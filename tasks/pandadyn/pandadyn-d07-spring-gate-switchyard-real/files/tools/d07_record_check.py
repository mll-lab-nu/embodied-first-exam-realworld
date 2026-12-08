#!/usr/bin/env python3
"""D07 spring gate switchyard, robot part: what the two arms' own record says about the judged attempt.

Each tool is fixed to its gripper, so its frame follows from the arm's TCP (between the fingertips, the `tcp_pose`
state): tool position = TCP position + R(q_tcp) . OFFSET, tool orientation = q_tcp . (0, 1, 0, 0) (the tool's z axis
is opposite to the TCP's). `left_hand` is the left TCP itself (OFFSET = 0): the left arm has no tool, its fingers
hold the gate's handle. `right_paddle`: OFFSET = (0.120, 0, 0.040) m, the paddle's centre. With --at, `left_hand` also
gives `gate_angle_deg`: the angle of the hand about the gate's hinge at (100, 50), 0 with the gate closed (handle
towards -y), positive towards the right arm; it is the gate's angle only while the fingers hold the handle (the hand
is then 130 +- 15 mm from the hinge: `hinge_distance_mm`).
This tool sees only the robots, never the objects: the judges decide from the video when a catch, hit or contact
happens, then ask this tool where the tools were and how fast they moved at that moment. Positions in mm in the world
frame (origin on the table top, x from the left arm towards the right arm, y to the left arm's left, z up), speeds in mm/s, angles in degrees, times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout; the proprio group `tcp_pose` must hold 14 values: the left arm then the right arm,
                  each x, y, z (m), qw, qx, qy, qz.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout; one row per control period of motion.
  events.jsonl    optional: picks the judged attempt, the LAST one (after the last finished reset), and the operator's
                  pauses.
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}; used to give times as frame numbers.

Times: first_motion = the first row where either TCP is more than 2 mm from the attempt's first row; deadline =
first_motion + 30 s; all times given below are seconds since first_motion.

Usage:
  python3 d07_record_check.py <trial folder>                     first motion, deadline (also as video frames), pauses, and the
                                                      closest approach of each tool to the task's points
  python3 d07_record_check.py <trial folder> --at S [S ...]      each tool's position, speed (horizontal and 3-D, over +-20 ms)
                                                      and tilt from level at each time S (and the video frames there)
  python3 d07_record_check.py <trial folder> --compare S1 S2     how far each tool moved and turned between S1 and S2
Prints JSON. Exit code 0, or 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

# ---- this task -------------------------------------------------------------------------------------------------------
TOOLS = {"left_hand": (0, (0.0, 0.0, 0.0)), "right_paddle": (1, (0.12, 0.0, 0.04))}           # name: (arm index 0 left / 1 right, offset of the tool frame in the TCP frame, m)
POINTS = {}            # name: (tool, (x, y, z) mm or (x, y) mm for horizontal only, radius mm)
HINGE_MM = (100.0, 50.0)       # the gate's hinge axis (x, y), mm
# ----------------------------------------------------------------------------------------------------------------------
MOVED_MM, DEADLINE_S, HALF_WINDOW_S = 2.0, 30.0, 0.02


def bad(msg):
    print(f"{os.path.basename(__file__)}: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n=14):
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, g = spec["proprio_layout"], spec["proprio_groups"]["tcp_pose"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the proprio group tcp_pose from spec.json: {e!r}")
    if g[1] != n:
        bad(f"tcp_pose has {g[1]} values, this task needs {n}")
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except (OSError, csv.Error) as e:
        bad(f"cannot read proprio.csv: {e!r}")
    c0 = 2 + g[0]
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][c0:c0 + n] != names[g[0]:g[0] + n]:
        bad("proprio.csv's header does not match spec.json")
    body = [r for r in rows[1:] if len(r) == len(rows[0])]
    try:
        X = np.array([[float(r[0])] + [float(v) for v in r[c0:c0 + n]] for r in body], float).reshape(-1, n + 1)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if len(X) < 2 or not np.all(np.isfinite(X)):
        bad("proprio.csv has fewer than 2 usable rows")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)
    return X[keep, 0], X[keep, 1:]


def events(trial):
    out = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line); out.append((float(e["t"]), e.get("ev"), e.get("kind")))
                except (ValueError, KeyError, TypeError):
                    pass
    except OSError:
        pass
    return out


def judged_attempt(evs, t):
    done = [et for et, ev, _ in evs if ev == "reset_done"]
    if done:
        i0 = max(0, int(np.searchsorted(t, done[-1] + 0.0005, side="right")) - 1)
    else:
        press = [et for et, ev, k in evs if ev == "operator" and k == "reset_done"]
        i0 = int(np.searchsorted(t, press[0] - 0.001)) if press else 0
    req = [et for et, ev, _ in evs if ev == "reset_requested" and et > t[min(i0, len(t) - 1)]]
    i1 = int(np.searchsorted(t, req[0], side="right")) if req else len(t)
    return i0, i1, len(done) + 1


def pauses(evs, t_last):
    out, start = [], None
    for et, ev, kind in sorted(evs):
        if ev == "operator" and kind == "pause" and start is None:
            start = et
        elif ev == "operator" and kind == "resume" and start is not None:
            out.append((start, et)); start = None
    if start is not None:
        out.append((start, max(start, t_last)))
    return out


def frames(trial, times):
    out, d = {}, os.path.join(trial, "video")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith(".jsonl"):
            continue
        ft = []
        for line in open(os.path.join(d, fn)):
            try:
                ft.append(float(json.loads(line)["t"]))
            except (ValueError, KeyError, TypeError):
                ft.append(np.nan)
        ft = np.asarray(ft); ok = np.isfinite(ft)
        if not ok.any():
            continue
        idx, tt = np.nonzero(ok)[0], ft[ok]
        out[fn[:-6]] = {k: (None if np.searchsorted(tt, x, side="right") == 0 else
                            int(idx[np.searchsorted(tt, x, side="right") - 1])) for k, x in times.items()}
    return out


def mats(q):
    w, x, y, z = (q / np.linalg.norm(q, axis=1)[:, None]).T
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], -1),
                     np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], -1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1)], 1)


def tool_track(V):
    """{tool: (positions mm (rows x 3), rotation matrices of the tool frame (rows x 3 x 3))}."""
    out = {}
    for name, (arm, off) in TOOLS.items():
        pose = V[:, 7 * arm:7 * arm + 7]
        R = mats(pose[:, 3:7])
        out[name] = ((pose[:, :3] + R @ np.asarray(off, float)) * 1000.0, R @ np.diag([1.0, -1.0, -1.0]))
    return out


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--at", type=float, nargs="+", metavar="S")
    ap.add_argument("--compare", type=float, nargs=2, metavar=("S1", "S2"))
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t, V = read_rows(a.trial)
    evs = events(a.trial)
    i0, i1, n_att = judged_attempt(evs, t)
    t, V = t[i0:i1], V[i0:i1]
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 rows")
    tcp = np.hstack([V[:, 0:3], V[:, 7:10]]) * 1000.0
    moved = (np.linalg.norm(tcp[:, :3] - tcp[0, :3], axis=1) > MOVED_MM) | \
            (np.linalg.norm(tcp[:, 3:] - tcp[0, 3:], axis=1) > MOVED_MM)
    out = {"trial": os.path.abspath(a.trial), "attempt": {"number": n_att, "rows": len(t)}}
    if not moved.any():
        out["first_motion"] = None; print(json.dumps(out, indent=1)); return
    t0 = t[int(np.argmax(moved))]
    T = t - t0
    tr = tool_track(V)
    out["first_motion"] = {"unix": round(float(t0), 3)}
    out["deadline_s"] = DEADLINE_S
    out["video_frames"] = frames(a.trial, {"first_motion": t0, "deadline": t0 + DEADLINE_S})
    out["pauses"] = [{"from_s": r(s - t0, 3), "to_s": r(e - t0, 3)} for s, e in pauses(evs, t[-1])
                     if s < t[-1] and e > t0]
    if a.at:
        res = {}
        for s in a.at:
            k = int(np.clip(np.searchsorted(T, s), 0, len(T) - 1))
            lo = int(np.searchsorted(T, s - HALF_WINDOW_S)); hi = int(np.clip(np.searchsorted(T, s + HALF_WINDOW_S), 0, len(T) - 1))
            lo = min(lo, hi - 1) if hi > 0 else 0
            row = {"row_t_s": r(T[k], 3), "video_frames": frames(a.trial, {"t": t0 + s})}
            for name, (P, R) in tr.items():
                dt = T[hi] - T[lo]
                v = (P[hi] - P[lo]) / dt if dt > 0 else np.zeros(3)
                tilt = np.degrees(np.arccos(np.clip(R[k][2, 2], -1, 1)))
                row[name] = {"pos_mm": [r(x) for x in P[k]], "speed_xy_mm_s": r(np.linalg.norm(v[:2])),
                             "speed_mm_s": r(np.linalg.norm(v)), "tilt_deg": r(tilt)}
                if name == "left_hand":
                    dx, dy = P[k][0] - HINGE_MM[0], P[k][1] - HINGE_MM[1]
                    row[name]["gate_angle_deg"] = r(np.degrees(np.arctan2(dx, -dy)))
                    row[name]["hinge_distance_mm"] = r(np.hypot(dx, dy))
            res[f"{s:g}"] = row
        out["at"] = res
    if a.compare:
        k1, k2 = (int(np.clip(np.searchsorted(T, s), 0, len(T) - 1)) for s in a.compare)
        cmp_ = {}
        for name, (P, R) in tr.items():
            Rr = R[k1].T @ R[k2]
            ang = np.degrees(np.arccos(np.clip((np.trace(Rr) - 1) / 2, -1, 1)))
            cmp_[name] = {"moved_mm": r(np.linalg.norm(P[k2] - P[k1])), "turned_deg": r(ang)}
        out["compare"] = {"from_s": r(T[k1], 3), "to_s": r(T[k2], 3), "tools": cmp_}
    m = (T >= 0) & (T <= DEADLINE_S)
    pts = {}
    for name, (tool, xyz, rad) in POINTS.items():
        P = tr[tool][0][m]
        d = np.linalg.norm(P[:, :len(xyz)] - np.asarray(xyz, float), axis=1)
        k = int(np.argmin(d))
        hit = np.nonzero(d <= rad)[0]
        pts[name] = {"tool": tool, "closest_mm": r(d[k]), "closest_at_s": r(T[m][k], 3), "radius_mm": rad,
                     "first_within_s": r(T[m][hit[0]], 3) if len(hit) else None}
    out["points"] = pts
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
