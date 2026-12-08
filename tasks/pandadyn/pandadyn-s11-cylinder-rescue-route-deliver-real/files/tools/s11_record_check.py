#!/usr/bin/env python3
"""S11 cylinder rescue, guide route and oriented delivery, robot part: what the robot's own record says about the
judged attempt.

The receiver tray is fixed to the hand, so its pose follows from the TCP: tray centre (the centre of its floor's top
surface) = TCP position + R(q_tcp) . (0.12, -0.12, 0.08) m; the tray's axes are the TCP's turned half a turn about the
TCP's x axis (tray x = TCP x, tray y = -TCP y, tray z = -TCP z). At the start the tray centre is at (100, 0, 90), level.
The tray's outer box in its own frame: x -60..60, y -60..60, z -5 (floor underside) .. 30 (wall tops). This tool cannot
see the cylinder or the pocket: the judges decide every state from the video. It gives them the times (first motion,
deadline, the frames of both), the moment the tray first came down on the start pad, the operator's pauses, and a hint
where the tray may have touched a fixed part. Positions are in mm in the world frame (origin on the table top, x
forward, y to the arm's left, z up), times in seconds.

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

Times:
  first_motion    the first row where the TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s (state 5 must be complete by then)
  judged_until    the earliest of: first_motion + S (--until-s S: the time at which the judges saw state 5 complete on
                  the video), the deadline, the attempt's last row; "why": "--until-s", "deadline" or "end of attempt".
                  Every check looks only at times up to judged_until. Without --until-s the record is judged up to the
                  deadline: run it again with --until-s once the judges have found state 5 on video.
  pad_press       a hint: the first row where the start pad's lid would be pushed down 3 mm or more by the tray's floor
                  (the pad's top centre (100, -40, 70) lies within the floor's 120 x 120 mm and at least 3 mm above its
                  underside). The pad's LED decides; this only helps to find it. Null if never.
  first_motion, deadline, judged_until and pad_press are given as unix time and, per camera, as the last frame at or
                  before them: "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg
                  (from 0), "video_s" = its time since that camera's first frame; "after_recording_end": true when the
                  recording stopped before that time.
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none). "pauses":
                  every one that overlaps the attempt, as {"from_s", "to_s"} (s since first_motion; null if the robot
                  never moved).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until (nothing later counts):
  tray_clearance   a hint only, not a failure by itself: no point of the tray's outer box (sampled every 10 mm or less
                   on its surface) comes more than 2 mm into a fixed part: the riser (x -380..-220, y -130..30,
                   z 0..150), the lane slab and its block (x -180..20, y 0..100, z 0 up to the sloping top, 108 at
                   x = -180 to 100 at x = 20; the slab is 16 thick and under x > -100 there is free space), the channel
                   and its block (x -196..20, y 172..328; floor 10 thick, top 150 at x = -180 to 146 at x = 20, side
                   walls 8 thick to 22 above the floor, entry wall x -196..-180 to z = 180; block under x -196..-80), or
                   the table (z < 0). The moving pocket and the start pad are not checked. value: the deepest
                   intrusion (mm) and the part's name; t_s: when. When it fails, look closely at the video then.
  within_deadline  --until-s is given and is at most 30 s. value: seconds to spare (negative: late); t_s: --until-s.
                   Without --until-s: not ok, with a note (state 5 is found on the video).
  no_pause         no pause overlaps first_motion..judged_until. A pause holds the robot while the cylinder and the
                   pocket keep moving, so it changes the task; the SOP voids such a trial. value: the pauses that
                   overlap (a list of {"from_s", "to_s"}); t_s: the first one's start (null if none).

Usage:  python3 s11_record_check.py <trial folder> [--until-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

MOUNT = np.array([120.0, -120.0, 80.0])          # tray centre in the TCP frame (mm)
TRAY = ((-60.0, 60.0), (-60.0, 60.0), (-5.0, 30.0))   # the tray's outer box in its own frame (mm)
PAD = np.array([100.0, -40.0, 70.0]); PAD_HALF, PAD_PRESS = 60.0, 3.0
INTRUDE = 2.0
MOVED_MM, DEADLINE_S = 2.0, 30.0
N_TCP = 7


def lane_top(x):
    return 100.0 + 8.0 * (20.0 - x) / 200.0


def chan_top(x):
    return 146.0 + 4.0 * (20.0 - x) / 200.0


def depth_in_parts(q):
    """Points q (n x 3, mm, world): the deepest intrusion into each fixed part, {name: (depth mm, index)}. Each part is a
    few boxes; a box's floor and top may follow the slope (functions of x)."""
    x, y, z = q[:, 0], q[:, 1], q[:, 2]
    lt, ct = lane_top(x), chan_top(x)
    parts = {
        "riser": [(-380, -220, -130, 30, 0.0, 150.0)],
        "lane": [(-180, 20, 0, 100, lt - 16, lt), (-180, -100, 0, 100, 0.0, lt - 16)],
        "channel": [(-180, 20, 172, 328, ct - 10, ct),             # floor
                    (-196, 20, 172, 180, ct - 10, ct + 22),        # side walls
                    (-196, 20, 320, 328, ct - 10, ct + 22),
                    (-196, -180, 172, 328, ct - 10, 180.0),        # entry wall
                    (-196, -80, 172, 328, 0.0, ct - 10)],          # support block
        "table": [(-np.inf, np.inf, -np.inf, np.inf, -np.inf, 0.0)],
    }
    out = {}
    for name, boxes in parts.items():
        best = np.full(len(q), -np.inf)
        for x0, x1, y0, y1, z0, z1 in boxes:
            m = np.min(np.stack(np.broadcast_arrays(x - x0, x1 - x, y - y0, y1 - y, z - z0, z1 - z), 1), 1)
            best = np.maximum(best, m)
        k = int(np.argmax(best))
        if best[k] > 0:
            out[name] = (float(best[k]), k)
    return out


