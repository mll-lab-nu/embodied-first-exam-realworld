"""rr-sim: the real-robot shim of the PoC, an eai-standard/2.2 service built on the shared layer (rcb_limited.py, copied
unchanged from embodied_first_exam/standard/). It replaces a simulator adapter (toy_server.py is the template) by a
client of the robot bridge: the agent sees the same /spec, /observe, /submit, /kinematics as for any standard task.

What differs from a simulator adapter (and why), in the order a reviewer would ask:
  * Time. A chunk executes in real time: each control step is a wall-clock period. Between calls the robot holds its
    last target (it does not pause the world; for a static tabletop scene the difference is small).
  * Twin pre-check. Before anything moves, the chunk is expanded to the bridge's loop rate and checked on the
    kinematic twin (the same FK the bridge uses): joint limits (clip, reported as 2.1 says), velocity and the TCP
    workspace. The first unsafe row cuts the chunk: the safe prefix runs, `meta.safety` says why, never a 500. The
    bridge checks again (it trusts nobody).
  * Resume. A crashed shim cannot "replay its journal" into a real robot. Episode(resume="approx") gets a step()
    that does nothing: the physical world kept the state, the bridge held the robot (watchdog), and the resume compares
    the measured proprio with the checkpoint (RCB_RESUME_MAX_DEV_M) instead of a state hash (there is none).
  * Frozen instance -> scene verification. At start the bridge verifies the scene (robot home, cube in place within
    tolerance); a mismatch is the hardware analogue of instance_mismatch: infra_error = 1, the runner reruns.
  * Safety stops. An operator e-stop ends the episode: cause "agent" (the agent's motion was unsafe) is the agent's 0;
    any other cause (a person entered the cell, a hardware fault) is infra_error = 1. A protective stop raised by
    the agent's own commands is the agent's 0.
  * Verdict. The bridge's checker (a fiducial / vision checker in a real cell) decides success after a hold window,
    with an optional human verdict recorded beside it (RR_REQUIRE_OPERATOR=1: the human's verdict decides)."""
from __future__ import annotations
import base64, hashlib, json, math, os, socket, sys, threading, time
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rcb_limited as L  # noqa: E402

DATA = os.environ.get("RCB_DATA", "/data"); os.makedirs(DATA, exist_ok=True)
SOCK = os.environ.get("RR_SOCK", "/run/rr/robot.sock")
CTRL_HZ = 50; LOOP_HZ = 250; SUB = LOOP_HZ // CTRL_HZ; N = 4
WALL = float(os.environ.get("RCB_WALL_CLOCK_S", "1800"))
HOLD_S = 1.0                                     # success must hold this long after the episode ends (settle window)
LOCK = threading.Lock()
E = {"ready": False, "step": 0, "calls": 0, "done": False, "reason": None, "success": False, "t0": time.time(), "error": None}
EP = L.Episode(DATA, dim=N, resume="approx")
EP.startup()

# ---- the same kinematic model as the bridge (the twin)
L0, L1, L2 = 0.30, 0.40, 0.35
SPEC_LO = np.array([-2.5, -0.1, 0.25, 0.0]); SPEC_HI = np.array([2.5, 1.5, 2.5, 1.0])   # /spec limits (inside the bridge's)
V_MAX = np.array([1.0, 1.0, 1.2, 2.0]); WS = {"x": (0.10, 0.75), "y": (-0.45, 0.45), "z": (0.015, 0.70)}


def fk(q):
    r = L1 * math.cos(q[1]) + L2 * math.cos(q[1] - q[2]); z = L0 + L1 * math.sin(q[1]) + L2 * math.sin(q[1] - q[2])
    return np.array([r * math.cos(q[0]), r * math.sin(q[0]), z])


def ik(p):
    x, y, z = p; yaw = math.atan2(y, x); r = math.hypot(x, y); zz = z - L0
    c = (r * r + zz * zz - L1 * L1 - L2 * L2) / (2 * L1 * L2)
    if abs(c) > 1: return None
    el = math.acos(c)                              # elbow-up: el > 0, forearm bends down
    sh = math.atan2(zz, r) + math.atan2(L2 * math.sin(el), L1 + L2 * math.cos(el))
    return np.array([yaw, sh, el])


