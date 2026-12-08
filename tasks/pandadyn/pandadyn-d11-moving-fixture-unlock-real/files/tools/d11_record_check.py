#!/usr/bin/env python3
"""D11 moving fixture unlock, robot part: what the two arms' own record says about the judged attempt.

The left gripper holds the fixture by its handle, so while it holds it the fixture moves with the left TCP:
fixture pose(t) = TCP(t) . TCP(t_grip)^-1 . fixture start pose, where t_grip is the moment the left gripper closed on
the handle and the start pose is the fixture's on its stand (origin (-60, -50, 120), its floor sloping 1 deg down
towards +x). The peg is fixed to the right gripper: peg tip = right TCP position + R(q_tcp) . (0.120, 0, 0.090) m. The
tool checks the fixture's path and the peg tip relative to the socket. It cannot see the latch, the ball or whether the
handle slips in the fingers: the judges decide those from the video (if the handle slipped, the fixture's computed
pose is wrong from then on: say so in the trial sheet and judge from the video). Positions are in mm in the world
frame (origin on the table top, x from the left arm towards the right arm, y to the left arm's left, z up), times in
seconds.

Fixture frame (as in the instruction): origin = centre of the channel floor's top surface, x towards the outlet.
Socket axis at (20, 65) in it, socket mouth at z = 90; the peg's depth = 90 minus the tip's height in the fixture
frame. The latch's pad top is at depth 33 when the latch is up, so a depth of 50 or more means the latch is pressed
down 17 mm or more. Outlet point (30, 0, 0). Chute: upper end of its floor (65, 50, 62), lower end (225, 50, 45).

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout: the proprio group `tcp_pose` (14 values: left then right arm, x, y, z (m), qw, qx,
                  qy, qz) and, for the automatic grip time, the column `left_gripper` (opening in m).
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout.
  events.jsonl    optional. Picks the judged attempt, the LAST one, and holds the operator's pauses.
  video/<camera>.jsonl  optional: the recorded frames' times, to give frame numbers.

Times (seconds after first_motion; read them off the video when asked):
  --grip-s S      the moment the left fingers closed on the handle. Default: the first row after first_motion where
                  the left gripper's opening is at most 22 mm (the handle is 16 mm thick).
  --exit-s S      the moment the ball passed the outlet (its centre over the gate's outer face): the outlet check.
  --until-s S     the moment state 5 (the ball at rest in the basin for 1 s) was complete; without it, the deadline.
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row; deadline = +30 s.

Checks, each {"ok", "t_s", "value"}, up to judged_until; "ok": null when a needed time is missing:
  lift            state 1: after the grip, the fixture's origin more than 18 from its start, moving faster than
                  5 mm/s. t_s: first time.
  insert          state 2: the peg tip within 5 of the socket axis (horizontally, fixture frame), depth 10 to 35, the
                  fixture moving faster than 3 mm/s, held 0.3 s. t_s: when the 0.3 s are complete.
  latch_depth     state 3 (with the video: the peg touching the pad, the gate down): after insert, the depth reaches
                  50. value: the largest depth.
  withdraw        state 4: after latch_depth, the tip more than 15 above the socket's mouth (depth < -15).
  outlet          at --exit-s: the outlet point 0 to 60 down the chute from its upper end, within 8 of its centre line,
                  0 to 70 above its floor plane, the fixture's x axis within 15 deg of the chute's direction (seen from
                  above). value: {"along", "lateral", "height", "heading_deg"}.
  fixture_floor   the fixture's origin stays at or above z = 40 from the grip on. value: its lowest z.
  order           lift, insert, latch_depth, withdraw in this order.
  within_deadline withdraw no later than deadline - 1.7 s (the ball still needs to roll down and rest 1 s).
  no_pause        no operator pause overlaps first_motion..judged_until (a pause voids the trial).

Usage:  python3 d11_record_check.py <trial folder> [--grip-s S] [--exit-s S] [--until-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails or is missing, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

PEG_TIP_IN_TCP = np.array([120.0, 0.0, 90.0])   # mm, peg tip in the right TCP frame
FIX_START = np.array([-60.0, -50.0, 120.0])     # mm, fixture origin on its stand
FIX_SLOPE_DEG = 1.0                              # the stand's slope, nose (+x) down
SOCKET_XY, MOUTH_Z, AXIS_R = np.array([20.0, 65.0]), 90.0, 5.0
DEPTH_IN, LATCH_DEPTH, WITHDRAW = (10.0, 35.0), 50.0, -15.0
OUTLET = np.array([30.0, 0.0, 0.0])
CHUTE_A, CHUTE_B = np.array([65.0, 50.0, 62.0]), np.array([225.0, 50.0, 45.0])
LIFT_MM, LIFT_SPEED, INSERT_SPEED, INSERT_HOLD = 18.0, 0.005, 0.003, 0.3
FLOOR_Z, GRIP_OPEN_M = 40.0, 0.022
MOVED_MM, DEADLINE_S, TAIL_S = 2.0, 30.0, 1.7
EPS = 1e-6
N_TCP = 14


def bad(msg):
    print(f"d11_record_check: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n):
    """(t unix s, tcp_pose rows x n, left gripper opening rows or None) of every row of proprio.csv."""
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, groups = spec["proprio_layout"], spec["proprio_groups"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the proprio layout from spec.json: {e!r}")
    g = groups.get("tcp_pose") if isinstance(groups, dict) else None
    if not isinstance(g, list) or len(g) < 2 or not all(isinstance(x, int) for x in g[:2]) or g[1] != n \
            or not 0 <= g[0] <= len(names) - n:
        bad(f"spec.json has no {n}-value proprio group `tcp_pose`: this task needs it (see the task README)")
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except (OSError, csv.Error) as e:
        bad(f"cannot read proprio.csv: {e!r}")
    c0 = 2 + g[0]
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][c0:c0 + n] != names[g[0]:g[0] + n]:
        bad("proprio.csv's header does not match spec.json (expected t, step, then proprio_layout)")
    cg = 2 + names.index("left_gripper") if "left_gripper" in names else None
    body = rows[1:]
    if body and len(body[-1]) != len(rows[0]):
        body = body[:-1]                             # a last line cut short (the service was killed while writing)
    short = [i for i, row in enumerate(body) if len(row) != len(rows[0])]
    if short:
        bad(f"proprio.csv row {short[0] + 2} has {len(body[short[0]])} values, the header {len(rows[0])}")
    if not body:
        bad("proprio.csv has no rows")
    try:
        X = np.array([[float(r[0])] + [float(v) for v in r[c0:c0 + n]] + [float(r[cg]) if cg else 0.0]
                      for r in body], float).reshape(-1, n + 2)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if not np.all(np.isfinite(X)):
        bad("proprio.csv has NaN or inf values")
    if np.any(np.diff(X[:, 0]) < 0):
        bad(f"proprio.csv's times go backwards at row {int(np.argmax(np.diff(X[:, 0]) < 0)) + 2}")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)    # equal times: keep the later row
    X = X[keep]
    return X[:, 0], X[:, 1:n + 1], (X[:, n + 1] if cg else None)


def judged_attempt(trial, t):
    """[i0, i1) of the judged (last) attempt in the rows, and a description of it."""
    evs = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line); evs.append((float(e["t"]), e.get("ev"), e.get("kind")))
                except (ValueError, KeyError, TypeError):
                    pass
    except OSError:
        return 0, len(t), {"attempts": None, "start": "first row (no events.jsonl)"}
    done = [et for et, ev, _ in evs if ev == "reset_done"]       # an AI reset the operator finished: a new attempt
    if done:          # the attempt's first row is the one written at the "Reset done" press, the last one before this event
        i0 = int(np.searchsorted(t, done[-1] + 0.0005, side="right")) - 1
        how = f"the row at the operator's \"Reset done\" press that finished reset {len(done)}"
    else:
        press = [et for et, ev, k in evs if ev == "operator" and k == "reset_done"]
        i0 = int(np.searchsorted(t, press[0] - 0.001)) if press else 0
        how = "the row at the first \"Reset done\" press" if press else "first row (no \"Reset done\" event)"
    if not 0 <= i0 < len(t):
        bad("no proprio row at the start of the last attempt")
    req = [et for et, ev, _ in evs if ev == "reset_requested" and et > t[i0]]
    i1 = int(np.searchsorted(t, req[0], side="right")) if req else len(t)
    info = {"attempts": len(done) + 1, "start": how}
    if req:
        info["end"] = "a reset requested at the end was never finished: cut there"
    return i0, i1, info


def pause_intervals(trial, t_last):
    """[(from, to)] unix s of the operator's pauses: each "pause" to the next "resume" (to t_last if there is none)."""
    evs = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line)
                    if e.get("ev") == "operator" and e.get("kind") in ("pause", "resume"):
                        evs.append((float(e["t"]), e["kind"]))
                except (ValueError, KeyError, TypeError, AttributeError):
                    pass
    except OSError:
        return []
    out, start = [], None
    for et, kind in sorted(evs, key=lambda x: x[0]):
        if kind == "pause" and start is None:
            start = et
        elif kind == "resume" and start is not None:
            out.append((start, et)); start = None
    if start is not None:
        out.append((start, max(start, t_last)))
    return out


