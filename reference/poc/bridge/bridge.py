"""rr-bridge: the robot bridge daemon of the real-robot PoC (scratch, not part of either repository).

It owns the robot. In a real cell it would wrap a vendor SDK (libfranka / UR RTDE / a ROS 2 controller / LeRobot's
robot classes); here it wraps StubArm, a kinematic 3-joint arm + gripper with a cube on a table, integrated at 250 Hz in
its own thread, so that timing, safety stops and watchdogs behave like they would on hardware.

Two interfaces, on two different roads:
  * the shim link: a filesystem Unix socket on the `rr_link_trusted` volume (only the trusted `sim` shim mounts it; the
    agent's network namespace has no route here, and a path socket is not reachable through a shared netns the way an
    abstract socket or a 127.0.0.1 port would be). One JSON request per connection, one JSON answer.
  * the operator API: HTTP on this container's own network (`python bridge.py op <cmd>` from `docker exec`): e-stop,
    release, scene verification, human verdict. The agent cannot reach it.

The bridge enforces its own limits and never trusts the shim (defence in depth: the shim's twin pre-check is advisory):
joint soft limits, per-joint velocity, a Cartesian workspace box on the TCP (checked on every target row before motion
and on the measured state at every tick), an effort threshold (a protective stop), a command lease + heartbeat
watchdog (no heartbeat for HEARTBEAT_HOLD_S: hold; for HEARTBEAT_STOP_S: protective stop), and a latched e-stop.
Everything it does goes to /rr_log/bridge.jsonl (an evidence file the agent never sees)."""
from __future__ import annotations
import base64, json, math, os, socket, socketserver, sys, threading, time
from http.server import BaseHTTPRequestHandler, HTTPServer
import numpy as np

SOCK = os.environ.get("RR_SOCK", "/run/rr/robot.sock")
LOG_DIR = os.environ.get("RR_LOG", "/rr_log")
OP_PORT = int(os.environ.get("RR_OP_PORT", "9000"))
LOOP_HZ = 250.0
# hardware soft limits (tighter than the arm's mechanical ones; the shim's /spec limits are tighter still)
Q_LO = np.array([-2.6, -0.2, 0.2, 0.0]); Q_HI = np.array([2.6, 1.6, 2.6, 1.0])
V_MAX = np.array([1.0, 1.0, 1.2, 2.0])                        # rad/s (gripper: units/s)
WORKSPACE = {"x": (0.10, 0.75), "y": (-0.45, 0.45), "z": (0.015, 0.70)}   # TCP box, metres (table at z = 0)
EFFORT_STOP = 40.0                                             # protective stop above this drive-effort estimate
MAX_START_JUMP = 0.15                                          # a stream's first row may be at most this far from q (rad)
HEARTBEAT_HOLD_S = float(os.environ.get("RR_HEARTBEAT_HOLD_S", "0.3"))
HEARTBEAT_STOP_S = float(os.environ.get("RR_HEARTBEAT_STOP_S", "2.0"))
L0, L1, L2 = 0.30, 0.40, 0.35                                  # base height, upper arm, forearm (m)
HOME = np.array([0.0, 0.6, 1.6, 1.0])
CUBE_START = np.array([0.45, 0.12, 0.025])                     # the frozen instance (hidden from the agent)
CUBE_TOL_M = 0.01                                              # scene verification tolerance


def fk(q) -> np.ndarray:
    """TCP position of joint vector q = [yaw, shoulder, elbow, (gripper)]. Shoulder 0 = upper arm horizontal."""
    yaw, sh, el = float(q[0]), float(q[1]), float(q[2])
    r = L1 * math.cos(sh) + L2 * math.cos(sh - el)
    z = L0 + L1 * math.sin(sh) + L2 * math.sin(sh - el)
    return np.array([r * math.cos(yaw), r * math.sin(yaw), z])


