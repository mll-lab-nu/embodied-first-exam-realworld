#!/usr/bin/env python3
"""swap blocks: where the blocks rest, the moves, the button presses, and whether they came in the right order.

From a trial folder it reads:
- the top camera's recording `video/<camera>.mjpeg` (+ `.jsonl`): in each sampled frame it finds the layout sheet's four
  ArUco markers (4x4, DICT_4X4_50, ids 0-3), maps the image onto the table, finds the red blocks and fits each one's
  outline (a cube seen from a camera `--cam-height-mm` above the table, looking straight down), and decides which mats
  hold a block: centre within 22 mm of the mat's centre, horizontally;
- `press_log.csv` from the button logger (columns `t`, `board_ms`, `event` = down | up; `t` on the robot PC's clock);
- `events.jsonl`: the episode runs from the operator's "Reset done" to `episode_end`.

It then lists the moves (a block leaves one mat and comes to rest on another) and the presses, and checks the plain
order: move, press, move, press, move, press; the three moves are (1) one block onto the empty mat, (2) the other block
onto the first block's start mat, (3) the first block onto the second block's start mat; exactly 3 presses in the
episode, the button released at the end. It does NOT judge lifting (each move must lift the block clear; front camera)
or the arms (arms_back_check.py). The judges confirm every item on the recordings.

Usage:
  python3 swap_check.py <trial folder> --camera w_top [--every 0.4] [--cam-height-mm 1000] [--block-mm 35]
                        [--mat-mm 5] [--button-mm 60]
  python3 swap_check.py --image frame.jpg [same options]        one frame: which mats hold a block
Prints JSON; exit code 0 = the order and the end state are right (`order_ok`), 1 = not (`order_wrong`), 2 = cannot be
checked (`unmeasured`: judge by eye; `void`: no press logged and a logger test press missing).
Needs: pip install numpy opencv-python   (OpenCV 4.7 or newer)
"""
import argparse, csv, json, math, os, sys
import cv2
import numpy as np

ON_MAT_MM = 22.0
BLOCK, MAT_T = 35.0, 5.0
SHEET = (420.0, 297.0); MARK = 36.0; INSET = 10.0
SHEET_CENTRE = (0.0, -200.0)                                 # on the table
MATS = {"L": (-115.0, 0.0), "M": (0.0, 0.0), "R": (115.0, 0.0)}   # sheet frame
BUTTON = (0.0, -100.0); BUTTON_MASK_R = 42.0                 # sheet frame; red there is the button, not a block
MPP = 0.5
ROI = (-210.0, 210.0, -148.5, 148.5)


def marker_corners_mm(j):
    ax, ay = SHEET[0] / 2 - INSET - MARK / 2, SHEET[1] / 2 - INSET - MARK / 2
    cx, cy = [(-ax, ay), (ax, ay), (ax, -ay), (-ax, -ay)][j]; h = MARK / 2
    return np.array([[cx - h, cy + h], [cx + h, cy + h], [cx + h, cy - h], [cx - h, cy - h]], float)


def homography(img):
    det = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50), cv2.aruco.DetectorParameters())
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = det.detectMarkers(gray)
    found = [(int(i), c.reshape(4, 2)) for c, i in zip(corners, ids.ravel())] if ids is not None else []
    found = [(i, c) for i, c in found if i < 4]
    if not found:
        return None, 0
    src = cv2.cornerSubPix(gray, np.concatenate([c for _, c in found]).astype(np.float32).reshape(-1, 1, 2), (5, 5), (-1, -1),
                           (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.01)).reshape(-1, 2)
    dst = np.concatenate([marker_corners_mm(i) for i, _ in found]).astype(np.float32)
    return cv2.findHomography(dst, src, 0)[0], len(found)


def to_px(P, org):
    return np.stack([(P[:, 0] - org[0]) / MPP, (org[1] - P[:, 1]) / MPP], 1)


def square(x, y, a):
    half = BLOCK / 2; c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return np.array([[-half, -half], [half, -half], [half, half], [-half, half]]) @ np.array([[c, -s], [s, c]]).T + [x, y]


