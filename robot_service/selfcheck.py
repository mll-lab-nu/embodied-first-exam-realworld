"""The driver's self-check. `service.py --check` runs all of it; every start of a trial runs the read-only part first and
refuses to start when a check fails.

  read-only  info(), read(), images(), link_pose(), fk(home), and what the task needs (its cameras, its proprio groups)
  motion     hold() and command(the current position): the robot must not move
  (the API part, conformance.py against the service in the same process, is run by service.py)
"""
from __future__ import annotations
import threading, time
import numpy as np


class keepalive:
    """heartbeat() at 10 Hz while the self-check runs: the controller's watchdog must not trip before the trial's own
    heartbeat starts. Its errors are ignored here (the check reports them)."""

    def __init__(self, d):
        self.d, self.stop = d, threading.Event()

    def __enter__(self):
        def loop():
            while not self.stop.wait(0.1):
                try:
                    self.d.heartbeat()
                except Exception:  # noqa: BLE001
                    pass
        threading.Thread(target=loop, daemon=True).start()
        return self

    def __exit__(self, *exc):
        self.stop.set()


class Report:
    """PASS / WARN / FAIL lines. quiet: print only WARN and FAIL."""

    def __init__(self, quiet=False):
        self.items, self.quiet = [], quiet

    def add(self, ok, name, detail=""):
        tag = "WARN" if ok == "warn" else "PASS" if ok else "FAIL"
        self.items.append((tag, name, detail))
        if tag != "PASS" or not self.quiet:
            print(f"{tag}  {name}" + (f"  ({detail})" if detail != "" and tag != "PASS" else ""), flush=True)
        return tag == "PASS"

    def count(self, tag):
        return sum(t == tag for t, _, _ in self.items)


def call(rep, name, f, *args):
    """(True, result) or (False, None) with a FAIL saying why: a TODO left (NotImplementedError) or an exception."""
    try:
        return True, f(*args)
    except NotImplementedError as e:
        rep.add(False, name, f"not written yet: {e}" if str(e) else "not written yet (TODO)")
    except Exception as e:  # noqa: BLE001
        rep.add(False, name, f"raised {e!r}"[:300])
    return False, None


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and bool(np.isfinite(v))


def numbers(v, n=None):
    """Whether v is a flat sequence of finite numbers (of length n)."""
    try:
        a = np.asarray(v, float)
    except (TypeError, ValueError):
        return False
    return a.ndim == 1 and (n is None or len(a) == n) and bool(np.all(np.isfinite(a)))


def matrix(v, rows, cols):
    """v as a finite rows x cols array, or None."""
    try:
        a = np.asarray(v, float)
    except (TypeError, ValueError):
        return None
    return a if a.shape == (rows, cols) and np.all(np.isfinite(a)) else None


def timed(f):
    t0 = time.perf_counter(); f(); return time.perf_counter() - t0


def todo(v):
    return " (None: a TODO left in the driver?)" if v is None else ""


def overridden(d, name):
    """Whether the driver defines a method itself (not the default of driver.Driver)."""
    from driver import Driver
    f = getattr(type(d), name, None)
    return callable(f) and f is not getattr(Driver, name, None)


