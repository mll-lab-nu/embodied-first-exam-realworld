#!/usr/bin/env python3
"""S10 swinging load transit and dock, robot part: what the robot's own record says about the judged attempt.

The bar centre is the TCP (the fingers grip the bar at its centre), so the TCP path in proprio.csv is the bar-centre
path. This tool checks it against the task's geometry. The judges still decide the visual states from the video: the
fingers on the bar's centre, no contact with the obstacle, the pendulum settled, the ball resting on the dock floor.
Positions are in mm in the world frame (origin on the table top, x forward, y left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json state.names. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robot holds between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the deadline's frame.

Times:
  first_motion    the first row where the TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 25 s (the attempt must be finished by then). Both are given as unix time and, per camera,
                  as the last frame at or before them: "frame" = line number in video/<camera>.jsonl = frame number in
                  video/<camera>.mjpeg (from 0), "video_s" = its time since that camera's first frame;
                  "after_recording_end": true when the recording stopped before that time (the last frame is given).

Checks, each {"ok", "t_s" (s since first_motion), "value"}:
  waypoint_A       after first_motion the TCP comes within 35 of A (-50, 40, 380). value: closest approach (mm);
                   t_s: first time within 35 (if never: the closest approach).
  braked_at_B      after waypoint_A, an interval of at least 0.2 s with the TCP within 35 of B (0, 150, 370) and its
                   speed below 25 mm/s. value: that interval's length (s; if none is long enough, the longest one);
                   t_s: its start. Also "closest_mm": closest approach to B after A.
  bar_floor        TCP z >= 160 from first_motion on. value: the minimum z (mm); t_s: when.
  slow_dock_entry  whenever the ball is in the dock zone (TCP |x - 70| < 57 + ball/2 and |y - 190| < 55 + ball/2,
                   = 79 and 77, and TCP z < 70 + 12 + length + ball/2 = 254: the ball's bottom below the dock rim), the
                   speed is at most 50 mm/s, to the end of the attempt. value: the worst speed in the zone (mm/s; null
                   if the zone was never entered); t_s: when.
  dock_position    the TCP's last position: horizontal distance to the dock centre (70, 190) <= 35, and z within +-6 of
                   the resting height 15 + ball/2 + length + 12 = 199 (the ball on the dock floor; the judges decide from
                   the video whether it rests there). value: {"horizontal_mm", "dz_mm"}; t_s: the last row.
  order            A, then braked_at_B, then the first time in the dock zone (after first_motion).
                   value: {"A", "braked_at_B", "dock_zone"} (their t_s); t_s: the dock-zone entry.
  within_deadline  the first row where dock_position holds (horizontal <= 35, z within +-6) is no later than the
                   deadline. value: seconds to spare (negative: late); t_s: that row.
Speed at time t = |p(t) - p(t - 0.05 s)| / 0.05 s, with p linearly interpolated between rows, evaluated every 10 ms and
at every row. A gap between rows (the robot holding between the AI's calls) is time that counts, with any motion
spread evenly over it. --length-mm (hinge axis to ball centre) and --ball-mm (ball diameter) are the carrier as built.

Usage:  python3 s10_record_check.py <trial folder> [--length-mm 150] [--ball-mm 44]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

A, B, WAYPOINT_R = np.array([-50.0, 40.0, 380.0]), np.array([0.0, 150.0, 370.0]), 35.0
BRAKE_SPEED, BRAKE_HOLD_S = 25.0, 0.2
FLOOR_Z = 160.0
DOCK_XY, DOCK_HALF, DOCK_RIM_Z, DOCK_FLOOR_Z = np.array([70.0, 190.0]), (57.0, 55.0), 70.0, 15.0  # outer half-sizes
HINGE_MM = 12.0                          # hinge axis below the bar centre
DOCK_SPEED, DOCK_R, DOCK_DZ = 50.0, 35.0, 6.0
MOVED_MM, DEADLINE_S, WINDOW_S, GRID_S = 2.0, 25.0, 0.05, 0.01
N_TCP = 7


def bad(msg):
    print(f"s10_record_check: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n):
    """(t unix s, tcp_pose values rows x n) of every row of proprio.csv."""
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, groups = spec["state"]["names"], spec["state"]["groups"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the state layout from spec.json: {e!r}")
    g = groups.get("tcp_pose") if isinstance(groups, dict) else None
    if not isinstance(g, list) or len(g) < 2 or not all(isinstance(x, int) for x in g[:2]) or g[1] != n \
            or not 0 <= g[0] <= len(names) - n:
        bad(f"spec.json has no {n}-value proprio group `tcp_pose`: this task needs it (see the task README)")
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except OSError as e:
        bad(f"cannot read proprio.csv: {e!r}")
    c0 = 2 + g[0]
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][c0:c0 + n] != names[g[0]:g[0] + n]:
        bad("proprio.csv's header does not match spec.json (expected t, step, then state.names)")
    body = rows[1:]
    if body and len(body[-1]) != len(rows[0]):
        body = body[:-1]                             # a last line cut short (the service was killed while writing)
    short = [i for i, row in enumerate(body) if len(row) != len(rows[0])]
    if short:
        bad(f"proprio.csv row {short[0] + 2} has {len(body[short[0]])} values, the header {len(rows[0])}")
    if not body:
        bad("proprio.csv has no rows")
    try:
        X = np.array([[float(r[0])] + [float(v) for v in r[c0:c0 + n]] for r in body], float).reshape(-1, n + 1)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if not np.all(np.isfinite(X)):
        bad("proprio.csv has NaN or inf values")
    if np.any(np.diff(X[:, 0]) < 0):
        bad(f"proprio.csv's times go backwards at row {int(np.argmax(np.diff(X[:, 0]) < 0)) + 2}")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)    # equal times: keep the later row
    return X[keep, 0], X[keep, 1:]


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


def dense(t, p, t0):
    """Times every GRID_S s from t0 to the last row plus every row time, the interpolated position there and the speed
    over the last WINDOW_S (rows joined by straight lines: a gap between rows is time that counts)."""
    g = np.union1d(np.arange(t0, t[-1], GRID_S), t[t >= t0])
    at = lambda x: np.stack([np.interp(x, t, p[:, k]) for k in range(p.shape[1])], 1)
    pg = at(g)
    return g, pg, np.linalg.norm(pg - at(g - WINDOW_S), axis=1) / WINDOW_S


def runs(mask):
    """(first, last) index of each run of consecutive True values."""
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1))


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--length-mm", type=float, default=150.0, help="hinge axis to ball centre (default 150)")
    ap.add_argument("--ball-mm", type=float, default=44.0, help="ball diameter (default 44)")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, p = t_all[i0:i1], V[i0:i1, :3] * 1000.0
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    rb = a.ball_mm / 2
    zone_half = (DOCK_HALF[0] + rb, DOCK_HALF[1] + rb)
    zone_z, rest_z = DOCK_RIM_Z + HINGE_MM + a.length_mm + rb, DOCK_FLOOR_Z + rb + a.length_mm + HINGE_MM
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "params": {"length_mm": a.length_mm, "ball_mm": a.ball_mm, "dock_zone_z_below_mm": r(zone_z),
                      "rest_z_mm": r(rest_z)}}
    moved = np.linalg.norm(p - p[0], axis=1) > MOVED_MM
    names = ("waypoint_A", "braked_at_B", "bar_floor", "slow_dock_entry", "dock_position", "order", "within_deadline")
    if not moved.any():
        out.update(first_motion=None, deadline=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the TCP never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    T, P = t[i_fm:], p[i_fm:]
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    C = {}
    # waypoint A
    dA = np.linalg.norm(P - A, axis=1); inA = np.nonzero(dA < WAYPOINT_R)[0]
    tA = T[inA[0]] if len(inA) else None
    C["waypoint_A"] = {"ok": tA is not None, "t_s": rel(tA if tA is not None else T[np.argmin(dA)]), "value": r(dA.min())}
    # braked at B (on the dense time grid)
    g, pg, v = dense(t, p, t_fm)
    tB = None
    if tA is None:
        C["braked_at_B"] = {"ok": False, "t_s": None, "value": None, "note": "waypoint A not reached"}
    else:
        m = (g >= tA) & (np.linalg.norm(pg - B, axis=1) < WAYPOINT_R) & (v < BRAKE_SPEED)
        holds = [(g[i], g[j] - g[i]) for i, j in runs(m)]
        long_ = [h for h in holds if h[1] >= BRAKE_HOLD_S - 1e-6]
        best = long_[0] if long_ else (max(holds, key=lambda h: h[1]) if holds else (None, None))
        tB = best[0] if long_ else None
        C["braked_at_B"] = {"ok": bool(long_), "t_s": rel(best[0]), "value": r(best[1], 3),
                            "closest_mm": r(np.linalg.norm(P[T >= tA] - B, axis=1).min())}
    # bar floor
    k = int(np.argmin(P[:, 2]))
    C["bar_floor"] = {"ok": bool(P[k, 2] >= FLOOR_Z), "t_s": rel(T[k]), "value": r(P[k, 2])}
    # slow dock entry
    zone = (np.abs(pg[:, 0] - DOCK_XY[0]) < zone_half[0]) & (np.abs(pg[:, 1] - DOCK_XY[1]) < zone_half[1]) & (pg[:, 2] < zone_z)
    t_zone = g[int(np.argmax(zone))] if zone.any() else None
    if zone.any():
        k = int(np.argmax(np.where(zone, v, -1.0)))
        C["slow_dock_entry"] = {"ok": bool(v[k] <= DOCK_SPEED), "t_s": rel(g[k]), "value": r(v[k]),
                                "entered_s": rel(t_zone)}
    else:
        C["slow_dock_entry"] = {"ok": True, "t_s": None, "value": None, "note": "the dock zone was never entered"}
    # dock position (the last row) and when it first held
    h, dz = np.linalg.norm(P[:, :2] - DOCK_XY, axis=1), P[:, 2] - rest_z
    C["dock_position"] = {"ok": bool(h[-1] <= DOCK_R and abs(dz[-1]) <= DOCK_DZ), "t_s": rel(T[-1]),
                          "value": {"horizontal_mm": r(h[-1]), "dz_mm": r(dz[-1])}}
    at_dock = np.nonzero((h <= DOCK_R) & (np.abs(dz) <= DOCK_DZ))[0]
    t_dock = T[at_dock[0]] if len(at_dock) else None
    # order and deadline
    seq = {"A": rel(tA), "braked_at_B": rel(tB), "dock_zone": rel(t_zone)}
    C["order"] = {"ok": None not in (tA, tB, t_zone) and tA < tB < t_zone, "t_s": rel(t_zone), "value": seq}
    C["within_deadline"] = {"ok": t_dock is not None and t_dock <= t_dl, "t_s": rel(t_dock),
                            "value": None if t_dock is None else round(float(t_dl - t_dock), 3)}
    for c in C.values():
        c["ok"] = bool(c["ok"])
    out["checks"] = C
    out["record_ok"] = all(c["ok"] for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