def twin_check(start, rows):
    """Index of the first unsafe loop-rate row (or len(rows)) and the reason."""
    prev = start
    for i, r in enumerate(rows):
        if np.any(np.abs(r - prev) * LOOP_HZ > V_MAX * 1.0 + 1e-9):
            return i, f"velocity limit at control step {i // SUB}"
        p = fk(r)
        for k, j in zip("xyz", range(3)):
            lo, hi = WS[k]
            if not lo <= p[j] <= hi:
                return i, f"tcp {k}={p[j]:.3f} m outside the workspace [{lo}, {hi}] at control step {i // SUB}"
        prev = r
    return len(rows), None


# ---- the bridge link
def call(op: str, **kw) -> dict:
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.settimeout(5.0)
    try:
        s.connect(SOCK); s.sendall((json.dumps({"op": op, **kw}) + "\n").encode())
        buf = b""
        while not buf.endswith(b"\n"):
            chunk = s.recv(1 << 20)
            if not chunk: break
            buf += chunk
        return json.loads(buf)
    finally:
        s.close()


OP_FILE = os.environ.get("RR_OP_FILE", "/run/rr-op/interventions.jsonl")   # written by the cell's live monitor
OPS_SEEN = {"off": 0}


def ingest_interventions():
    """Every operator action the live monitor logged since the last look: logged in the episode record with the control
    step it happened at (the trajectory index), counted for final.json, hints queued for the next response."""
    try:
        with open(OP_FILE) as f:
            f.seek(OPS_SEEN["off"]); new = f.read(); OPS_SEEN["off"] = f.tell()
    except OSError:
        return
    for line in new.splitlines():
        try:
            iv = json.loads(line)
        except ValueError:
            continue
        iv = {"kind": str(iv.get("kind")), "text": str(iv.get("text") or "")[:500], "ts": iv.get("ts"), "control_step": EP.rows,
              "call": E["calls"], "agent_time_s": round(L.agent_time(E), 2)}
        E.setdefault("interventions", []).append(iv); EP.log({"ev": "intervention", **iv})
        if iv["kind"] == "hint":
            E.setdefault("pending_hints", []).append(iv["text"])


def operator_meta() -> dict:
    """What the agent is told about the operator: a hint once, and whether the robot is paused by a human."""
    ingest_interventions()
    out = {}
    if E.get("pending_hints"):
        out["operator_message"] = " | ".join(E.pop("pending_hints"))
    if ST.get("paused"):
        out["operator_paused"] = True
    return out


ST = {"q": None, "target": None, "effort": None, "tcp": None, "img": None}


def poll(capture=False):
    r = call("capture" if capture else "state")
    ST.update(q=np.array(r["q"]), target=np.array(r["target"]), effort=np.array(r["effort"]), tcp=np.array(r["tcp"]), paused=bool(r.get("paused")))
    if capture:
        ST["img"] = np.frombuffer(base64.b64decode(r["rgb"]), np.uint8).reshape(r["shape"])
    return r


# ---- start: wait for the bridge, verify the scene (the frozen instance's hardware analogue)
for _ in range(120):
    try:
        poll(capture=True); break
    except OSError:
        time.sleep(0.5)
else:
    EP.give_up("bridge_unreachable", infra=True)
EP.scene_built()

