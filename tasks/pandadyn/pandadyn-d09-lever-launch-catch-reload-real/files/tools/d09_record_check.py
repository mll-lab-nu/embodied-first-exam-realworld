#!/usr/bin/env python3
"""D09 lever launch, catch and reload, robot part: what the two arms' own record says about the judged attempt.

The cup and the mallet are fixed to the grippers, so their positions follow from the two TCPs (tcp_pose):
  cup point     = the centre of the cup's inside floor = right TCP + R(q_tcp) . (0.120, 0, 0.040) m
  mallet centre = left TCP + R(q_tcp) . (0.120, -0.130, 0.075) m
At the start: cup point (140, 160, 160), mallet centre (160, -170, 220). This tool cannot see the ball, the lever or the
box: the judges decide from the video when each load, launch and catch happens and whether the ball rests in the moving
box. It gives them what the video cannot: when the cup has left the clear zone after each load (its point more than
160 mm from the clear point (0, 0, 180), above the basket), the robots' first motion and the deadline, and the
operator's pauses. Positions in mm in the world frame (origin on the table top under the basket, x towards the right
arm, y to the left arm's left, z up), times in seconds after the robots' first motion.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values: the left arm (yam-0) then the
                  right arm (yam-1), each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout.
  events.jsonl    optional. Picks the judged attempt, the LAST one (after the last "Reset done" of an AI reset), and
                  holds the operator's pauses.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}; used to give the times as frames.

Times:
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s: state 6 (the ball held in the moving box for 1 s) must be complete by then.
  judged_until    the earliest of first_motion + S (--until-s S: when the judges saw state 6 complete), the deadline
                  and the attempt's last row. Nothing later is judged.
  Each is also given per camera as the last frame at or before it ("frame" = line in video/<camera>.jsonl = frame in
  video/<camera>.mjpeg, from 0).

Checks, each {"ok", "t_s", "value"}, up to judged_until:
  clear_1        with --load-s S1 (the time the judges saw the first load complete: the ball at rest in the basket for
                 0.5 s): the cup point is more than 160 mm from (0, 0, 180) at some time at or after S1. t_s: the first
                 such time; value: the largest distance after S1 (mm). Without --load-s: not checked (ok null).
  clear_2        the same after S2 (the second load), with --load-s S1 S2.
  no_pause       no operator pause overlaps first_motion..judged_until (a pause holds the arms while the ball and the
                 box keep moving: the SOP voids such a trial). value: the pauses that overlap.
Also printed: "cup_clear_intervals", every interval in which the cup point is outside the clear zone, and the lowest
cup point and mallet centre (z, mm) as a hint for contact with the table.

Usage:  python3 d09_record_check.py <trial folder> [--until-s S] [--load-s S1 [S2]]
Prints JSON. Exit code 0 when every check made passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

CUP_IN_TCP = np.array([0.120, 0.0, 0.040])          # m, the cup's floor centre in the TCP frame
MALLET_IN_TCP = np.array([0.120, -0.130, 0.075])    # m, the mallet's centre in the TCP frame
CLEAR_PT, CLEAR_R = np.array([0.0, 0.0, 180.0]), 160.0
MOVED_MM, DEADLINE_S = 2.0, 30.0
EPS = 1e-6
N_TCP = 14


def bad(msg):
    print(f"d09_record_check: {msg}", file=sys.stderr); sys.exit(2)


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


def tool_point(pose, offset):
    return (pose[:, :3] + quat_to_mats(pose[:, 3:7]) @ offset) * 1000.0


def r(x, n=1):
    return None if x is None else round(float(x), n)


def intervals(T, m):
    out, start = [], None
    for ti, mi in zip(T, m):
        if mi and start is None:
            start = ti
        elif not mi and start is not None:
            out.append((start, ti)); start = None
    if start is not None:
        out.append((start, T[-1]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, metavar="S",
                    help="seconds after first motion at which the judges saw state 6 complete on the video")
    ap.add_argument("--load-s", type=float, nargs="+", default=[], metavar="S",
                    help="seconds after first motion at which the judges saw the first (and second) load complete")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    if len(a.load_s) > 2 or any(not 0 <= x < np.inf for x in a.load_s):
        bad("--load-s takes one or two times in seconds >= 0")
    if a.until_s is not None and not 0 <= a.until_s < np.inf:
        bad(f"--until-s must be a number of seconds >= 0, not {a.until_s}")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    tcp_l, tcp_r = V[:, 0:3] * 1000.0, V[:, 7:10] * 1000.0
    cup, mal = tool_point(V[:, 7:14], CUP_IN_TCP), tool_point(V[:, 0:7], MALLET_IN_TCP)
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "start": {"cup_point_mm": [r(x) for x in cup[0]], "mallet_centre_mm": [r(x) for x in mal[0]]}}
    moved = (np.linalg.norm(tcp_l - tcp_l[0], axis=1) > MOVED_MM) | (np.linalg.norm(tcp_r - tcp_r[0], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    if not moved.any():
        out.update(first_motion=None, record_ok=False, note="neither TCP moved")
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ends = ([(t_fm + a.until_s, "--until-s")] if a.until_s is not None else []) + [(t_dl, "deadline"), (t[-1], "end of attempt")]
    t_end, why = min(ends, key=lambda e: e[0])
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    w = t <= t_end + EPS
    T, CUP, MAL = t[w], cup[w], mal[w]
    dist = np.linalg.norm(CUP - CLEAR_PT, axis=1)
    clear = dist > CLEAR_R
    out["cup_clear_intervals"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in intervals(T, clear) if e >= t_fm]
    out["lowest"] = {"cup_point_z_mm": r(CUP[:, 2].min()), "mallet_centre_z_mm": r(MAL[:, 2].min())}
    C = {}
    for k in (0, 1):
        name = f"clear_{k + 1}"
        if k >= len(a.load_s):
            C[name] = {"ok": None, "t_s": None, "value": None, "note": "no --load-s time given"}
            continue
        m = T >= t_fm + a.load_s[k] - EPS
        hit = np.nonzero(m & clear)[0]
        C[name] = {"ok": bool(len(hit)), "t_s": rel(T[hit[0]]) if len(hit) else None,
                   "value": r(dist[m].max()) if m.any() else None}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    out["checks"] = C
    out["record_ok"] = all(c["ok"] is not False for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