def in_workspace(p) -> str | None:
    for i, k in enumerate("xyz"):
        lo, hi = WORKSPACE[k]
        if not (lo - 1e-9 <= p[i] <= hi + 1e-9):
            return f"tcp {k}={p[i]:.3f} outside [{lo}, {hi}]"
    return None


class Log:
    def __init__(self):
        os.makedirs(LOG_DIR, exist_ok=True)
        self.f = open(os.path.join(LOG_DIR, "bridge.jsonl"), "a"); self.lock = threading.Lock()

    def __call__(self, ev: str, **kw):
        with self.lock:
            self.f.write(json.dumps({"ts": round(time.time(), 4), "ev": ev, **kw}) + "\n"); self.f.flush()


LOG = Log()


class StubArm:
    """Stands in for the vendor driver: measured q tracks the commanded target under the velocity limit."""

    def __init__(self):
        self.q = HOME.copy(); self.target = HOME.copy(); self.cube = CUBE_START.copy(); self.grasped = False
        self.effort = np.zeros(4)

    def tick(self, dt: float):
        dq = np.clip(self.target - self.q, -V_MAX * dt, V_MAX * dt)
        self.q = self.q + dq
        tcp = fk(self.q)
        self.effort = 5.0 * np.abs(dq) / (V_MAX * dt + 1e-9)
        if tcp[2] < 0.0:                                     # pushing into the table: effort rises (a contact)
            self.effort[1:3] += 200.0 * -tcp[2]
        closed = self.q[3] < 0.3
        if not self.grasped and closed and np.linalg.norm(tcp - self.cube) < 0.03:
            self.grasped = True
        if self.grasped and not closed:
            self.grasped = False
        if self.grasped:
            self.cube = tcp.copy()
        elif self.cube[2] > 0.025:                            # dropped: falls to the table
            self.cube[2] = max(0.025, self.cube[2] - 9.81 * dt * 0.5)

    def image(self, scene: bool = False) -> np.ndarray:
        """64x64 top-down RGB from a pinhole at (0.42, 0, 1.5) looking down (the spec's camera calibration). scene=True:
        the monitor's own 128x128 view (an evidence camera the agent never gets), the arm drawn as its links."""
        S = 128 if scene else 64; k = S / 64
        img = np.full((S, S, 3), 200, np.uint8)
        if scene:
            for t in np.linspace(0, 1, 40):
                for a, b in ((np.array([0.0, 0.0, L0]), self.elbow()), (self.elbow(), fk(self.q))):
                    u, v = project(a + (b - a) * t)
                    u, v = int(k * (u - 32) + S / 2), int(k * (v - 32) + S / 2)
                    if 0 <= u < S and 0 <= v < S: img[v, u] = (90, 90, 90)
        for p, col, r in ((self.cube, (220, 30, 30), int(2 * k)), (fk(self.q), (30, 30, 220) if self.q[3] > 0.3 else (30, 160, 30), int(1 * k))):
            u, v = project(p); u, v = int(k * (u - 32) + S / 2), int(k * (v - 32) + S / 2)
            if 0 <= u < S and 0 <= v < S:
                img[max(0, v - r):v + r + 1, max(0, u - r):u + r + 1] = col
        return img


def _elbow(self):
    yaw, sh = float(self.q[0]), float(self.q[1]); r = L1 * math.cos(sh)
    return np.array([r * math.cos(yaw), r * math.sin(yaw), L0 + L1 * math.sin(sh)])


StubArm.elbow = _elbow
FX = 80.0; CAM = np.array([0.42, 0.0, 1.5])


def project(p):
    # camera x = world -y, camera y = world -x (down-looking), z forward = world -z
    xc, yc, zc = -(p[1] - CAM[1]), -(p[0] - CAM[0]), CAM[2] - p[2]
    return int(FX * xc / zc + 32), int(FX * yc / zc + 32)