def surface_points():
    """Points on the tray's outer box, at most 10 mm apart (tray frame, mm)."""
    (x0, x1), (y0, y1), (z0, z1) = TRAY
    xs, ys, zs = np.linspace(x0, x1, 13), np.linspace(y0, y1, 13), np.linspace(z0, z1, 5)
    pts = []
    for a in xs:
        for b in ys:
            pts += [(a, b, z0), (a, b, z1)]
        for c in zs:
            pts += [(a, y0, c), (a, y1, c)]
    for b in ys:
        for c in zs:
            pts += [(x0, b, c), (x1, b, c)]
    return np.array(pts)


def rotm(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


FLIP = np.diag([1.0, -1.0, -1.0])               # the tray's axes: the TCP's turned half a turn about its x axis


def bad(msg):
    print(f"s11_record_check: {msg}", file=sys.stderr); sys.exit(2)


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


def runs(mask):
    """(first, last) index of each run of consecutive True values."""
    d = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1))


def r(x, n=1):
    return None if x is None else round(float(x), n)



def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, metavar="S",
                    help="seconds after the first motion at which the judges saw state 5 complete")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    if a.until_s is not None and not 0 <= a.until_s < np.inf:
        bad(f"--until-s must be a number of seconds >= 0, not {a.until_s}")
    t_all, V, _ = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    p = V[:, :3] * 1000.0
    R = np.array([rotm(q) for q in V[:, 3:7]])
    Rt = R @ FLIP                                    # the tray's rotation
    c = p + np.einsum("nij,j->ni", R, MOUNT)         # the tray centre
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "tray_centre_at_start_mm": [r(x) for x in c[0]]}
    moved = np.linalg.norm(p - p[0], axis=1) > MOVED_MM
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("tray_clearance", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pad_press=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the TCP never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ends = ([(t_fm + a.until_s, "--until-s")] if a.until_s is not None else []) + [(t_dl, "deadline"),
                                                                                  (t[-1], "end of attempt")]
    t_end, why = min(ends, key=lambda e: e[0])
    # the pad: its top centre in the tray's frame
    qp = np.einsum("nji,nj->ni", Rt, PAD - c)
    pressed = (np.abs(qp[:, 0]) <= PAD_HALF) & (np.abs(qp[:, 1]) <= PAD_HALF) & (qp[:, 2] >= TRAY[2][0] + PAD_PRESS)
    t_pad = t[int(np.argmax(pressed))] if pressed.any() else None
    times = {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end}
    if t_pad is not None:
        times["pad_press"] = t_pad
    vid = video_frames(a.trial, times)
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {k: v["first_motion"] for k, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {k: v["deadline"] for k, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {k: v["judged_until"] for k, v in vid.items()}}
    out["pad_press"] = None if t_pad is None else {"after_first_motion_s": rel(t_pad), "unix": round(float(t_pad), 3),
                                                    "video": {k: v["pad_press"] for k, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    C = {}
    # tray clearance (hint): the rows from first_motion to judged_until
    S = surface_points()
    worst = (-np.inf, None, None)
    for k in range(i_fm, len(t)):
        if t[k] > t_end + 1e-6:
            break
        for name, (d, _) in depth_in_parts(c[k] + S @ Rt[k].T).items():
            if d > worst[0]:
                worst = (d, name, t[k])
    if worst[1] is None:
        C["tray_clearance"] = {"ok": True, "t_s": None, "value": None}
    else:
        C["tray_clearance"] = {"ok": bool(worst[0] <= INTRUDE), "t_s": rel(worst[2]),
                               "value": {"depth_mm": r(worst[0]), "part": worst[1]}}
    if a.until_s is None:
        C["within_deadline"] = {"ok": False, "t_s": None, "value": None,
                                "note": "no --until-s: give the time at which state 5 was complete on the video"}
    else:
        C["within_deadline"] = {"ok": a.until_s <= DEADLINE_S, "t_s": round(a.until_s, 3),
                                "value": round(DEADLINE_S - a.until_s, 3)}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    for v in C.values():
        v["ok"] = bool(v["ok"])
    out["checks"] = C
    out["record_ok"] = all(v["ok"] for v in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
