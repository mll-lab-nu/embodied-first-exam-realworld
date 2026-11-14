#!/usr/bin/env python3
"""cover_blocks state 6, arm part: RoboDojo's all_robot_back_to_origin, applied to a real-robot proprio log.

Each arm's link6 (end-effector) pose at the judged moment must be within 0.15 m of its pose at the start of the episode
on EACH of x, y and z separately, and within 20 deg of the start orientation (RoboDojo func_parser.all_robot_back_to_origin
with pos_threshold = 0.15, rot_threshold = 20, as the EFE sim instruction states).

Input: the bridge's proprio log as .npy or .csv, shape (N, 58), columns in the eai-standard/2.2 RoboDojo layout
(tcp_pose = columns 14..27: left x y z qw qx qy qz, then right). Row 0 = episode start (before the first /submit);
--row selects the judged row (default: last).  Usage:  python3 arms_back_check.py proprio.npy [--row K]
"""
import argparse, json, numpy as np

POS_TOL_M, ROT_TOL_DEG = 0.15, 20.0

def quat_angle_deg(q1, q2):
    q1, q2 = np.asarray(q1, float), np.asarray(q2, float)
    q1, q2 = q1 / np.linalg.norm(q1), q2 / np.linalg.norm(q2)
    d = min(1.0, abs(float(np.dot(q1, q2))))          # q and -q are the same rotation
    return float(np.degrees(2.0 * np.arccos(d)))

def check(start_row, end_row):
    out = {}
    for k, arm in enumerate(("left", "right")):
        s = np.asarray(start_row[14 + 7 * k: 21 + 7 * k], float); e = np.asarray(end_row[14 + 7 * k: 21 + 7 * k], float)
        dpos = (e[:3] - s[:3]).tolist(); ang = quat_angle_deg(s[3:], e[3:])
        ok = all(abs(v) <= POS_TOL_M for v in dpos) and ang <= ROT_TOL_DEG
        out[arm] = {"dxyz_m": [round(v, 4) for v in dpos], "rot_deg": round(ang, 2), "ok": ok}
    out["arms_back"] = out["left"]["ok"] and out["right"]["ok"]
    return out

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("log"); ap.add_argument("--row", type=int, default=-1); a = ap.parse_args()
    P = np.load(a.log) if a.log.endswith(".npy") else np.loadtxt(a.log, delimiter=",", ndmin=2)
    assert P.shape[1] >= 28, f"expected the 58-column proprio layout, got {P.shape}"
    print(json.dumps(check(P[0], P[a.row]), indent=1))
