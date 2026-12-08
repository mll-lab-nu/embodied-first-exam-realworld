#!/usr/bin/env python3
"""S07 conveyor load, brake and unload, robot part: what the robot's own record says about the judged attempt.

The judges decide the states from the video: the part gripped while it rides the belt, the part let go on the running
carriage, the fingers on the handle only, the part in the dock. This tool adds what the record shows better: when the
robot first moved (the 30 s start), how high the TCP was while the fingers held something (the two lifts), that the hand
came to rest while it held the handle (the stop), and the operator's pauses. Positions are in mm in the world frame
(origin on the table top, 480 mm in front of the arm's base; x forward, y to the arm's left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz.
                  A state column named "gripper" (the opening between the fingertips, m) is needed for the grip checks.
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
                  differs by more than 1 mm from its value there
  deadline        first_motion + 30 s (state 5 must be complete by then)
  judged_until    the earliest of: first_motion + S (--until-s S: the time at which the judges saw state 5, the part at
                  rest in the dock, complete on the video), the deadline, the attempt's last row; "why": "--until-s",
                  "deadline" or "end of attempt". Every check looks only at times up to judged_until. Without --until-s
                  the record is judged up to the deadline: run it again with --until-s once the judges have found
                  state 5 on video.
  first_motion, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them:
                  "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0),
                  "video_s" = its time since that camera's first frame; "after_recording_end": true when the recording
                  stopped before that time (the last frame is given).
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none), as
                  {"from_s", "to_s"} (s since first_motion).

Grips: every run of rows with the gripper opening at most 39 mm whose median opening is 30 to 39 mm (the fingers closed
on a 36 mm object, the part or the handle; closing on nothing goes below 30). "grips" lists each one: {"from_s",
"to_s", "opening_mm" (median), "tcp_z_max_mm", "tcp_z_min_mm"}.

Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until (nothing later counts):
  lift_1          a grip during which TCP z reaches 155 or more (state 1: the part lifted off the belt).
                  value: the highest TCP z in that grip; t_s: when z first reached 155.
  handle_hold     a later grip (after the one of lift_1 has ended) in which the TCP stays below 155 and slower than
                  12 mm/s for at least 1 s (state 3: the hand on the handle has come to rest with the stopped carriage).
                  value: that interval's length (s; if none is long enough, the longest one); t_s: its start; also
                  "tcp_y_mm" (the TCP's y at its start).
  lift_2          a grip after the one of handle_hold has ended in which TCP z reaches 155 or more (state 4: the part
                  lifted off the carriage). value: the highest TCP z; t_s: when z first reached 155.
  order           lift_1, handle_hold, lift_2 in this order (the checks above already look for them so).
                  value: their t_s.
  within_deadline with --until-s: lift_2 before first_motion + S, and S <= 30. Without it: lift_2 found, and a note
                  that state 5 is judged on the video. value: seconds to spare (30 - S), or null.
  no_pause        no pause overlaps first_motion..judged_until. A pause holds the robot while the belt and the carriage
                  keep moving, so it changes the task; the SOP voids such a trial. value: the pauses that overlap.
Speed at time t = |p(t) - p(t - 0.05 s)| / 0.05 s, with p linearly interpolated between rows, evaluated every 10 ms and
at every row. A gap between rows (the robot holding between the AI's calls) is time that counts.

Usage:  python3 s07_record_check.py <trial folder> [--until-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

LIFT_Z = 155.0                           # TCP height of a lift (the simulation: the part's centre above 155)
GRIP_MAX, GRIP_MIN = 39.0, 30.0          # opening of fingers closed on the 36 mm part or handle
STILL_SPEED, STILL_S = 12.0, 1.0         # the hand at rest on the stopped carriage's handle
MOVED_MM, GRIP_MOVED_MM, DEADLINE_S, WINDOW_S, GRID_S = 2.0, 1.0, 30.0, 0.05, 0.01
EPS = 1e-6                               # s, for comparing times
N_TCP = 7


def bad(msg):
    print(f"s07_record_check: {msg}", file=sys.stderr); sys.exit(2)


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


def first_long(holds, s):
    """The first (start, length) of `holds` lasting at least s seconds, or None."""
    return next((h for h in holds if h[1] >= s - 1e-6), None)


def r(x, n=1):
    return None if x is None else round(float(x), n)


def grips_of(T, P, G):
    """[(i_first, i_last)] row runs with the opening <= GRIP_MAX and a median opening of GRIP_MIN..GRIP_MAX."""
    return [(i, j) for i, j in runs(G <= GRIP_MAX) if GRIP_MIN <= float(np.median(G[i:j + 1])) <= GRIP_MAX]


def lift_in(T, P, runs_, after):
    """The first grip run starting after `after` (unix s) whose TCP z reaches LIFT_Z: (run, time z first >= LIFT_Z)."""
    for i, j in runs_:
        if T[i] <= after + EPS:
            continue
        up = np.nonzero(P[i:j + 1, 2] >= LIFT_Z)[0]
        if len(up):
            return (i, j), T[i + up[0]]
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None,
                    help="s after first_motion at which the judges saw state 5 complete on the video")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V, Gall = read_rows(a.trial, N_TCP)
    if Gall is None:
        bad("spec.json has no \"gripper\" state column: this task needs the gripper opening (see the task README)")
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, p, grip = t_all[i0:i1], V[i0:i1, :3] * 1000.0, Gall[i0:i1] * 1000.0
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att, "params": {"until_s": a.until_s}}
    moved = (np.linalg.norm(p - p[0], axis=1) > MOVED_MM) | (np.abs(grip - grip[0]) > GRIP_MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("lift_1", "handle_hold", "lift_2", "order", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None, grips=[],
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the robot never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    cands = [(t_dl, "deadline"), (t[-1], "end of attempt")]
    if a.until_s is not None:
        cands.insert(0, (t_fm + a.until_s, "--until-s"))
    t_end, why = min(cands, key=lambda c: c[0])
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    # from here on only times from first_motion up to judged_until
    w = (t >= t_fm - EPS) & (t <= t_end + EPS)
    T, P, G = t[w], p[w], grip[w]
    g, pg, v = dense(T, P, T[0])
    R = grips_of(T, P, G)
    out["grips"] = [{"from_s": rel(T[i]), "to_s": rel(T[j]), "opening_mm": r(np.median(G[i:j + 1])),
                     "tcp_z_max_mm": r(P[i:j + 1, 2].max()), "tcp_z_min_mm": r(P[i:j + 1, 2].min())} for i, j in R]
    C = {}
    run1, tl1 = lift_in(T, P, R, T[0] - 1.0)
    C["lift_1"] = {"ok": run1 is not None, "t_s": rel(tl1),
                   "value": r(P[run1[0]:run1[1] + 1, 2].max()) if run1 else None}
    # handle hold: a later grip, TCP below LIFT_Z and slower than STILL_SPEED for STILL_S
    best, run_h = None, None
    if run1 is not None:
        for i, j in R:
            if T[i] <= T[run1[1]] + EPS:
                continue
            m = (g >= T[i] - EPS) & (g <= T[j] + EPS) & (v < STILL_SPEED) & (pg[:, 2] < LIFT_Z)
            for a_, b_ in runs(m):
                h = (g[a_], g[b_] - g[a_], pg[a_, 1])
                if best is None or (best[1] < STILL_S - 1e-6 and h[1] > best[1]):
                    best, run_h = h, (i, j)
            if best is not None and best[1] >= STILL_S - 1e-6:
                break
    hold_ok = best is not None and best[1] >= STILL_S - 1e-6
    C["handle_hold"] = {"ok": hold_ok, "t_s": rel(best[0]) if best else None, "value": r(best[1], 3) if best else None,
                        "tcp_y_mm": r(best[2]) if best else None}
    if run1 is None:
        C["handle_hold"]["note"] = "lift_1 not found: the stop comes after it"
    run2, tl2 = (lift_in(T, P, R, T[run_h[1]]) if hold_ok else (None, None))
    C["lift_2"] = {"ok": run2 is not None, "t_s": rel(tl2),
                   "value": r(P[run2[0]:run2[1] + 1, 2].max()) if run2 else None}
    if not hold_ok:
        C["lift_2"]["note"] = "handle_hold not found: the second lift comes after it"
    seq = {"lift_1": rel(tl1), "handle_hold": rel(best[0]) if hold_ok else None, "lift_2": rel(tl2)}
    C["order"] = {"ok": None not in seq.values(), "t_s": rel(tl2), "value": seq}
    if a.until_s is not None:
        C["within_deadline"] = {"ok": run2 is not None and a.until_s <= DEADLINE_S and tl2 <= t_fm + a.until_s + EPS,
                                "t_s": a.until_s, "value": round(DEADLINE_S - a.until_s, 3)}
    else:
        C["within_deadline"] = {"ok": run2 is not None, "t_s": None, "value": None,
                                "note": "state 5 is judged on the video: run again with --until-s"}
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