class Bridge:
    def __init__(self):
        self.arm = StubArm(); self.lock = threading.RLock()
        self.estop = None            # None or {"cause", "ts"} (latched until the operator releases it)
        self.pstop = None            # protective stop reason (latched until a new episode)
        self.stream: list = []       # queued target rows, one per loop tick
        self.stream_id = 0; self.executed = 0
        self.last_hb = time.monotonic(); self.holding = False
        self.episode_open = False; self.verified = False; self.operator_verdict = None
        self.paused = False; self.late_max = 0.0   # operator pause (holds, keeps the queued rows); loop lateness (s)
        threading.Thread(target=self.loop, daemon=True).start()

    # ---- the 250 Hz loop (a vendor SDK's realtime thread in a real cell)
    def loop(self):
        dt = 1.0 / LOOP_HZ; nxt = time.monotonic(); n = 0
        while True:
            nxt += dt; n += 1
            self.late_max = max(self.late_max, time.monotonic() - nxt + dt)
            with self.lock:
                now = time.monotonic(); quiet = now - self.last_hb
                if self.estop or self.pstop:
                    self.stream.clear(); self.arm.target = self.arm.q.copy()          # stopped: hold where it is
                elif self.paused:
                    self.arm.target = self.arm.target                                    # hold: rows stay queued
                elif self.stream and quiet > HEARTBEAT_HOLD_S:
                    if not self.holding:
                        LOG("watchdog_hold", quiet_s=round(quiet, 3), dropped_rows=len(self.stream))
                    self.holding = True; self.stream.clear(); self.arm.target = self.arm.q.copy()
                elif self.stream:
                    self.arm.target = self.stream.pop(0); self.executed += 1
                if self.episode_open and quiet > HEARTBEAT_STOP_S and not self.pstop and not self.estop:
                    self.protective_stop(f"heartbeat lost for {quiet:.1f} s")
                self.arm.tick(dt)
                tcp = fk(self.arm.q)
                bad = in_workspace(tcp)
                if bad and not self.pstop and not self.estop:
                    self.protective_stop("measured " + bad)
                if self.arm.effort.max() > EFFORT_STOP and not self.pstop and not self.estop:
                    self.protective_stop(f"effort {self.arm.effort.max():.1f} > {EFFORT_STOP}")
                if n % 25 == 0:
                    LOG("state", q=[round(v, 4) for v in self.arm.q], tcp=[round(v, 4) for v in tcp], cube=[round(v, 4) for v in self.arm.cube],
                        effort_max=round(float(self.arm.effort.max()), 2), late_ms=round(1000 * self.late_max, 2), paused=self.paused)
                    self.late_max = 0.0
            time.sleep(max(0.0, nxt - time.monotonic()))

    def protective_stop(self, why: str):
        self.pstop = why; self.stream.clear(); self.arm.target = self.arm.q.copy(); LOG("protective_stop", reason=why)

    # ---- the shim link (trusted). What is not in this table is refused.
    def handle(self, req: dict) -> dict:
        op = req.get("op")
        with self.lock:
            if op in MONITOR_OPS:                     # the live monitor: read-only, never a heartbeat
                return self.op_scene(req) if op == "scene" else {"ok": False}
            self.last_hb = time.monotonic()
            if self.holding and op in ("heartbeat", "state"):
                self.holding = False
            fn = getattr(self, "op_" + str(op), None) if op in OPS else None
            if fn is None:
                LOG("refused", op=str(op)[:40], why="unknown operation"); return {"ok": False, "refused": "unknown operation"}
            return fn(req)

    def _state(self) -> dict:
        a = self.arm
        return {"ok": True, "q": a.q.tolist(), "target": a.target.tolist(), "effort": a.effort.tolist(), "tcp": fk(a.q).tolist(),
                "executed": self.executed, "queued": len(self.stream), "stream_id": self.stream_id, "estop": self.estop,
                "pstop": self.pstop, "holding": self.holding, "paused": self.paused}

    def op_heartbeat(self, req): return {"ok": True}

    def op_scene(self, req):
        """The monitor's scene camera (never an agent camera) + the robot's state. Read-only."""
        img = self.arm.image(scene=True)
        return {"ok": True, "shape": list(img.shape), "rgb": base64.b64encode(img.tobytes()).decode(), "q": self.arm.q.tolist(),
                "tcp": fk(self.arm.q).tolist(), "effort": self.arm.effort.tolist(), "queued": len(self.stream), "paused": self.paused,
                "estop": self.estop, "pstop": self.pstop, "holding": self.holding}
    def op_state(self, req): return self._state()

    def op_capture(self, req):
        img = self.arm.image()
        return {"ok": True, "shape": list(img.shape), "rgb": base64.b64encode(img.tobytes()).decode(), **self._state()}

    def op_stream(self, req):
        """Rows at the loop rate (the shim expanded the agent's chunk). Refused as a whole if any row is unsafe."""
        if self.estop: return self._refuse("estop latched")
        if self.pstop: return self._refuse("protective stop latched: " + self.pstop)
        if not self.episode_open: return self._refuse("no episode open")
        try:
            R = np.asarray(req.get("rows"), dtype=np.float64)
        except (TypeError, ValueError):
            return self._refuse("rows malformed")
        if R.ndim != 2 or R.shape[1] != 4 or len(R) == 0 or len(R) > LOOP_HZ * 15 or not np.all(np.isfinite(R)):
            return self._refuse("rows must be finite (T<=3750, 4)")
        if np.any(R < Q_LO - 1e-9) or np.any(R > Q_HI + 1e-9):
            return self._refuse("joint soft limit")
        start = self.stream[-1] if self.stream else self.arm.q
        if np.max(np.abs(R[0, :3] - start[:3])) > MAX_START_JUMP:
            return self._refuse("first row too far from the current target (a jump)")
        v = np.abs(np.diff(np.vstack([start, R]), axis=0)) * LOOP_HZ
        if np.any(v > V_MAX * 1.05):
            return self._refuse("velocity limit")
        for i, r in enumerate(R):
            bad = in_workspace(fk(r))
            if bad:
                return self._refuse(f"row {i}: {bad}")
        if req.get("replace", True):
            self.stream.clear()
        self.stream.extend(list(R)); self.stream_id += 1; self.executed = 0
        LOG("stream", id=self.stream_id, rows=len(R))
        return {"ok": True, "stream_id": self.stream_id}

    def _refuse(self, why):
        LOG("refused", op="stream", why=why); return {"ok": False, "refused": why}

    def op_hold(self, req):
        self.stream.clear(); self.arm.target = self.arm.q.copy(); LOG("hold"); return {"ok": True}

    def op_verify_scene(self, req):
        """Scene verification at episode start (the frozen instance on hardware): robot at home, cube where the instance
        says, within tolerance. A real cell does this with a fiducial or a vision checker."""
        d_cube = float(np.linalg.norm(self.arm.cube - CUBE_START)); d_home = float(np.max(np.abs(self.arm.q - HOME)))
        ok = d_cube <= CUBE_TOL_M and d_home <= 0.02 and not self.estop
        self.verified = ok
        LOG("verify_scene", ok=ok, cube_err_m=round(d_cube, 4), home_err=round(d_home, 4))
        return {"ok": ok, "cube_err_m": d_cube, "home_err": d_home, "estop": self.estop}

    def op_open_episode(self, req):
        if not self.verified: return self._refuse("scene not verified")
        self.episode_open = True; self.pstop = None; self.operator_verdict = None; LOG("episode_open"); return {"ok": True}

    def op_recover(self, req):
        """After a shim restart: clear a protective stop that only the lost heartbeat caused (never an e-stop, never a
        stop the motion caused: those need the operator)."""
        if self.estop or not (self.pstop or "").startswith("heartbeat"):
            return self._refuse("nothing the shim may clear")
        LOG("recover", cleared=self.pstop); self.pstop = None; return {"ok": True}

    def op_judge(self, req):
        """The success checker (a fiducial / vision checker in a real cell): a bool, never a pose."""
        ok = bool(self.arm.cube[2] > 0.10 and self.arm.grasped)
        return {"ok": True, "success": ok, "operator_verdict": self.operator_verdict}

    def op_close_episode(self, req):
        self.episode_open = False; self.stream.clear(); self.arm.target = self.arm.q.copy(); LOG("episode_close")
        return {"ok": True, "estop": self.estop, "pstop": self.pstop, "operator_verdict": self.operator_verdict}

    # ---- operator side (not reachable from the agent)
    def operator(self, cmd: str, arg: str | None):
        with self.lock:
            if cmd == "estop":
                self.estop = {"cause": arg or "unknown", "ts": time.time()}; self.stream.clear(); self.arm.target = self.arm.q.copy()
            elif cmd == "pause":
                self.paused = True
            elif cmd == "resume":
                self.paused = False
            elif cmd == "release":
                self.estop = None; self.pstop = None
            elif cmd == "reset_scene":              # a human (or a scripted routine) puts the scene back
                self.arm.q = HOME.copy(); self.arm.target = HOME.copy(); self.arm.cube = CUBE_START.copy(); self.arm.grasped = False
            elif cmd == "nudge_cube":               # a sloppy human reset: the cube 3 cm off its frozen position
                self.arm.cube = self.arm.cube + np.array([0.03, 0.0, 0.0])
            elif cmd == "verdict":
                self.operator_verdict = arg
            else:
                return {"ok": False, "error": "unknown command"}
            LOG("operator", cmd=cmd, arg=arg)
            return {"ok": True, **{k: v for k, v in self._state().items() if k in ("estop", "pstop", "q")}}