# ------------------------------------------------------------------ info()
def check_info(info, task, rep):
    """info() as the service and the AI's prompt need it. Returns False when the rest cannot be checked."""
    if not rep.add(isinstance(info, dict), "info() returns a dict", type(info).__name__):
        return False
    missing = [k for k in ("robot", "control_hz", "joints", "home", "cameras", "proprio") if k not in info]
    if not rep.add(not missing, "info() has robot, control_hz, joints, home, cameras, proprio", f"missing {missing}"):
        return False
    hz = info["control_hz"]
    hz_ok = rep.add(is_num(hz) and 1 <= hz <= 1000, "control_hz: the rate of command() in Hz (1 to 1000)", repr(hz))
    J = info["joints"]
    if not rep.add(isinstance(J, list) and len(J) > 0 and all(
            isinstance(j, dict) and isinstance(j.get("name"), str) and all(is_num(j.get(k)) for k in ("lo", "hi", "vmax"))
            for j in J), "joints: a list of {name, lo, hi, vmax}, numbers", "see driver.py"):
        return False
    names = [j["name"] for j in J]; D = len(J)
    rep.add(len(set(names)) == D, f"{D} joints with unique names", sorted({n for n in names if names.count(n) > 1}))
    bad = [j["name"] for j in J if not j["lo"] < j["hi"]]
    rep.add(not bad, "every joint has lo < hi", f"not for {bad}")
    bad = [j["name"] for j in J if not j["vmax"] > 0]
    rep.add(not bad, "every joint has vmax > 0 (per second)", f"not for {bad}")
    home = info["home"]
    if rep.add(isinstance(home, (list, tuple)) and numbers(home, D),
               f"home: {D} numbers, one per joint", repr(home)[:120]):
        out = [j["name"] for j, v in zip(J, home) if not j["lo"] <= v <= j["hi"]]
        rep.add(not out, "home is within the joint limits", f"outside for {out}")
    cams = info["cameras"]
    if not rep.add(isinstance(cams, dict) and len(cams) > 0, "cameras: at least one camera the AI sees", repr(cams)[:80]):
        return False
    for c, ci in cams.items():
        ci = ci if isinstance(ci, dict) else {}
        problems = []
        res = ci.get("resolution")
        if not (isinstance(res, (list, tuple)) and len(res) == 2 and all(isinstance(v, int) and v > 0 for v in res)):
            problems.append("resolution [width, height] in pixels" + todo(res))
        K = matrix(ci.get("intrinsic_cv"), 3, 3)
        if K is None or K[0, 0] <= 0 or K[1, 1] <= 0 or not np.allclose(K[2], [0, 0, 1]):
            problems.append("intrinsic_cv [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]" + todo(ci.get("intrinsic_cv")))
        m = ci.get("mount") if isinstance(ci.get("mount"), dict) else {}
        if m.get("type") not in ("static", "link"):
            problems.append('mount.type "static" or "link"')
        if m.get("type") == "link" and not isinstance(m.get("link"), str):
            problems.append("mount.link: the link the camera is fixed to")
        E = matrix(m.get("extrinsic_cv"), 3, 4)
        if E is None:
            problems.append("mount.extrinsic_cv: 3x4 [R | t]" + todo(m.get("extrinsic_cv")))
        elif not (np.allclose(E[:, :3] @ E[:, :3].T, np.eye(3), atol=1e-3) and abs(np.linalg.det(E[:, :3]) - 1) < 1e-3):
            problems.append("mount.extrinsic_cv: its left 3x3 is not a rotation (R Rᵀ = I, det R = 1)")
        rep.add(not problems, f"camera {c}: resolution and calibration", "; ".join(problems))
    W = info.get("witness_cameras", [])
    if not isinstance(W, list) or not W:
        rep.add("warn", "witness_cameras: none; the judges need their own cameras (task SOP, section 4)")
    else:
        rep.add(not set(W) & set(cams), f"witness_cameras {W} are not cameras the AI sees", f"both: {sorted(set(W) & set(cams))}")
    P = info["proprio"] if isinstance(info["proprio"], dict) else {}
    pn, groups = P.get("names"), P.get("groups") if isinstance(P.get("groups"), dict) else {}
    if rep.add(isinstance(pn, list) and all(isinstance(n, str) for n in pn), "proprio.names: one name per value of read()['proprio']"):
        bad = [g for g, v in groups.items() if not (isinstance(v, (list, tuple)) and len(v) >= 2 and isinstance(v[0], int)
                                                     and isinstance(v[1], int) and v[0] >= 0 and v[1] > 0 and v[0] + v[1] <= len(pn))]
        rep.add(not bad, "proprio.groups: [first column, number of columns(, unit)] within proprio.names", f"bad: {bad}")
        jp = groups.get("joint_pos")
        rep.add(isinstance(jp, (list, tuple)) and len(jp) >= 2 and jp[1] == D,
                f"proprio group joint_pos: the {D} joints (the AI reads them there)", repr(jp))
    if not info.get("world"):
        rep.add("warn", "world: describe the world frame (the task SOP's, section 1)")
    w = info.get("watchdog_s")
    rep.add(True if is_num(w) and 0 < w <= 2 else "warn", "watchdog_s: the robot stops by itself after this silence (0 to 2 s)",
            f"{w!r}; the driver must stop the robot when command() and heartbeat() stop")
    if task is not None:
        need = task.get("cameras") or list(cams)
        miss = [c for c in need if c not in cams]
        rep.add(not miss, f"the task's cameras {need} are in info()['cameras']", f"missing {miss}; the driver has {list(cams)}")
        req = task.get("required_proprio") or []
        if req:
            miss = [g for g in req if g not in groups]
            rep.add(not miss, f"the task's proprio groups {req} are in info()['proprio']['groups']",
                    f"missing {miss}; the driver has {list(groups)}")
        miss = [k for k in ("time_limit_s", "step_limit") if k not in task]
        rep.add(not miss, "the task settings have time_limit_s and step_limit", f"missing {miss}")
        fps = task.get("record_fps", 5)
        if hz_ok and is_num(fps) and fps > hz:
            rep.add("warn", f"the task's record_fps {fps:g} is above control_hz {hz:g}",
                    f"/observe defaults to {max(1, int(hz))} frames per second here, not {fps:g}")
    return hz_ok