def blocks_in(img, H, nadir, cam_h):
    """Fitted blocks in one frame: [{"xy": sheet mm, "iou": ...}]."""
    x0, x1, y0, y1 = ROI; w, h = int((x1 - x0) / MPP), int((y1 - y0) / MPP); org = (x0, y1)
    G = np.array([[MPP, 0, x0], [0, -MPP, y1], [0, 0, 1]])
    rect = cv2.warpPerspective(img, H @ G, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(0, 0, 0))
    hsv = cv2.cvtColor(rect, cv2.COLOR_BGR2HSV)
    red = (((hsv[..., 0] <= 10) | (hsv[..., 0] >= 170)) & (hsv[..., 1] >= 90) & (hsv[..., 2] >= 50)).astype(np.uint8)
    q = to_px(np.array([BUTTON]), org)[0]
    cv2.circle(red, (int(q[0]), int(q[1])), int(BUTTON_MASK_R / MPP), 0, -1)
    red = cv2.morphologyEx(red, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    known = ((hsv[..., 2] >= 60) | (red > 0)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(red, 8)
    out = []
    for k in range(1, n):
        area = st[k, cv2.CC_STAT_AREA] * MPP * MPP
        if area < 0.4 * BLOCK * BLOCK:
            continue
        if area > 2.0 * BLOCK * BLOCK:
            return None                                              # two blocks seen as one: skip this frame
        ys, xs = np.nonzero(lab == k)
        r0, r1, q0, q1 = max(0, ys.min() - 40), ys.max() + 40, max(0, xs.min() - 40), xs.max() + 40
        obs = (lab[r0:r1, q0:q1] == k).astype(np.uint8); kn = known[r0:r1, q0:q1]
        o2 = (org[0] + q0 * MPP, org[1] - r0 * MPP)
        (cx, cy), _, ang = cv2.minAreaRect(np.stack([xs, ys], 1).astype(np.float32))
        p = np.array([org[0] + cx * MPP, org[1] - cy * MPP, -ang % 90])

        def score(p):
            sil = np.zeros(obs.shape, np.uint8)
            for z in np.linspace(MAT_T, MAT_T + BLOCK, 6):           # resting on a mat: from 5 to 40 mm up
                P = nadir + (square(*p) - nadir) * cam_h / (cam_h - z)
                cv2.fillPoly(sil, [np.round(to_px(P, o2) * 16).astype(np.int32)], 1, shift=4)
            return np.count_nonzero(sil & obs & kn) / max(1, np.count_nonzero((sil | obs) & kn))

        f = score(p); step = np.array([2.0, 2.0, 4.0])
        while step[0] > 0.1:
            moved = False
            for i in range(3):
                for d in (1, -1):
                    qq = p.copy(); qq[i] += d * step[i]; g = score(qq)
                    if g > f:
                        p, f, moved = qq, g, True
            if not moved:
                step /= 2
        out.append({"xy": [round(p[0], 1), round(p[1], 1)], "iou": round(f, 3)})
    return out


def occupancy(blocks):
    """mat -> distance (mm) of the block resting on it; blocks on no mat."""
    occ, off = {}, []
    for b in blocks:
        m = min(MATS, key=lambda k: math.dist(b["xy"], MATS[k])); d = math.dist(b["xy"], MATS[m])
        if d < ON_MAT_MM and b["iou"] >= 0.75:
            occ[m] = round(d, 1)
        else:
            off.append(b)
    return occ, off


def frames(trial, cam):
    idx = [json.loads(l) for l in open(os.path.join(trial, "video", f"{cam}.jsonl")) if l.strip()]
    f = open(os.path.join(trial, "video", f"{cam}.mjpeg"), "rb")
    for e in idx:
        f.seek(e["off"]); yield e["t"], cv2.imdecode(np.frombuffer(f.read(e["len"]), np.uint8), cv2.IMREAD_COLOR)


def main():
    global BLOCK, MAT_T, BUTTON_MASK_R
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial", nargs="?"); ap.add_argument("--camera", default="w_top"); ap.add_argument("--image")
    ap.add_argument("--every", type=float, default=0.4, help="seconds between the frames looked at")
    ap.add_argument("--cam-height-mm", type=float, default=1000.0)
    ap.add_argument("--block-mm", type=float, default=BLOCK, help="the blocks' edge length")
    ap.add_argument("--mat-mm", type=float, default=MAT_T, help="the mats' thickness")
    ap.add_argument("--button-mm", type=float, default=60.0, help="the button cap's diameter")
    a = ap.parse_args()
    BLOCK, MAT_T, BUTTON_MASK_R = a.block_mm, a.mat_mm, a.button_mm / 2 + 12

    def done(res, code):
        print(json.dumps(res, indent=1)); sys.exit(code)

    def nadir_of(img, H):
        c = np.linalg.solve(H, [img.shape[1] / 2, img.shape[0] / 2, 1.0]); return c[:2] / c[2]

    if a.image:
        img = cv2.imread(a.image, cv2.IMREAD_COLOR)
        H, n = homography(img)
        if H is None:
            done({"verdict": "unmeasured", "reason": "no layout-sheet marker found"}, 2)
        bl = blocks_in(img, H, nadir_of(img, H), a.cam_height_mm)
        if bl is None:
            done({"markers_found": n, "verdict": "unmeasured", "reason": "two blocks touch in this view; judge by eye"}, 2)
        occ, off = occupancy(bl)
        done({"markers_found": n, "blocks": bl, "on_mats": occ,
              "off_mats": [b["xy"] for b in off], "empty_mats": [m for m in MATS if m not in occ]}, 0)
    if not a.trial:
        sys.exit("give a trial folder or --image")

    ev = [json.loads(l) for l in open(os.path.join(a.trial, "events.jsonl")) if l.strip()]
    t_end = next((e["t"] for e in ev if e.get("ev") == "episode_end"), None)
    starts = [e["t"] for e in ev if e.get("ev") == "operator" and e.get("kind") == "reset_done" and (t_end is None or e["t"] <= t_end)]
    if t_end is None or not starts:
        done({"verdict": "unmeasured", "reason": "events.jsonl has no 'Reset done' and episode_end"}, 2)
    t0 = starts[-1]; res = {"episode_s": round(t_end - t0, 1)}

    # ---- presses
    p = os.path.join(a.trial, "press_log.csv")
    if not os.path.exists(p):
        done({**res, "verdict": "unmeasured", "reason": "press_log.csv is missing: the presses cannot be counted"}, 2)
    log = sorted((float(r["t"]), r["event"].strip()) for r in csv.DictReader(open(p)) if (r.get("t") or "").strip())
    downs = [t for t, e in log if e == "down" and t0 <= t <= t_end]
    last = [e for t, e in log if t <= t_end]
    held = bool(last) and last[-1] == "down"
    test_before = [t for t, e in log if e == "down" and t < t0]; test_after = [t for t, e in log if e == "down" and t > t_end]
    res.update(presses_s=[round(t - t0, 1) for t in downs], button_held_at_end=held,
               logger_test_press_before=bool(test_before), logger_test_press_after=bool(test_after))
    if not downs and not (test_before and test_after):
        done({**res, "verdict": "void", "reason": "no press logged and a logger test press is missing: the log proves nothing"}, 2)

    # ---- occupancy timeline (the camera and the sheet do not move: one homography from the first good frame)
    H = None; states = []; nxt = -1e18
    for t, img in frames(a.trial, a.camera):
        if t < t0 - 1 or t < nxt:
            continue
        nxt = t + a.every
        if H is None:
            H, nm = homography(img)
            if H is None or nm < 2:
                H = None; continue
            nadir = nadir_of(img, H); res["markers_found"] = nm
        bl = blocks_in(img, H, nadir, a.cam_height_mm)
        if bl is None:
            continue
        occ, off = occupancy(bl)
        states.append((t, frozenset(occ), occ, len(off)))
    if H is None or not states:
        done({**res, "verdict": "unmeasured", "reason": "the layout sheet's markers are not visible in the top camera"}, 2)
    # stable states: the same occupancy in 3 samples in a row
    stable = []
    for i in range(len(states) - 2):
        if states[i][1] == states[i + 1][1] == states[i + 2][1] and (not stable or stable[-1][1] != states[i][1]):
            stable.append(states[i])
    s0 = [s for s in stable if s[0] <= t0 + 2] or stable[:1]
    start = s0[-1][1]
    if len(start) != 2:
        done({**res, "verdict": "unmeasured", "reason": f"at the start the blocks are not on two mats: {sorted(start)}"}, 2)
    who = {m: f"block from {m}" for m in start}; empty = next(m for m in MATS if m not in start)
    moves, hand, prev, notes = [], None, start, []
    for t, occ, d, n_off in stable:
        if t <= s0[-1][0]:
            continue
        gone, came = prev - occ, occ - prev
        for m in gone:
            hand = (who.pop(m), m, t) if hand is None else hand
            if len(gone) > 1:
                notes.append(f"{round(t - t0, 1)} s: two mats emptied at once")
        for m in came:
            if hand is not None and hand[1] == m:                   # back on the mat it left: hidden for a moment, or put back
                who[m] = hand[0]; hand = None
                continue
            if hand is None:
                notes.append(f"{round(t - t0, 1)} s: a block appeared on mat {m} without leaving another mat"); who[m] = "unknown block"
                continue
            who[m] = hand[0]; moves.append({"block": hand[0], "from": hand[1], "to": m, "lift_s": round(hand[2] - t0, 1), "rest_s": round(t - t0, 1)}); hand = None
        prev = occ
    t_last, occ_end, dist_end, off_end = states[-1]
    res.update(start_mats=sorted(start), empty_mat=empty, moves=moves,
               end={"on_mats": {m: {"block": who.get(m), "centre_offset_mm": dist_end[m]} for m in sorted(occ_end)},
                    "blocks_off_mats": off_end, "frame_s": round(t_last - t0, 1)}, notes=notes)

    # ---- the plain order
    why = []
    a_, b_ = sorted(start)
    if len(moves) != 3:
        why.append(f"{len(moves)} moves seen, 3 needed")
    else:
        m1, m2, m3 = moves
        first, first_mat = m1["block"], m1["from"]; second_mat = b_ if first_mat == a_ else a_
        if m1["to"] != empty: why.append("move 1 does not go to the empty mat")
        if not (m2["from"] == second_mat and m2["to"] == first_mat): why.append("move 2 is not the other block onto the first block's mat")
        if not (m3["block"] == first and m3["from"] == empty and m3["to"] == second_mat): why.append("move 3 is not the first block onto the second block's mat")
        bounds = [(m1["rest_s"], m2["lift_s"]), (m2["rest_s"], m3["lift_s"]), (m3["rest_s"], res["episode_s"] + 0.01)]
        ps = res["presses_s"]
        for i, (lo, hi) in enumerate(bounds):
            if sum(lo - 1.0 <= x <= hi + 1.0 for x in ps) != 1:     # 1 s: the sampling of the top camera
                why.append(f"not exactly one press between the end of move {i + 1} and " + ("the next move" if i < 2 else "the end"))
    if len(res["presses_s"]) != 3: why.append(f"{len(res['presses_s'])} presses in the episode, exactly 3 needed")
    if held: why.append("the button is held down at the end")
    swapped = occ_end == start and all(who.get(m) == f"block from {o}" for m, o in ((a_, b_), (b_, a_)))
    if not swapped: why.append("at the end the blocks are not swapped on their mats")
    res["swapped_at_end"] = swapped
    if not (test_before and test_after):
        res["warning"] = "a logger test press is missing (before the start or after the end, SOP section 3)"
    done({**res, "verdict": "order_ok" if not why else "order_wrong", "problems": why}, 0 if not why else 1)


if __name__ == "__main__":
    main()
