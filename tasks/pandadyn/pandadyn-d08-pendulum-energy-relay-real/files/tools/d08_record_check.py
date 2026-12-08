#!/usr/bin/env python3
"""D08 pendulum energy relay, robot part: what the two arms' own record says about the judged attempt.

Each paddle is fixed to its gripper, so its blade follows from the TCP. Blade centre (the tool frame) = TCP position +
R(q_tcp) . (0.120, 0, 0.040) m; the blade is 12 mm thick along the TCP's x axis, 140 mm wide along its y axis and 50 mm
tall along its z axis. At the start: left blade centre (-40, -20, 100), right blade centre (280, 20, 100). This tool
cannot see the pendulum: the judges decide from the video when a paddle touches it, how it swings and when it hangs
still. It gives them the paddles' speeds at the moments they name, the deadline and the frames, and flags a blade that
comes near the table or the stand. Positions are in mm in the world frame (origin on the table top, x from the left arm
towards the right arm, y to the left arm's left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values: the left arm (yam-0) then the
                  right arm (yam-1), each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. There are no rows while the robots hold
                  between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one (after the last "Reset done" of an AI reset), and
                  holds the operator's pauses. Without the file: all rows.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times:
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s: state 5 (the pendulum hanging still for 1 s) must be complete by then.
  judged_until    the earliest of: first_motion + S (--until-s S: when the judges saw state 5 complete), the deadline,
                  the attempt's last row. Nothing later is judged.
  Each is also given per camera as the last frame at or before it ("frame" = line in video/<camera>.jsonl = frame
  number in video/<camera>.mjpeg, from 0; "video_s" = time since that camera's first frame).

Options for the moments the judges found on the video (seconds after first_motion, as the check prints it):
  --left-push S   the left paddle's first touch of state 1  -> check left_push_speed
  --right-push S  the right paddle's touch that sends the pendulum back in state 3 -> check right_push_speed
  --frame-of S    print the frame of each camera at first_motion + S (repeatable), to find a moment in the recordings

Checks, each {"ok", "t_s" (s since first_motion), "value"}, up to judged_until (nothing later counts):
  left_push_speed / right_push_speed  that paddle's blade centre moved faster than 30 mm/s at the touch: its mean speed
                  over the 50 ms before S (value: mm/s). Not run (ok false, "note") without the option.
  table_clearance every blade corner stays at least 5 mm above the table top (value: lowest corner z, mm). A flag: the
                  judges confirm a touch on the video.
  stand_clearance no blade corner comes into the stand's space: y > 135 with x 90..150 (the post and its foot), or
                  z > 285 with x 90..150 and y -25..50 (the hub, axle and bearing block). value: the nearest approach
                  (mm, negative = inside). A flag, as above.
  tcp_spacing     the two TCPs stay at least 300 mm apart (the driver stops both arms below that). value: minimum (mm).
  within_deadline with --until-s: S <= 30. value: seconds to spare. Without --until-s: not run (ok false, "note").
  no_pause        no operator pause overlaps first_motion..judged_until (a pause holds the robots while the pendulum
                  swings on; the SOP voids such a trial). value: the pauses that overlap.

Usage:  python3 d08_record_check.py <trial folder> [--until-s S] [--left-push S] [--right-push S] [--frame-of S ...]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

BLADE_IN_TCP = np.array([120.0, 0.0, 40.0])     # mm, blade centre in the TCP frame (the TCP points down)
# blade corners relative to its centre, in the TCP frame (tool frame = TCP frame turned 180 deg about x: same x, y and z flipped)
CORNERS_IN_TCP = np.array([[sx * 6.0, sy * 70.0, sz * 25.0] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
PUSH_MM_S, PUSH_WINDOW_S = 30.0, 0.05
TABLE_MIN_MM, TCP_MIN_MM = 5.0, 300.0
MOVED_MM, DEADLINE_S = 2.0, 30.0
EPS = 1e-6
N_TCP = 14


def bad(msg):
    print(f"d08_record_check: {msg}", file=sys.stderr); sys.exit(2)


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


def blade(pose):
    """(blade centre mm rows x 3, the blade's 8 corners mm rows x 8 x 3) from one arm's tcp_pose rows (m, wxyz)."""
    R = quat_to_mats(pose[:, 3:7]); p = pose[:, :3] * 1000.0
    centre = p + R @ BLADE_IN_TCP
    corners = centre[:, None, :] + np.einsum("nij,kj->nki", R, CORNERS_IN_TCP)
    return centre, corners


def r(x, n=1):
    return None if x is None else round(float(x), n)


def stand_depth(c):
    """Signed nearest distance (mm) of blade corners (rows x 8 x 3) to the stand's two keep-out boxes (negative: inside)."""
    x, y, z = c[..., 0], c[..., 1], c[..., 2]
    inx = np.minimum(x - 90.0, 150.0 - x)                       # > 0 inside the x band of both boxes
    post = np.minimum(inx, y - 135.0)
    hub = np.minimum(np.minimum(inx, np.minimum(y + 25.0, 50.0 - y)), z - 285.0)
    return -np.maximum(post, hub).max(axis=1)                    # per row: the deepest corner (negative = inside)


def mean_speed(t, P, t1, window):
    """Mean speed (mm/s) of the points P over [t1 - window, t1], from the rows around that window."""
    i0 = max(int(np.searchsorted(t, t1 - window, side="right")) - 1, 0)
    i1 = min(int(np.searchsorted(t, t1, side="right")) - 1, len(t) - 1)
    if i1 <= i0:
        i1 = min(i0 + 1, len(t) - 1)
    if i1 <= i0 or t[i1] <= t[i0]:
        return None
    return float(np.linalg.norm(P[i1] - P[i0]) / (t[i1] - t[i0]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, metavar="S")
    ap.add_argument("--left-push", type=float, default=None, metavar="S")
    ap.add_argument("--right-push", type=float, default=None, metavar="S")
    ap.add_argument("--frame-of", type=float, action="append", default=[], metavar="S")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    for k in ("until_s", "left_push", "right_push"):
        v = getattr(a, k)
        if v is not None and not 0 <= v < np.inf:
            bad(f"--{k.replace('_', '-')} must be a number of seconds >= 0, not {v}")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    tcp_l, tcp_r = V[:, 0:3] * 1000.0, V[:, 7:10] * 1000.0
    bl, cl = blade(V[:, 0:7]); br, cr = blade(V[:, 7:14])
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "start": {"left_blade_mm": [r(x) for x in bl[0]], "right_blade_mm": [r(x) for x in br[0]]}}
    moved = (np.linalg.norm(tcp_l - tcp_l[0], axis=1) > MOVED_MM) | (np.linalg.norm(tcp_r - tcp_r[0], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("left_push_speed", "right_push_speed", "table_clearance", "stand_clearance", "tcp_spacing",
             "within_deadline", "no_pause")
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
    marks = {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end}
    marks.update({f"at_{s:g}_s": t_fm + s for s in a.frame_of})
    vid = video_frames(a.trial, marks)
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    if a.frame_of:
        out["frames"] = {f"{s:g}": {c: v[f"at_{s:g}_s"] for c, v in vid.items()} for s in a.frame_of}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    w = t <= t_end + EPS
    t, bl, br, cl, cr, tcp_l, tcp_r = t[w], bl[w], br[w], cl[w], cr[w], tcp_l[w], tcp_r[w]
    C = {}
    for key, S, P in (("left_push_speed", a.left_push, bl), ("right_push_speed", a.right_push, br)):
        if S is None:
            C[key] = {"ok": False, "t_s": None, "value": None, "note": f"give --{key[:-6].replace('_', '-')} S"}
        elif t_fm + S > t_end + EPS:
            C[key] = {"ok": False, "t_s": S, "value": None, "note": "after judged_until"}
        else:
            v = mean_speed(t, P, t_fm + S, PUSH_WINDOW_S)
            C[key] = {"ok": v is not None and v > PUSH_MM_S, "t_s": S, "value": r(v)}
    zl, zr = cl[..., 2].min(axis=1), cr[..., 2].min(axis=1)
    zmin = np.minimum(zl, zr); k = int(np.argmin(zmin))
    C["table_clearance"] = {"ok": bool(zmin[k] >= TABLE_MIN_MM), "t_s": rel(t[k]), "value": r(zmin[k])}
    sd = np.minimum(stand_depth(cl), stand_depth(cr)); k = int(np.argmin(sd))
    C["stand_clearance"] = {"ok": bool(sd[k] > 0), "t_s": rel(t[k]), "value": r(sd[k])}
    d = np.linalg.norm(tcp_l - tcp_r, axis=1); k = int(np.argmin(d))
    C["tcp_spacing"] = {"ok": bool(d[k] >= TCP_MIN_MM), "t_s": rel(t[k]), "value": r(d[k])}
    if a.until_s is None:
        C["within_deadline"] = {"ok": False, "t_s": None, "value": None, "note": "give --until-s S (state 5 complete)"}
    else:
        C["within_deadline"] = {"ok": a.until_s <= DEADLINE_S + EPS, "t_s": a.until_s,
                                "value": round(DEADLINE_S - a.until_s, 3)}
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