# ------------------------------------------------------------------ the robot, read-only
def check_robot(d, info, task, rep):
    """read(), images(), link_pose(), fk() and ik(): nothing moves."""
    J = info["joints"]; D = len(J); P = 1.0 / float(info["control_hz"])
    names = (info.get("proprio") or {}).get("names") or []
    ok, st = call(rep, "read()", d.read)
    if ok and rep.add(isinstance(st, dict) and "q" in st and "proprio" in st, "read() returns {q, proprio, fault}", repr(st)[:120]):
        q = st["q"]
        if rep.add(numbers(q, D), f"read()['q']: {D} numbers, one per joint", repr(q)[:120]):
            margin = [0.05 * (j["hi"] - j["lo"]) for j in J]
            out = [j["name"] for j, v, m in zip(J, q, margin) if not j["lo"] - m <= float(v) <= j["hi"] + m]
            rep.add(True if not out else "warn", "the measured joints are within the joint limits", f"outside: {out}")
        pr = st["proprio"]
        rep.add(numbers(pr, len(names)), f"read()['proprio']: {len(names)} numbers, as proprio.names",
                f"{len(pr)} values" if hasattr(pr, "__len__") else repr(pr)[:80])
        rep.add(st.get("fault") is None, "read()['fault'] is None: the robot can move", repr(st.get("fault")))
        ok, t = call(rep, "read(), 20 times", lambda: [timed(d.read) for _ in range(20)])
        if ok:
            med = float(np.median(t))
            rep.add(med <= P / 4, f"read() is fast: {1000 * med:.1f} ms, at most a quarter of the control period "
                    f"({1000 * P:.0f} ms)", "it is called every control period: return the latest state, do not wait")
    agent = list((task or {}).get("cameras") or info["cameras"])
    agent = [c for c in agent if c in info["cameras"]]
    W = [c for c in info.get("witness_cameras") or [] if isinstance(c, str)]
    t0 = time.perf_counter()
    ok, imgs = call(rep, "images()", d.images, agent + W)
    dt = time.perf_counter() - t0
    if ok and rep.add(isinstance(imgs, dict), "images() returns {name: image}", type(imgs).__name__):
        for c in agent + W:
            a = imgs.get(c)
            shape_ok = isinstance(a, np.ndarray) and a.dtype == np.uint8 and a.ndim == 3 and a.shape[2] == 3
            want = ""
            res = (info["cameras"][c] or {}).get("resolution") if c in agent else None
            if shape_ok and numbers(res, 2):
                w, h = res
                shape_ok = a.shape[:2] == (h, w); want = f", {w} x {h} as in info()"
            rep.add(shape_ok, f"images(): {c} is uint8 RGB (height, width, 3){want}",
                    "missing" if a is None else f"{getattr(a, 'dtype', type(a).__name__)} {getattr(a, 'shape', '')}")
        rep.add(True, f"images() of {len(agent + W)} cameras took {dt:.2f} s")
        lat, done = [], threading.Event()

        def grab():
            try:
                d.images(agent + W)
            except Exception:  # noqa: BLE001
                pass
            done.set()
        def reads():
            while not done.is_set() and len(lat) < 500:
                lat.append(timed(d.read)); time.sleep(0.002)
        threading.Thread(target=grab, daemon=True).start()
        if call(rep, "read() while images() runs", reads)[0]:
            p95, worst = (float(np.percentile(lat, 95)), max(lat)) if lat else (0.0, 0.0)
            rep.add(p95 <= P, f"read() does not wait for images(): {1000 * p95:.1f} ms (95th percentile; worst "
                    f"{1000 * worst:.1f} ms) while images() runs, at most one control period", "keep the camera frames in your own capture threads")
    links = sorted({ci["mount"]["link"] for c, ci in info["cameras"].items()
                    if c in agent and isinstance(ci, dict) and isinstance(ci.get("mount"), dict)
                    and ci["mount"].get("type") == "link" and isinstance(ci["mount"].get("link"), str)})
    for link in links:
        ok, p = call(rep, f"link_pose({link!r})", d.link_pose, link)
        if ok:
            rep.add(numbers(p, 7) and abs(np.linalg.norm(np.asarray(p[3:7], float)) - 1) < 1e-2,
                    f"link_pose({link!r}): [x, y, z, qw, qx, qy, qz], a unit quaternion", repr(p)[:120])
    ws, kl = info.get("workspace"), info.get("kinematics_links") or []
    if overridden(d, "fk"):
        ok, poses = call(rep, "fk(home)", d.fk, np.asarray(info["home"], float))
        if ok and rep.add(isinstance(poses, dict), "fk(home) returns {link: [x, y, z, qw, qx, qy, qz]}", type(poses).__name__):
            miss = [k for k in list(kl) + list(ws or {}) if k not in poses]
            rep.add(not miss, "fk(home) has every link of kinematics_links and workspace", f"missing {miss}")
            for link, box in (ws or {}).items():
                if link in poses:
                    try:
                        out = [k for i, k in enumerate("xyz") if not box[k][0] <= poses[link][i] <= box[k][1]]
                    except (KeyError, IndexError, TypeError) as e:
                        rep.add(False, f"workspace of {link}: {{x: [lo, hi], y: [lo, hi], z: [lo, hi]}} in m", repr(e)); continue
                    rep.add(not out, f"home is inside the workspace of {link}", f"{out} outside (a /reset moves home)")
            if overridden(d, "ik") and kl and kl[0] in poses:
                ok, q = call(rep, "ik(link, fk(home)[link], home)", d.ik, kl[0], list(poses[kl[0]]), np.asarray(info["home"], float))
                if ok:
                    rep.add(True if q is not None and len(q) == D else "warn", f"ik reaches the home pose of {kl[0]}", repr(q)[:80])
    elif ws:
        rep.add(False, "info() has a workspace, so the driver needs fk() to check it")
    if overridden(d, "heartbeat"):
        if call(rep, "heartbeat()", d.heartbeat)[0]:
            rep.add(True, "heartbeat() runs")
    else:
        rep.add("warn", "heartbeat() is not written: the controller's watchdog must be fed some other way")


