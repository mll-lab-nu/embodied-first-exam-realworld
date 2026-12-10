#!/usr/bin/env python3
"""D04 shared tray transport and discharge, robot part: what the two arms' own record says about the judged attempt.

The tray rests with its two tabs in the two support forks, so the tray's position follows from the two TCPs. Fork frame
of each arm (the centre of its cradle floor's top surface) = TCP position + R(q_tcp) . (0.120, 0, 0.040) m. Tray point
= the midpoint of the two fork frames + 4 mm in z (the tray floor's top surface, the tabs seated). At the start: left
fork (-75, -20, 96), right fork (215, -20, 94), tray point (70, -20, 99). This tool checks the tray point's path against
the task's geometry. It cannot see the tray or the ball: the judges decide from the video whether the tray stays
seated on both forks, the ball comes back near the tray centre after B and rests there, and the ball is discharged
into the basin and at rest by the deadline. Positions are in mm in the world frame (origin on the table top, x forward,
y left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values: the left arm then the right arm,
                  each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robots hold between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
                  It also holds the operator's pauses: {"t", "ev": "operator", "kind": "pause"} and the same with "resume".
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times:
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s: the discharge (ball in the basin, at rest) is judged from the video by then.
  judged_until    the earliest of: first_motion + S (--until-s S: the time at which the judges saw state 5, the ball at
                  rest in the basin, complete on the video), the deadline, the attempt's last row; "why": "--until-s",
                  "deadline" or "end of attempt". Every check looks only at times up to judged_until: what the robots do
                  after state 5 is complete (or after the deadline) is not judged. Without --until-s the record is
                  judged up to the deadline: run it again with --until-s once the judges have found state 5 on video.
  first_motion, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them:
                  "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0),
                  "video_s" = its time since that camera's first frame; "after_recording_end": true when the recording
                  stopped before that time.
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none). "pauses":
                  every one that overlaps the attempt, as {"from_s", "to_s"} (s since first_motion; null if neither TCP
                  moved).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, up to judged_until (nothing later counts):
  waypoint_A     after first_motion the tray point comes within 25 of A (120, -60, 130). value: closest approach (mm);
                 t_s: first time within 25 (if never: the closest approach).
  waypoint_B     then (after waypoint_A) within 25 of B (20, 80, 130). Same value and t_s.
  exit           then (after waypoint_B) the tray point's horizontal distance to (70, 0) <= 40 (beside the basin).
                 value: closest horizontal approach after B (mm); t_s: first time within 40.
  tray_floor     tray point z >= 45 from the attempt's start to judged_until. value: the minimum z (mm); t_s: when.
  fork_spacing   a sanity flag only (the judges decide from the video whether both tabs stay seated): the distance
                 between the two fork frames stays within 240..350 (290 at the start) from the attempt's start to
                 judged_until, and their heights differ by at most 60 until the exit (as in "exit": the first time in
                 the exit zone after B; up to judged_until if there is none). The tray starts inside the exit zone
                 (its centre 20 from (70, 0)), so only an entry after B counts. From then on the height difference is
                 free: tilting the tray is how the ball is let out (the simulation's reference rolls the tray about x
                 by ~26 deg, its two forks level with each other). value: {"distance_min_mm", "distance_max_mm",
                 "dz_max_mm" (before the exit), "dz_max_after_exit_mm"}; t_s: the first time a limit is broken (null if
                 never).
  order          A, then B, then the exit (the first time in the exit zone after B).
                 value: {"A", "B", "exit_zone"} (their t_s); t_s: the exit.
  within_deadline  the exit (as in "exit") is reached no later than deadline - 1 s: state 5 needs the ball at rest in
                 the basin for at least 1 s after it. State 5 itself is judged on the video. value: seconds to spare
                 relative to deadline - 1 s (negative: late); t_s: the exit.
  no_pause       no pause overlaps first_motion..judged_until. A pause holds the robots in the middle of the task while
                 the ball keeps rolling, so it changes the task; the SOP voids such a trial. value: the pauses that
                 overlap (a list of {"from_s", "to_s"}); t_s: the first one's start (null if none).

Usage:  python3 d04_record_check.py <trial folder> [--until-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

FORK_IN_TCP = np.array([0.120, 0.0, 0.040])     # m, fork frame in the TCP frame
TRAY_ABOVE_FORKS = 4.0                           # mm: tray floor top above the cradle floors (tab bottom 4 below it)
A, B, WAYPOINT_R = np.array([120.0, -60.0, 130.0]), np.array([20.0, 80.0, 130.0]), 25.0
EXIT_XY, EXIT_R = np.array([70.0, 0.0]), 40.0
FLOOR_Z = 45.0
SPACING_MM, DZ_MAX = (240.0, 350.0), 60.0
MOVED_MM, DEADLINE_S, REST_S = 2.0, 30.0, 1.0   # REST_S: state 5 = the ball at rest in the basin for 1 s
EPS = 1e-6                                       # s, for comparing times
N_TCP = 14


def bad(msg):
    print(f"d04_record_check: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n):
    """(t unix s, tcp_pose values rows x n) of every row of proprio.csv."""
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


def fork_frame(pose):
    """Fork frame positions (mm, rows x 3) from one arm's tcp_pose rows (m, wxyz)."""
    return (pose[:, :3] + quat_to_mats(pose[:, 3:7]) @ FORK_IN_TCP) * 1000.0