LAYOUT = ["yaw", "shoulder", "elbow", "gripper"]
CAM_EXT = [[0, -1, 0, 0.0], [-1, 0, 0, 0.42], [0, 0, -1, 1.5]]          # world -> camera (OpenCV), see bridge.project
SPEC = {
    "protocol": L.PROTOCOL, "protocol_compat": L.COMPAT, "simulator": "none: a real robot behind rr-bridge (PoC stub driver)",
    "robot": "stub-3dof-arm", "task_text": "pick up the red cube and hold it above the table",
    "control_hz": CTRL_HZ, "physics_substeps": SUB, "max_chunk_s": 10.0, "max_watch_s": 10.0,
    "cameras": {"top": {"rgb": True, "depth": False, "mounted": "static", "resolution": [64, 64],
                        "intrinsic_cv": [[80, 0, 32], [0, 80, 32], [0, 0, 1]],
                        "mount": {"type": "static", "extrinsic_cv": CAM_EXT, "cam2world_gl": np.eye(4).tolist()}}},
    "default_cameras": ["top"],
    "action_types": {"joint_position": {"dim": N, "layout": LAYOUT, "units": "rad (gripper 0 closed .. 1 open)",
                                        "limits": {j: [float(a), float(b)] for j, a, b in zip(LAYOUT, SPEC_LO, SPEC_HI)},
                                        "semantics": "joint targets, rows dt apart, linear or hold; executed in real time"},
                     "not_yet": ["ee_pose"]},
    "proprio_layout": LAYOUT + [f"{j}_vel" for j in LAYOUT] + ["gripper_opening_m"] + ["tcp_x", "tcp_y", "tcp_z", "qw", "qx", "qy", "qz"]
                      + [f"{j}_effort" for j in LAYOUT],
    "proprio_groups": {"joint_pos": [0, 4, "measured"], "joint_vel": [4, 4, "measured"], "gripper_opening": [8, 1, "m"],
                       "tcp_pose": [9, 7, "tcp x y z + wxyz (orientation not modelled: identity)"], "joint_effort": [16, 4, "estimate"]},
    "static": {"items": "one red cube, 5 cm"},
    "world": {"frame": "robot base on the table, +x forward", "up": "+z", "units": {"length": "m"}, "quaternion_order": "wxyz", "camera_axes": "OpenCV"},
    "budget": {"reset": 0, "steps": None, "wall_clock_s": WALL},
    "robot_spec": {"name": "stub-3dof-arm", "description": "yaw + 2-link arm, link lengths 0.40 / 0.35 m, base height 0.30 m",
                   "joints": [{"name": j, "position_limits": [float(a), float(b)], "velocity_limit": float(v)} for j, a, b, v in zip(LAYOUT, SPEC_LO, SPEC_HI, V_MAX)],
                   "safety": {"workspace_tcp_m": WS, "note": "rows that leave the workspace or exceed a velocity limit are cut: meta.safety"}},
    "depth": {"modes": ["none"], "default": "none"},
    "kinematics": {"endpoint": "/kinematics", "joint_names": LAYOUT[:3], "frame": "world", "quaternion_order": "wxyz", "links": ["tcp"],
                   "tcp_frames": ["tcp"], "ee_frames": ["tcp"], "ik_targets": ["tcp"], "ik": {"solver": "analytic, elbow-up"}},
}


def proprio_row():
    q = ST["q"]; t = fk(q)
    return np.concatenate([q, np.zeros(4), [0.08 * q[3]], t, [1, 0, 0, 0], ST["effort"]]).astype(np.float32)


def grab(cams, want_depth):
    poll(capture=True)
    return {c: ST["img"] for c in cams}, {}


def clock():
    t = L.agent_time(E); return {"time_s": round(t, 2), "time_left_s": max(0.0, round(WALL - t, 1))}


def write_final(extra=None):
    if L.final_verdict(DATA): return
    fin = L._read_json(os.path.join(DATA, "final.json"))
    fin.update({"success": bool(E["success"]), "steps": E["step"], "calls": E["calls"], "control_steps": EP.rows, "done": E["done"],
                "reason": E["reason"], "protocol": L.PROTOCOL, "finalized": bool(E.get("finalized")),
                "live_success": bool(E.get("live_success", E["success"])), "hardware": True,
                **({"graded_by": "live", "replays": 0} if E.get("finalized") else {}), **(extra or {}), **EP.final_fields()})
    L._write_json(os.path.join(DATA, "final.json"), fin)


def finish(reason):
    if E["done"]: return
    E["done"] = True; E["reason"] = reason
    EP.log({"ev": "end", "reason": reason, "step": E["step"], "control_steps": EP.rows, "success": bool(E["success"])})
    try:
        call("hold")
    except OSError:
        pass
    write_final()


def stop_state(r):
    """An e-stop or protective stop seen during a call: end the episode, attributing it."""
    if r.get("estop"):
        cause = (r["estop"] or {}).get("cause")
        E["stop_cause"] = cause; finish("estop_agent" if cause == "agent" else "estop_external")
        return True
    if r.get("pstop"):
        E["stop_cause"] = r["pstop"]; finish("protective_stop"); return True
    return False