def read_only(d, task, rep):
    """Every check that moves nothing. Returns info() when it can be used, else None."""
    ok, info = call(rep, "info()", d.info)
    if not ok or not check_info(info, task, rep):
        return None
    check_robot(d, info, task, rep)
    return info


# ------------------------------------------------------------------ motion: holding still
def check_motion(d, info, rep):
    """hold(), then command() of the measured position for one second: the robot must stay where it is."""
    P = 1.0 / float(info["control_hz"])
    if not call(rep, "hold()", d.hold)[0]:
        return
    ok, st = call(rep, "read()", d.read)
    if not ok or not isinstance(st, dict) or not numbers(st.get("q"), len(info["joints"])):
        return
    q0 = np.asarray(st["q"], float); t = []; t_next = time.monotonic()
    for _ in range(max(1, int(round(1.0 / P)))):
        t0 = time.perf_counter()
        ok, _ = call(rep, "command(the current position)", d.command, q0.copy())
        if not ok:
            return
        t.append(time.perf_counter() - t0)
        t_next += P; time.sleep(max(0.0, t_next - time.monotonic()))
    call(rep, "hold()", d.hold)
    p95 = float(np.percentile(t, 95))
    rep.add(p95 <= P / 2, f"command() returns at once: {1000 * p95:.1f} ms (95th percentile; worst {1000 * max(t):.1f} ms), "
            "at most half the control period", "it must not wait for the motion")
    ok, st = call(rep, "read()", d.read)
    if ok and isinstance(st, dict) and numbers(st.get("q"), len(q0)):
        moved = float(np.max(np.abs(np.asarray(st["q"], float) - q0)))
        rep.add(True if moved <= 0.02 else "warn", f"commanding the current position keeps the robot still: moved {moved:.4f}",
                "check the units and the order of q in read() and command()")
