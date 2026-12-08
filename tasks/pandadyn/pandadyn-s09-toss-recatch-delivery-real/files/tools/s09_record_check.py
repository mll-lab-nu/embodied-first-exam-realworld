#!/usr/bin/env python3
"""S09 toss, recatch and delivery, robot part: what the robot's own record says about the judged attempt.

The toss cup is fixed to the gripper, so its frame follows from the TCP in proprio.csv: cup point = TCP + R (60, 400,
40) mm, cup z axis = -R (0, 0, 1), R the rotation of the TCP quaternion. This tool checks the cup's path against the
task's geometry. The judges decide the ball's states from the video (in the cup, the toss, the catch, in the box) and
give the moments they read there with --toss-s, --catch-s and --until-s.
Positions are in mm in the world frame (origin on the table top, x forward, y left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robot holds between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
                  It also holds the operator's pauses: {"t", "ev": "operator", "kind": "pause"} and the same with "resume".
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times (the --*-s options are seconds after first_motion, read by the judges in the video):
  first_motion    the first row where the cup point is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s (state 5 must be complete by then)
  --toss-s        state 3: the moment the ball leaves the cup floor
  --catch-s       state 4: the moment the ball comes down into the cup
  --until-s       state 5 complete (its 1 s hold over)
  judged_until    --until-s if given, otherwise the deadline or the attempt's last row, whichever is earlier; "why":
                  "state 5 complete (judges)", "deadline" or "end of attempt". Every check looks only at times up to
                  judged_until.
  first_motion, deadline, judged_until and the three judges' moments are given as unix time and, per camera, as the
                  last frame at or before them: "frame" = line number in video/<camera>.jsonl = frame number in
                  video/<camera>.mjpeg (from 0), "video_s" = its time since that camera's first frame;
                  "after_recording_end": true when the recording stopped before that time (the last frame is given).
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none), every one
                  that overlaps the attempt, as {"from_s", "to_s"} (s since first_motion).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until (nothing later counts):
  launch_point      the cup point comes within 25 of the launch point (210, 211, 176). value: closest approach (mm);
                    t_s: the first time within 25 (if never: the closest approach). Also "cup_z_mm": the cup point's
                    height then, and "toss_min_ball_z_mm" = cup_z_mm + 60: the height the ball's centre must rise above
                    in state 3 (the judges measure it in W1).
  toss_level        at --toss-s, after launch_point: the cup's z axis within 20 deg of vertical. value: its tilt (deg).
                    Also "cup_mm": the cup point then, and "rim_top_z_mm": the cup floor's height + 15 there (the ball's
                    bottom must rise above the rim).
  recatch_displaced at --catch-s, after --toss-s: the cup point more than 30 from where it was at --toss-s,
                    horizontally. value: that distance (mm).
  order             launch_point, then --toss-s, then --catch-s, then --until-s. value: their t_s.
  within_deadline   --until-s is given and no later than 30. value: seconds to spare (negative: late).
  no_pause          no pause overlaps first_motion..judged_until. A pause holds the robot while the box keeps sliding, so
                    it changes the task; the SOP voids such a trial. value: the pauses that overlap.
The cup point between rows is interpolated linearly (a gap between rows is the robot holding: time that counts).

Usage:  python3 s09_record_check.py <trial folder> [--toss-s S] [--catch-s S] [--until-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input. Without the
three moments the checks that need them fail with a note: run it once without them to get the frames of first_motion,
the deadline and the launch point, then again with them.
"""
import argparse, csv, json, os, sys
import numpy as np

LAUNCH, LAUNCH_R = np.array([210.0, 211.0, 176.0]), 25.0
MOUNT_MM = np.array([60.0, 400.0, 40.0])     # cup point in the TCP's frame
TOSS_RISE_MM, RIM_MM, LEVEL_DEG, DISPLACED_MM = 60.0, 15.0, 20.0, 30.0
MOVED_MM, DEADLINE_S = 2.0, 30.0
EPS = 1e-6
N_TCP = 7


def rotations(q):
    """(n, 3, 3) rotation matrices of (n, 4) quaternions wxyz (normalised here)."""
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    w, x, y, z = q.T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], 1),
                     np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], 1),
                     np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], 1)], 1)


def cup_frame(V):
    """Cup point (mm) and cup z axis of each tcp_pose row (x, y, z in m, qw, qx, qy, qz)."""
    R = rotations(V[:, 3:7])
    return V[:, :3] * 1000.0 + R @ MOUNT_MM, -R[:, :, 2]


def bad(msg):
    print(f"s09_record_check: {msg}", file=sys.stderr); sys.exit(2)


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
    jg = None                                       # the gripper is not used in this task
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


