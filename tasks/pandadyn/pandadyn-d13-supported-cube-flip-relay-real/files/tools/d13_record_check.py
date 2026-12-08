#!/usr/bin/env python3
"""D13 supported cube flip relay, robot part: what the two arms' own record says about the judged attempt.

The tray is fixed to the left gripper, so its centre (the centre of its floor's top surface) follows from the left TCP:
tray point = TCP position + R(q_tcp) . (0.120, 0, 0.040) m. At the start it is at (40, -35, 80). This tool checks the
tray point's path against the task's geometry and the tray's speed during the two tips. It cannot see the cube or the
pusher: the judges decide from the video whether the cube stays on the tray, which face is up, when the pusher touches
and lets go, and when the cube passes half-way (45 deg); they give those times to this tool. Positions are in mm in the
world frame (origin on the table top, x from the left arm towards the right arm, y to the left arm's left, z up),
times in seconds, speeds in m/s.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values: the left arm (yam-0) then the
                  right arm (yam-1), each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robots hold between the AI's calls (the tray is then still: speed 0).
  events.jsonl    optional. Picks the judged attempt, the LAST one (after the last AI reset the operator finished; an
                  unfinished reset at the end cuts the attempt there), and holds the operator's pauses. Without the
                  file: all rows.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times (seconds after first_motion; read them off the video, e.g. W2 side, frame by frame):
  --until-s S     the moment state 5 (the cube at rest, blue face up, the tray at the output point, for 1 s) was
                  complete. Without it the record is judged up to the deadline.
  --tip1 A B      the first push: A = the pusher's first contact of the push that made the first tip, B = the moment the
                  cube passed half-way (45 deg).
  --tip2 A B      the same for the second tip.
  --after2-s S    the end of state 2 (the cube settled, red face up, for 0.5 s): the start of the relocation.
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s.
  judged_until    the earliest of first_motion + --until-s, the deadline and the attempt's last row; nothing later counts.
  first_motion, deadline and judged_until are also given per camera as the last frame at or before them ("frame" =
  line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg, from 0).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, up to judged_until. "ok": null means the times the check
needs were not given (then record_ok is false and "missing" names them):
  presentation   the tray point comes within 25 of (80, 15, 80). value: closest approach (mm); t_s: first time within.
  tip1_speed     the tray point's speed stays >= 0.08 m/s from --tip1 A to B. value: its minimum (m/s); t_s: when.
  relocate       a guide for state 3 (judged on the video, from the cube): the tray point's largest horizontal distance
                 from where it was at --after2-s, before --tip2 A (or judged_until). value: mm; t_s: first time > 25 mm.
  tip2_speed     as tip1_speed, from --tip2 A to B.
  output         the tray point stays within 25 of (-40, 160, 100) for 1 s without a break. value: closest approach
                 (mm); t_s: when the first such second is complete.
  order          presentation, then tip1 A, tip1 B, --after2-s, tip2 A, tip2 B, then the output second's start.
  within_deadline  the output second is complete by the deadline. value: seconds to spare.
  no_pause       no operator pause overlaps first_motion..judged_until (a pause voids the trial).

Usage:  python3 d13_record_check.py <trial folder> [--until-s S] [--tip1 A B] [--tip2 A B] [--after2-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails or is missing, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

TRAY_IN_TCP = np.array([0.120, 0.0, 0.040])     # m, tray frame in the left TCP frame
PRESENT, OUTPUT, GOAL_R = np.array([80.0, 15.0, 80.0]), np.array([-40.0, 160.0, 100.0]), 25.0
MIN_SPEED, RELOCATE_MM, OUTPUT_HOLD_S = 0.08, 25.0, 1.0
MOVED_MM, DEADLINE_S = 2.0, 30.0
EPS = 1e-6
N_TCP = 14


def bad(msg):
    print(f"d13_record_check: {msg}", file=sys.stderr); sys.exit(2)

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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, metavar="S")
    ap.add_argument("--tip1", type=float, nargs=2, default=None, metavar=("A", "B"))
    ap.add_argument("--tip2", type=float, nargs=2, default=None, metavar=("A", "B"))
    ap.add_argument("--after2-s", type=float, default=None, metavar="S")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    for name, v in (("--until-s", a.until_s), ("--after2-s", a.after2_s)):
        if v is not None and not 0 <= v < np.inf:
            bad(f"{name} must be a number of seconds >= 0, not {v}")
    for name, v in (("--tip1", a.tip1), ("--tip2", a.tip2)):
        if v is not None and not 0 <= v[0] <= v[1] < np.inf:
            bad(f"{name} needs two times A <= B, seconds >= 0")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    tcp_l, tcp_r = V[:, 0:3] * 1000.0, V[:, 7:10] * 1000.0
    tray = (V[:, 0:3] + quat_to_mats(V[:, 3:7]) @ TRAY_IN_TCP) * 1000.0
    out = {"trial": os.path.abspath(a.trial), "attempt": att, "start": {"tray_point_mm": [r(x) for x in tray[0]]}}
    moved = (np.linalg.norm(tcp_l - tcp_l[0], axis=1) > MOVED_MM) | (np.linalg.norm(tcp_r - tcp_r[0], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("presentation", "tip1_speed", "relocate", "tip2_speed", "output", "order", "within_deadline", "no_pause")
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
    t, tray = t[w], tray[w]
    T, P = t[i_fm:], tray[i_fm:]
    S = T - t_fm                                         # seconds since first motion
    spd = speeds(T, P)
    C, missing = {}, []
    d = np.linalg.norm(P - PRESENT, axis=1)
    t_pres, c = first_within(T, d, GOAL_R, strict=False)
    C["presentation"] = {"ok": t_pres is not None, "t_s": rel(t_pres if t_pres is not None else T[np.argmin(d)]),
                         "value": r(c)}
    for key, tip in (("tip1_speed", a.tip1), ("tip2_speed", a.tip2)):
        if tip is None:
            C[key] = {"ok": None, "t_s": None, "value": None}; missing.append("--" + key[:4]); continue
        m = (S >= tip[0] - EPS) & (S <= tip[1] + EPS)
        if not m.any():
            C[key] = {"ok": False, "t_s": tip[0], "value": 0.0, "note": "no rows in the window: the robots held still"}
            continue
        k = int(np.argmin(np.where(m, spd, np.inf)))
        C[key] = {"ok": bool(spd[k] >= MIN_SPEED), "t_s": round(float(S[k]), 3), "value": round(float(spd[k]), 3)}
    if a.after2_s is None:
        C["relocate"] = {"ok": None, "t_s": None, "value": None}; missing.append("--after2-s")
    else:
        k0 = int(np.searchsorted(S, a.after2_s + EPS, side="right")) - 1
        stop = a.tip2[0] if a.tip2 is not None else S[-1]
        m = (S >= a.after2_s - EPS) & (S <= stop + EPS)
        h = np.linalg.norm(P[:, :2] - P[max(k0, 0), :2], axis=1)
        hit = np.nonzero(m & (h > RELOCATE_MM))[0]
        C["relocate"] = {"ok": bool(len(hit)), "t_s": round(float(S[hit[0]]), 3) if len(hit) else None,
                         "value": r(h[m].max()) if m.any() else None}
    dO = np.linalg.norm(P - OUTPUT, axis=1)
    t_out = held_within(T, dO, GOAL_R, OUTPUT_HOLD_S)
    C["output"] = {"ok": t_out is not None, "t_s": rel(t_out), "value": r(dO.min())}
    seq = [rel(t_pres)] + ([a.tip1[0], a.tip1[1]] if a.tip1 else [None, None]) + [a.after2_s] + \
          ([a.tip2[0], a.tip2[1]] if a.tip2 else [None, None]) + [None if t_out is None else rel(t_out - OUTPUT_HOLD_S)]
    if None in seq[1:-1]:
        ok = None                                        # the judges' times are missing
    else:
        ok = None not in seq and all(x <= y + EPS for x, y in zip(seq, seq[1:]))
    C["order"] = {"ok": ok, "t_s": seq[-1],
                  "value": dict(zip(("presentation", "tip1_A", "tip1_B", "after2", "tip2_A", "tip2_B", "output_start"), seq))}
    C["within_deadline"] = {"ok": t_out is not None and t_out <= t_dl + EPS, "t_s": rel(t_out),
                            "value": None if t_out is None else round(float(t_dl - t_out), 3)}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    for v in C.values():
        v["ok"] = None if v["ok"] is None else bool(v["ok"])
    out["checks"] = C
    out["missing"] = missing
    out["record_ok"] = all(v["ok"] is True for v in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
