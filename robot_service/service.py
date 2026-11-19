#!/usr/bin/env python3
"""Robot service (docs/protocol/robot_api.md, efe-robot/1): runs on the robot PC, one process per trial.

  port 8000  the AI's API: /spec /observe /submit /finish (+ /reset /message /kinematics)
  port 8080  the operator console (with a token): cameras, the AI's calls, the trial buttons; also read by our
             scripts/run_trial.py (waits for Reset done, collects the trial folder) and the live board

The robot is reached only through a driver (driver.py): the lab's my_robot.py, the one file a lab writes. Usage:
  python3 robot_service/service.py --check [--task TASK]           check the driver: read-only checks, holding still,
                                                                    then the API's conformance test (conformance.py)
  python3 robot_service/service.py --task TASK --trial T-0001      one trial: checks the driver (read-only), prints the
                                                                    console's link, waits for the operator's Reset done
  python3 robot_service/service.py --check --url http://<robot PC>:8000
                                                                    the conformance test against a running service (a
                                                                    lab's own implementation of the API)
  TASK: a task folder (tasks/<benchmark>/<task>) or its service.json.
  --driver: robot_service/my_robot.py by default; any driver file (path.py or path.py:Class), "fake" (fake_driver.py),
            or an importable module:Class. The console's token is kept in <data>/.console_token, so its link stays the same.
"""
from __future__ import annotations
import argparse, base64, collections, csv, importlib, importlib.util, inspect, io, json, os, secrets, socket, sys, tarfile, threading, time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import numpy as np
from PIL import Image
import driver as _driver_module
from driver import Driver
import selfcheck

sys.modules.setdefault("robot_service.driver", _driver_module)   # one Driver class, however a lab's driver imports it

API = "efe-robot/1"
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
# the settings of `--check` without --task (a task's service.json has the same keys)
CHECK_TASK = {"name": "self-check", "time_limit_s": 600, "step_limit": 200, "resets": 0, "max_chunk_s": 10,
              "max_images_per_call": 100, "assistance": "none", "record_fps": 5, "record_after_end_s": 1}


def jpeg(img, q=85) -> bytes:
    b = io.BytesIO(); Image.fromarray(np.asarray(img, np.uint8)).save(b, "JPEG", quality=q); return b.getvalue()


def quat_to_mat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def refuse(msg):
    raise SystemExit("[robot] refusing to start: " + msg)


class EndOfEpisode(Exception):
    pass


class BadRequest(ValueError):
    """A malformed request: answered 400, nothing ran, the episode goes on."""


def num(b, key, default, lo, hi, lo_open=False):
    """A numeric request field; anything else (null, a string, a list, NaN, out of range) is a BadRequest."""
    v = b.get(key, default)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not np.isfinite(v) \
            or (v <= lo if lo_open else v < lo) or v > hi:
        raise BadRequest(f"{key} must be a number in {'(' if lo_open else '['}{lo:g}, {hi:g}]")
    return float(v)


def vec(v, n, key):
    """A list of n finite numbers, else a BadRequest."""
    try:
        a = np.asarray(v, float)
    except (TypeError, ValueError):
        a = None
    if a is None or a.shape != (n,) or not np.all(np.isfinite(a)):
        raise BadRequest(f"{key} must be a list of {n} numbers")
    return a