def r(x, n=1):
    return None if x is None else round(float(x), n)




def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--toss-s", type=float, help="state 3: the ball leaves the cup floor (s after first_motion)")
    ap.add_argument("--catch-s", type=float, help="state 4: the ball comes down into the cup (s after first_motion)")
    ap.add_argument("--until-s", type=float, help="state 5 complete (s after first_motion)")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V, _ = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t = t_all[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    p, up = cup_frame(V[i0:i1])
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "params": {"toss_s": a.toss_s, "catch_s": a.catch_s, "until_s": a.until_s}}
    moved = np.linalg.norm(p - p[0], axis=1) > MOVED_MM
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("launch_point", "toss_level", "recatch_displaced", "order", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the cup never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ab = lambda s: None if s is None else t_fm + s
    if a.until_s is not None:
        t_end, why = ab(a.until_s), "state 5 complete (judges)"
    elif t_dl <= t[-1]:
        t_end, why = t_dl, "deadline"
    else:
        t_end, why = t[-1], "end of attempt"
    times = {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end}
    for k in ("toss_s", "catch_s"):
        if getattr(a, k) is not None:
            times[k] = ab(getattr(a, k))
    vid = video_frames(a.trial, times)
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    for k in ("toss_s", "catch_s"):
        if k in times:
            out[k] = {"after_first_motion_s": getattr(a, k), "video": {c: v[k] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    at = lambda x: np.array([np.interp(x, t, p[:, k]) for k in range(3)])
    up_at = lambda x: (lambda u: u / np.linalg.norm(u))(np.array([np.interp(x, t, up[:, k]) for k in range(3)]))
    w = (t >= t_fm - EPS) & (t <= t_end + EPS)
    T, P = t[w], p[w]
    C = {}
    # launch point
    d = np.linalg.norm(P - LAUNCH, axis=1)
    inL = np.nonzero(d < LAUNCH_R)[0]
    tL = T[inL[0]] if len(inL) else None
    k = int(inL[0]) if len(inL) else int(np.argmin(d))
    C["launch_point"] = {"ok": tL is not None, "t_s": rel(T[k]), "value": r(d.min()), "cup_z_mm": r(P[k, 2]),
                         "toss_min_ball_z_mm": r(P[k, 2] + TOSS_RISE_MM) if tL is not None else None}
    # toss: the cup level when the ball leaves it
    tT, tC = ab(a.toss_s), ab(a.catch_s)
    if tT is None:
        C["toss_level"] = {"ok": False, "t_s": None, "value": None, "note": "give --toss-s (read in the video)"}
    elif not t_fm - EPS <= tT <= t_end + EPS:
        C["toss_level"] = {"ok": False, "t_s": rel(tT), "value": None, "note": "--toss-s outside first_motion..judged_until"}
    else:
        tilt = float(np.degrees(np.arccos(np.clip(up_at(tT)[2], -1.0, 1.0))))
        c = at(tT)
        C["toss_level"] = {"ok": tilt <= LEVEL_DEG and tL is not None and tT > tL, "t_s": rel(tT), "value": r(tilt),
                           "cup_mm": [r(x) for x in c], "rim_top_z_mm": r(c[2] + RIM_MM)}
        if tL is None or tT <= tL:
            C["toss_level"]["note"] = "the toss must come after launch_point"
    # recatch displaced
    if tT is None or tC is None:
        C["recatch_displaced"] = {"ok": False, "t_s": rel(tC), "value": None, "note": "give --toss-s and --catch-s"}
    elif not (tT < tC <= t_end + EPS):
        C["recatch_displaced"] = {"ok": False, "t_s": rel(tC), "value": None,
                                  "note": "--catch-s must be after --toss-s and not after judged_until"}
    else:
        dh = float(np.linalg.norm(at(tC)[:2] - at(tT)[:2]))
        C["recatch_displaced"] = {"ok": dh > DISPLACED_MM, "t_s": rel(tC), "value": r(dh)}
    # order and deadline
    seq = {"launch_point": rel(tL), "toss": a.toss_s, "catch": a.catch_s, "state_5": a.until_s}
    vals = [tL, tT, tC, ab(a.until_s)]
    C["order"] = {"ok": None not in vals and all(x < y for x, y in zip(vals, vals[1:])), "t_s": a.until_s, "value": seq}
    C["within_deadline"] = {"ok": a.until_s is not None and a.until_s <= DEADLINE_S + EPS, "t_s": a.until_s,
                            "value": None if a.until_s is None else round(DEADLINE_S - a.until_s, 3)}
    if a.until_s is None:
        C["within_deadline"]["note"] = "give --until-s (state 5 complete, read in the video)"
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
