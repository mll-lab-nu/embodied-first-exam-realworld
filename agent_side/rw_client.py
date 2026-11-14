"""Client for the robot service (efe-robot/1, docs/protocol/robot_api.md). Installed in the AI container at /opt/tools/rw_client.py.

    from rw_client import Robot
    r = Robot()                                    # $ROBOT_URL (the robot PC), waits until the service answers
    spec = r.spec()                                # joints and limits, cameras, control rate, time and step limits
    obs = r.observe(["cam_head"])                  # obs["frames"][-1]["images"]["cam_head"] -> uint8 (H, W, 3)
    res = r.submit(A, dt=0.04, cameras=["cam_head"], fps=5)   # A: (T, n_joints) joint targets; frames of the motion
    res["clipped"], res["stopped"], res["episode"]  # what was clipped, why it stopped early, steps and time left
    r.finish()                                     # end the episode: the state now is judged
"""
import base64, io, os, sys, time
import numpy as np
import requests
from PIL import Image


class EpisodeOver(Exception):
    """The episode has ended (finish, time or step limit, a fault, or the operator)."""


class RobotError(RuntimeError):
    """The robot service failed (5xx) or answered something that is not JSON."""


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
                    self._spec = r.json(); return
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
        if r.status_code == 409:
            raise EpisodeOver((d or {}).get("reason") or err)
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
            if r.status_code != 503:                      # 503: the operator is still setting the scene
                break
            print(f"[rw_client] {((_json(r) or {}).get('error')) or r.text[:200]}", file=sys.stderr); time.sleep(5)
        d = self._check(r)
        for m in d.get("operator_messages") or []:
            if m["id"] not in self._seen:
                self._seen.add(m["id"]); print(f"[operator] {m['text']}", file=sys.stderr, flush=True)
        for fr in d.get("frames") or []:
            fr["images"] = {c: np.asarray(Image.open(io.BytesIO(base64.b64decode(b))).convert("RGB")) for c, b in fr["images"].items()}
        return d

    def observe(self, cameras=None, seconds=0.0, fps=10):
        return self._post("/observe", {"cameras": cameras or self._spec["default_cameras"], "seconds": float(seconds), "fps": fps})

    def submit(self, actions, dt=None, cameras=None, fps=10):
        A = np.asarray(actions, float)
        if A.ndim == 1:
            A = A[None]
        return self._post("/submit", {"actions": A.tolist(), "dt": float(dt or 1.0 / self._spec["control_hz"]),
                                      "cameras": cameras if cameras is not None else self._spec["default_cameras"], "fps": fps})

    def finish(self):
        return self._post("/finish", {})

    def reset(self, cameras=None):
        return self._post("/reset", {"cameras": cameras or self._spec["default_cameras"]}, timeout=3600)

    def fk(self, q):
        return self._post("/kinematics", {"fk": [float(v) for v in q]})["poses"]

    def ik(self, link, pose, seed=None):
        r = self._post("/kinematics", {"ik": {"link": link, "pose": [float(v) for v in pose],
                                              **({} if seed is None else {"seed": [float(v) for v in seed]})}})
        return np.asarray(r["q"]) if r["ok"] else None

    def say(self, text):
        return self._post("/message", {"text": str(text)})

    def messages(self, since=0):
        return self._check(requests.get(self.url + "/message", params={"since": since}, timeout=30)).get("messages", [])
