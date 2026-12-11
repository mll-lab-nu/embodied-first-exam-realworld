#!/usr/bin/env python3
"""path_rules.py: count the strokes on the main sheet and check the path rules, from a trial's robot record.

    python3 path_rules.py --trial <data>/<trial id> --instance instance.json --surface-z 0.3 [--episode N] [--out result_path.json]

Reads the trial folder's proprio.csv (the robot state at every control period of motion) and spec.json (which columns
hold the brush-tip pose, `tcp_pose`). With resets, events.jsonl splits the trial into episodes at each `reset_done`:
--episode N takes episode N (1 = the first); the default is the last one, the judged episode. The rules and the brush
model come from instance.json ("target"/"success" and "brush"). --surface-z is the main sheet's surface height in mm
(the site table's `paper.surface_z_mm`).

Definitions (task frame of the SOP, mm):
  press      = surface_z - tip z (how far the tip of the unbent tuft is below the paper surface).
  contact    = the tip over the main sheet (|x|, |y| <= half the sheet side) with a press of at least CONTACT_MM. Below that
               press the model's mark is under 0.3 mm wide, and the TCP calibration allows 0.3 mm of error.
  stroke     = a run of consecutive samples in contact. Two runs are one stroke when, between them, the tip never rose to
               the paper surface and moved less than `stroke_gap_mm` (a light press, not a lift). A stroke longer than
               `max_stroke_path_mm` counts once per started `max_stroke_path_mm`.
  path_mm    = the tip's x-y path between consecutive samples in contact, summed over all strokes (as in the
               simulation's rules).
  mark width = the brush model's width at each segment's mean press (width_cm of instance "brush", saturating at
               z_max_cm), averaged along the path: mark_width_mm = sum(width * segment) / path_mm. The simulation measures
               the inked area instead; the model reads 20-25 % wider on the reference solutions, which only matters far
               from the colouring-in limit.
  colouring in = path_mm > max_path_mm and mark_width_mm < min_mark_width_mm.
  scrubbing  = strokes whose path is longer than max_scribble x their own x-y bounding-box diagonal (at least
               scribble_min_mm) hold more than max_scribble_share of path_mm.
The marks on the practice sheet and in the ink dish never count. Needs Python 3.8+ and numpy.
"""
from __future__ import annotations
import argparse, csv, json, math, os, sys

import numpy as np

CONTACT_MM = 0.5


def episode_starts(trial: str) -> list:
    """Wall times at which each episode after the first begins (the `reset_done` events of events.jsonl)."""
    path = os.path.join(trial, "events.jsonl")
    if not os.path.exists(path):
        return []
    evs = [json.loads(ln) for ln in open(path) if ln.strip()]
    return [float(e["t"]) for e in evs if e.get("ev") == "reset_done"]


def load_tip(trial: str, episode: int | None = None):
    """(t, x, y, z) of the brush tip in mm, from proprio.csv; columns from spec.json's proprio_groups (or brush_tip_x/y/z);
    only the rows of `episode` (1-based; None = the last episode)."""
    with open(os.path.join(trial, "proprio.csv"), newline="") as f:
        rows = list(csv.reader(f))
    head, body = rows[0], [r for r in rows[1:] if r]
    cols = None
    spec_path = os.path.join(trial, "spec.json")
    if os.path.exists(spec_path):
        g = (json.load(open(spec_path)).get("proprio_groups") or {}).get("tcp_pose")
        if g:
            cols = [2 + g[0] + i for i in range(3)]          # proprio.csv = t, step, then the proprio_layout names
    if cols is None:
        cols = [head.index(n) for n in ("brush_tip_x", "brush_tip_y", "brush_tip_z")]
    a = np.array([[float(r[0])] + [float(r[c]) for c in cols] for r in body])
    bounds = [-math.inf] + episode_starts(trial) + [math.inf]
    k = len(bounds) - 1 if episode is None else episode
    if not 1 <= k <= len(bounds) - 1:
        sys.exit(f"episode {episode}: the trial has {len(bounds) - 1}")
    a = a[(a[:, 0] >= bounds[k - 1]) & (a[:, 0] < bounds[k])]
    return a[:, 0], a[:, 1] * 1000.0, a[:, 2] * 1000.0, a[:, 3] * 1000.0


def width_mm(press: np.ndarray, brush: dict) -> np.ndarray:
    a, b = brush["width_cm"]
    p_cm = np.clip(press / 10.0, 0.0, brush["z_max_cm"])
    return np.clip(10.0 * (a * p_cm + b), 0.0, None)


