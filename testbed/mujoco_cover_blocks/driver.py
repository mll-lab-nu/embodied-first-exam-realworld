"""MuJoCo "fake real robot" for cover_blocks: a Driver that behaves like the bimanual ARX X5 robot PC.

Physics runs in its own thread in real time (stepped to the wall clock); the arms track the latest command() target
through position actuators (setpoints slewed at vmax, like a joint-space controller). hold() freezes the joints where
they are; the watchdog holds by itself when neither command() nor heartbeat() arrives for watchdog_s. An arm link
pressing on the table harder than collision_force_n latches read()["fault"] = "collision: ..." (protective stop:
commands are ignored until reset()). Render offscreen with MUJOCO_GL=osmesa (or egl).
"""
from __future__ import annotations

import logging
import math
import os
import sys
import threading
import time

os.environ.setdefault("MUJOCO_GL", "osmesa")
os.environ.setdefault("PYOPENGL_PLATFORM", os.environ["MUJOCO_GL"])
import mujoco  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S  # noqa: E402

try:
    from robot_service.driver import Driver   # inside the repo
except ImportError:                             # standalone robot-PC image: same interface
    class Driver:
        def heartbeat(self): ...
        def check_scene(self): return True, "operator confirmed"
        def judge(self): return None
        def close(self): ...

log = logging.getLogger("mujoco_cover_blocks")
SIDES = ("left", "right")
JOINTS = [f"{s}_{n}" for s in SIDES for n in [f"joint{i}" for i in range(1, 7)] + ["gripper"]]
VMAX = [2.0, 2.0, 2.0, 3.0, 3.0, 3.0]      # rad/s per arm joint 1..6
GRIP_VMAX = 2.0                             # normalised command units per second
AGENT_CAMS = {"cam_head": None, "cam_left_wrist": "left_link6", "cam_right_wrist": "right_link6"}
WITNESS_CAMS = ("w_top", "w_front")
RES = {"agent": (640, 480), "witness": (960, 540)}


def _quat_angle(q1, q2):
    return 2 * math.acos(min(1.0, abs(float(np.dot(q1, q2)))))


