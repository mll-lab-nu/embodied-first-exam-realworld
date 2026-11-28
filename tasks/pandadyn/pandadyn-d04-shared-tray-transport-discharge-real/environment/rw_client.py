"""Client for the robot service (eai-standard/3.0, docs/protocol/robot_api.md). Installed in the AI container at /opt/tools/rw_client.py.

    from rw_client import Robot
    r = Robot()                                    # $ROBOT_URL (the robot PC), waits until the service answers
    spec = r.spec()                                # action types and limits, cameras, proprio layout, budgets
    obs = r.get_obs(["cam_head"])                  # the frame of now: obs.last["cam_head"] -> uint8 (H, W, 3)
    obs = r.get_obs(last_s=1.0)                    # what the recorder kept of the last second (reading moves nothing)
    obs.meta["proprio"]                            # {"layout": [...], "now": [...]}
    res = r.submit("joint_position", A, dt=0.04)   # A: (T, n_joints) joint targets; returns when the motion is done
    res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames   # frames of the motion, at video_fps
    res = r.hold(2.0)                              # let 2 s pass with the robot holding its last target
    r.finish()                                     # end the episode: the state now is judged
"""
import base64, io, os, sys, time
import numpy as np
import requests
from PIL import Image

PROTOCOL = "eai-standard/3.0"
GONE = ("get_obs() only reads and takes no seconds: hold(seconds) lets time pass with the robot holding still "
        "(a hold chunk: POST /submit with interpolate \"hold\", seconds and no rows)")


class EpisodeOver(Exception):
    """The episode has ended (finish, the time or step limit, a fault, or the operator)."""


class RobotError(RuntimeError):
    """The robot service failed (5xx) or answered something that is not JSON."""


class Result(dict):
    """An answer of /observe, /submit or /reset: {"meta": {...}, "frames": [...]}, images decoded to uint8 (H, W, 3).
    .meta, .frames (one dict per frame: frame_step, frame_time_s, proprio, images, extrinsic_cv), .last ({camera: the
    newest image}), .stopped (why the service stopped a chunk early, or None)."""

    meta = property(lambda self: self["meta"])
    frames = property(lambda self: self.get("frames") or [])
    stopped = property(lambda self: self["meta"].get("stopped"))

    @property
    def last(self):
        out = {}
        for fr in self.frames:
            out.update(fr["images"])
        return out


def _json(r):
    try:
        d = r.json()
    except ValueError:
        d = None
    return d if isinstance(d, dict) else None


