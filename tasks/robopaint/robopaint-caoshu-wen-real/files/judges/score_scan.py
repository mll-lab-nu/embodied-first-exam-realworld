#!/usr/bin/env python3
"""score_scan.py: score a real scan (or a straight-down photo) of the RoboPaint main sheet with the benchmark's own picture rule.

    python score_scan.py --scan trial_017.png --instance instance.json [--strokes 5] [--out out_dir]

Input: an image of the whole main sheet (227.18 mm square) carrying the four printed corner marks of `corner_marks_A3.pdf`
(square rings: the large one at the sheet's far-left corner, three small ones at the other corners). A flatbed scan (A3,
600 dpi, colour, no auto-enhancement) is best; a sharp photo taken straight down also works. The sheet may lie at any
position and rotation; the image must not be mirrored.

Steps (only the first three are new; the metrics are the released scorer's own functions, rcb_brush_score.py):
  1. find the four corner marks (dark square rings: one hole of about a quarter of the ring's area, concentric), keep the four
     that form the best square, order them by the large mark (sheet origin) and the image's handedness;
  2. rectify: the homography from the marks' known sheet positions to the image, sampled onto the 1024 x 1024 sheet raster of
     the task (0.2219 mm/px; image top = the sheet's far edge, image left = the robot's left), with an anti-alias blur matched
     to the scan's resolution;
  3. normalise the colour: divide out uneven lighting (a 15 mm grey closing of each channel, smoothed), measure blank paper
     P and solid ink K on the sheet itself, ink coverage c = clip(((P - I) . (P - K)) / |P - K|^2, 0, 1) (the released colour
     model); the four corner-mark zones (16 mm squares, far from the character) are set to blank paper;
  4. write that coverage as a canvas in the simulator's paper / ink colours (rectified_canvas.png) and score it exactly as the
     released `rcb_brush_score.py score` does: load_truth + the same colour-to-coverage formula + score_ink (registration by
     the best translation within 5 mm, IoU, boundary F, per-stroke coverage, stray ink); with --strokes N (the strokes counted
     by the graders from the video) also the released is_success and final_reward.

Outputs (--out, default next to the scan): result.json, rectified_scan.png (the sheet raster as scanned, colour-normalised),
rectified_canvas.png, overlay.png (black = both, green = target ink missing, red = ink off the target, before the shift).
Needs Python 3.9+, numpy, scipy, Pillow, svgpathtools; rcb_brush_score.py and rcb_brush.py next to this file (no simulator).
"""
from __future__ import annotations
import argparse, itertools, json, os, sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
Image.MAX_IMAGE_PIXELS = None

SHEET_MM = 227.1845            # the main sheet (instance sheets[0]: 1024 px x px_m)
MARK_INSET_MM = 8.0            # every mark's centre lies 8 mm from the two nearest sheet edges
MARK_OUTER_MM = {"origin": 10.0, "other": 8.0}   # outer side; the hole is half of it (a quarter of the area)
MASK_MM = 16.0                 # corner zones not scored (the marks; the character is > 60 mm away)
CLOSE_MM, SMOOTH_MM = 15.0, 8.0


def mark_centres_mm(L: float = SHEET_MM) -> np.ndarray:
    """Sheet-frame mark centres (X right, Y towards the robot, origin = far-left corner): origin, far-right, near-left, near-right."""
    m = MARK_INSET_MM
    return np.array([[m, m], [L - m, m], [m, L - m], [L - m, L - m]], float)