class Trial:
    def __init__(self, driver, task: dict, data: str, trial_id: str):
        self.d, self.task, self.data, self.trial_id = driver, task, data, trial_id
        info = driver.info(); self.info = info
        self.names = [j["name"] for j in info["joints"]]
        self.lo = np.array([j["lo"] for j in info["joints"]], float); self.hi = np.array([j["hi"] for j in info["joints"]], float)
        self.vmax = np.array([j["vmax"] for j in info["joints"]], float); self.hz = float(info["control_hz"])
        self.D = len(self.names)
        self.agent_cams = list(task.get("cameras") or info["cameras"].keys())
        # ---- refuse to start on a configuration that cannot run safely (before anything is written)
        missing = [c for c in self.agent_cams if c not in info["cameras"]]
        if missing:
            refuse(f"the task wants cameras {missing}, the driver has {list(info['cameras'])}")
        if len(info["home"]) != self.D:
            refuse(f"info()['home'] has {len(info['home'])} values, the driver has {self.D} joints")
        groups = info["proprio"].get("groups") or {}
        missing = [g for g in task.get("required_proprio") or [] if g not in groups]
        if missing:
            refuse(f"the task needs proprio groups {missing}; the driver's info()['proprio']['groups'] has {list(groups)}")
        ws = info.get("workspace")
        if ws:
            if not self.has("fk"):
                refuse("info() has a workspace but the driver does not implement fk(): the safe area cannot be checked")
            try:
                poses = driver.fk(np.asarray(info["home"], float))
            except Exception as e:  # noqa: BLE001
                refuse(f"fk(home) failed: {e!r}")
            missing = [k for k in ws if k not in poses]
            if missing:
                refuse(f"fk(home) has no pose for the workspace links {missing} (it has {list(poses)})")
        self.witness = list(info.get("witness_cameras", []))
        self.lock = threading.RLock()            # episode state
        self.motion = threading.Lock()           # one call that moves time at a time
        self.t_first = None; self.t_start = None; self.steps = 0; self.done = False; self.reason = None
        self.end_request = None; self.started = False; self.waiting_reset = False; self.resets = 0
        self.paused = False; self.paused_s = 0.0; self.pauses = []; self.interventions = []; self.messages = []; self.delivered = 0
        self.target = None; self.calls = 0; self.final = None; self.verdict = None; self.note = None
        self.views = collections.deque(maxlen=60); self.n_views = 0   # the last images each /observe or /submit returned to the AI
        self.time_limit = float(task["time_limit_s"]); self.step_limit = int(task["step_limit"])
        self.n_resets = int(task.get("resets", 0)); self.assistance = task.get("assistance", "none")
        self.max_chunk_s = float(task.get("max_chunk_s", 10)); self.max_images = int(task.get("max_images_per_call", 600))
        self.spec = self._spec()
        # ---- records
        os.makedirs(data); os.makedirs(os.path.join(data, "video"))
        with open(os.path.join(data, "spec.json"), "w") as f:
            json.dump(self.spec, f, indent=1)
        self.f_calls = open(os.path.join(data, "calls.jsonl"), "a"); self.f_events = open(os.path.join(data, "events.jsonl"), "a")
        self.f_traj = open(os.path.join(data, "trajectory.csv"), "w", newline=""); self.traj = csv.writer(self.f_traj)
        self.traj.writerow(["t", "step"] + [f"target_{n}" for n in self.names] + [f"q_{n}" for n in self.names])
        self.f_prop = open(os.path.join(data, "proprio.csv"), "w", newline=""); self.prop = csv.writer(self.f_prop)
        self.prop.writerow(["t", "step"] + list(info["proprio"]["names"])); self.f_prop.flush()
        self.event("service_start", trial=trial_id, task=task.get("name"), robot=info.get("robot"))

    # ---------------------------------------------------------------- records
    def event(self, ev, **kw):
        with self.lock:
            self.f_events.write(json.dumps({"t": round(time.time(), 3), "ev": ev, **kw}) + "\n"); self.f_events.flush()

    def call_log(self, **kw):
        with self.lock:
            self.f_calls.write(json.dumps({"t": round(time.time(), 3), **kw}) + "\n"); self.f_calls.flush()

    def proprio_row(self, st=None, flush=True):
        st = st or self.d.read()
        with self.lock:
            self.prop.writerow([round(time.time(), 4), self.steps] + [round(float(v), 6) for v in st["proprio"]])
            if flush:
                self.f_prop.flush()

    def agent_time(self):
        return 0.0 if self.t_first is None else time.time() - self.t_first

    def episode(self):
        return {"steps_used": self.steps, "steps_left": max(0, self.step_limit - self.steps),
                "time_left_s": round(max(0.0, self.time_limit - self.agent_time()), 1), "done": self.done,
                "reason": self.reason, "resets_left": self.n_resets - self.resets}

    # ---------------------------------------------------------------- spec
    def _spec(self):
        info = self.info; cams = {}
        for c in self.agent_cams:
            ci = info["cameras"][c]; m = ci["mount"]
            mount = ({"type": "static", "world_to_camera": m["extrinsic_cv"]} if m["type"] == "static"
                     else {"type": "link", "link": m["link"], "link_to_camera": m["extrinsic_cv"]})
            cams[c] = {"width": ci["resolution"][0], "height": ci["resolution"][1], "intrinsics": ci["intrinsic_cv"], "mount": mount}
        eps = ["/spec", "/observe", "/submit", "/finish"] + (["/reset"] if self.n_resets else []) \
            + (["/message"] if self.assistance != "none" else []) + (["/kinematics"] if self.has("fk") else [])
        return {"api": API, "robot": info.get("robot"), "control_hz": self.hz, "execution": "wait",
                "action": {"type": "joint_position", "names": self.names, "lo": self.lo.tolist(), "hi": self.hi.tolist(),
                           "vmax": self.vmax.tolist(), "units": info.get("action_units", "rad")},
                "state": info["proprio"], "cameras": cams, "default_cameras": self.agent_cams[:1],
                "world": info.get("world"), "kinematics_links": info.get("kinematics_links", []),
                "limits": {"time_s": self.time_limit, "steps": self.step_limit, "max_chunk_s": self.max_chunk_s,
                           "max_images_per_call": self.max_images},
                "resets": self.n_resets, "endpoints": eps}

    def has(self, m):
        """Whether the driver implements an optional method (does not inherit driver.Driver's)."""
        f = getattr(type(self.d), m, None)
        return callable(f) and f is not getattr(Driver, m, None)

    # ---------------------------------------------------------------- frames
    def frame(self, cams):
        st = self.d.read(); imgs = self.d.images(cams); poses = {}
        for c in cams:
            m = self.info["cameras"][c]["mount"]
            if m["type"] == "link":
                p = self.d.link_pose(m["link"]); T = np.eye(4); T[:3, :3] = quat_to_mat(p[3:7]); T[:3, 3] = p[:3]
                L2C = np.vstack([np.asarray(m["extrinsic_cv"], float), [0, 0, 0, 1]])
                poses[c] = (L2C @ np.linalg.inv(T))[:3].round(5).tolist()
        return {"t": round(time.time() - (self.t_start or time.time()), 3), "step": self.steps, "state": list(map(float, st["proprio"])),
                "images": {c: base64.b64encode(jpeg(imgs[c])).decode() for c in cams}, "camera_poses": poses}, st

    def keep_view(self, path, frames):
        """Keep what the AI just received (the last frame of the call, per camera) for the console and the live board."""
        with self.lock:
            self.n_views += 1
            self.views.append({"id": self.n_views, "t": round(time.time(), 3), "path": path, "step": self.steps,
                               "n_frames": len(frames), "cameras": list(frames[-1]["images"]),
                               "jpeg": {c: base64.b64decode(b) for c, b in frames[-1]["images"].items()}})

    # ---------------------------------------------------------------- ending
    def request_end(self, reason, detail=None):
        """End the episode now (or at the next control step if a motion is running)."""
        with self.lock:
            if self.done:
                return
            self.end_request = (reason, detail)
        self.try_pending()

    def try_pending(self):
        if self.end_request and self.motion.acquire(blocking=False):
            try:
                self._finish_pending()
            finally:
                self.motion.release()

    def _finish_pending(self):
        with self.lock:
            if self.done or not self.end_request:
                return
            reason, detail = self.end_request; self.end_request = None
        self.finish(reason, detail)

    def infra_error(self, reason):
        if self.verdict in ("void", "fail"):            # the operator's verdict decides
            return self.verdict == "void"
        return reason == "void" or reason.startswith("fault: hardware")

    def write_final(self):
        with self.lock:
            with open(os.path.join(self.data, "final.json"), "w") as f:
                json.dump(self.final, f, indent=1)

    def finish(self, reason, detail=None):
        with self.lock:
            if self.done:
                return
            self.done = True; self.reason = reason
        try:
            self.d.hold()
        except Exception:  # noqa: BLE001
            traceback.print_exc()
        try:
            self.proprio_row()                          # the end state, robot holding
        except Exception:  # noqa: BLE001
            traceback.print_exc()
        judge = None
        try:
            judge = self.d.judge()
        except Exception as e:  # noqa: BLE001
            judge = {"error": repr(e)}
        with self.lock:
            self.final = {"trial": self.trial_id, "task": self.task.get("name"), "reason": reason, "detail": detail,
                          "operator_verdict": self.verdict, "operator_note": self.note, "infra_error": self.infra_error(reason),
                          "steps": self.steps, "agent_time_s": round(self.agent_time(), 1), "calls": self.calls,
                          "resets": self.resets, "assistance": self.assistance, "interventions": self.interventions,
                          "n_interventions": len(self.interventions), "assisted": bool(self.interventions),
                          "paused_s": round(self.paused_s, 1), "pauses": self.pauses,
                          "n_messages_operator": sum(m["from"] == "operator" for m in self.messages),
                          "n_messages_agent": sum(m["from"] == "agent" for m in self.messages),
                          "checker": judge, "verdict": "pending_judges", "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
            self.write_final()
        self.event("episode_end", reason=reason, detail=detail, steps=self.steps, checker=judge)
        print(f"[robot] episode ended: {reason} after {self.steps} steps", flush=True)

    def check_end(self):
        if self.end_request:
            self._finish_pending()
        if not self.done and self.t_first is not None and self.agent_time() >= self.time_limit:
            self.finish("time_limit")
        if not self.done and self.steps >= self.step_limit:
            self.finish("step_limit")
        if self.done:
            raise EndOfEpisode(self.reason)

    # ---------------------------------------------------------------- motion
    def run(self, rows, cams, fps, count=True):
        """Execute control-rate targets in real time (the caller holds self.motion). count=False: a move that is not
        the agent's (the reset's move home), checked and recorded the same way but using no steps.
        Returns (frames, stopped, rows done)."""
        every = max(1, int(round(self.hz / max(1, fps)))) if cams else 0
        P = 1.0 / self.hz; frames = []; stopped = None; n_done = 0; prev = self.target.copy(); t_next = time.monotonic()
        try:
            for i, row in enumerate(rows):
                self.check_end()
                while self.paused:
                    self.d.hold(); time.sleep(0.05); self.paused_s += 0.05; self.check_end()
                if np.any(np.abs(row - prev) * self.hz > self.vmax * 1.001):
                    j = int(np.argmax(np.abs(row - prev) * self.hz / self.vmax))
                    stopped = f"speed limit of {self.names[j]} at row {i}"; break
                bad = self.workspace_violation(row)
                if bad:
                    stopped = f"{bad} at row {i}"; break
                time.sleep(max(0.0, t_next - time.monotonic()))
                self.d.command(row); prev = row; self.target = row.copy()
                # the next command at least one period after this one: a late period is never made up, so the
                # speed check above (one row per period) holds for what the robot receives
                t_next = max(t_next + P, time.monotonic() + P)
                time.sleep(max(0.0, t_next - time.monotonic()))
                st = self.d.read(); self.steps += 1 if count else 0
                self.traj.writerow([round(time.time(), 4), self.steps] + [round(float(v), 5) for v in row]
                                   + [round(float(v), 5) for v in st["q"]])
                self.proprio_row(st, flush=False)
                if st.get("fault"):
                    self.finish("fault: " + str(st["fault"])); stopped = str(st["fault"]); break
                n_done += 1
                if every and (i % every == 0 or i == len(rows) - 1):
                    frames.append(self.frame(cams)[0])
            else:
                self.check_end()
        except EndOfEpisode as e:
            stopped = stopped or f"episode ended ({e})"
        self.f_traj.flush(); self.f_prop.flush()
        if stopped and not self.done:
            self.d.hold(); self.target = np.asarray(self.d.read()["q"], float)
            self.event("stopped", why=stopped, step=self.steps)
        return frames, stopped, n_done

    def workspace_violation(self, row):
        ws = self.info.get("workspace")
        if not ws:
            return None
        poses = self.d.fk(row)
        for link, box in ws.items():
            p = poses[link]
            for k, i in zip("xyz", range(3)):
                if not box[k][0] <= p[i] <= box[k][1]:
                    return f"{link} {k}={p[i]:.3f} m outside the safe area [{box[k][0]}, {box[k][1]}]"
        return None

    # ---------------------------------------------------------------- operator
    def operator(self, kind, text=""):
        """A console button. reset_done / fail / void / pause / resume are the operator's (pause holds the robot, the
        clock keeps running, and it is not an intervention); message is an intervention (assisted trials); agent_stopped
        is scripts/run_trial.py's, when the AI's session ends without /finish."""
        text = str(text or "")[:2000]
        self.event("operator", kind=kind, text=text, step=self.steps)
        if kind == "reset_done":
            with self.lock:
                opened = not self.started or self.waiting_reset
                if not self.started:
                    self.started = True; self.t_start = time.time(); self.target = np.asarray(self.d.read()["q"], float)
                    self.event("episode_open", step=self.steps)
                self.waiting_reset = False
            if opened and not self.done:
                self.proprio_row()                      # the start state
            return {"ok": True}
        if kind == "agent_stopped":                     # the AI's session ended without /finish (scripts/run_trial.py)
            with self.lock:
                if self.done or not self.started:
                    return {"ok": False, "error": "the episode is not running"}
            self.request_end("agent_stopped", text or None)
            return {"ok": True}
        if kind in ("fail", "void"):
            with self.lock:
                self.verdict, self.note = kind, text or None
                if self.done:                           # after the end (e.g. a fault): the verdict still counts
                    self.event("verdict_after_end", verdict=kind, reason=self.reason)
                    if self.final is not None:          # (otherwise finish() is writing it and picks the verdict up)
                        self.final.update(operator_verdict=kind, operator_note=self.note,
                                          infra_error=self.infra_error(self.final["reason"]))
                        self.write_final()
                    return {"ok": True}
            self.request_end({"fail": "operator_fail", "void": "void"}[kind])
            return {"ok": True}
        if kind in ("pause", "resume"):
            with self.lock:
                self.paused = kind == "pause"
                self.pauses.append({"kind": kind, "text": text, "t": round(time.time(), 3), "step": self.steps,
                                    "agent_time_s": round(self.agent_time(), 1)})
            return {"ok": True}
        if kind != "message":
            return {"ok": False, "error": "unknown button"}
        if self.assistance == "none":
            return {"ok": False, "error": "official trial: no messages to the AI"}
        with self.lock:
            self.interventions.append({"kind": kind, "text": text, "t": round(time.time(), 3), "step": self.steps,
                                       "agent_time_s": round(self.agent_time(), 1)})
            self.add_message("operator", text)
        return {"ok": True}

    def add_message(self, frm, text):
        with self.lock:
            m = {"id": len(self.messages) + 1, "t": round(time.time(), 3), "from": frm, "text": str(text)[:2000],
                 "step": self.steps, "agent_time_s": round(self.agent_time(), 1)}
            self.messages.append(m)
            with open(os.path.join(self.data, "messages.jsonl"), "a") as f:
                f.write(json.dumps(m) + "\n")
            return m

    def new_operator_messages(self):
        with self.lock:
            out = [{"id": m["id"], "t": m["t"], "text": m["text"]} for m in self.messages
                   if m["from"] == "operator" and m["id"] > self.delivered]
            if out:
                self.delivered = out[-1]["id"]
            return out


# -------------------------------------------------------------------- the AI's API (port 8000)
def make_api(T: Trial):
    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def reply(self, code, obj):
            if code == 200 and isinstance(obj, dict) and self.path.split("?")[0] != "/spec":
                obj.setdefault("episode", T.episode())
                msgs = T.new_operator_messages()
                if msgs:
                    obj["operator_messages"] = msgs
            body = json.dumps(obj).encode()
            try:
                self.send_response(code); self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass
            T.call_log(method=self.command, path=self.path, status=code, step=T.steps,
                       **({"error": obj.get("error")} if code >= 400 else {}))

        def bad(self, e):
            return self.reply(400, {"error": f"{e} (nothing ran)"})

        def body(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                raise BadRequest("bad Content-Length") from None
            if n < 0 or n > 64 << 20:
                raise BadRequest("bad Content-Length")
            try:
                b = json.loads(self.rfile.read(n) or b"{}")
            except ValueError as e:
                raise BadRequest(f"body is not JSON: {e}") from None
            if not isinstance(b, dict):
                raise BadRequest("body must be a JSON object")
            return b

        def touch(self):
            """The AI's first request other than /spec and GET /message (after Reset done) starts the episode clock."""
            with T.lock:
                if T.t_first is None and T.started:
                    T.t_first = time.time(); T.event("first_request")

        def do_GET(self):
            path, _, q = self.path.partition("?")
            if path == "/spec":
                return self.reply(200, T.spec)
            if path == "/message" and T.assistance != "none":
                try:
                    since = int((parse_qs(q).get("since") or ["0"])[0] or 0)
                except ValueError:
                    return self.bad("since must be an integer")
                with T.lock:
                    msgs = [{"id": m["id"], "t": m["t"], "text": m["text"]} for m in T.messages if m["from"] == "operator" and m["id"] > since]
                return self.reply(200, {"messages": msgs})
            return self.reply(404, {"error": "no such endpoint"})

        def do_POST(self):
            path = self.path.split("?")[0]
            if path not in ("/observe", "/submit", "/finish", "/reset", "/message", "/kinematics"):
                return self.reply(404, {"error": "no such endpoint"})
            try:
                b = self.body()
            except BadRequest as e:
                return self.bad(e)
            if path == "/kinematics":
                return self.kinematics(b)
            if path == "/message":
                if T.assistance == "none":
                    return self.reply(404, {"error": "no such endpoint"})
                if not isinstance(b.get("text"), str) or not b["text"].strip():
                    return self.bad("text must be a non-empty string")
                self.touch(); m = T.add_message("agent", b["text"]); T.event("agent_message", id=m["id"])
                return self.reply(200, {"ok": True, "id": m["id"]})
            if not T.started:
                return self.reply(503, {"error": "the operator has not finished setting the scene (reset done); retry in a few seconds"})
            self.touch()
            with T.motion:
                if T.waiting_reset:
                    return self.reply(503, {"error": "the operator is resetting the scene; retry in a few seconds"})
                T.calls += 1
                try:
                    if T.done and path != "/observe":
                        return self.reply(409, {"error": "episode finished", "reason": T.reason})
                    T.check_end() if path != "/observe" else None
                    return getattr(self, "ep_" + path.strip("/"))(b)
                except EndOfEpisode:
                    return self.reply(409, {"error": "episode finished", "reason": T.reason})
                except BadRequest as e:
                    return self.bad(e)
                except Exception as e:  # noqa: BLE001  (the driver failed)
                    traceback.print_exc(); T.finish("fault: service error " + repr(e)[:200])
                    return self.reply(500, {"error": "service error", "detail": repr(e)[:200]})

        def cams_fps(self, b):
            cams = b.get("cameras", T.spec["default_cameras"])
            if isinstance(cams, str):
                cams = [cams]
            if not isinstance(cams, list) or any(not isinstance(c, str) or c not in T.agent_cams for c in cams):
                raise BadRequest(f"cameras must be a list of {T.agent_cams}")
            return cams, num(b, "fps", min(10.0, T.hz), 0, T.hz, lo_open=True)

        def ep_observe(self, b):
            cams, fps = self.cams_fps(b); s = num(b, "seconds", 0, 0, T.max_chunk_s)
            n = int(round(s * T.hz))
            if len(cams) * (n / max(1, round(T.hz / fps)) + 2) > T.max_images:
                raise BadRequest(f"more than {T.max_images} images in one call: lower fps, seconds or cameras")
            frames = []; stopped = None
            if n and not T.done:
                frames, stopped, _ = T.run(np.repeat(T.target[None], n, 0), cams, fps)
            fr, st = T.frame(cams); frames.append(fr); T.keep_view("/observe", frames)
            return self.reply(200, {"frames": frames, "stopped": stopped, "state": fr["state"]})

        def ep_submit(self, b):
            cams, fps = self.cams_fps(b)
            try:
                A = np.asarray(b.get("actions"), float)
            except (TypeError, ValueError):
                raise BadRequest("actions must be a list of rows of numbers") from None
            if A.ndim != 2 or A.shape[1] != T.D or len(A) == 0:
                raise BadRequest(f"actions must be T rows of {T.D} values ({', '.join(T.names)})")
            if not np.all(np.isfinite(A)):
                raise BadRequest("actions contain NaN or inf")
            dt = num(b, "dt", 1.0 / T.hz, 0, T.max_chunk_s, lo_open=True); k = int(round(dt * T.hz))
            if k < 1 or abs(k / T.hz - dt) > 1e-6:
                raise BadRequest(f"dt must be a multiple of the control period {1.0 / T.hz:g} s")
            if len(A) * dt > T.max_chunk_s + 1e-9:
                raise BadRequest(f"a chunk may cover at most {T.max_chunk_s} s")
            if len(cams) * (len(A) * k / max(1, round(T.hz / fps)) + 2) > T.max_images:
                raise BadRequest(f"more than {T.max_images} images in one call: lower fps or cameras")
            clipped = [[int(i), int(j)] for i, j in zip(*np.where((A < T.lo) | (A > T.hi)))]
            A = np.clip(A, T.lo, T.hi); rows = []; prev = T.target.copy()
            for r in A:
                for s in range(1, k + 1):
                    rows.append(prev + (r - prev) * s / k)
                prev = r
            frames, stopped, n_done = T.run(np.array(rows), cams, fps)
            fr, _ = T.frame(cams); frames.append(fr); T.keep_view("/submit", frames)
            return self.reply(200, {"executed_rows": n_done // k, "clipped": clipped, "stopped": stopped, "frames": frames,
                                    "state": fr["state"]})

        def ep_finish(self, b):
            T.finish("finish"); return self.reply(200, {"ok": True})

        def ep_reset(self, b):
            cams, _ = self.cams_fps(b)
            if T.resets >= T.n_resets:
                raise BadRequest(f"no resets left (this task allows {T.n_resets})")
            T.resets += 1; T.event("reset_requested", n=T.resets, step=T.steps)
            home = np.asarray(T.info["home"], float); cur = T.target.copy()
            n = max(1, int(np.ceil(np.max(np.abs(home - cur) / (0.5 * T.vmax)) * T.hz)))
            _, stopped, _ = T.run(cur + (home - cur) * (np.arange(1, n + 1) / n)[:, None], [], 1, count=False)  # not the agent's: no steps
            if stopped and not T.done:
                T.finish("void", "the move home for the reset was stopped: " + stopped)
            T.check_end()
            T.d.hold()
            with T.lock:
                T.waiting_reset = True
            T.motion.release()                                         # Fail / Void / faults need the lock meanwhile
            try:
                t0 = time.time()
                while T.waiting_reset and not T.done:                 # the operator rebuilds the scene, presses reset done
                    if time.time() - t0 > float(T.task.get("reset_timeout_s", 1800)):
                        T.request_end("void", "the reset was not finished in time"); break
                    time.sleep(0.2)
            finally:
                T.motion.acquire()
                with T.lock:
                    T.waiting_reset = False
            T.check_end()
            ok, detail = T.d.check_scene()
            if not ok:
                T.finish("void", "scene check failed after the reset: " + str(detail)); T.check_end()
            T.event("reset_done", n=T.resets, step=T.steps)
            fr, _ = T.frame(cams)
            return self.reply(200, {"frames": [fr], "state": fr["state"]})

        def kinematics(self, b):
            if not T.has("fk"):
                return self.reply(404, {"error": "no such endpoint"})
            self.touch()
            try:
                if "fk" in b:
                    q = vec(b["fk"], T.D, "fk")
                    return self.reply(200, {"poses": {k: list(map(float, v)) for k, v in T.d.fk(q).items()}})
                if "ik" in b:
                    r = b["ik"]; links = T.info.get("kinematics_links") or []
                    if not isinstance(r, dict):
                        raise BadRequest('ik must be {"link": ..., "pose": [x, y, z, qw, qx, qy, qz], "seed": [q...]}')
                    if not isinstance(r.get("link"), str) or (links and r["link"] not in links):
                        raise BadRequest(f"ik.link must be one of {links}")
                    pose = vec(r.get("pose"), 7, "ik.pose")
                    seed = vec(r["seed"], T.D, "ik.seed") if r.get("seed") is not None else \
                        (T.target.copy() if T.target is not None else np.asarray(T.d.read()["q"], float))
                    if not T.has("ik"):
                        raise BadRequest("this robot's driver has no ik")
                    q = T.d.ik(r["link"], pose.tolist(), seed)
                    return self.reply(200, {"ok": q is not None, "q": None if q is None else list(map(float, q))})
                raise BadRequest('send {"fk": q} or {"ik": {"link", "pose", "seed"}}')
            except BadRequest as e:
                return self.bad(e)
            except Exception as e:  # noqa: BLE001  (the driver's fk/ik failed: the episode goes on)
                traceback.print_exc()
                return self.reply(500, {"error": "kinematics failed in the driver", "detail": repr(e)[:200]})
    return H


# -------------------------------------------------------------------- recorder: every camera, the whole trial
class Recorder:
    def __init__(self, T: Trial, fps: float):
        self.T, self.fps = T, fps; self.latest = {}; self.cond = threading.Condition(); self.stop_at = None
        self.closed = threading.Event()                     # set once the trial folder is complete
        self.cams = T.agent_cams + T.witness
        self.files = {c: open(os.path.join(T.data, "video", f"{c}.mjpeg"), "ab") for c in self.cams}
        self.index = {c: open(os.path.join(T.data, "video", f"{c}.jsonl"), "a") for c in self.cams}
        threading.Thread(target=self.loop, daemon=True).start()

    def loop(self):
        while True:
            t = time.time()
            if self.T.done and self.stop_at is None:
                self.stop_at = t + float(self.T.task.get("record_after_end_s", 10))
            if self.stop_at and t > self.stop_at:
                for f in list(self.files.values()) + list(self.index.values()):
                    f.close()
                self.closed.set()
                print(f"[robot] trial {self.T.trial_id} over ({self.T.reason}); its folder is complete: {self.T.data}", flush=True)
                return
            try:
                imgs = self.T.d.images(self.cams)
                for c, img in imgs.items():
                    j = jpeg(img, 75); f = self.files[c]; off = f.tell(); f.write(j); f.flush()
                    self.index[c].write(json.dumps({"t": round(t, 3), "step": self.T.steps, "off": off, "len": len(j)}) + "\n")
                    self.index[c].flush()
                with self.cond:
                    self.latest = {c: jpeg(imgs[c], 70) for c in imgs}; self.cond.notify_all()
            except Exception:  # noqa: BLE001
                traceback.print_exc()
            time.sleep(max(0.0, t + 1.0 / self.fps - time.time()))


# -------------------------------------------------------------------- operator console (port 8080)
def make_console(T: Trial, R: Recorder, token: str):
    page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "console.html"), encoding="utf-8").read()

    class C(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def ok(self):
            q = parse_qs(urlsplit(self.path).query)
            return bool(token) and ((q.get("token") or [""])[0] == token or self.headers.get("X-Token") == token)

        def send(self, code, ctype, body):
            self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body)

        def js(self, obj):
            self.send(200, "application/json", json.dumps(obj).encode())

        def do_GET(self):
            if not self.ok():
                return self.send(401, "text/plain", "token required: open /?token=...".encode())
            path = urlsplit(self.path).path
            cfg = {"cameras": R.cams, "agent_cameras": T.agent_cams, "assistance": T.assistance,
                   "trial": T.trial_id, "task": T.task.get("name"), "record_fps": R.fps}
            if path == "/":
                return self.send(200, "text/html; charset=utf-8", page.replace("__CONFIG__", json.dumps(cfg)).encode())
            if path == "/api/config":
                return self.js(cfg)
            if path == "/api/views":                       # what the AI received: newest last
                try:
                    since = int((parse_qs(urlsplit(self.path).query).get("since") or ["0"])[0])
                except ValueError:
                    since = 0
                with T.lock:
                    return self.js({"views": [{k: v for k, v in w.items() if k != "jpeg"} for w in T.views if w["id"] > since]})
            if path.startswith("/api/view/") and path.endswith(".jpg"):   # /api/view/<id>/<camera>.jpg
                vid, _, cam = path[len("/api/view/"):-len(".jpg")].partition("/")
                with T.lock:
                    j = next((w["jpeg"].get(cam) for w in T.views if str(w["id"]) == vid), None)
                return self.send(200, "image/jpeg", j) if j else self.send(404, "text/plain", b"no such view")
            if path.startswith("/api/snapshot/") and path.endswith(".jpg"):  # the latest recorder frame of one camera
                with R.cond:
                    j = R.latest.get(path[len("/api/snapshot/"):-len(".jpg")])
                return self.send(200, "image/jpeg", j) if j else self.send(404, "text/plain", b"no frame yet")
            if path == "/api/state":
                st = T.d.read()
                return self.js({"episode": T.episode(), "started": T.started, "waiting_reset": T.waiting_reset, "paused": T.paused,
                                "q": [round(float(v), 3) for v in st["q"]], "names": T.names, "fault": st.get("fault"),
                                "calls": T.calls, "final": T.final, "complete": R.closed.is_set() and T.final is not None})
            if path == "/api/trial.tar":                   # the whole trial folder, once it is complete (run_trial.py)
                if not (R.closed.is_set() and T.final is not None):
                    return self.send(409, "text/plain", b"the trial is not over, or its recording goes on")
                self.send_response(200); self.send_header("Content-Type", "application/x-tar"); self.end_headers()
                with tarfile.open(fileobj=self.wfile, mode="w|") as tf:
                    tf.add(T.data, arcname=T.trial_id)
                return
            if path == "/api/log":
                q = parse_qs(urlsplit(self.path).query); out = {}
                for name in ("calls", "events", "messages"):
                    p = os.path.join(T.data, name + ".jsonl")
                    try:
                        off = max(0, int((q.get(name) or ["0"])[0]))
                        with open(p) as f:
                            f.seek(off); txt = f.read(); out[name] = {"off": f.tell(), "lines": [json.loads(x) for x in txt.splitlines() if x.strip()][-300:]}
                    except (OSError, ValueError):
                        out[name] = {"off": 0, "lines": []}
                return self.js(out)
            if path.startswith("/stream/") and path.endswith(".mjpg"):
                cam = path[len("/stream/"):-len(".mjpg")]
                self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=f"); self.end_headers()
                try:
                    while True:
                        with R.cond:
                            R.cond.wait(timeout=5); j = R.latest.get(cam)
                        if j:
                            self.wfile.write(b"--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(j) + j + b"\r\n")
                except (BrokenPipeError, ConnectionResetError):
                    return
            return self.send(404, "text/plain", b"no")

        def do_POST(self):
            if not self.ok():
                return self.send(401, "text/plain", b"token required")
            if urlsplit(self.path).path != "/api/button":
                return self.send(404, "text/plain", b"no")
            try:
                b = json.loads(self.rfile.read(int(self.headers.get("Content-Length") or 0)) or b"{}")
            except ValueError:
                b = {}
            if not isinstance(b, dict):
                b = {}
            return self.js(T.operator(str(b.get("kind")), b.get("text", "")))
    return C


# -------------------------------------------------------------------- start-up
def load_driver(spec: str, args: str):
    """The driver object. spec: a file (path.py or path.py:Class; a relative path is tried from the current folder, then
    from the repository), "fake" (fake_driver.py), or module:Class on the Python path (the repository is on it)."""
    if spec == "fake":
        spec = os.path.join(HERE, "fake_driver.py")
    path, _, cls = spec.rpartition(":") if spec.rpartition(":")[0].endswith(".py") else (spec, "", "")
    if path.endswith(".py"):
        if not os.path.exists(path) and os.path.exists(os.path.join(ROOT, path)):
            path = os.path.join(ROOT, path)
        if not os.path.exists(path):
            refuse(f"no driver file {path}")
        sys.path.insert(0, os.path.dirname(os.path.abspath(path)))     # the driver may import modules next to it
        name = os.path.splitext(os.path.basename(path))[0]
        name = "lab_" + name if name in sys.modules else name            # e.g. a file called driver.py
        mod = importlib.util.module_from_spec(importlib.util.spec_from_file_location(name, path))
        sys.modules[name] = mod; mod.__spec__.loader.exec_module(mod)
        if not cls:
            found = [c for _, c in inspect.getmembers(mod, inspect.isclass)
                     if issubclass(c, Driver) and c is not Driver and c.__module__ == name]
            if len(found) != 1:
                refuse(f"{path} defines {len(found)} Driver subclasses {[c.__name__ for c in found]}: "
                       f"name one with --driver {path}:Class")
            cls = found[0].__name__
    else:
        mod_name, _, cls = spec.partition(":")
        sys.path[1:1] = [ROOT, os.getcwd()]
        mod = importlib.import_module(mod_name)
    print(f"[robot] driver {getattr(mod, '__file__', mod.__name__)}: {cls}", flush=True)
    return getattr(mod, cls)(**json.loads(args))


def load_task(path: str) -> dict:
    """A task folder's service.json, or the service.json itself."""
    p = os.path.join(path, "service.json") if os.path.isdir(path) else path
    if not os.path.exists(p):
        refuse(f"no task settings at {p}: give a task folder (tasks/<benchmark>/<task>) or its service.json")
    return json.load(open(p))


def start_heartbeat(T: Trial, driver):
    """10 Hz, whatever happens: feeds the driver's watchdog, ends the episode at the time limit and on a fault between motions."""
    def loop():
        while True:
            try:
                driver.heartbeat()
                with T.lock:
                    live = T.started and not T.done
                    late = live and T.t_first is not None and T.agent_time() >= T.time_limit
                if late:
                    T.request_end("time_limit")
                elif live and not T.waiting_reset and T.motion.acquire(blocking=False):  # between motions (run() checks during one)
                    try:
                        f = driver.read().get("fault")
                        if f:
                            T.finish("fault: " + str(f))
                    finally:
                        T.motion.release()
                T.try_pending()
            except Exception:  # noqa: BLE001
                traceback.print_exc()
            time.sleep(0.1)
    threading.Thread(target=loop, daemon=True).start()


def run_check(a) -> int:
    """service.py --check: the driver's checks, then the API's conformance test against this service, in this process.
    With --url: only the conformance test, against a running service (e.g. a lab's own implementation of the API)."""
    import conformance
    if a.url:
        print(f"[check] the API's conformance test against {a.url}: a trial must be running there, after Reset done, "
              "and it ends that trial")
        return conformance.run(a.url.rstrip("/"), finish=True)
    task = load_task(a.task) if a.task else None
    print(f"[check] task settings: {a.task or 'none (add --task tasks/<benchmark>/<task> to check what a task needs)'}")
    try:
        driver = load_driver(a.driver, a.driver_args)
    except SystemExit:
        raise
    except BaseException as e:  # noqa: BLE001
        print(f"FAIL  load the driver  ({e!r})"); traceback.print_exc(); return 1
    rep = selfcheck.Report(); alive = selfcheck.keepalive(driver).__enter__()
    try:
        print("\n-- the driver and the robot, read-only")
        info = selfcheck.read_only(driver, task, rep)
        n_api = n_api_ok = 0; data = None
        if info is not None and not rep.count("FAIL"):
            print("\n-- holding still: the robot must not move. Keep people out of its reach.")
            if sys.stdin.isatty():
                input("   Robot at its start pose, e-stop at hand? Press Enter to go on, Ctrl-C to stop. ")
            selfcheck.check_motion(driver, info, rep)
        if info is not None and not rep.count("FAIL"):
            print("\n-- the API (conformance.py), against this service on 127.0.0.1")
            data = os.path.join(os.path.expanduser(a.data), time.strftime("CHECK-%Y%m%d-%H%M%S"))
            data += "-2" if os.path.exists(data) else ""
            T = Trial(driver, dict(task or CHECK_TASK, record_after_end_s=1), data, os.path.basename(data))
            rec = Recorder(T, float((task or CHECK_TASK).get("record_fps", 5)))
            start_heartbeat(T, driver); alive.__exit__()
            api = ThreadingHTTPServer(("127.0.0.1", 0), make_api(T))
            threading.Thread(target=api.serve_forever, daemon=True).start()
            T.operator("reset_done")
            conformance.run(f"http://127.0.0.1:{api.server_address[1]}", finish=True)
            n_api, n_api_ok = len(conformance.R), sum(conformance.R); api.shutdown()
            t0 = time.time()
            while not all(f.closed for f in rec.files.values()) and time.time() - t0 < 10:   # the recorder's last second
                time.sleep(0.1)
        if data is None:
            print("\n-- not run yet: holding still (hold(), command()) and the API; they run once the checks above pass")
        n_fail = rep.count("FAIL") + n_api - n_api_ok
        print(f"\n[check] {rep.count('PASS') + n_api_ok} passed, {n_fail} failed, {rep.count('WARN')} warnings"
              + (f"; the test trial's records: {data}" if data else ""))
        print("[check] " + ("ready: start a trial with  python3 robot_service/service.py --task <task folder> --trial <id>"
                            if not n_fail else "fix the FAIL lines, then run the check again"))
        return 1 if n_fail else 0
    finally:
        alive.__exit__()
        try:
            driver.close()
        except Exception:  # noqa: BLE001
            traceback.print_exc()


def console_token(data):
    """The console's token, kept in <data>/.console_token: made at the first start, the same afterwards."""
    p = os.path.join(data, ".console_token")
    try:
        with open(p) as f:
            t = f.read().strip()
        if t:
            return t
    except FileNotFoundError:
        pass
    os.makedirs(data, exist_ok=True)
    t = secrets.token_urlsafe(9)
    with os.fdopen(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as f:
        f.write(t + "\n")
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the driver (and, with --task, what the task needs), then exit")
    ap.add_argument("--url", help="with --check: only the conformance test, against the running service at this URL")
    ap.add_argument("--driver", default=os.path.join(HERE, "my_robot.py"),
                    help="path.py[:Class], fake, or module:Class (default: robot_service/my_robot.py)")
    ap.add_argument("--driver-args", default="{}", help="JSON: keyword arguments of the driver's constructor")
    ap.add_argument("--task", help="the task folder (tasks/<benchmark>/<task>) or its service.json")
    ap.add_argument("--trial", help="the trial id: a new one for every trial")
    ap.add_argument("--data", default="~/trials", help="where trial folders are written (default ~/trials)")
    ap.add_argument("--port", type=int, default=8000); ap.add_argument("--bind", default="0.0.0.0", help="the AI's API address")
    ap.add_argument("--console-port", type=int, default=8080)
    ap.add_argument("--console-bind", default="0.0.0.0", help="the console's address")
    ap.add_argument("--console-token", default=os.environ.get("RW_CONSOLE_TOKEN", ""),
                    help="the operator console's password ($RW_CONSOLE_TOKEN; default: the one in <data>/.console_token, "
                         "made at the first start)")
    a = ap.parse_args()
    if a.check:
        sys.exit(run_check(a))
    if not a.task or not a.trial:
        refuse("a trial needs --task <task folder> and --trial <id> (a new id for every trial); or run --check")
    data = os.path.join(os.path.expanduser(a.data), a.trial)
    if os.path.exists(data):
        refuse(f"trial folder exists: use a new trial id ({data})")
    task = load_task(a.task)
    token = a.console_token or console_token(os.path.expanduser(a.data))
    driver = load_driver(a.driver, a.driver_args)
    rep = selfcheck.Report(quiet=True)                   # the driver's read-only checks, before anything is written
    try:
        with selfcheck.keepalive(driver):
            selfcheck.read_only(driver, task, rep)
        if rep.count("FAIL"):
            refuse(f"{rep.count('FAIL')} self-check(s) failed (above); details: python3 robot_service/service.py --check --task {a.task}")
        T = Trial(driver, task, data, a.trial)
    except BaseException:
        try:
            driver.close()
        finally:
            raise
    T.event("self_check", passed=rep.count("PASS"), warnings=[n for t, n, _ in rep.items if t == "WARN"])
    print(f"[robot] self-check: {rep.count('PASS')} passed, {rep.count('WARN')} warnings", flush=True)
    R = Recorder(T, float(task.get("record_fps", 5)))
    start_heartbeat(T, driver)
    con = ThreadingHTTPServer((a.console_bind, a.console_port), make_console(T, R, token))
    threading.Thread(target=con.serve_forever, daemon=True).start()
    host = socket.gethostname() if a.console_bind == "0.0.0.0" else a.console_bind
    print(f"[robot] operator console: http://{host}:{a.console_port}/?token={token}", flush=True)
    print(f"[robot] {API} trial {a.trial} on {a.bind}:{a.port}; waiting for Reset done in the console; records in {data}",
          flush=True)
    ThreadingHTTPServer((a.bind, a.port), make_api(T)).serve_forever()


if __name__ == "__main__":
    main()
