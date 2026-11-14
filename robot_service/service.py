#!/usr/bin/env python3
"""Robot service (docs/protocol/robot_api.md, efe-robot/1): runs on the robot PC, one process per trial.

  port 8000  the AI's API: /spec /observe /submit /finish (+ /reset /message /kinematics)
  port 8080  the operator console (token): cameras, robot state, the AI's calls, chat, trial buttons, the AI container view

The robot is reached only through a Driver (driver.py). Usage:
  python3 service.py --driver pkg.module:Class [--driver-args JSON] --task service.json --trial T-0001 --data /data/trials
                     [--console-token TOKEN] [--agent-watch URL]
"""
from __future__ import annotations
import argparse, base64, csv, importlib, io, json, os, sys, threading, time, traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit
import numpy as np
from PIL import Image


API = "efe-robot/1"


def jpeg(img, q=85) -> bytes:
    b = io.BytesIO(); Image.fromarray(np.asarray(img, np.uint8)).save(b, "JPEG", quality=q); return b.getvalue()


def quat_to_mat(q):
    w, x, y, z = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class EndOfEpisode(Exception):
    pass


class Trial:
    def __init__(self, driver, task: dict, data: str, trial_id: str):
        self.d, self.task, self.data, self.trial_id = driver, task, data, trial_id
        os.makedirs(os.path.join(data, "video"), exist_ok=True)
        info = driver.info(); self.info = info
        self.names = [j["name"] for j in info["joints"]]
        self.lo = np.array([j["lo"] for j in info["joints"]], float); self.hi = np.array([j["hi"] for j in info["joints"]], float)
        self.vmax = np.array([j["vmax"] for j in info["joints"]], float); self.hz = float(info["control_hz"])
        self.D = len(self.names)
        self.agent_cams = list(task.get("cameras") or info["cameras"].keys())
        missing = [c for c in self.agent_cams if c not in info["cameras"]]
        if missing:
            raise SystemExit(f"the task wants cameras {missing}, the driver has {list(info['cameras'])}")
        self.witness = list(info.get("witness_cameras", []))
        self.lock = threading.RLock()            # episode state
        self.motion = threading.Lock()           # one call that moves time at a time
        self.t_first = None; self.t_start = None; self.steps = 0; self.done = False; self.reason = None
        self.end_request = None; self.started = False; self.waiting_reset = False; self.resets = 0
        self.paused = False; self.paused_s = 0.0; self.interventions = []; self.messages = []; self.delivered = 0
        self.target = None; self.calls = 0; self.final = None
        self.time_limit = float(task["time_limit_s"]); self.step_limit = int(task["step_limit"])
        self.n_resets = int(task.get("resets", 0)); self.assistance = task.get("assistance", "none")
        self.max_chunk_s = float(task.get("max_chunk_s", 10)); self.max_images = int(task.get("max_images_per_call", 600))
        self.f_calls = open(os.path.join(data, "calls.jsonl"), "a"); self.f_events = open(os.path.join(data, "events.jsonl"), "a")
        self.f_traj = open(os.path.join(data, "trajectory.csv"), "a", newline=""); self.traj = csv.writer(self.f_traj)
        if self.f_traj.tell() == 0:
            self.traj.writerow(["t", "step"] + [f"target_{n}" for n in self.names] + [f"q_{n}" for n in self.names])
        self.event("service_start", trial=trial_id, task=task.get("name"), robot=info.get("robot"))
        self.spec = self._spec()

    # ---------------------------------------------------------------- records
    def event(self, ev, **kw):
        with self.lock:
            self.f_events.write(json.dumps({"t": round(time.time(), 3), "ev": ev, **kw}) + "\n"); self.f_events.flush()

    def call_log(self, **kw):
        with self.lock:
            self.f_calls.write(json.dumps({"t": round(time.time(), 3), **kw}) + "\n"); self.f_calls.flush()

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
        """Whether the driver implements an optional method (overrides the base class)."""
        for k in type(self.d).__mro__:
            if k.__name__ == "Driver" or k is object:
                return False
            if m in k.__dict__:
                return True
        return False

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

    # ---------------------------------------------------------------- ending
    def request_end(self, reason, **kw):
        """End the episode now (or at the next control step if a motion is running)."""
        with self.lock:
            if self.done:
                return
            self.end_request = (reason, kw)
        if self.motion.acquire(blocking=False):
            try:
                self._finish_pending()
            finally:
                self.motion.release()

    def _finish_pending(self):
        with self.lock:
            if self.done or not self.end_request:
                return
            reason, kw = self.end_request; self.end_request = None
        self.finish(reason, **kw)

    def finish(self, reason, **kw):
        with self.lock:
            if self.done:
                return
            self.done = True; self.reason = reason
        try:
            self.d.hold()
        except Exception:  # noqa: BLE001
            traceback.print_exc()
        judge = None
        try:
            judge = self.d.judge()
        except Exception as e:  # noqa: BLE001
            judge = {"error": repr(e)}
        kinds = [i["kind"] for i in self.interventions]
        self.final = {"trial": self.trial_id, "task": self.task.get("name"), "reason": reason, **kw,
                      "infra_error": reason == "void" or reason.startswith("fault: hardware"),
                      "steps": self.steps, "agent_time_s": round(self.agent_time(), 1), "calls": self.calls,
                      "resets": self.resets, "assistance": self.assistance, "interventions": self.interventions,
                      "n_interventions": len(kinds), "assisted": any(k != "estop" for k in kinds), "paused_s": round(self.paused_s, 1),
                      "n_messages_operator": sum(m["from"] == "operator" for m in self.messages),
                      "n_messages_agent": sum(m["from"] == "agent" for m in self.messages),
                      "checker": judge, "verdict": "pending_judges", "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open(os.path.join(self.data, "final.json"), "w") as f:
            json.dump(self.final, f, indent=1)
        self.event("episode_end", reason=reason, steps=self.steps, checker=judge)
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
    def run(self, rows, cams, fps, limit_check=True):
        """Execute control-rate targets in real time. Returns (frames, stopped)."""
        every = max(1, int(round(self.hz / max(1, fps)))) if cams else 0
        frames = []; stopped = None; prev = self.target.copy(); t_next = time.monotonic()
        try:
            for i, row in enumerate(rows):
                self.check_end()
                while self.paused:
                    self.d.hold(); time.sleep(0.05); self.paused_s += 0.05; self.check_end(); t_next = time.monotonic()
                if np.any(np.abs(row - prev) * self.hz > self.vmax * 1.001):
                    j = int(np.argmax(np.abs(row - prev) * self.hz / self.vmax))
                    stopped = f"speed limit of {self.names[j]} at row {i}"; break
                bad = self.workspace_violation(row)
                if bad:
                    stopped = f"{bad} at row {i}"; break
                self.d.command(row); prev = row; self.target = row.copy()
                t_next += 1.0 / self.hz; time.sleep(max(0.0, t_next - time.monotonic()))
                st = self.d.read(); self.steps += 1
                self.traj.writerow([round(time.time(), 4), self.steps] + [round(float(v), 5) for v in row]
                                   + [round(float(v), 5) for v in st["q"]])
                if st.get("fault"):
                    self.finish("fault: " + st["fault"]); stopped = st["fault"]; break
                if every and (i % every == 0 or i == len(rows) - 1):
                    frames.append(self.frame(cams)[0])
            else:
                self.check_end()
        except EndOfEpisode as e:
            stopped = stopped or f"episode ended ({e})"
        self.f_traj.flush()
        if stopped and not self.done:
            self.d.hold(); self.target = np.asarray(self.d.read()["q"], float)
            self.event("stopped", why=stopped, step=self.steps)
        return frames, stopped

    def workspace_violation(self, row):
        ws = self.info.get("workspace")
        if not ws or not self.has("fk"):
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
        """A console button. reset_done / fail / void are trial buttons; pause / resume / message are interventions."""
        text = str(text or "")[:2000]
        self.event("operator", kind=kind, text=text, step=self.steps)
        if kind == "reset_done":
            with self.lock:
                if not self.started:
                    self.started = True; self.t_start = time.time(); self.target = np.asarray(self.d.read()["q"], float)
                    self.event("episode_open", step=self.steps)
                self.waiting_reset = False
            return {"ok": True}
        if kind in ("fail", "void"):
            self.request_end("operator_fail" if kind == "fail" else "void", operator_note=text); return {"ok": True}
        if kind not in ("pause", "resume", "message"):
            return {"ok": False, "error": "unknown button"}
        if self.assistance == "none":
            return {"ok": False, "error": "unassisted trial: watching only"}
        with self.lock:
            self.interventions.append({"kind": kind, "text": text, "t": round(time.time(), 3), "step": self.steps,
                                       "agent_time_s": round(self.agent_time(), 1)})
            if kind == "pause":
                self.paused = True
            elif kind == "resume":
                self.paused = False
            else:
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

        def body(self):
            n = int(self.headers.get("Content-Length") or 0)
            if n < 0 or n > 64 << 20:
                raise ValueError("bad Content-Length")
            b = json.loads(self.rfile.read(n) or b"{}")
            if not isinstance(b, dict):
                raise ValueError("body must be a JSON object")
            return b

        def touch(self):
            with T.lock:
                if T.t_first is None and self.path.split("?")[0] != "/spec":
                    T.t_first = time.time(); T.event("first_request")

        def do_GET(self):
            path, _, q = self.path.partition("?")
            if path == "/spec":
                return self.reply(200, T.spec)
            if path == "/message" and T.assistance != "none":
                self.touch()
                since = int((parse_qs(q).get("since") or ["0"])[0] or 0)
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
            except (ValueError, json.JSONDecodeError) as e:
                return self.reply(400, {"error": str(e)})
            if path == "/kinematics":
                return self.kinematics(b)
            if path == "/message":
                if T.assistance == "none":
                    return self.reply(404, {"error": "no such endpoint"})
                if not isinstance(b.get("text"), str) or not b["text"].strip():
                    return self.reply(400, {"error": "text must be a non-empty string"})
                self.touch(); m = T.add_message("agent", b["text"]); T.event("agent_message", id=m["id"])
                return self.reply(200, {"ok": True, "id": m["id"]})
            if not T.started:
                return self.reply(503, {"error": "the operator has not finished setting the scene (reset done); retry in a few seconds"})
            self.touch()
            with T.motion:
                T.calls += 1
                try:
                    if T.done and path != "/observe":
                        return self.reply(409, {"error": "episode finished", "reason": T.reason})
                    T.check_end() if path != "/observe" else None
                    return getattr(self, "ep_" + path.strip("/"))(b)
                except EndOfEpisode:
                    return self.reply(409, {"error": "episode finished", "reason": T.reason})
                except ValueError as e:
                    return self.reply(400, {"error": str(e)})
                except Exception as e:  # noqa: BLE001
                    traceback.print_exc(); T.finish("fault: service error " + repr(e)[:200])
                    return self.reply(500, {"error": "service error", "detail": repr(e)[:200]})

        def cams_fps(self, b):
            cams = b.get("cameras", T.spec["default_cameras"])
            if isinstance(cams, str):
                cams = [cams]
            if not isinstance(cams, list) or any(c not in T.agent_cams for c in cams):
                raise ValueError(f"cameras must be a list of {T.agent_cams}")
            fps = float(b.get("fps", 10))
            if not 0 < fps <= T.hz:
                raise ValueError(f"fps must be in (0, {T.hz}]")
            return cams, fps

        def ep_observe(self, b):
            cams, fps = self.cams_fps(b); s = float(b.get("seconds", 0))
            if not 0 <= s <= T.max_chunk_s:
                raise ValueError(f"seconds must be in [0, {T.max_chunk_s}]")
            n = int(round(s * T.hz))
            if len(cams) * (n / max(1, round(T.hz / fps)) + 2) > T.max_images:
                raise ValueError(f"more than {T.max_images} images in one call: lower fps, seconds or cameras")
            frames = []; stopped = None
            if n and not T.done:
                frames, stopped = T.run(np.repeat(T.target[None], n, 0), cams, fps)
            fr, st = T.frame(cams); frames.append(fr)
            return self.reply(200, {"frames": frames, "stopped": stopped, "state": fr["state"]})

        def ep_submit(self, b):
            cams, fps = self.cams_fps(b)
            try:
                A = np.asarray(b.get("actions"), float)
            except (TypeError, ValueError):
                raise ValueError("actions must be a list of rows of numbers") from None
            if A.ndim != 2 or A.shape[1] != T.D or len(A) == 0:
                raise ValueError(f"actions must be T rows of {T.D} values ({', '.join(T.names)})")
            if not np.all(np.isfinite(A)):
                raise ValueError("actions contain NaN or inf")
            dt = float(b.get("dt", 1.0 / T.hz)); k = int(round(dt * T.hz))
            if k < 1 or abs(k / T.hz - dt) > 1e-6:
                raise ValueError(f"dt must be a multiple of the control period {1.0 / T.hz:g} s")
            if len(A) * dt > T.max_chunk_s + 1e-9:
                raise ValueError(f"a chunk may cover at most {T.max_chunk_s} s")
            if len(cams) * (len(A) * k / max(1, round(T.hz / fps)) + 2) > T.max_images:
                raise ValueError(f"more than {T.max_images} images in one call: lower fps or cameras")
            clipped = [[int(i), int(j)] for i, j in zip(*np.where((A < T.lo) | (A > T.hi)))]
            A = np.clip(A, T.lo, T.hi); rows = []; prev = T.target.copy()
            for r in A:
                for s in range(1, k + 1):
                    rows.append(prev + (r - prev) * s / k)
                prev = r
            frames, stopped = T.run(np.array(rows), cams, fps)
            executed = len(A) if not stopped else None
            fr, _ = T.frame(cams); frames.append(fr)
            return self.reply(200, {"executed_rows": executed, "clipped": clipped, "stopped": stopped, "frames": frames, "state": fr["state"]})

        def ep_finish(self, b):
            T.finish("finish"); return self.reply(200, {"ok": True})

        def ep_reset(self, b):
            if T.resets >= T.n_resets:
                raise ValueError(f"no resets left (this task allows {T.n_resets})")
            T.resets += 1; T.event("reset_requested", n=T.resets, step=T.steps)
            home = np.asarray(T.info["home"], float); cur = T.target.copy()
            n = max(1, int(np.ceil(np.max(np.abs(home - cur) / (0.5 * T.vmax)) * T.hz)))
            for s in range(1, n + 1):                                  # the move home is not the agent's: no steps
                T.d.command(cur + (home - cur) * s / n); time.sleep(1.0 / T.hz)
            T.d.hold(); T.target = home.copy()
            with T.lock:
                T.waiting_reset = True
            t0 = time.time()
            while T.waiting_reset and not T.done:                     # the operator rebuilds the scene, presses reset done
                if time.time() - t0 > float(T.task.get("reset_timeout_s", 1800)):
                    T.finish("void", operator_note="the reset was not finished in time"); break
                if T.end_request:
                    T._finish_pending()
                time.sleep(0.2)
            T.check_end()
            ok, detail = T.d.check_scene()
            if not ok:
                T.finish("void", operator_note="scene check failed after the reset: " + str(detail)); T.check_end()
            T.event("reset_done", n=T.resets, step=T.steps)
            cams, _ = self.cams_fps(b); fr, _ = T.frame(cams)
            return self.reply(200, {"frames": [fr], "state": fr["state"]})

        def kinematics(self, b):
            if not T.has("fk"):
                return self.reply(404, {"error": "no such endpoint"})
            try:
                if "fk" in b:
                    q = np.asarray(b["fk"], float)
                    if q.shape != (T.D,):
                        raise ValueError(f"fk needs {T.D} joint values")
                    return self.reply(200, {"poses": {k: list(map(float, v)) for k, v in T.d.fk(q).items()}})
                if "ik" in b:
                    r = b["ik"]; seed = np.asarray(r.get("seed", T.target), float)
                    q = T.d.ik(r["link"], [float(v) for v in r["pose"]], seed)
                    return self.reply(200, {"ok": q is not None, "q": None if q is None else list(map(float, q))})
                raise ValueError('send {"fk": q} or {"ik": {"link", "pose", "seed"}}')
            except (KeyError, TypeError, ValueError) as e:
                return self.reply(400, {"error": str(e)})
    return H


# -------------------------------------------------------------------- recorder: every camera, the whole trial
class Recorder:
    def __init__(self, T: Trial, fps: float):
        self.T, self.fps = T, fps; self.latest = {}; self.cond = threading.Condition(); self.stop_at = None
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
def make_console(T: Trial, R: Recorder, token: str, agent_watch: str):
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
            if path == "/":
                cfg = json.dumps({"agent_watch": agent_watch, "cameras": R.cams, "assistance": T.assistance, "trial": T.trial_id,
                                  "task": T.task.get("name")})
                return self.send(200, "text/html; charset=utf-8", page.replace("__CONFIG__", cfg).encode())
            if path == "/api/state":
                st = T.d.read()
                return self.js({"episode": T.episode(), "started": T.started, "waiting_reset": T.waiting_reset, "paused": T.paused,
                                "q": [round(float(v), 3) for v in st["q"]], "names": T.names, "fault": st.get("fault"),
                                "calls": T.calls, "final": T.final})
            if path == "/api/log":
                q = parse_qs(urlsplit(self.path).query); out = {}
                for name in ("calls", "events", "messages"):
                    off = int((q.get(name) or ["0"])[0]); p = os.path.join(T.data, name + ".jsonl")
                    try:
                        with open(p) as f:
                            f.seek(off); txt = f.read(); out[name] = {"off": f.tell(), "lines": [json.loads(x) for x in txt.splitlines() if x.strip()][-300:]}
                    except OSError:
                        out[name] = {"off": off, "lines": []}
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
            n = int(self.headers.get("Content-Length") or 0)
            try:
                b = json.loads(self.rfile.read(n) or b"{}")
            except ValueError:
                b = {}
            return self.js(T.operator(str(b.get("kind")), b.get("text", "")))
    return C


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--driver", required=True); ap.add_argument("--driver-args", default="{}")
    ap.add_argument("--task", required=True); ap.add_argument("--trial", required=True); ap.add_argument("--data", default="/data/trials")
    ap.add_argument("--port", type=int, default=8000); ap.add_argument("--console-port", type=int, default=8080)
    ap.add_argument("--console-token", default=os.environ.get("RW_CONSOLE_TOKEN", ""))
    ap.add_argument("--agent-watch", default=os.environ.get("RW_AGENT_WATCH", ""))
    ap.add_argument("--start", action="store_true", help="press reset-done at start (tests only)")
    a = ap.parse_args()
    mod, cls = a.driver.split(":"); driver = getattr(importlib.import_module(mod), cls)(**json.loads(a.driver_args))
    task = json.load(open(a.task)); data = os.path.join(a.data, a.trial)
    T = Trial(driver, task, data, a.trial); R = Recorder(T, float(task.get("record_fps", 5)))

    def heartbeat():
        while True:
            try:
                driver.heartbeat()
                with T.lock:
                    late = not T.done and T.t_first is not None and T.agent_time() >= T.time_limit
                if late:
                    T.request_end("time_limit")
            except Exception:  # noqa: BLE001
                traceback.print_exc()
            time.sleep(0.1)
    threading.Thread(target=heartbeat, daemon=True).start()
    if a.start:
        T.operator("reset_done")
    if a.console_token:
        con = ThreadingHTTPServer(("0.0.0.0", a.console_port), make_console(T, R, a.console_token, a.agent_watch))
        threading.Thread(target=con.serve_forever, daemon=True).start()
        print(f"[robot] console on :{a.console_port}", flush=True)
    print(f"[robot] {API} trial {a.trial} on :{a.port}; waiting for reset done" if not T.started else f"[robot] {API} on :{a.port}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", a.port), make_api(T)).serve_forever()


if __name__ == "__main__":
    main()