def otsu(v: np.ndarray) -> float:
    h, e = np.histogram(v, bins=256, range=(0.0, 1.0))
    c = (e[:-1] + e[1:]) / 2; w = np.cumsum(h); w2 = w[-1] - w
    m1 = np.cumsum(h * c); mt = m1[-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        var = (mt * w - m1 * w[-1]) ** 2 / (w * w2)
    var[~np.isfinite(var)] = 0
    return float(c[int(np.argmax(var))])


def find_marks(rgb: np.ndarray) -> tuple[np.ndarray, dict]:
    """Image (col, row) centres of the 4 corner marks in sheet order (origin, far-right, near-left, near-right) + diagnostics."""
    lum = rgb.mean(-1)
    step = max(1, int(round(max(lum.shape) / 3000)))          # find on a reduced image, refine at full resolution
    small = lum[::step, ::step]
    dark = small < otsu(small[::2, ::2].ravel())
    lab, n = ndimage.label(dark)
    cands = []
    for k, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == k
        a = int(comp.sum())
        if a < 30:
            continue
        filled = ndimage.binary_fill_holes(comp)
        hole = filled & ~comp
        af, ah = int(filled.sum()), int(hole.sum())
        if ah == 0 or not 0.12 <= ah / af <= 0.40:
            continue
        hl, hn = ndimage.label(hole)
        if hn != 1:
            continue
        cf = np.array(ndimage.center_of_mass(filled)); ch = np.array(ndimage.center_of_mass(hole))
        if np.hypot(*(cf - ch)) > 0.12 * np.sqrt(af):
            continue
        h, w = comp.shape
        if not 0.5 <= h / w <= 2.0 or af / (h * w) < 0.45:     # square-ish (a rotated square fills >= 50 % of its box)
            continue
        cands.append({"rc": (cf + [sl[0].start, sl[1].start]) * step, "area": af * step * step, "sl": sl})
    if len(cands) < 4:
        raise SystemExit(f"found {len(cands)} corner marks (need 4): is the whole sheet in the image, marks printed, image sharp?")
    best = None
    for quad in itertools.combinations(range(len(cands)), 4):
        P = np.array([cands[i]["rc"][::-1] for i in quad])          # (x=col, y=row)
        d = sorted(np.hypot(*(P[i] - P[j])) for i, j in itertools.combinations(range(4), 2))
        side, diag = np.mean(d[:4]), np.mean(d[4:])
        err = (np.ptp(d[:4]) + np.ptp(d[4:])) / side + abs(diag / side - np.sqrt(2))
        if best is None or err < best[0]:
            best = (err, quad, side)
    err, quad, side = best
    areas = np.array([cands[i]["area"] for i in quad])
    oi = int(np.argmax(areas))
    if areas[oi] / np.median(np.delete(areas, oi)) < 1.25:
        raise SystemExit("cannot tell the large (origin) corner mark from the others")
    P = {i: np.array(cands[q]["rc"][::-1], float) for i, q in enumerate(quad)}
    o = P[oi]; rest = [i for i in range(4) if i != oi]
    far = max(rest, key=lambda i: np.hypot(*(P[i] - o)))
    a, b = [i for i in rest if i != far]
    u, v = P[a] - o, P[b] - o
    cr = u[0] * v[1] - u[1] * v[0]
    xi, yi = (a, b) if cr > 0 else (b, a)        # image rows grow downwards: X then Y is clockwise on the image (not mirrored)
    order = [oi, xi, yi, far]
    pts = np.array([refine_centre(lum, P[i], side / (SHEET_MM - 2 * MARK_INSET_MM)) for i in order])
    return pts, {"square_error": round(float(err), 4), "px_per_mm": round(float(side / (SHEET_MM - 2 * MARK_INSET_MM)), 3),
                 "area_ratio_origin": round(float(areas[oi] / np.median(np.delete(areas, oi))), 3), "candidates": len(cands)}


def refine_centre(lum: np.ndarray, xy: np.ndarray, ppm: float) -> np.ndarray:
    """Darkness-weighted centroid of the ring around a mark's rough centre (sub-pixel; the ring is symmetric about its centre).
    The window (+-6.5 mm) stays inside the sheet (the centre is 8 mm from its edges), so a dark background never enters."""
    r = int(np.ceil(ppm * 6.5))
    x0, y0 = int(round(xy[0])), int(round(xy[1]))
    sl = (slice(max(0, y0 - r), y0 + r + 1), slice(max(0, x0 - r), x0 + r + 1))
    w = lum[sl]
    hi, lo = np.percentile(w, 95), np.percentile(w, 2)
    wt = np.clip((hi - w) / max(hi - lo, 1e-6), 0, 1)
    lab, n = ndimage.label(wt > 0.5)
    cy, cx = y0 - sl[0].start, x0 - sl[1].start
    ring = np.zeros_like(wt, bool)
    for k in range(1, n + 1):
        f = ndimage.binary_fill_holes(lab == k)
        if f[min(cy, f.shape[0] - 1), min(cx, f.shape[1] - 1)]:
            ring = f; break
    if not ring.any():
        raise SystemExit("a corner mark could not be measured (blurred or partly cut off?)")
    wt = wt * ndimage.binary_dilation(ring, iterations=2)
    yy, xx = np.mgrid[sl]
    s = wt.sum()
    return np.array([(xx * wt).sum() / s, (yy * wt).sum() / s])


def homography(src: np.ndarray, dst: np.ndarray) -> np.ndarray:
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    _, _, Vt = np.linalg.svd(np.asarray(A, float))
    H = Vt[-1].reshape(3, 3)
    return H / H[2, 2]


def rectify(rgb: np.ndarray, H: np.ndarray, n: int, px_mm: float, ppm: float) -> np.ndarray:
    g = (np.arange(n) + 0.5) * px_mm
    X, Y = np.meshgrid(g, g)
    q = H @ np.stack([X.ravel(), Y.ravel(), np.ones(X.size)])
    cx, cy = (q[0] / q[2]).reshape(n, n), (q[1] / q[2]).reshape(n, n)
    pad = int(4 * ppm) + 4
    r0, r1 = max(0, int(cy.min()) - pad), min(rgb.shape[0], int(cy.max()) + pad)
    c0, c1 = max(0, int(cx.min()) - pad), min(rgb.shape[1], int(cx.max()) + pad)
    crop = rgb[r0:r1, c0:c1].astype(np.float32)
    sigma = 0.45 * px_mm * ppm                  # source pixels per output pixel x 0.45: an area-like average, no aliasing
    out = np.empty((n, n, 3), np.float32)
    for ch in range(3):
        src = ndimage.gaussian_filter(crop[..., ch], sigma) if sigma > 0.5 else crop[..., ch]
        out[..., ch] = ndimage.map_coordinates(src, [cy - r0, cx - c0], order=1, mode="nearest")
    return out


def normalise(img: np.ndarray, px_mm: float, mask_px: int):
    """Flat-field each channel by its paper level (grey closing removes the ink, then smoothing), measure P and K, coverage."""
    k = int(round(CLOSE_MM / px_mm)) | 1
    flat = np.empty_like(img)
    for ch in range(3):
        bg = ndimage.grey_closing(img[..., ch], size=(k, k))
        bg = ndimage.gaussian_filter(bg, SMOOTH_MM / px_mm)
        flat[..., ch] = img[..., ch] / np.maximum(bg, 1e-3)
    n = img.shape[0]
    zone = np.ones((n, n), bool)
    for r in (slice(0, mask_px), slice(n - mask_px, n)):
        for c in (slice(0, mask_px), slice(n - mask_px, n)):
            zone[r, c] = False
    lum = flat.mean(-1)
    P = np.median(flat[zone & (lum > 0.85)], axis=0)
    t = 0.5 * (1.0 + float(np.percentile(lum[zone], 0.5)))
    core = zone & (lum < min(t, 0.6))
    if core.sum() >= 400:
        dk = flat[core]
        K = np.median(dk[dk.mean(-1) <= np.median(dk.mean(-1))], axis=0)
        ksrc = "ink"
    else:                                      # (almost) no ink on the sheet: the printed marks' black
        K = np.median(flat[~zone][flat[~zone].mean(-1) < 0.5], axis=0) if (flat[~zone].mean(-1) < 0.5).sum() > 50 else np.zeros(3)
        ksrc = "corner marks"
    d = P - K
    cov = np.clip(((P - flat) * d).sum(-1) / max(float((d * d).sum()), 1e-6), 0, 1).astype(np.float32)
    cov[~zone] = 0.0
    return flat, cov, {"paper_rgb_rel": np.round(P, 4).tolist(), "ink_rgb_rel": np.round(K, 4).tolist(), "ink_colour_from": ksrc}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scan", required=True); ap.add_argument("--instance", required=True, help="the graders' instance.json (target.png next to it)")
    ap.add_argument("--strokes", type=int, help="strokes on the main sheet counted by the graders (enables the full verdict)")
    ap.add_argument("--out", help="output directory (default: <scan>_score/)")
    a = ap.parse_args()
    import rcb_brush as R
    import rcb_brush_score as G
    inst = json.load(open(a.instance))
    sheets = R.sheets_from_inst(inst); main_sheet = sheets["main"]
    n = int(inst["sheets"][0]["rows"]); px_mm = float(inst["sheets"][0]["px_m"]) * 1000.0
    out = a.out or os.path.splitext(a.scan)[0] + "_score"
    os.makedirs(out, exist_ok=True)
    rgb = np.asarray(Image.open(a.scan).convert("RGB"), np.float32) / 255.0
    pts, diag = find_marks(rgb)
    H = homography(mark_centres_mm(n * px_mm), pts)
    ppm = diag["px_per_mm"]
    img = rectify(rgb, H, n, px_mm, ppm)
    flat, cov, col = normalise(img, px_mm, int(round(MASK_MM / px_mm)))
    paper, ink = np.asarray(R.PAPER_RGB), np.asarray(R.INK_RGB)
    canvas = np.clip(np.round((paper + cov[..., None] * (ink - paper)) * 255), 0, 255).astype(np.uint8)
    Image.fromarray(canvas).save(os.path.join(out, "rectified_canvas.png"))
    Image.fromarray(np.clip(np.round(flat / np.maximum(flat.max(), 1) * 255), 0, 255).astype(np.uint8)).save(os.path.join(out, "rectified_scan.png"))
    # ---- the released scorer, exactly as `rcb_brush_score.py score --canvas rectified_canvas.png`
    base = os.path.dirname(os.path.abspath(a.instance))
    tgt = G.load_truth(inst, main_sheet, base, R.TargetPicture(os.path.join(base, inst["target"]["image"])))
    im = np.asarray(Image.open(os.path.join(out, "rectified_canvas.png")).convert("RGB"), np.float64) / 255.0
    c2 = np.clip(((paper - im) * (paper - ink)).sum(-1) / ((paper - ink) ** 2).sum(), 0.0, 1.0).astype(np.float32)
    cfg = inst["target"]["success"]
    m = G.score_ink(c2, tgt, None, cfg=cfg)
    picture_ok = bool(m["iou"] >= cfg["iou"] and m["boundary_f"] >= cfg["boundary_f"]
                      and m["min_stroke_coverage"] >= cfg["min_stroke_coverage"] and m["stray_frac"] <= cfg["max_stray_frac"])
    res = {"scan": os.path.basename(a.scan), "picture_rule_ok": picture_ok,
           "thresholds": {k: cfg[k] for k in ("iou", "boundary_f", "min_stroke_coverage", "max_stray_frac", "register_mm", "max_strokes")},
           "metrics": m, "rectification": {**diag, "dpi_estimate": round(diag["px_per_mm"] * 25.4)}, "colour": col}
    if a.strokes is not None:
        m2 = dict(m, n_strokes=float(a.strokes), max_strokes=float(cfg["max_strokes"]), stroke_count_ok=float(a.strokes <= cfg["max_strokes"]))
        res["strokes_counted"] = a.strokes
        res["success_picture_and_count"] = G.is_success(m2, cfg)
        res["final_reward"] = G.final_reward(m2)
    warn = []
    if res["rectification"]["dpi_estimate"] < 250:
        warn.append("resolution under 250 dpi: scan at 600 dpi")
    if diag["square_error"] > 0.03:
        warn.append("the corner marks are far from a square: strong perspective or a wrong mark picked; check overlay.png")
    if m.get("register_at_edge"):
        warn.append("the best shift lies at the 5 mm limit: the sheet was misplaced by more than 5 mm (no shift applied)")
    res["warnings"] = warn
    T = tgt.mask; I = c2 >= 0.5
    ov = np.full((n, n, 3), 255, np.uint8); ov[T & I] = (20, 20, 20); ov[T & ~I] = (40, 170, 60); ov[~T & I] = (215, 40, 40)
    Image.fromarray(ov).save(os.path.join(out, "overlay.png"))
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1)
    keys = ("iou", "boundary_f", "min_stroke_coverage", "stray_frac", "register_dx_mm", "register_dy_mm")
    print(json.dumps({"picture_rule_ok": picture_ok, **{k: m.get(k) for k in keys}, "dpi": res["rectification"]["dpi_estimate"],
                      **({"success": res["success_picture_and_count"]} if a.strokes is not None else {}), "warnings": warn}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
