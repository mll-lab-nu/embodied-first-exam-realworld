#!/usr/bin/env python3
"""D10 moving grasp handover, robot part: what the two arms' own record says about the judged attempt.

The bar is held by the grippers, so while a gripper holds it the bar moves with that gripper's TCP. The judges read
from the video when the left fingers close on the bar (--grip-s G) and where (--grip-offset-mm D: the bar's centre
tick is D mm towards +x from the middle between the fingers). At G the bar lies on the belt, long sides along x, its
centre at (x_tcp + D, y_tcp, 82) mm; this tool takes the bar as fixed in the left gripper from then on, so the bar's
centre while the left gripper holds it = left TCP position + R(q_tcp) . v, v fixed at G. The bar's speed is the speed
of that centre while the left gripper holds it, and the right TCP's speed after the left fingers let go (--release-s).
It cannot see the bar, the belt or the slot: the judges decide from the video whether the fingers hold the bar, whether
it rides the belt at G, and whether it lies settled in the slot. Positions in mm in the world frame (origin on the table
top, x from the left arm towards the right arm, y to the left arm's left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values (left then right TCP, each x, y,
                  z (m), qw, qx, qy, qz) and `joint_pos` 14 (left arm's 6 joints and gripper opening (m), then the
                  right arm's).
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. There are no rows while the robots hold
                  between the AI's calls; speeds are taken over the rows' own time steps.
  events.jsonl    optional. Picks the judged attempt, the LAST one (after the last finished AI reset), and holds the
                  operator's pauses. Without the file: all rows.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}, to give the frames of the times.

Times (all options in seconds after first_motion, read from the video):
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s
  judged_until    the earliest of first_motion + S (--until-s), the deadline and the attempt's last row.

Checks, each {"ok", "t_s", "value"}, up to judged_until; a check whose times were not given is "ok": null:
  lift            after G, the bar's centre (left-held) rises above z = 125. value: its highest z before R (mm).
  presentation    after the lift and before R, the bar's centre comes within 70 of (70, -50, 140) while moving faster
                  than 15 mm/s. value: the closest such approach (mm).
  bar_floor       from the lift to R, the bar's centre (left-held) stays at or above z = 80. value: its lowest z.
  overlap         --overlap-s A B: B - A >= 0.3 s and the bar (left-held) moves faster than 40 mm/s over [A, B].
                  value: {"duration_s", "min_speed_mm_s"}.
  release         --release-s R: the bar's speed (right TCP) at R is above 40 mm/s; the left opening goes above 65 mm
                  at some time t_open >= R; over [t_open, t_open + 0.3] the left opening stays above 65 mm and the right
                  TCP moves faster than 40 mm/s. value: {"speed_at_R_mm_s", "t_open_s", "min_speed_mm_s"}.
  slot_speed      --press-s P with --drop-s Q and --until-s S: the slot's speed |35 cos(0.175 (t - P))| mm/s is above
                  20 at Q and over [S - 0.7, S]. value: {"at_drop_mm_s", "min_in_hold_mm_s"}.
  order           G < lift < presentation < A, B <= R < Q <= S - 0.7 for the times that are known.
  within_deadline judged state 5 (S) no later than the deadline. value: seconds to spare.
  no_pause        no operator pause overlaps first_motion..judged_until.

Usage:  python3 d10_record_check.py <trial folder> --grip-s G --grip-offset-mm D [--overlap-s A B] [--release-s R]
            [--press-s P] [--drop-s Q] [--until-s S]
Prints JSON. Exit code 0 when no check fails ("record_ok"; unknown checks do not fail), 1 when one fails, 2 on
unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

P_PRESENT, PRESENT_R, PRESENT_V = np.array([70.0, -50.0, 140.0]), 70.0, 15.0
LIFT_Z, FLOOR_Z, BAR_REST_Z = 125.0, 80.0, 82.0
HAND_V, HOLD_S, OPEN_MM = 40.0, 0.3, 65.0
SLOT_V0, SLOT_W, SLOT_MIN_V, SLOT_HOLD_S = 35.0, 0.175, 20.0, 0.7
MOVED_MM, DEADLINE_S = 2.0, 30.0
EPS = 1e-6


def bad(msg):
    print(f"d10_record_check: {msg}", file=sys.stderr); sys.exit(2)


def group(names, groups, key, n):
    g = groups.get(key) if isinstance(groups, dict) else None
    if not isinstance(g, list) or len(g) < 2 or not all(isinstance(x, int) for x in g[:2]) or g[1] != n \
            or not 0 <= g[0] <= len(names) - n:
        bad(f"spec.json has no {n}-value proprio group `{key}`: this task needs it (see the task README)")
    return g[0]


def read_rows(trial):
    """(t unix s, tcp_pose rows x 14, joint_pos rows x 14) of every row of proprio.csv."""
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, groups = spec["proprio_layout"], spec["proprio_groups"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the proprio layout from spec.json: {e!r}")
    gt, gj = group(names, groups, "tcp_pose", 14), group(names, groups, "joint_pos", 14)
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except (OSError, csv.Error) as e:
        bad(f"cannot read proprio.csv: {e!r}")
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][2:2 + len(names)] != names:
        bad("proprio.csv's header does not match spec.json (expected t, step, then proprio_layout)")
    body = rows[1:]
    if body and len(body[-1]) != len(rows[0]):
        body = body[:-1]                             # a last line cut short (the service was killed while writing)
    if any(len(row) != len(rows[0]) for row in body):
        bad("proprio.csv has a row with another number of values than its header")
    if not body:
        bad("proprio.csv has no rows")
    try:
        X = np.array([[float(r[0])] + [float(v) for v in r[2:2 + len(names)]] for r in body], float)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if not np.all(np.isfinite(X)):
        bad("proprio.csv has NaN or inf values")
    if np.any(np.diff(X[:, 0]) < 0):
        bad("proprio.csv's times go backwards")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)    # equal times: keep the later row
    X = X[keep]
    return X[:, 0], X[:, 1 + gt:1 + gt + 14], X[:, 1 + gj:1 + gj + 14]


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




def speed(t, p):
    """mm/s of positions p (rows x 3, mm) at times t: central differences over the rows' own time steps."""
    if len(t) < 2:
        return np.zeros(len(t))
    return np.linalg.norm(np.gradient(p, t, axis=0), axis=1)


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--grip-s", type=float, required=True, metavar="G")
    ap.add_argument("--grip-offset-mm", type=float, required=True, metavar="D")
    ap.add_argument("--overlap-s", type=float, nargs=2, metavar=("A", "B"))
    ap.add_argument("--release-s", type=float, metavar="R")
    ap.add_argument("--press-s", type=float, metavar="P")
    ap.add_argument("--drop-s", type=float, metavar="Q")
    ap.add_argument("--until-s", type=float, metavar="S")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, TP, JP = read_rows(a.trial)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, TP, JP = t_all[i0:i1], TP[i0:i1], JP[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    pl, pr = TP[:, 0:3] * 1000.0, TP[:, 7:10] * 1000.0
    Rl = quat_to_mats(TP[:, 3:7])
    open_l = JP[:, 6] * 1000.0
    out = {"trial": os.path.abspath(a.trial), "attempt": att}
    moved = (np.linalg.norm(pl - pl[0], axis=1) > MOVED_MM) | (np.linalg.norm(pr - pr[0], axis=1) > MOVED_MM)
    if not moved.any():
        out.update(first_motion=None, record_ok=False, note="neither TCP moved")
        print(json.dumps(out, indent=1)); sys.exit(1)
    t_fm = t[int(np.argmax(moved))]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    ab = lambda s: None if s is None else t_fm + s
    ends = ([(ab(a.until_s), "--until-s")] if a.until_s is not None else []) + [(t_dl, "deadline"), (t[-1], "end of attempt")]
    t_end, why = min(ends, key=lambda e: e[0])
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    w = t <= t_end + EPS
    t, pl, pr, Rl, open_l = t[w], pl[w], pr[w], Rl[w], open_l[w]
    C = {}
    # the bar's centre while the left gripper holds it
    tg = ab(a.grip_s)
    if tg > t[-1]:
        bad("--grip-s is after the end of the judged part")
    ig = int(np.searchsorted(t, tg))
    c_g = np.array([pl[ig, 0] + a.grip_offset_mm, pl[ig, 1], BAR_REST_Z])
    v = Rl[ig].T @ (c_g - pl[ig])
    bar = pl + np.einsum("nij,j->ni", Rl, v)
    vbar, vr = speed(t, bar), speed(t, pr)
    t_rel = ab(a.release_s) if a.release_s is not None else t[-1]
    held = (t >= tg) & (t <= t_rel + EPS)
    out["grip"] = {"t_s": rel(t[ig]), "left_tcp_mm": [r(x) for x in pl[ig]], "bar_centre_mm": [r(x) for x in c_g],
                   "bar_in_tcp_frame_mm": [r(x) for x in v]}
    # lift
    hz = np.nonzero(held & (bar[:, 2] > LIFT_Z))[0]
    t_lift = t[hz[0]] if len(hz) else None
    C["lift"] = {"ok": t_lift is not None, "t_s": rel(t_lift), "value": r(bar[held, 2].max()) if held.any() else None}
    # presentation
    d = np.linalg.norm(bar - P_PRESENT, axis=1)
    m = held & (t >= (t_lift if t_lift is not None else np.inf)) & (vbar > PRESENT_V)
    hit = np.nonzero(m & (d < PRESENT_R))[0]
    t_pres = t[hit[0]] if len(hit) else None
    C["presentation"] = {"ok": t_pres is not None, "t_s": rel(t_pres), "value": r(d[m].min()) if m.any() else None}
    # bar floor
    m = held & (t >= (t_lift if t_lift is not None else np.inf))
    C["bar_floor"] = {"ok": bool(not m.any() or bar[m, 2].min() >= FLOOR_Z),
                      "t_s": rel(t[m][np.argmin(bar[m, 2])]) if m.any() else None,
                      "value": r(bar[m, 2].min()) if m.any() else None}
    # overlap
    if a.overlap_s:
        A, B = ab(a.overlap_s[0]), ab(a.overlap_s[1])
        m = (t >= A - EPS) & (t <= B + EPS)
        mv = float(vbar[m].min()) if m.any() else None
        C["overlap"] = {"ok": B - A >= HOLD_S - EPS and mv is not None and mv > HAND_V, "t_s": rel(A),
                        "value": {"duration_s": round(B - A, 3), "min_speed_mm_s": r(mv)}}
    else:
        C["overlap"] = {"ok": None, "t_s": None, "value": None, "note": "no --overlap-s"}
    # release
    if a.release_s is not None:
        R = ab(a.release_s); iR = min(int(np.searchsorted(t, R)), len(t) - 1)
        op = np.nonzero((t >= R - EPS) & (open_l > OPEN_MM))[0]
        t_open = t[op[0]] if len(op) else None
        val = {"speed_at_R_mm_s": r(vr[iR]), "t_open_s": rel(t_open), "min_speed_mm_s": None}
        ok = vr[iR] > HAND_V and t_open is not None
        if t_open is not None:
            m = (t >= t_open - EPS) & (t <= t_open + HOLD_S + EPS)
            val["min_speed_mm_s"] = r(vr[m].min())
            ok = ok and t_open + HOLD_S <= t[-1] + EPS and vr[m].min() > HAND_V and open_l[m].min() > OPEN_MM
        C["release"] = {"ok": bool(ok), "t_s": rel(R), "value": val}
    else:
        C["release"] = {"ok": None, "t_s": None, "value": None, "note": "no --release-s"}
    # slot speed from its law
    if None not in (a.press_s, a.drop_s, a.until_s):
        sv = lambda x: abs(SLOT_V0 * np.cos(SLOT_W * (x - a.press_s)))
        hold = np.linspace(a.until_s - SLOT_HOLD_S, a.until_s, 71)
        at_q, mn = sv(a.drop_s), float(min(sv(x) for x in hold))
        C["slot_speed"] = {"ok": at_q > SLOT_MIN_V and mn > SLOT_MIN_V, "t_s": a.drop_s,
                           "value": {"at_drop_mm_s": r(at_q), "min_in_hold_mm_s": r(mn)}}
    else:
        C["slot_speed"] = {"ok": None, "t_s": None, "value": None, "note": "needs --press-s, --drop-s and --until-s"}
    # order
    seq = [("grip", a.grip_s), ("lift", rel(t_lift)), ("presentation", rel(t_pres)),
           ("overlap_start", a.overlap_s[0] if a.overlap_s else None), ("overlap_end", a.overlap_s[1] if a.overlap_s else None),
           ("release", a.release_s), ("drop", a.drop_s),
           ("hold_start", None if a.until_s is None else round(a.until_s - SLOT_HOLD_S, 3))]
    known = [(k, x) for k, x in seq if x is not None]
    C["order"] = {"ok": all(x1 <= x2 + EPS for (_, x1), (_, x2) in zip(known, known[1:])) and t_lift is not None
                  and t_pres is not None, "t_s": None, "value": dict(seq)}
    if a.until_s is not None:
        C["within_deadline"] = {"ok": a.until_s <= DEADLINE_S, "t_s": a.until_s, "value": round(DEADLINE_S - a.until_s, 3)}
    else:
        C["within_deadline"] = {"ok": None, "t_s": None, "value": None, "note": "no --until-s"}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    for c in C.values():
        c["ok"] = None if c["ok"] is None else bool(c["ok"])
    out["checks"] = C
    out["record_ok"] = all(c["ok"] is not False for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