def video_frames(trial, times):
    """{camera: {label: {"frame", "video_s", "frame_unix"}}}: the last frame at or before each time."""
    out, d = {}, os.path.join(trial, "video")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith(".jsonl"):
            continue
        ft = []
        with open(os.path.join(d, fn)) as f:
            for line in f:
                try:
                    ft.append(float(json.loads(line)["t"]))
                except (ValueError, KeyError, TypeError):
                    ft.append(np.nan)                # keep the frame numbering of the .mjpeg
        ft = np.asarray(ft)
        ok = np.isfinite(ft)
        if not ok.any():
            continue
        idx, tt = np.nonzero(ok)[0], ft[ok]
        cam = {}
        for label, x in times.items():
            k = int(np.searchsorted(tt, x, side="right")) - 1
            if k < 0:
                cam[label] = None
                continue
            cam[label] = {"frame": int(idx[k]), "video_s": round(float(tt[k] - tt[0]), 3), "frame_unix": round(float(tt[k]), 3)}
            if x > tt[-1]:
                cam[label]["after_recording_end"] = True
        out[fn[:-len(".jsonl")]] = cam
    return out


def quat_to_mats(q):
    """Rotation matrices (rows x 3 x 3) of quaternions wxyz (rows x 4)."""
    nq = np.linalg.norm(q, axis=1)
    if np.any(nq < 1e-9):
        bad("a tcp_pose quaternion is zero")
    w, x, y, z = (q / nq[:, None]).T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)


