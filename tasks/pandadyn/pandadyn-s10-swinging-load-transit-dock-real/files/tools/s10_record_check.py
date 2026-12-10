#!/usr/bin/env python3
"""S10 swinging load transit and dock, robot part: what the robot's own record says about the judged attempt.

The bar centre is the TCP (the AI closes the fingers with the TCP at the bar's centre: grip_height), so the TCP path in
proprio.csv is the bar-centre path. This tool checks it against the task's geometry. The judges still decide the visual
states from the video: the fingers on the bar's centre, no contact with the obstacle, the pendulum settled.
Positions are in mm in the world frame (origin on the table top, x forward, y left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz.
                  A state column named "gripper" (the gripper opening, m) is used for first_motion and grip_height if
                  there is one.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robot holds between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
                  It also holds the operator's pauses: {"t", "ev": "operator", "kind": "pause"} and the same with "resume".
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times:
  first_motion    the first row where the TCP is more than 2 mm from the attempt's first row, or the gripper opening
                  differs by more than 1 mm from its value there (the TCP alone without a "gripper" column)
  deadline        first_motion + 30 s (state 5 must be complete by then)
  t_success       state 5 complete, as far as the record shows: after the end of braked_at_B's 0.2 s hold, the first
                  interval of at least 0.5 s with the TCP's horizontal distance to the dock centre (70, 190) <= 35 and
                  |dz| <= 3, dz = TCP z - the resting height 15 + ball/2 + length + 12 = 199 (the ball on the dock floor;
                  the simulation requires the ball's height within +-3). t_success = that interval's start + 0.5 s. It is
                  looked for to the end of the attempt, so it can be after the deadline (late). There is none without
                  braked_at_B (state 5 comes after state 3).
                  The judges decide from the video whether the ball rests on the floor and the pendulum is settled.
  judged_until    t_success if there is one, otherwise the deadline or the attempt's last row, whichever is earlier;
                  "why": "state 5 complete", "deadline" or "end of attempt". Every check looks only at times up to
                  judged_until: what the robot does after state 5 is complete (e.g. opening the gripper and lifting the
                  hand) or after the deadline is not judged.
  first_motion, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them:
                  "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0),
                  "video_s" = its time since that camera's first frame; "after_recording_end": true when the recording
                  stopped before that time (the last frame is given).
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none). "pauses":
                  every one that overlaps the attempt, as {"from_s", "to_s"} (s since first_motion; null if the robot
                  never moved).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until (nothing later counts):
  grip_height      the fingers close on the bar with the TCP at the bar's centre, so that the TCP stands for it: at the
                   first row where the gripper opening is at most 31.5 (the 30 mm bar + 1.5), TCP z is within 2 of 360
                   (the bar's centre, resting on the ledges). value: TCP z - 360 (mm); t_s: that row; also "opening_mm".
                   Fails if the opening never gets that small. Without a "gripper" column: ok, value null, and a note
                   (the judges check the grip height on video).
  waypoint_A       the TCP comes within 35 of A (-50, 40, 380). value: closest approach (mm);
                   t_s: first time within 35 (if never: the closest approach).
  braked_at_B      after waypoint_A, an interval of at least 0.2 s with the TCP within 35 of B (0, 150, 370) and its
                   speed below 25 mm/s. value: that interval's length (s; if none is long enough, the longest one);
                   t_s: its start. Also "closest_mm": closest approach to B after A.
  bar_floor        TCP z >= 160. value: the minimum z (mm); t_s: when.
  slow_dock_entry  whenever the ball is in the dock zone (TCP |x - 70| < 57 + ball/2 and |y - 190| < 55 + ball/2,
                   = 79 and 77, and TCP z < 70 + 12 + length + ball/2 = 254: the ball's bottom below the dock rim), the
                   speed is at most 50 mm/s. value: the worst speed in the zone (mm/s; null if the zone was never
                   entered); t_s: when. Also "entered_s": the first time in the zone.
  dock_position    the 0.5 s hold of t_success exists (the simulation's dock hold). value: {"horizontal_mm", "dz_mm"} at its start; t_s: its start;
                   "hold_s": how long the TCP stayed within 35 and +-3 (s; the whole interval, which may go on after
                   judged_until: shown, not judged). Without the hold: value and t_s where max(horizontal / 35,
                   |dz| / 3) is smallest after braked_at_B's 0.2 s hold (after first_motion without braked_at_B),
                   "hold_s" the longest interval within 35 and +-3 there, and a "note".
  order            A, then braked_at_B, then the first time in the dock zone.
                   value: {"A", "braked_at_B", "dock_zone"} (their t_s); t_s: the dock-zone entry.
  within_deadline  t_success exists and is no later than the deadline. value: seconds to spare (negative: late);
                   t_s: t_success.
  no_pause         no pause overlaps first_motion..judged_until. A pause holds the robot while the pendulum keeps
                   moving, so it changes the task; the SOP voids such a trial. value: the pauses that overlap (a list of
                   {"from_s", "to_s"}); t_s: the first one's start (null if none).
Speed at time t = |p(t) - p(t - 0.05 s)| / 0.05 s, with p linearly interpolated between rows, evaluated every 10 ms and
at every row. A gap between rows (the robot holding between the AI's calls) is time that counts, with any motion
spread evenly over it. braked_at_B, slow_dock_entry and the dock hold use these times, the other checks the rows.
--length-mm (hinge axis to ball centre) and --ball-mm (ball diameter) are the carrier as built.

Usage:  python3 s10_record_check.py <trial folder> [--length-mm 150] [--ball-mm 44]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

A, B, WAYPOINT_R = np.array([-50.0, 40.0, 380.0]), np.array([0.0, 150.0, 370.0]), 35.0
BRAKE_SPEED, BRAKE_HOLD_S = 25.0, 0.2
FLOOR_Z = 160.0
BAR_Z, BAR_W, GRIP_SHUT_MM, GRIP_DZ = 360.0, 30.0, 1.5, 2.0   # bar centre on the ledges, bar width, closed margin, tol
DOCK_XY, DOCK_HALF, DOCK_RIM_Z, DOCK_FLOOR_Z = np.array([70.0, 190.0]), (57.0, 55.0), 70.0, 15.0  # outer half-sizes
HINGE_MM = 12.0                          # hinge axis below the bar centre
DOCK_SPEED, DOCK_R, DOCK_DZ, DOCK_HOLD_S = 50.0, 35.0, 3.0, 0.5
MOVED_MM, GRIP_MOVED_MM, DEADLINE_S, WINDOW_S, GRID_S = 2.0, 1.0, 30.0, 0.05, 0.01
EPS = 1e-6                               # s, for comparing times
N_TCP = 7


def bad(msg):
    print(f"s10_record_check: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n):
    """(t unix s, tcp_pose values rows x n, the "gripper" column or None) of every row of proprio.csv."""
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, groups = spec["proprio_layout"], spec["proprio_groups"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the proprio layout from spec.json: {e!r}")
    g = groups.get("tcp_pose") if isinstance(groups, dict) else None
    if not isinstance(g, list) or len(g) < 2 or not all(isinstance(x, int) for x in g[:2]) or g[1] != n \
            or not 0 <= g[0] <= len(names) - n:
        bad(f"spec.json has no {n}-value proprio group `tcp_pose`: this task needs it (see the task README)")
    jg = names.index("gripper") if "gripper" in names else None
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except (OSError, csv.Error) as e:
        bad(f"cannot read proprio.csv: {e!r}")
    c0 = 2 + g[0]
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][c0:c0 + n] != names[g[0]:g[0] + n] \
            or (jg is not None and rows[0][2 + jg:3 + jg] != ["gripper"]):
        bad("proprio.csv's header does not match spec.json (expected t, step, then proprio_layout)")
    cols = list(range(c0, c0 + n)) + ([2 + jg] if jg is not None else [])
    body = rows[1:]
    if body and len(body[-1]) != len(rows[0]):
        body = body[:-1]                             # a last line cut short (the service was killed while writing)
    short = [i for i, row in enumerate(body) if len(row) != len(rows[0])]
    if short:
        bad(f"proprio.csv row {short[0] + 2} has {len(body[short[0]])} values, the header {len(rows[0])}")
    if not body:
        bad("proprio.csv has no rows")
    try:
        X = np.array([[float(r[0])] + [float(r[c]) for c in cols] for r in body], float).reshape(-1, len(cols) + 1)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if not np.all(np.isfinite(X)):
        bad("proprio.csv has NaN or inf values")
    if np.any(np.diff(X[:, 0]) < 0):
        bad(f"proprio.csv's times go backwards at row {int(np.argmax(np.diff(X[:, 0]) < 0)) + 2}")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)    # equal times: keep the later row
    return X[keep, 0], X[keep, 1:n + 1], (X[keep, n + 1] if jg is not None else None)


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


def a_and_b(T, P, g, pg, v):
    """The first row time within WAYPOINT_R of A (None if never) and the slow intervals at B after it on the dense
    grid, [(start, length)]."""
    inA = np.nonzero(np.linalg.norm(P - A, axis=1) < WAYPOINT_R)[0]
    if not len(inA):
        return None, []
    tA = T[inA[0]]
    m = (g >= tA) & (np.linalg.norm(pg - B, axis=1) < WAYPOINT_R) & (v < BRAKE_SPEED)
    return tA, [(g[i], g[j] - g[i]) for i, j in runs(m)]


def first_long(holds, s):
    """The first (start, length) of `holds` lasting at least s seconds, or None."""
    return next((h for h in holds if h[1] >= s - 1e-6), None)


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
    t_all, V, G = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, p = t_all[i0:i1], V[i0:i1, :3] * 1000.0
    grip = None if G is None else G[i0:i1] * 1000.0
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
    if grip is not None:
        moved |= np.abs(grip - grip[0]) > GRIP_MOVED_MM
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]   # overlapping the attempt
    names = ("grip_height", "waypoint_A", "braked_at_B", "bar_floor", "slow_dock_entry", "dock_position", "order",
             "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the TCP never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    T, P = t[i_fm:], p[i_fm:]
    g, pg, v = dense(t, p, t_fm)
    # state 5 complete as far as the record shows, looked for to the end of the attempt (so also when late)
    hg, dzg = np.linalg.norm(pg[:, :2] - DOCK_XY, axis=1), pg[:, 2] - rest_z
    near = (hg <= DOCK_R) & (np.abs(dzg) <= DOCK_DZ)
    braked = first_long(a_and_b(T, P, g, pg, v)[1], BRAKE_HOLD_S)
    hold = None
    if braked is not None:                       # state 5 comes after state 3: after braked_at_B's 0.2 s hold
        m = near & (g >= braked[0] + BRAKE_HOLD_S - EPS)
        hold = first_long([(g[i], g[j] - g[i]) for i, j in runs(m)], DOCK_HOLD_S)
    t_ok = None if hold is None else hold[0] + DOCK_HOLD_S
    if t_ok is not None:
        t_end, why = t_ok, "state 5 complete"
    elif t_dl <= t[-1]:
        t_end, why = t_dl, "deadline"
    else:
        t_end, why = t[-1], "end of attempt"
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    # from here on only times up to judged_until
    wr, wg = T <= t_end + EPS, g <= t_end + EPS
    T, P = T[wr], P[wr]
    g, pg, v, hg, dzg, near = g[wg], pg[wg], v[wg], hg[wg], dzg[wg], near[wg]
    C = {}
    # grip height: the TCP's height when the fingers first close on the bar
    if grip is None:
        C["grip_height"] = {"ok": True, "t_s": None, "value": None,
                            "note": "no \"gripper\" column: the judges check the grip height on video"}
    else:
        Gw = grip[i_fm:][wr]
        shut = np.nonzero(Gw <= BAR_W + GRIP_SHUT_MM)[0]
        if len(shut):
            k = int(shut[0])
            dz = P[k, 2] - BAR_Z
            C["grip_height"] = {"ok": bool(abs(dz) <= GRIP_DZ), "t_s": rel(T[k]), "value": r(dz), "opening_mm": r(Gw[k])}
        else:
            C["grip_height"] = {"ok": False, "t_s": None, "value": None,
                                "note": f"the gripper opening never got to {BAR_W + GRIP_SHUT_MM:g} mm or less"}
    # waypoint A
    dA = np.linalg.norm(P - A, axis=1)
    tA, holds = a_and_b(T, P, g, pg, v)
    C["waypoint_A"] = {"ok": tA is not None, "t_s": rel(tA if tA is not None else T[np.argmin(dA)]), "value": r(dA.min())}
    # braked at B (on the dense time grid)
    tB = None
    if tA is None:
        C["braked_at_B"] = {"ok": False, "t_s": None, "value": None, "note": "waypoint A not reached"}
    else:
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
    # dock position: the 0.5 s hold of state 5 (t_success), else the closest the TCP came to it
    if hold is not None:
        k = int(np.searchsorted(g, hold[0]))
        C["dock_position"] = {"ok": True, "t_s": rel(hold[0]), "value": {"horizontal_mm": r(hg[k]), "dz_mm": r(dzg[k])},
                              "hold_s": r(hold[1], 3)}
    else:
        m = g >= (t_fm if tB is None else tB + BRAKE_HOLD_S) - EPS
        note = f"no {DOCK_HOLD_S:g} s hold within 35 mm and ±3 mm" if tB is not None else \
            "braked_at_B not found: state 5 must come after it"
        if m.any():
            k = int(np.argmin(np.where(m, np.maximum(hg / DOCK_R, np.abs(dzg) / DOCK_DZ), np.inf)))
            C["dock_position"] = {"ok": False, "t_s": rel(g[k]), "value": {"horizontal_mm": r(hg[k]), "dz_mm": r(dzg[k])},
                                  "hold_s": r(max([g[j] - g[i] for i, j in runs(near & m)], default=0.0), 3), "note": note}
        else:
            C["dock_position"] = {"ok": False, "t_s": None, "value": None, "hold_s": None, "note": note}
    # order and deadline
    seq = {"A": rel(tA), "braked_at_B": rel(tB), "dock_zone": rel(t_zone)}
    C["order"] = {"ok": None not in (tA, tB, t_zone) and tA < tB < t_zone, "t_s": rel(t_zone), "value": seq}
    C["within_deadline"] = {"ok": t_ok is not None and t_ok <= t_dl, "t_s": rel(t_ok),
                            "value": None if t_ok is None else round(float(t_dl - t_ok), 3)}
    # operator pauses within the judged time
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    for c in C.values():
        c["ok"] = bool(c["ok"])
    out["checks"] = C
    out["record_ok"] = all(c["ok"] for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
