#!/usr/bin/env python3
"""D12 reciprocal sliding transfer, robot part: what the two arms' own record says about the judged attempt.

Each scoop is fixed to its gripper, so its centre (the centre of its floor's top surface) follows from its TCP:
scoop point = TCP position + R(q_tcp) . (0.120, 0, 0.040) m, and its floor normal is -R(q_tcp) . z (the TCP points
down when the scoop is level). At the start the left scoop is at (-15, -40, 120), the right one at (175, -40, 117). This
tool checks the scoops' speeds at the two hand-overs, their braking, the relocation and their tilt. It cannot see the
cube: the judges decide from the video when the cube first touches the receiving scoop (the arrival), whether it
settles, whether it stays in contact with a scoop, and the end states; they give those times to this tool. Positions
are in mm in the world frame (origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up), times in seconds, speeds in m/s.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 14 values: the left arm (yam-0) then the
                  right arm (yam-1), each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robots hold between the AI's calls (the scoops are then still: speed 0).
  events.jsonl    optional. Picks the judged attempt, the LAST one (after the last AI reset the operator finished; an
                  unfinished reset at the end cuts the attempt there), and holds the operator's pauses. Without the
                  file: all rows.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times (seconds after first_motion; read them off the video, frame by frame):
  --arrive1 T     the cube first touches the right scoop (first hand-over).
  --after2-s S    the end of state 2 (the cube settled on the braked right scoop for 0.5 s).
  --arrive2 T     the cube first touches the left scoop (second hand-over).
  --after4-s S    the end of state 4: the tilt rule ends there (without it: judged_until).
  --until-s S     the moment state 5 was complete. Without it the record is judged up to the deadline.
  first_motion    the first row where either TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s.
  judged_until    the earliest of first_motion + --until-s, the deadline and the attempt's last row; nothing later counts.
  first_motion, deadline and judged_until are also given per camera as the last frame at or before them ("frame" =
  line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg, from 0).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, up to judged_until. "ok": null means the times the check
needs were not given (then record_ok is false and "missing" names them):
  arrival1       at --arrive1 (velocities averaged over +-30 ms): the right scoop's horizontal speed >= 0.2 and the
                 horizontal difference of the two scoops' velocities <= 0.05. value: {"speed", "mismatch"} (m/s).
  brake1         after --arrive1 the right scoop's speed falls below 0.02 within 1.5 s and then stays below it for
                 0.5 s. value: s from the arrival to the start of that rest; t_s: its start.
  relocate       between --after2-s and --arrive2 (or judged_until) the right scoop's centre gets more than 60 from where
                 it was at --after2-s. value: the largest distance (mm); t_s: first time > 60.
  arrival2, brake2  the same for the second hand-over, the left scoop receiving.
  tilt           both scoops within 2.1 deg of level from first_motion to --after4-s (or judged_until). value: the
                 largest tilt of each (deg); t_s: the first time over.
  order          --arrive1 < --after2-s < --arrive2 < --after4-s (<= --until-s), each rest after its arrival.
  within_deadline  state 4's end (--after4-s) leaves at least 1 s before the deadline for state 5. value: s to spare.
  no_pause       no operator pause overlaps first_motion..judged_until (a pause voids the trial).

Usage:  python3 d12_record_check.py <trial folder> [--until-s S] [--arrive1 T] [--after2-s S] [--arrive2 T] [--after4-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails or is missing, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

SCOOP_IN_TCP = np.array([0.120, 0.0, 0.040])    # m, scoop frame in the TCP frame
MIN_SPEED, MATCH, REST_SPEED, BRAKE_WINDOW, REST_HOLD = 0.2, 0.05, 0.02, 1.5, 0.5
WIN = 0.03                                       # s, half window for the arrival velocities
RELOCATE_MM, TILT_DEG = 60.0, 2.1
MOVED_MM, DEADLINE_S, FINAL_HOLD_S = 2.0, 30.0, 1.0
EPS = 1e-6
N_TCP = 14


def bad(msg):
    print(f"d12_record_check: {msg}", file=sys.stderr); sys.exit(2)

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


def velocities(t, P):
    """Velocity (m/s, rows x 3) of the point P (mm), by central differences (one-sided at the ends)."""
    v = np.zeros_like(P)
    if len(t) >= 2:
        v[1:-1] = (P[2:] - P[:-2]) / np.maximum(t[2:] - t[:-2], EPS)[:, None]
        v[0] = (P[1] - P[0]) / max(t[1] - t[0], EPS)
        v[-1] = (P[-1] - P[-2]) / max(t[-1] - t[-2], EPS)
    return v / 1000.0


def mean_vel(S, v, t0):
    """Mean velocity over rows within +-WIN of t0 (the nearest row if none)."""
    m = np.abs(S - t0) <= WIN + EPS
    return v[m].mean(axis=0) if m.any() else v[int(np.argmin(np.abs(S - t0)))]


def rest_after(S, spd, t0):
    """Start (s) of the first stretch after t0 in which speed < REST_SPEED holds for REST_HOLD s (None if never).
    A gap between rows is the robot holding still."""
    start = None
    for si, vi in zip(S, spd):
        if si < t0 - EPS:
            continue
        if vi < REST_SPEED:
            start = si if start is None else start
            if si - start >= REST_HOLD - EPS:
                return start
        else:
            start = None
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    for name in ("--until-s", "--arrive1", "--after2-s", "--arrive2", "--after4-s"):
        ap.add_argument(name, type=float, default=None, metavar="S")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    for name in ("until_s", "arrive1", "after2_s", "arrive2", "after4_s"):
        v = getattr(a, name)
        if v is not None and not 0 <= v < np.inf:
            bad(f"--{name.replace('_', '-')} must be a number of seconds >= 0, not {v}")
    t_all, V = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, V = t_all[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    tcp_l, tcp_r = V[:, 0:3] * 1000.0, V[:, 7:10] * 1000.0
    Rl, Rr = quat_to_mats(V[:, 3:7]), quat_to_mats(V[:, 10:14])
    sl = (V[:, 0:3] + Rl @ SCOOP_IN_TCP) * 1000.0
    sr = (V[:, 7:10] + Rr @ SCOOP_IN_TCP) * 1000.0
    tilt_l = np.degrees(np.arccos(np.clip(-Rl[:, 2, 2], -1, 1)))
    tilt_r = np.degrees(np.arccos(np.clip(-Rr[:, 2, 2], -1, 1)))
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "start": {"left_scoop_mm": [r(x) for x in sl[0]], "right_scoop_mm": [r(x) for x in sr[0]]}}
    moved = (np.linalg.norm(tcp_l - tcp_l[0], axis=1) > MOVED_MM) | (np.linalg.norm(tcp_r - tcp_r[0], axis=1) > MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("arrival1", "brake1", "relocate", "arrival2", "brake2", "tilt", "order", "within_deadline", "no_pause")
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
    t, sl, sr, tilt_l, tilt_r = t[w], sl[w], sr[w], tilt_l[w], tilt_r[w]
    T = t[i_fm:]; S = T - t_fm
    PL, PR, TL, TR = sl[i_fm:], sr[i_fm:], tilt_l[i_fm:], tilt_r[i_fm:]
    vL, vR = velocities(T, PL), velocities(T, PR)
    spdL, spdR = np.linalg.norm(vL, axis=1), np.linalg.norm(vR, axis=1)
    C, missing = {}, []
    for k, arr, (vrec, vdon, spd) in (("1", a.arrive1, (vR, vL, spdR)), ("2", a.arrive2, (vL, vR, spdL))):
        if arr is None:
            C["arrival" + k] = {"ok": None, "t_s": None, "value": None}
            C["brake" + k] = {"ok": None, "t_s": None, "value": None}
            missing.append("--arrive" + k); continue
        u, d = mean_vel(S, vrec, arr), mean_vel(S, vdon, arr)
        speed, mism = float(np.linalg.norm(u[:2])), float(np.linalg.norm((u - d)[:2]))
        C["arrival" + k] = {"ok": speed >= MIN_SPEED and mism <= MATCH, "t_s": arr,
                            "value": {"speed": round(speed, 3), "mismatch": round(mism, 3)}}
        rs = rest_after(S, spd, arr)
        C["brake" + k] = {"ok": rs is not None and rs - arr <= BRAKE_WINDOW + EPS,
                          "t_s": None if rs is None else round(float(rs), 3),
                          "value": None if rs is None else round(float(rs - arr), 3)}
    if a.after2_s is None:
        C["relocate"] = {"ok": None, "t_s": None, "value": None}; missing.append("--after2-s")
    else:
        k0 = max(int(np.searchsorted(S, a.after2_s + EPS, side="right")) - 1, 0)
        stop = a.arrive2 if a.arrive2 is not None else S[-1]
        m = (S >= a.after2_s - EPS) & (S <= stop + EPS)
        dist = np.linalg.norm(PR - PR[k0], axis=1)
        hit = np.nonzero(m & (dist > RELOCATE_MM))[0]
        C["relocate"] = {"ok": bool(len(hit)), "t_s": round(float(S[hit[0]]), 3) if len(hit) else None,
                         "value": r(dist[m].max()) if m.any() else None}
    t_tilt = a.after4_s if a.after4_s is not None else S[-1]
    m = S <= t_tilt + EPS
    over = np.nonzero(m & ((TL > TILT_DEG) | (TR > TILT_DEG)))[0]
    C["tilt"] = {"ok": not len(over), "t_s": round(float(S[over[0]]), 3) if len(over) else None,
                 "value": {"left_max_deg": r(TL[m].max(), 2), "right_max_deg": r(TR[m].max(), 2)}}
    if a.after4_s is None:
        C["tilt"]["note"] = "no --after4-s: checked up to judged_until"
    seq = [a.arrive1, a.after2_s, a.arrive2, a.after4_s]
    if None in seq:
        ok = None
        missing += [] if a.after4_s is not None else ["--after4-s"]
    else:
        ok = all(x < y for x, y in zip(seq, seq[1:])) and (a.until_s is None or a.after4_s <= a.until_s)
        for k in ("1", "2"):
            ok = ok and C["brake" + k]["t_s"] is not None
        ok = ok and C["brake1"]["t_s"] < a.after2_s + EPS and C["brake2"]["t_s"] < a.after4_s + EPS
    C["order"] = {"ok": ok, "t_s": a.after4_s, "value": dict(zip(("arrive1", "after2", "arrive2", "after4"), seq))}
    C["within_deadline"] = {"ok": None if a.after4_s is None else a.after4_s <= DEADLINE_S - FINAL_HOLD_S + EPS,
                            "t_s": a.after4_s,
                            "value": None if a.after4_s is None else round(DEADLINE_S - FINAL_HOLD_S - a.after4_s, 3)}
    overp = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not overp, "t_s": rel(overp[0][0]) if overp else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in overp]}
    for v in C.values():
        v["ok"] = None if v["ok"] is None else bool(v["ok"])
    out["checks"] = C
    out["missing"] = sorted(set(missing))
    out["record_ok"] = all(v["ok"] is True for v in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