def execute(rows_ctrl, rec):
    """Expand control-rate targets to the loop rate, twin-check, stream, follow in real time. Returns the safety note."""
    start = ST["target"].copy()
    fine = []
    prev = start
    for r in rows_ctrl:
        for s in range(1, SUB + 1):
            fine.append(prev + (r - prev) * s / SUB)
        prev = r
    fine = np.array(fine)
    cut, why = twin_check(start, fine)
    safety = None
    if why:
        safety = {"cut_at_control_step": cut // SUB, "reason": why, "by": "twin pre-check"}
        fine = fine[: (cut // SUB) * SUB]
    if len(fine) == 0:
        return safety
    r = call("stream", rows=fine.tolist())
    if not r.get("ok"):
        if not stop_state(r):
            safety = {"cut_at_control_step": 0, "reason": r.get("refused"), "by": "bridge"}
        return safety
    n_ctrl = len(fine) // SUB; k = 0; sid = r["stream_id"]; t_pause = 0.0
    while k < n_ctrl:
        time.sleep(1.0 / CTRL_HZ)
        st = poll()                                         # also the bridge's heartbeat
        ingest_interventions()
        if st.get("paused"): t_pause += 1.0 / CTRL_HZ
        if stop_state(st): break
        ex = min(n_ctrl, int(st["executed"]) // SUB) if st["stream_id"] == sid else n_ctrl
        while k < ex:                                       # the journal holds what the robot executed
            EP.journal(rows_ctrl[k]); k += 1; rec.tick()
        if call("judge").get("success") and not E["success"]:
            E["success"] = True; finish("success")
        if E["done"] or EP.stopping:
            call("hold"); break
        if st.get("holding") and not st.get("queued"):      # the watchdog dropped the stream
            break
    E["paused_s_call"] = E.get("paused_s_call", 0.0) + t_pause; E["paused_s"] = E.get("paused_s", 0.0) + t_pause
    return safety


def ctrl_steps(): return EP.rows


def do_submit(meta, A):
    if meta.get("type") != "joint_position": raise ValueError("type must be joint_position")
    if A.ndim != 2 or A.shape[1] != N: raise ValueError(f"actions must be (T, {N})")
    dt = float(meta.get("dt", 1.0 / CTRL_HZ)); k = int(round(dt * CTRL_HZ))
    if k < 1 or abs(k / CTRL_HZ - dt) > 1e-6 or dt > 0.5: raise ValueError("dt must be a multiple of 0.02 s, at most 0.5 s")
    if len(A) * dt > SPEC["max_chunk_s"] + 1e-9: raise ValueError("chunk longer than max_chunk_s")
    clipped = [{"row": int(i), "index": int(j), "reason": "limit"} for i, j in zip(*np.where((A < SPEC_LO) | (A > SPEC_HI)))]
    A = np.clip(A, SPEC_LO, SPEC_HI)
    rows = []; prev = ST["target"].copy()
    for r in A:                                             # linear (or hold) between rows dt apart, at the control rate
        for s in range(1, k + 1):
            rows.append(prev + (r - prev) * s / k if meta.get("interpolate", "linear") == "linear" else r)
        prev = r
    rec = L.Recorder(meta.get("cameras") or ["top"], max(1, CTRL_HZ // int(meta.get("video_fps") or 10)), grab, proprio_row,
                     lambda cs: {c: np.array(CAM_EXT) for c in cs}, ctrl_steps, clock_hz=CTRL_HZ)
    E["calls"] += 1; rec.tick(force=True); E["paused_s_call"] = 0.0
    safety = execute(np.array(rows), rec)
    poll(); rec.tick(force=True, last=True); E["step"] += len(A)
    EP.log({"ev": "submit", "call": E["calls"], "rows": len(A), "control_steps": EP.rows, "safety": safety})
    return ({"step": E["step"], "calls": E["calls"], "control_steps": EP.rows, "executed_rows": len(A) if not safety else None,
             "clipped": clipped, "n_clipped": len(clipped), "safety": safety, "done": E["done"], "reason": E["reason"],
             "proprio": {"layout": SPEC["proprio_layout"], "now": proprio_row().tolist()}, "ok": True, **clock(),
             **operator_meta(), **({"operator_paused_s": round(E["paused_s_call"], 2)} if E.get("paused_s_call") else {})},
            rec.parts(meta.get("video", "mp4"), int(meta.get("video_fps") or 10)))


def do_observe(meta):
    seconds = float(meta.get("seconds", 0))
    if seconds > SPEC["max_watch_s"]: raise ValueError("seconds > max_watch_s")
    rec = L.Recorder(meta.get("cameras") or ["top"], max(1, CTRL_HZ // int(meta.get("video_fps") or 10)), grab, proprio_row,
                     lambda cs: {c: np.array(CAM_EXT) for c in cs}, ctrl_steps, clock_hz=CTRL_HZ)
    rec.tick(force=True)
    if seconds > 0 and not E["done"]:
        hold = ST["target"].copy()
        execute(np.repeat(hold[None], int(round(seconds * CTRL_HZ)), axis=0), rec)
    E["calls"] += 1; rec.tick(force=True, last=True)
    return ({"calls": E["calls"], "control_steps": EP.rows, "done": E["done"], "reason": E["reason"],
             "proprio": {"layout": SPEC["proprio_layout"], "now": proprio_row().tolist()}, "ok": True, **clock(), **operator_meta()},
            rec.parts(meta.get("video", "frames"), int(meta.get("video_fps") or 10)))


def do_kinematics(req):
    if req["op"] == "fk":
        p = fk(np.asarray(req["q"], float)); return L.fk_response({"tcp": p.tolist() + [1, 0, 0, 0]}, "world")
    tgt = req["targets"].get("tcp"); q = ik(tgt[:3]) if tgt else None
    if q is None: return L.ik_response(None, False, {"tcp": (None, None)}, "world", "unreachable")
    return L.ik_response(q.tolist(), True, {"tcp": (float(np.linalg.norm(fk(q) - np.asarray(tgt[:3]))), 0.0)}, "world")


def status():
    return {"step": E["step"], "calls": E["calls"], "control_steps": EP.rows, "done": E["done"], "reason": E["reason"],
            "elapsed_s": round(time.time() - E["t0"], 1)}


def end_episode():
    """The collect hook's SIGUSR1 (the agent's processes are already killed): stop the robot, run the hold window,
    judge, write the verdict. Nothing is replayed (PROTOCOL H.4): the physical episode is the deliverable."""
    with LOCK:
        if not E["done"]:
            finish("timeout")
        E["live_success"] = bool(E["success"])
        t_end = time.monotonic(); held = True
        while time.monotonic() - t_end < HOLD_S:                       # settle / hold window on the live robot
            j = call("judge")
            if not j.get("success"): held = False
            time.sleep(0.05)
        j = call("judge"); fin = call("close_episode")
        auto = bool(E["success"]) and held
        cause = E.get("stop_cause"); reason = E["reason"]
        infra = reason in ("estop_external",)
        need_op = os.environ.get("RR_REQUIRE_OPERATOR") == "1"
        op = j.get("operator_verdict")
        success = (op == "success") if need_op else auto
        E["success"] = success and not infra
        E["finalized"] = True
        ingest_interventions()
        ivs = E.get("interventions", []); kinds = [i["kind"] for i in ivs]
        assisted = any(k not in ("estop",) for k in kinds)
        write_final({"interventions": ivs, "n_interventions": len(ivs), **{f"n_{k}": kinds.count(k) for k in ("pause", "hint", "takeover", "reset", "estop")},
                     "paused_s": round(E.get("paused_s", 0.0), 2), "assisted": assisted,
                     "unassisted_success": bool(E["success"]) and not assisted,
                     "success_checker": auto, "hold_window_s": HOLD_S, "operator_verdict": op, "verdict_source": "operator" if need_op else "checker",
                     "stop_cause": cause, **({"infra_error": 1} if infra else {})})


def physical_step(row):
    """Resume 'replay' on hardware: nothing to re-execute. The world kept its state and the bridge held the robot."""


if not any(e.get("ev") == "start" for e in EP.events()):     # a fresh episode: verify the scene, then open it
    r0 = call("verify_scene")
    if not r0.get("ok"):
        EP.give_up(f"instance_mismatch: scene verification failed (cube {r0.get('cube_err_m', -1):.3f} m off)", infra=True)
    call("open_episode")
else:                                                          # a resume: the bridge held the robot meanwhile
    print("[rr-sim] resuming:", call("recover"), flush=True)
poll(capture=True)


def heartbeat_thread():
    """The shim's own liveness, 10 Hz, whatever the agent does: the bridge's heartbeat watchdog must measure whether the
    trusted side is alive, not whether the agent is calling (an agent thinking for a minute is normal; the robot holds)."""
    while True:
        try:
            call("heartbeat")
        except OSError:
            pass
        time.sleep(0.1)


threading.Thread(target=heartbeat_thread, daemon=True).start()
EP.begin(state=E, step=physical_step, state_sha=lambda: None, proprio=proprio_row, spec=SPEC, start_event={"task": "rr-pick-cube"},
         on_end=end_episode)
with LOCK:
    E["ready"] = True; write_final()
open(os.path.join(DATA, "server.pid"), "w").write(str(os.getpid()))
print(f"{L.PROTOCOL} rr-sim (real-robot shim) ready (startup {EP.n_startups}, resumes {EP.resumes})", flush=True)
L.serve(L.Service(spec=SPEC, lock=LOCK, state=E, submit=do_submit, observe=do_observe, kinematics=do_kinematics, status=status,
                  on_submit_error=lambda exc: finish("error"), log=EP.log, episode=EP, state_sha=lambda: None, proprio=proprio_row))
