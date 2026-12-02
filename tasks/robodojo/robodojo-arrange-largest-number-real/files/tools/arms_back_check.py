#!/usr/bin/env python3
"""arrange_largest_number, arm part of the success check: are both arms back at their start pose? (RoboDojo's all_robot_back_to_origin.)

Each arm's end-effector pose at the end of the episode must be within 0.15 m of its pose at the start on EACH of x, y
and z separately, and within 20 degrees of its start orientation (pos_threshold = 0.15, rot_threshold = 20, as in the
simulation task).

Input: a trial folder written by the robot service. It reads `spec.json` for the column layout and `proprio.csv`, whose
first row is the state when the operator pressed "Reset done" and whose last row is the state after the episode ended.
The task requires the proprio group `tcp_pose`: 14 values, the left then the right end-effector pose in the world frame,
each x, y, z (m), qw, qx, qy, qz.

Usage:  python3 arms_back_check.py <trial folder>      prints JSON; exit code 0 when both arms are back
"""
import argparse, csv, json, os, sys
import numpy as np

POS_TOL_M, ROT_TOL_DEG = 0.15, 20.0


def quat_angle_deg(q1, q2):
    q1, q2 = np.asarray(q1, float), np.asarray(q2, float)
    q1, q2 = q1 / np.linalg.norm(q1), q2 / np.linalg.norm(q2)
    d = min(1.0, abs(float(np.dot(q1, q2))))          # q and -q are the same rotation
    return float(np.degrees(2.0 * np.arccos(d)))


def check(start, end):
    out = {}
    for k, arm in enumerate(("left", "right")):
        s, e = np.asarray(start[7 * k: 7 * k + 7], float), np.asarray(end[7 * k: 7 * k + 7], float)
        dpos = (e[:3] - s[:3]).tolist(); ang = quat_angle_deg(s[3:], e[3:])
        ok = all(abs(v) <= POS_TOL_M for v in dpos) and ang <= ROT_TOL_DEG
        out[arm] = {"dxyz_m": [round(v, 4) for v in dpos], "rot_deg": round(ang, 2), "ok": ok}
    out["arms_back"] = out["left"]["ok"] and out["right"]["ok"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial"); a = ap.parse_args()
    spec = json.load(open(os.path.join(a.trial, "spec.json")))
    g = (spec.get("proprio_groups") or {}).get("tcp_pose")          # /spec proprio_groups: [first column, count, unit]
    if not g or g[1] != 14:
        sys.exit("spec.json has no 14-value proprio group `tcp_pose`: this task needs it (see the task README)")
    rows = list(csv.reader(open(os.path.join(a.trial, "proprio.csv"))))
    head, body = rows[0], rows[1:]
    if len(body) < 2:
        sys.exit("proprio.csv needs a start row and an end row")
    c0 = head.index(spec["proprio_layout"][g[0]])                 # first tcp_pose column (after t, step)
    res = check([float(v) for v in body[0][c0:c0 + 14]], [float(v) for v in body[-1][c0:c0 + 14]])
    print(json.dumps(res, indent=1))
    sys.exit(0 if res["arms_back"] else 1)


if __name__ == "__main__":
    main()