def first_within(T, d, lim, after=None, strict=True):
    """(time of the first row with d < lim (d <= lim if not strict) at or after `after`, closest d there)."""
    m = np.ones(len(T), bool) if after is None else T >= after
    if not m.any():
        return None, None
    hit = np.nonzero(m & ((d < lim) if strict else (d <= lim)))[0]
    return (T[hit[0]] if len(hit) else None), float(d[m].min())


def r(x, n=1):
    return None if x is None else round(float(x), n)


def speeds(t, P):
    """Speed (m/s) of the point P (mm) at each row, by central differences (one-sided at the ends)."""
    if len(t) < 2:
        return np.zeros(len(t))
    v = np.empty(len(t))
    v[1:-1] = np.linalg.norm(P[2:] - P[:-2], axis=1) / np.maximum(t[2:] - t[:-2], EPS)
    v[0] = np.linalg.norm(P[1] - P[0]) / max(t[1] - t[0], EPS)
    v[-1] = np.linalg.norm(P[-1] - P[-2]) / max(t[-1] - t[-2], EPS)
    return v / 1000.0


def held_within(T, d, lim, hold):
    """Time at which d <= lim has first held for `hold` s without a break (None if never)."""
    start = None
    for ti, di in zip(T, d):
        if di <= lim:
            start = ti if start is None else start
            if ti - start >= hold - EPS:
                return ti
        else:
            start = None
    return None