def analyse(t, x, y, z, rules: dict, brush: dict, half_mm: float, surface_z: float) -> dict:
    press = surface_z - z
    over = (np.abs(x) <= half_mm) & (np.abs(y) <= half_mm)
    contact = over & (press >= CONTACT_MM)
    runs, i, n = [], 0, len(t)
    while i < n:
        if contact[i]:
            j = i
            while j + 1 < n and contact[j + 1]:
                j += 1
            runs.append([i, j]); i = j + 1
        else:
            i += 1
    strokes = []                                            # merge runs joined by a light press (no lift, short move)
    for r in runs:
        if strokes:
            a, b = strokes[-1][1], r[0]
            gap = np.sum(np.hypot(np.diff(x[a:b + 1]), np.diff(y[a:b + 1])))
            if np.all(press[a:b + 1] > 0) and np.all(over[a:b + 1]) and gap < rules["stroke_gap_mm"]:
                strokes[-1][1] = r[1]; continue
        strokes.append(list(r))
    out, path_total, wsum = [], 0.0, 0.0
    for k, (a, b) in enumerate(strokes, 1):
        idx = np.arange(a, b + 1)
        seg = idx[:-1][contact[idx[:-1]] & contact[idx[1:]]]  # segments with both ends in contact
        d = np.hypot(np.diff(x)[seg], np.diff(y)[seg]) if len(seg) else np.zeros(0)
        w = width_mm(0.5 * (press[seg] + press[seg + 1]), brush) if len(seg) else np.zeros(0)
        path = float(d.sum())
        diag = max(math.hypot(np.ptp(x[idx]), np.ptp(y[idx])), rules["scribble_min_mm"])
        out.append({"stroke": k, "t_start": round(float(t[a]), 3), "t_end": round(float(t[b]), 3),
                    "path_mm": round(path, 1), "press_max_mm": round(float(press[idx].max()), 2),
                    "mark_width_mm": round(float((w * d).sum() / path), 2) if path > 0 else 0.0,
                    "path_over_diagonal": round(path / diag, 2),
                    "counts_as": max(1, math.ceil(path / rules["max_stroke_path_mm"]))})
        path_total += path; wsum += float((w * d).sum())
    mark_w = wsum / path_total if path_total > 0 else 0.0
    counted = int(sum(s["counts_as"] for s in out))
    scribble = sum(s["path_mm"] for s in out if s["path_over_diagonal"] > rules["max_scribble"])
    share = scribble / path_total if path_total > 0 else 0.0
    colouring = bool(path_total > rules["max_path_mm"] and mark_w < rules["min_mark_width_mm"])
    scrubbing = bool(share > rules["max_scribble_share"])
    return {"contact_press_mm": CONTACT_MM, "surface_z_mm": surface_z, "samples": int(n),
            "strokes_counted": counted, "max_strokes": int(rules["max_strokes"]),
            "strokes_ok": bool(counted <= rules["max_strokes"]),
            "path_mm": round(path_total, 1), "mark_width_mm": round(mark_w, 2), "colouring_in": colouring,
            "scribble_share": round(share, 3), "scrubbing": scrubbing,
            "press_max_mm": round(float(press[over].max()), 2) if over.any() else None,
            "path_rules_ok": bool(not colouring and not scrubbing), "strokes": out}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--trial", required=True, help="the trial folder (proprio.csv, spec.json)")
    ap.add_argument("--instance", required=True, help="the graders' instance.json")
    ap.add_argument("--surface-z", type=float, required=True, help="main sheet surface height, mm (site table)")
    ap.add_argument("--episode", type=int, help="with resets: the episode, 1 = the first (default: the last, the judged one)")
    ap.add_argument("--out", help="result file (default: <trial>/path_rules.json, with --episode N path_rules_eN.json)")
    a = ap.parse_args()
    inst = json.load(open(a.instance))
    s0 = inst["sheets"][0]
    half = s0["rows"] * s0["px_m"] * 1000.0 / 2
    res = analyse(*load_tip(a.trial, a.episode), inst["target"]["success"], inst["brush"], half, a.surface_z)
    res["episode"] = a.episode or len(episode_starts(a.trial)) + 1
    out = a.out or os.path.join(a.trial, f"path_rules_e{a.episode}.json" if a.episode else "path_rules.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "strokes"}))
    for s in res["strokes"]:
        print(f"  stroke {s['stroke']}: {s['t_start']}-{s['t_end']} s, {s['path_mm']} mm, press <= {s['press_max_mm']} mm, "
              f"width {s['mark_width_mm']} mm, path/diagonal {s['path_over_diagonal']}, counts as {s['counts_as']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