class MujocoCoverBlocks(Driver):
    def __init__(self, ic: str = "IC-01", control_hz: int = 25, watchdog_s: float = 0.5,
                 collision_force_n: float = 25.0, head_pitch_deg: float = 30.0, head_fovy_deg: float = 68.0,
                 start: bool = True):
        self.ic, self.control_hz, self.watchdog_s, self.collision_force_n = ic, control_hz, watchdog_s, collision_force_n
        self.m = mujoco.MjModel.from_xml_string(S.build_mjcf(ic, head_pitch_deg, head_fovy_deg))
        self.d, self._kd = mujoco.MjData(self.m), mujoco.MjData(self.m)    # live data / kinematics scratch
        m = self.m
        jid = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_JOINT, n)
        self._qadr = np.array([m.jnt_qposadr[jid(n)] for n in S.ARM_JOINTS])
        self._dadr = np.array([m.jnt_dofadr[jid(n)] for n in S.ARM_JOINTS])
        fing = [f"{s}_finger_{k}" for s in SIDES for k in "ab"]
        self._fq = np.array([m.jnt_qposadr[jid(n)] for n in fing])
        self._fd = np.array([m.jnt_dofadr[jid(n)] for n in fing])
        act = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_ACTUATOR, n)
        self._aj, self._af = np.array([act(n) for n in S.ARM_JOINTS]), np.array([act(n) for n in fing])
        self._lo = np.array([r[0] for r in S.JOINT_RANGE] * 2)
        self._hi = np.array([r[1] for r in S.JOINT_RANGE] * 2)
        self._vmax = np.array(VMAX * 2)
        self._body = lambda n: mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_BODY, n)
        self._link6 = {s: self._body(f"{s}_link6") for s in SIDES}
        table = mujoco.mj_name2id(m, mujoco.mjtObj.mjOBJ_GEOM, "table")
        arm_bodies = {self._body(f"{s}_{n}") for s in SIDES
                      for n in [f"link{i}" for i in range(1, 7)] + ["finger_a", "finger_b"]}
        self._table_geom = table
        self._arm_geoms = {g for g in range(m.ngeom) if m.geom_bodyid[g] in arm_bodies}
        self._objects = [n for n in S.initial_layout(ic)]
        self._lock, self._klock, self._rlock = threading.RLock(), threading.Lock(), threading.Lock()
        self._renderers, self._stop = {}, threading.Event()
        self.home = [0.0] * 6 + [1.0] + [0.0] * 6 + [1.0]
        self.watchdog_events, self._stats = 0, {}
        self.reset(ic)
        self._home_fk = self.fk(self.home)
        self._thread = threading.Thread(target=self._loop, name="mujoco-physics", daemon=True)
        self.images(["cam_head", "w_top"])          # warm up both GL contexts (first frame compiles ~0.4 s)
        self._last_alive = time.monotonic()         # the watchdog counts from now, not from before the warm-up
        if start:
            self._thread.start()

    # ---------------------------------------------------------------- state / control
    def reset(self, ic: str | None = None) -> None:
        """Test-rig extra (not in the Driver interface): robot home, objects back at the IC, fault cleared."""
        self.ic = ic or self.ic
        with self._lock:
            d = self.d
            mujoco.mj_resetData(self.m, d)
            for name, p in S.initial_layout(self.ic).items():
                adr = self.m.jnt_qposadr[mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_JOINT, f"{name}_free")]
                d.qpos[adr:adr + 7] = [*p, 1, 0, 0, 0]
            d.qpos[self._fq] = S.FINGER_MAX
            self._target, self._sp = np.zeros(12), np.zeros(12)
            self._g_target, self._g_sp = np.ones(2), np.ones(2)
            self._apply_ctrl(0.0)
            mujoco.mj_forward(self.m, d)
            self._init_pos = {n: d.xpos[self._body(n)].copy() for n in self._objects}
            self._fault, self._progress, self._failed, self._wd_held = None, 0, None, False
            self._last_alive = time.monotonic()

    def _apply_ctrl(self, dt: float) -> None:
        if dt > 0:
            step = self._vmax * dt
            self._sp += np.clip(self._target - self._sp, -step, step)
            self._g_sp += np.clip(self._g_target - self._g_sp, -GRIP_VMAX * dt, GRIP_VMAX * dt)
        self.d.ctrl[self._aj] = self._sp
        self.d.ctrl[self._af] = np.repeat(self._g_sp, 2) * S.FINGER_MAX

    def _hold_here(self) -> None:
        with self._lock:
            self._target = self.d.qpos[self._qadr].copy()
            self._sp = self._target.copy()            # grippers keep their last command (do not drop the cup)

    def command(self, q_target) -> None:
        q = np.asarray(q_target, float).reshape(14)
        with self._lock:
            self._last_alive, self._wd_held = time.monotonic(), False
            if self._fault:
                return
            self._target = np.clip(np.r_[q[0:6], q[7:13]], self._lo, self._hi)
            self._g_target = np.clip([q[6], q[13]], 0.0, 1.0)

    def hold(self) -> None:
        self._hold_here()

    def heartbeat(self) -> None:
        with self._lock:
            self._last_alive, self._wd_held = time.monotonic(), False

    def _loop(self) -> None:
        dt, max_batch = self.m.opt.timestep, 150    # catch up after stalls up to 0.3 s, beyond that run late
        wall0, sim0 = time.perf_counter(), self.d.time
        busy, dropped, next_mon, win = 0.0, 0.0, 0.0, (time.perf_counter(), self.d.time, 0.0)
        while not self._stop.is_set():
            n = int((sim0 + time.perf_counter() - wall0 - self.d.time) / dt)
            if n > max_batch:                        # cannot keep up: run late rather than spiral
                dropped += (n - max_batch) * dt
                wall0 += (n - max_batch) * dt
                n = max_batch
            if n > 0:
                t0 = time.perf_counter()
                with self._lock:
                    for _ in range(n):
                        self._apply_ctrl(dt)
                        mujoco.mj_step(self.m, self.d)
                    self._check_collision()
                    if self.d.time >= next_mon:
                        next_mon = self.d.time + 0.1
                        self._evaluate()
                    if not self._wd_held and time.monotonic() - self._last_alive > self.watchdog_s:
                        self._wd_held = True
                        self.watchdog_events += 1
                        self._hold_here()
                        log.warning("watchdog: no command()/heartbeat() for %.2f s -> holding", self.watchdog_s)
                busy += time.perf_counter() - t0
            now = time.perf_counter()
            if now - win[0] >= 1.0:
                self._stats = {"rtf": (self.d.time - win[1]) / (now - win[0]),
                               "physics_load": (busy - win[2]) / (now - win[0]), "dropped_sim_s": dropped,
                               "sim_time": self.d.time}
                win = (now, self.d.time, busy)
            time.sleep(0.001)

    def stats(self) -> dict:
        """Test-rig extra: rtf (sim s per wall s, last second), physics_load (fraction of wall time spent stepping)."""
        return dict(self._stats)

    def _check_collision(self) -> None:
        if self._fault:
            return
        f6 = np.zeros(6)
        for i in range(self.d.ncon):
            c = self.d.contact[i]
            g = {c.geom1, c.geom2}
            if self._table_geom in g and g & self._arm_geoms:
                mujoco.mj_contactForce(self.m, self.d, i, f6)
                if f6[0] > self.collision_force_n:
                    other = (g - {self._table_geom}).pop()
                    body = mujoco.mj_id2name(self.m, mujoco.mjtObj.mjOBJ_BODY, self.m.geom_bodyid[other])
                    self._fault = f"collision: {body} hit the table ({f6[0]:.0f} N > {self.collision_force_n:.0f} N)"
                    log.error(self._fault)
                    self._hold_here()
                    return

    # ---------------------------------------------------------------- measurement
    def read(self) -> dict:
        with self._lock:
            d = self.d
            qa, va = d.qpos[self._qadr].copy(), d.qvel[self._dadr].copy()
            fq, fv = d.qpos[self._fq].reshape(2, 2).sum(1), d.qvel[self._fd].reshape(2, 2).sum(1)
            tcp = np.concatenate([np.r_[d.xpos[self._link6[s]], d.xquat[self._link6[s]]] for s in SIDES])
            eff, gcmd, fault = d.actuator_force[self._aj].copy(), self._g_target.copy(), self._fault
        g = fq / (2 * S.FINGER_MAX)
        q = np.r_[qa[:6], g[0], qa[6:], g[1]]
        qd = np.r_[va[:6], fv[0] / (2 * S.FINGER_MAX), va[6:], fv[1] / (2 * S.FINGER_MAX)]
        proprio = np.r_[q, tcp, gcmd, qd, fq, eff]
        return {"q": q.tolist(), "proprio": proprio.tolist(), "fault": fault}

    def link_pose(self, link: str):
        with self._lock:
            b = self._body(link)
            if b < 0:
                raise KeyError(link)
            return np.r_[self.d.xpos[b], self.d.xquat[b]].tolist()

    @staticmethod
    def _q12(q):
        q = np.asarray(q, float).ravel()
        return np.r_[q[0:6], q[7:13]] if q.size == 14 else q.reshape(12)

    def fk(self, q) -> dict:
        with self._klock:
            self._kd.qpos[self._qadr] = self._q12(q)
            mujoco.mj_kinematics(self.m, self._kd)
            return {f"{s}_link6": np.r_[self._kd.xpos[self._link6[s]], self._kd.xquat[self._link6[s]]].tolist()
                    for s in SIDES}

    def ik(self, link: str, pose, seed=None):
        """Damped least squares on the MuJoCo model (position 1 mm, orientation 0.6 deg); None if unreachable."""
        side = link.split("_")[0]
        if link not in (f"{s}_link6" for s in SIDES):
            return None
        seed = np.asarray(self.home if seed is None else seed, float).ravel()
        q12 = self._q12(seed)
        sl = slice(0, 6) if side == "left" else slice(6, 12)
        tp, tq = np.asarray(pose[:3], float), np.asarray(pose[3:7], float) / np.linalg.norm(pose[3:7])
        bid, kd = self._link6[side], self._kd
        jp, jr, err, qc, best = np.zeros((3, self.m.nv)), np.zeros((3, self.m.nv)), np.zeros(6), np.zeros(4), None
        starts = [q12[sl], np.zeros(6), np.array([0, 0.6, 1.2, 0.6, 0, 0]), np.array([0, 1.2, 0.6, 1.2, 0, 0])]
        with self._klock:
            kd.qpos[self._qadr] = q12
            for qs in starts:
                qs = qs.copy()
                for _ in range(200):
                    kd.qpos[self._qadr[sl]] = qs
                    mujoco.mj_kinematics(self.m, kd)
                    mujoco.mj_comPos(self.m, kd)
                    err[:3] = tp - kd.xpos[bid]
                    mujoco.mju_negQuat(qc, kd.xquat[bid])
                    qe = np.zeros(4)
                    mujoco.mju_mulQuat(qe, tq, qc)
                    mujoco.mju_quat2Vel(err[3:], qe if qe[0] >= 0 else -qe, 1.0)
                    pe, re = np.linalg.norm(err[:3]), np.linalg.norm(err[3:])
                    if best is None or pe + 0.1 * re < best[0]:
                        best = (pe + 0.1 * re, pe, re, qs.copy())
                    if pe < 1e-3 and re < 1e-2:
                        break
                    mujoco.mj_jacBody(self.m, kd, jp, jr, bid)
                    J = np.vstack([jp[:, self._dadr[sl]], jr[:, self._dadr[sl]]])
                    dq = J.T @ np.linalg.solve(J @ J.T + 1e-3 * np.eye(6), err)
                    dq *= min(1.0, 0.4 / (np.abs(dq).max() + 1e-12))
                    qs = np.clip(qs + dq, self._lo[sl], self._hi[sl])
                if best[1] < 1e-3 and best[2] < 1e-2:
                    break
        if best[1] > 2e-3 or best[2] > 2e-2:
            return None
        q12[sl] = best[3]
        if seed.size == 14:
            return np.r_[q12[:6], seed[6], q12[6:], seed[13]].tolist()
        return q12.tolist()

    # ---------------------------------------------------------------- cameras
    def _cam_extrinsic(self, name: str) -> list:
        c = mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_CAMERA, name)
        R = np.zeros(9)
        mujoco.mju_quat2Mat(R, self.m.cam_quat[c])
        Rcv = R.reshape(3, 3) @ np.diag([1.0, -1.0, -1.0])        # OpenCV axes in the parent frame
        return np.c_[Rcv.T, -Rcv.T @ self.m.cam_pos[c]].round(6).tolist()

    def _intrinsic(self, name: str, w: int, h: int) -> list:
        fovy = self.m.cam_fovy[mujoco.mj_name2id(self.m, mujoco.mjtObj.mjOBJ_CAMERA, name)]
        f = 0.5 * h / math.tan(math.radians(fovy) / 2)
        return [[round(f, 4), 0.0, w / 2], [0.0, round(f, 4), h / 2], [0.0, 0.0, 1.0]]

    def images(self, names: list) -> dict:
        out = {}
        for name in names:
            w, h = RES["witness" if name in WITNESS_CAMS else "agent"]
            with self._rlock:
                r = self._renderers.get((w, h))
                if r is None:
                    r = self._renderers[(w, h)] = mujoco.Renderer(self.m, h, w)
                with self._lock:                     # scene snapshot only; the GL render runs without the physics lock
                    r.update_scene(self.d, camera=name)
                out[name] = r.render().copy()
        return out

    # ---------------------------------------------------------------- description
    def info(self) -> dict:
        joints = []
        for k, n in enumerate(JOINTS):
            i, side = k % 7, k // 7
            if i == 6:
                joints.append({"name": n, "lo": 0.0, "hi": 1.0, "vmax": GRIP_VMAX})
            else:
                joints.append({"name": n, "lo": S.JOINT_RANGE[i][0], "hi": S.JOINT_RANGE[i][1], "vmax": VMAX[i]})
        w, h = RES["agent"]
        cams = {}
        for c, link in AGENT_CAMS.items():
            mount = ({"type": "static", "extrinsic_cv": self._cam_extrinsic(c)} if link is None else
                     {"type": "link", "link": link, "extrinsic_cv": self._cam_extrinsic(c)})
            cams[c] = {"resolution": [w, h], "intrinsic_cv": self._intrinsic(c, w, h), "mount": mount}
        layout = (JOINTS + [f"{s}_link6_{a}" for s in SIDES for a in ("x", "y", "z", "qw", "qx", "qy", "qz")]
                  + [f"{s}_gripper_cmd" for s in SIDES] + [f"{n}_vel" for n in JOINTS]
                  + [f"{s}_gripper_opening_m" for s in SIDES] + [f"{n}_effort" for n in S.ARM_JOINTS])
        groups = {"joint_pos": [0, 14, "rad (gripper: 1 open .. 0 closed, measured)"],
                  "tcp_pose": [14, 14, "m + quaternion wxyz, link6 in the world frame"],
                  "gripper_cmd": [28, 2, "normalised"], "joint_vel": [30, 14, "rad/s"],
                  "gripper_opening": [44, 2, "m"], "joint_effort": [46, 12, "N m (actuator force)"]}
        z_lo = S.TABLE_Z + S.PAD_TO + 0.005           # link6 can never put the fingertips below the table top
        ws = {f"{s}_link6": {"x": [-0.75, 0.45] if s == "left" else [-0.45, 0.75], "y": [-0.6, 0.5],
                             "z": [round(z_lo, 3), 1.5]} for s in SIDES}
        return {"robot": "arx-x5-bimanual", "simulated": f"mujoco {mujoco.__version__} real2sim rig, {self.ic}",
                "control_hz": self.control_hz, "joints": joints, "action_units": "rad; grippers 0 = closed .. 1 = open", "home": list(self.home), "cameras": cams,
                "witness_cameras": list(WITNESS_CAMS), "witness_resolution": list(RES["witness"]),
                "proprio": {"names": layout, "groups": groups}, "kinematics_links": [f"{s}_link6" for s in SIDES],
                "world": {"frame": "x right (from the left arm to the right arm), y forward (away from the arms), z up;"
                                   " table top at z = 0.765; arm bases at (-0.3, -0.45, 0.765) and (0.3, -0.45, 0.765),"
                                   " both facing +y",
                          "units": {"length": "m", "angle": "rad"}, "quaternion_order": "wxyz"},
                "workspace": ws, "watchdog_s": self.watchdog_s}

    # ---------------------------------------------------------------- scene checks
    def _scene_state(self) -> dict:
        """Current-state check of the README success rule (call with the physics lock held)."""
        d, order = self.d, S.colour_order(self.ic)
        cups, covered, moved, blocks = {}, [], [], {}
        for k in range(3):
            b = self._body(f"cup{k}")
            axis = d.xmat[b].reshape(3, 3)[:, 2]
            tilt = math.degrees(math.acos(max(-1.0, min(1.0, axis[2]))))
            cups[f"cup{k}"] = {"xy": d.xpos[b][:2].round(4).tolist(), "rim_height_m": round(float(d.xpos[b][2]) - S.TABLE_Z, 4),
                               "tilt_deg": round(tilt, 1), "mouth_down": tilt < 10.0}
        for slot, colour in zip("LMR", order):
            b = self._body(f"block_{colour}")
            p, R = d.xpos[b], d.xmat[b].reshape(3, 3)
            corners = [p + R @ np.array([sx, sy, 0]) * S.BLOCK_HALF for sx in (-1, 1) for sy in (-1, 1)]
            disp = float(np.linalg.norm(p - self._init_pos[f"block_{colour}"]))
            blocks[slot] = {"colour": colour, "moved_mm": round(disp * 1000, 1)}
            if disp > 0.05:
                moved.append(colour)
            for c in cups.values():
                cxy = np.array(c["xy"])
                if (c["rim_height_m"] < 0.03 and c["tilt_deg"] < 10.0 and
                        all(np.linalg.norm(q[:2] - cxy) <= S.CUP_R_RIM for q in corners)):
                    covered.append(slot)
                    break
        tcp = {s: np.r_[d.xpos[self._link6[s]], d.xquat[self._link6[s]]] for s in SIDES}
        back = all(np.all(np.abs(tcp[s][:3] - self._home_fk[f"{s}_link6"][:3]) <= 0.15) and
                   math.degrees(_quat_angle(tcp[s][3:], self._home_fk[f"{s}_link6"][3:])) <= 20 for s in SIDES)
        slot_of = {c: s for s, c in zip("LMR", order)}
        C = set(covered)
        targets = [{"L"}, {"L", "M"}, {"L", "M", "R"}, {"L", "M", "R"} - {slot_of["red"]}, {slot_of["blue"]}, set()]
        mouth_down = all(c["mouth_down"] for c in cups.values())
        state = 0
        if mouth_down and not moved:
            for k, t in enumerate(targets, 1):
                if C == t and (k < 6 or back):
                    state = k
                    break
        return {"covered": sorted(C, key="LMR".index), "covered_colours": [blocks[s]["colour"] for s in sorted(C)],
                "cups_mouth_down": mouth_down, "blocks_moved_gt_50mm": moved, "arms_back": back,
                "state_now": state, "blocks": blocks, "cups": cups}

    def _evaluate(self) -> dict:
        st = self._scene_state()
        if st["blocks_moved_gt_50mm"] and not self._failed:
            self._failed = f"block moved > 50 mm: {st['blocks_moved_gt_50mm']}"
        if st["state_now"] == self._progress + 1 and st["state_now"] != 0:
            self._progress += 1
        return st

    def judge(self) -> dict:
        """Current state against the README rule, plus the 1..6 progression seen by the 10 Hz monitor."""
        with self._lock:
            st = self._evaluate()
            prog, failed = self._progress, self._failed
        st["progress"], st["failed"] = prog, failed
        return {"success": prog >= 6 and not failed, "detail": st}

    def check_scene(self) -> tuple:
        with self._lock:
            d, issues = self.d, []
            for n, p in S.initial_layout(self.ic).items():
                b = self._body(n)
                dxy = 1000 * np.linalg.norm(d.xpos[b][:2] - np.array(p[:2]))
                if dxy > 3.0:
                    issues.append(f"{n} {dxy:.1f} mm off")
                R = d.xmat[b].reshape(3, 3)
                if math.degrees(math.acos(min(1.0, R[2, 2]))) > 10:
                    issues.append(f"{n} tilted")
                if n.startswith("block"):
                    yaw = math.degrees(math.atan2(R[1, 0], R[0, 0])) % 90
                    if min(yaw, 90 - yaw) > 3.0:
                        issues.append(f"{n} yaw {yaw:.1f} deg")
            qa = d.qpos[self._qadr]
            if np.abs(qa).max() > 0.01:
                issues.append(f"arms not home (max |q| {np.abs(qa).max():.3f} rad)")
        return (not issues, "; ".join(issues) or f"scene matches {self.ic}")

    def close(self) -> None:
        self._stop.set()
        if self._thread.is_alive():
            self._thread.join(timeout=2)
        with self._rlock:
            for r in self._renderers.values():
                r.close()
            self._renderers.clear()