def pose_mats(V):
    """4x4 poses (mm) from tcp rows (m, wxyz)."""
    M = np.tile(np.eye(4), (len(V), 1, 1))
    M[:, :3, :3] = quat_to_mats(V[:, 3:7]); M[:, :3, 3] = V[:, :3] * 1000.0
    return M


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--grip-s", type=float, default=None, metavar="S")
    ap.add_argument("--exit-s", type=float, default=None, metavar="S")
    ap.add_argument("--until-s", type=float, default=None, metavar="S")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    for name, v in (("--grip-s", a.grip_s), ("--exit-s", a.exit_s), ("--until-s", a.until_s)):
        if v is not None and not 0 <= v < np.inf:
            bad(f"{name} must be a number of seconds >= 0, not {v}")
    t_all, V, G = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    G = None if G is None else G[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    TL, TR = pose_mats(V[:, 0:7]), pose_mats(V[:, 7:14])
    tip = TR[:, :3, 3] + TR[:, :3, :3] @ PEG_TIP_IN_TCP
    out = {"trial": os.path.abspath(a.trial), "attempt": att, "start": {"peg_tip_mm": [r(x) for x in tip[0]]}}
    moved = (np.linalg.norm(TL[:, :3, 3] - TL[0, :3, 3], axis=1) > MOVED_MM) | \
            (np.linalg.norm(TR[:, :3, 3] - TR[0, :3, 3], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("lift", "insert", "latch_depth", "withdraw", "outlet", "fixture_floor", "order", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "neither TCP moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ends = ([(t_fm + a.until_s, "--until-s")] if a.until_s is not None else []) + [(t_dl, "deadline"),
                                                                                  (t[-1], "end of attempt")]
    t_end, why = min(ends, key=lambda e: e[0])
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    w = t <= t_end + EPS
    t, TL, tip = t[w], TL[w], tip[w]
    G = None if G is None else G[w]
    S = t - t_fm
    C = {k: {"ok": None, "t_s": None, "value": None} for k in names}
    # the grip
    if a.grip_s is not None:
        k_g = int(np.searchsorted(S, a.grip_s - EPS))
        grip_how = "--grip-s"
    elif G is not None:
        hit = np.nonzero((S >= 0) & (G <= GRIP_OPEN_M))[0]
        k_g = int(hit[0]) if len(hit) else None
        grip_how = "left gripper opening <= 22 mm"
    else:
        k_g, grip_how = None, "no left_gripper column: give --grip-s"
    if k_g is None or k_g >= len(t):
        out["grip"] = {"t_s": None, "how": grip_how}
        for k in ("lift", "insert", "latch_depth", "withdraw", "outlet", "fixture_floor", "order", "within_deadline"):
            C[k] = {"ok": False, "t_s": None, "value": None, "note": "the left gripper never closed on the handle"}
    else:
        out["grip"] = {"t_s": round(float(S[k_g]), 3), "how": grip_how}
        cs, sn = np.cos(np.radians(FIX_SLOPE_DEG)), np.sin(np.radians(FIX_SLOPE_DEG))
        F0 = np.eye(4); F0[:3, :3] = [[cs, 0, sn], [0, 1, 0], [-sn, 0, cs]]; F0[:3, 3] = FIX_START
        off = np.linalg.inv(TL[k_g]) @ F0
        F = TL @ off                                   # the fixture pose while gripped (rows from the grip on count)
        T, Fg, tipg, Sg = t[k_g:], F[k_g:], tip[k_g:], S[k_g:]
        org = Fg[:, :3, 3]
        spd = speeds(T, org)
        loc = np.einsum("nji,nj->ni", Fg[:, :3, :3], tipg - org)      # the tip in the fixture frame
        depth = MOUTH_Z - loc[:, 2]
        axis_d = np.linalg.norm(loc[:, :2] - SOCKET_XY, axis=1)
        dist0 = np.linalg.norm(org - FIX_START, axis=1)
        hit = np.nonzero((dist0 > LIFT_MM) & (spd > LIFT_SPEED))[0]
        t_lift = T[hit[0]] if len(hit) else None
        C["lift"] = {"ok": t_lift is not None, "t_s": rel(t_lift), "value": r(dist0.max())}
        t_ins = None
        if t_lift is not None:
            good = (axis_d < AXIS_R) & (depth > DEPTH_IN[0]) & (depth < DEPTH_IN[1]) & (spd > INSERT_SPEED) & (T >= t_lift)
            t_ins = held_within(T, np.where(good, 0.0, 1.0), 0.5, INSERT_HOLD)
        m = (T >= t_lift) if t_lift is not None else np.ones(len(T), bool)
        C["insert"] = {"ok": t_ins is not None, "t_s": rel(t_ins),
                       "value": {"closest_axis_mm": r(axis_d[m].min()) if m.any() else None,
                                 "depth_max_mm": r(depth[m].max()) if m.any() else None}}
        t_lat = None
        if t_ins is not None:
            hit = np.nonzero((T >= t_ins) & (depth >= LATCH_DEPTH) & (axis_d < AXIS_R + 3))[0]
            t_lat = T[hit[0]] if len(hit) else None
            C["latch_depth"] = {"ok": t_lat is not None, "t_s": rel(t_lat), "value": r(depth[T >= t_ins].max())}
        else:
            C["latch_depth"] = {"ok": False, "t_s": None, "value": None, "note": "no insertion"}
        t_wd = None
        if t_lat is not None:
            hit = np.nonzero((T >= t_lat) & (depth < WITHDRAW))[0]
            t_wd = T[hit[0]] if len(hit) else None
            C["withdraw"] = {"ok": t_wd is not None, "t_s": rel(t_wd), "value": r(depth[T >= t_lat].min())}
        else:
            C["withdraw"] = {"ok": False, "t_s": None, "value": None, "note": "the latch depth was never reached"}
        k = int(np.argmin(org[:, 2]))
        C["fixture_floor"] = {"ok": bool(org[k, 2] >= FLOOR_Z), "t_s": rel(T[k]), "value": r(org[k, 2])}
        if a.exit_s is not None:
            j = min(int(np.searchsorted(Sg, a.exit_s - EPS)), len(Sg) - 1)
            outlet = Fg[j, :3, :3] @ OUTLET + org[j] - CHUTE_A
            ax_c = (CHUTE_B - CHUTE_A) / np.linalg.norm(CHUTE_B - CHUTE_A)
            hd = np.array([ax_c[0], ax_c[1], 0.0]) / np.linalg.norm(ax_c[:2])
            lat = np.array([-hd[1], hd[0], 0.0]); nrm = np.cross(ax_c, lat)
            along, lateral, height = float(outlet @ ax_c), float(outlet @ lat), float(outlet @ nrm)
            fx = Fg[j, :3, 0]
            heading = float(np.degrees(np.arctan2(fx[0] * hd[1] - fx[1] * hd[0], fx[0] * hd[0] + fx[1] * hd[1])))
            ok = 0 <= along <= 60 and abs(lateral) <= 8 and 0 < height <= 70 and abs(heading) <= 15
            C["outlet"] = {"ok": ok, "t_s": round(float(Sg[j]), 3),
                           "value": {"along": r(along), "lateral": r(lateral), "height": r(height), "heading_deg": r(heading)}}
        seq = [t_lift, t_ins, t_lat, t_wd]
        C["order"] = {"ok": None not in seq and all(x <= y for x, y in zip(seq, seq[1:])), "t_s": rel(t_wd),
                      "value": dict(zip(("lift", "insert", "latch_depth", "withdraw"), [rel(x) for x in seq]))}
        C["within_deadline"] = {"ok": t_wd is not None and t_wd <= t_dl - TAIL_S, "t_s": rel(t_wd),
                                "value": None if t_wd is None else round(float(t_dl - TAIL_S - t_wd), 3)}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    missing = ["--exit-s"] if C["outlet"]["ok"] is None else []
    for v in C.values():
        v["ok"] = None if v["ok"] is None else bool(v["ok"])
    out["checks"] = C
    out["missing"] = missing
    out["record_ok"] = all(v["ok"] is True for v in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