MONITOR_OPS = {"scene"}
OPS = {"heartbeat", "state", "capture", "stream", "hold", "verify_scene", "open_episode", "recover", "judge", "close_episode"}
B: Bridge | None = None


class Link(socketserver.StreamRequestHandler):
    def handle(self):
        try:
            req = json.loads(self.rfile.readline(64 * 1024 * 1024) or b"{}")
            out = B.handle(req if isinstance(req, dict) else {})
        except Exception as exc:  # noqa: BLE001
            out = {"ok": False, "refused": f"bad request: {exc!r}"[:200]}
        self.wfile.write((json.dumps(out) + "\n").encode())


class ThreadingUnix(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True


class Op(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def do_POST(self):
        parts = self.path.strip("/").split("/")
        out = B.operator(parts[0], parts[1] if len(parts) > 1 else None)
        body = json.dumps(out).encode(); self.send_response(200 if out.get("ok") else 400)
        self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)


def main():
    global B
    if len(sys.argv) >= 3 and sys.argv[1] == "op":           # operator CLI: python bridge.py op estop agent
        import urllib.request
        path = "/" + "/".join(sys.argv[2:4])
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{OP_PORT}{path}", method="POST"), timeout=5)
            print(r.read().decode())
        except Exception as exc:  # noqa: BLE001
            print(getattr(exc, "read", lambda: str(exc).encode())().decode()); sys.exit(1)
        return
    B = Bridge()
    os.makedirs(os.path.dirname(SOCK), exist_ok=True)
    try:
        os.remove(SOCK)
    except OSError:
        pass
    srv = ThreadingUnix(SOCK, Link); os.chmod(SOCK, 0o660)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    LOG("bridge_up", sock=SOCK, op_port=OP_PORT)
    print(f"rr-bridge up: link {SOCK}, operator :{OP_PORT}", flush=True)
    HTTPServer(("0.0.0.0", OP_PORT), Op).serve_forever()


if __name__ == "__main__":
    main()