class Robot:
    def __init__(self, url=None, timeout=600.0):
        url = url or os.environ.get("ROBOT_URL")
        if not url:
            raise RuntimeError("no robot service address: set ROBOT_URL (e.g. http://<robot-pc>:8000) or pass Robot(url)")
        self.url = url.rstrip("/")
        self._seen = set(); t0 = time.time(); last = None
        while time.time() - t0 < timeout:
            try:
                r = requests.get(self.url + "/spec", timeout=10)
                if r.ok and _json(r) is not None:
                    self._spec = r.json()
                    if self._spec.get("protocol") != PROTOCOL:
                        raise RuntimeError(f"not an {PROTOCOL} service: protocol {self._spec.get('protocol')!r}")
                    return
                last = f"{r.status_code}: {r.text[:200]}"
            except requests.RequestException as e:
                last = e
            time.sleep(2)
        raise RuntimeError(f"robot service at {self.url} not answering: {last}")

    def spec(self):
        return self._spec

    def _check(self, r):
        """The JSON body of a response, or the matching exception."""
        d = _json(r)
        err = (d or {}).get("error") or r.text[:300]
        if r.status_code == 409 and (d or {}).get("done") is True:
            raise EpisodeOver((d or {}).get("reason") or err)
        if r.status_code == 409:                                 # e.g. "reset budget exhausted": the episode goes on
            raise ValueError(f"409: {err}")
        if r.status_code >= 500:
            raise RobotError(f"robot service error {r.status_code} on {r.request.path_url}: {err}"
                             + (f" ({d['detail']})" if d and d.get("detail") else ""))
        if r.status_code >= 400:
            raise ValueError(f"{r.status_code}: {err}")         # a malformed request: nothing ran
        if d is None:
            raise RobotError(f"robot service answered {r.status_code} with a body that is not a JSON object: {r.text[:300]!r}")
        return d

    def _post(self, path, body, timeout=900):
        while True:
            r = requests.post(self.url + path, json=body, timeout=(10, timeout))
            if r.status_code != 503:                      # 503: the operator is setting the scene
                break
            print(f"[rw_client] {((_json(r) or {}).get('error')) or r.text[:200]}", file=sys.stderr); time.sleep(5)
        d = self._check(r)
        for m in d.get("operator_messages") or []:
            if m["id"] not in self._seen:
                self._seen.add(m["id"]); print(f"[operator] {m['text']}", file=sys.stderr, flush=True)
        for fr in d.get("frames") or []:
            fr["images"] = {c: np.asarray(Image.open(io.BytesIO(base64.b64decode(b))).convert("RGB")) for c, b in fr["images"].items()}
        return Result(d) if "meta" in d else d

    def _cams(self, cameras):
        if isinstance(cameras, str):
            cameras = [cameras]
        return list(cameras) if cameras is not None else self._spec["default_cameras"]

    def status(self):
        """GET /status: the episode's counters (steps, time, done, reason), no images."""
        return self._check(requests.get(self.url + "/status", timeout=30))

    def wait_ready(self, timeout=600.0):
        """After a connection error: wait until GET /status answers again, then return it."""
        t0 = time.time(); last = None
        while time.time() - t0 < timeout:
            try:
                return self.status()
            except requests.RequestException as e:
                last = e
            time.sleep(5)
        raise RuntimeError(f"robot service did not answer within {timeout:.0f} s: {last}")

    def get_obs(self, cameras=None, last_s=0.0, video_fps=None, seconds=None):
        """What the cameras see, at once: nothing moves. last_s=0: the frame of now; last_s=n: also the frames the
        recorder kept of the last n seconds (at most spec()["timing"]["recorder"]["buffer_s"]), video_fps apart."""
        if seconds:
            raise ValueError(GONE)
        return self._post("/observe", {"cameras": self._cams(cameras), "last_s": float(last_s),
                                       **({} if video_fps is None else {"video_fps": video_fps})})

    def submit(self, action_type, actions, dt=None, interpolate="linear", cameras=None, video_fps=None, note=""):
        """Run a chunk of absolute joint targets (T, dim), rows dt seconds apart (default one control period), linear
        or hold between rows; returns when the motion is done, with frames of it at video_fps."""
        A = np.asarray(actions, float)
        if A.ndim == 1:
            A = A[None]
        return self._post("/submit", {"type": action_type, "actions": A.tolist(),
                                      "dt": float(dt or 1.0 / self._spec["control_hz"]), "interpolate": interpolate,
                                      "cameras": self._cams(cameras), "note": note,
                                      **({} if video_fps is None else {"video_fps": video_fps})})

    def hold(self, seconds, cameras=None, video_fps=None, note=""):
        """Let `seconds` pass with the robot holding its last target (a hold chunk); returns frames like submit."""
        return self._post("/submit", {"type": next(iter(self._spec["action_types"])), "interpolate": "hold",
                                      "seconds": float(seconds), "cameras": self._cams(cameras), "note": note,
                                      **({} if video_fps is None else {"video_fps": video_fps})})

    def finish(self):
        """POST /finish: end the episode now; the state it is in is judged. After it every call but spec() and status()
        is refused (EpisodeOver). Returns the service's answer ({"ok": true, ...status fields})."""
        return self._post("/finish", {})

    def reset(self, cameras=None):
        """POST /reset (tasks with a reset budget): the robot goes to its start pose, a person rebuilds the scene, and
        the new episode's first frame comes back. Your clock keeps running meanwhile. No resets left: a ValueError,
        and the episode goes on."""
        return self._post("/reset", {"cameras": self._cams(cameras)}, timeout=3600)

    def kinematics(self, body):
        """POST /kinematics: never moves the robot."""
        return self._post("/kinematics", body)

    def fk(self, q, links=None):
        """{"ok", "frame", "poses": {link: [x, y, z, qw, qx, qy, qz]}} for joint vector q."""
        return self.kinematics({"op": "fk", "q": [float(v) for v in np.asarray(q).reshape(-1)],
                                **({} if links is None else {"links": list(links)})})

    def ik(self, targets, seed=None):
        """targets {link: [x, y, z, qw, qx, qy, qz]} (one link of spec()["kinematics"]["ik_targets"]) ->
        {"ok", "q", "error": {link: {"pos_m", "rot_rad"}}}; ok is false when there is no solution."""
        return self.kinematics({"op": "ik", "targets": {k: [float(v) for v in p] for k, p in targets.items()},
                                **({} if seed is None else {"seed": [float(v) for v in np.asarray(seed).reshape(-1)]})})

    def say(self, text):
        """Assisted trials: a message to the person watching the trial."""
        return self._post("/message", {"text": str(text)})

    def messages(self, since=0):
        """Assisted trials: the person's messages with an id above since."""
        return self._check(requests.get(self.url + "/message", params={"since": since}, timeout=30)).get("messages", [])