def first_within(T, d, lim, after=None, strict=True):
    """(time of the first row with d < lim (d <= lim if not strict) at or after `after`, closest d there)."""
    m = np.ones(len(T), bool) if after is None else T >= after
    if not m.any():
        return None, None
    hit = np.nonzero(m & ((d < lim) if strict else (d <= lim)))[0]
    return (T[hit[0]] if len(hit) else None), float(d[m].min())


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, metavar="S",
                    help="seconds after first motion at which the judges saw state 5 complete on the video")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    if a.until_s is not None and not 0 <= a.until_s < np.inf:
        bad(f"--until-s must be a number of seconds >= 0, not {a.until_s}")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    tcp_l, tcp_r = V[:, 0:3] * 1000.0, V[:, 7:10] * 1000.0
    fl, fr = fork_frame(V[:, 0:7]), fork_frame(V[:, 7:14])
    tray = (fl + fr) / 2 + [0.0, 0.0, TRAY_ABOVE_FORKS]
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "start": {"left_fork_mm": [r(x) for x in fl[0]], "right_fork_mm": [r(x) for x in fr[0]],
                     "tray_point_mm": [r(x) for x in tray[0]]}}
    moved = (np.linalg.norm(tcp_l - tcp_l[0], axis=1) > MOVED_MM) | (np.linalg.norm(tcp_r - tcp_r[0], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]   # overlapping the attempt
    names = ("waypoint_A", "waypoint_B", "exit", "tray_floor", "fork_spacing", "order", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "neither TCP moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ends = ([(t_fm + a.until_s, "--until-s")] if a.until_s is not None else []) + [(t_dl, "deadline"),
                                                                                  (t[-1], "end of attempt")]
    t_end, why = min(ends, key=lambda e: e[0])          # on a tie the first: --until-s, then the deadline
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    # from here on only the rows up to judged_until (the attempt's rows from its start, T and P from first_motion)
    w = t <= t_end + EPS
    t, tray, fl, fr = t[w], tray[w], fl[w], fr[w]
    T, P = t[i_fm:], tray[i_fm:]
    C = {}
    dA, dB = np.linalg.norm(P - A, axis=1), np.linalg.norm(P - B, axis=1)
    hE = np.linalg.norm(P[:, :2] - EXIT_XY, axis=1)
    tA, cA = first_within(T, dA, WAYPOINT_R)
    C["waypoint_A"] = {"ok": tA is not None, "t_s": rel(tA if tA is not None else T[np.argmin(dA)]), "value": r(cA)}
    tB = t_exit = None
    if tA is None:
        C["waypoint_B"] = {"ok": False, "t_s": None, "value": r(dB.min()), "note": "waypoint A not reached"}
    else:
        tB, cB = first_within(T, dB, WAYPOINT_R, after=tA)
        m = T >= tA
        C["waypoint_B"] = {"ok": tB is not None, "t_s": rel(tB if tB is not None else T[m][np.argmin(dB[m])]), "value": r(cB)}
    if tB is None:
        C["exit"] = {"ok": False, "t_s": None, "value": r(hE.min()), "note": "waypoint B not reached"}
    else:
        t_exit, cE = first_within(T, hE, EXIT_R, after=tB, strict=False)
        m = T >= tB
        C["exit"] = {"ok": t_exit is not None, "t_s": rel(t_exit if t_exit is not None else T[m][np.argmin(hE[m])]),
                     "value": r(cE)}
    # tray floor: the attempt up to judged_until
    k = int(np.argmin(tray[:, 2]))
    C["tray_floor"] = {"ok": bool(tray[k, 2] >= FLOOR_Z), "t_s": rel(t[k]), "value": r(tray[k, 2])}
    # fork spacing (sanity flag): distance the attempt up to judged_until, height difference until the exit. The tray
    # starts inside the exit zone, so the zone counts only once it is entered after B (t_exit)
    t_zone = t_exit
    dist, dz = np.linalg.norm(fl - fr, axis=1), np.abs(fl[:, 2] - fr[:, 2])
    transport = t <= (t_zone if t_zone is not None else t[-1])
    broken = (dist < SPACING_MM[0]) | (dist > SPACING_MM[1]) | (transport & (dz > DZ_MAX))
    after = dz[~transport]
    C["fork_spacing"] = {"ok": not broken.any(), "t_s": rel(t[int(np.argmax(broken))]) if broken.any() else None,
                         "value": {"distance_min_mm": r(dist.min()), "distance_max_mm": r(dist.max()),
                                   "dz_max_mm": r(dz[transport].max()),
                                   "dz_max_after_exit_mm": r(after.max()) if len(after) else None}}
    # order and deadline
    seq = {"A": rel(tA), "B": rel(tB), "exit_zone": rel(t_zone)}
    C["order"] = {"ok": None not in (tA, tB, t_zone) and tA < tB < t_zone, "t_s": rel(t_zone), "value": seq}
    t_need = t_dl - REST_S                               # state 5 needs the ball at rest for 1 s after the exit
    C["within_deadline"] = {"ok": t_exit is not None and t_exit <= t_need, "t_s": rel(t_exit),
                            "value": None if t_exit is None else round(float(t_need - t_exit), 3)}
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
