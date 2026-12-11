# Judges' material: never in the AI container

Everything in this folder is for the judges and the evaluator only. **Never copy it into the AI container.**
`scripts/make_task.py --out` leaves this folder out of the task a trial runs, and the AI container is built from
`environment/` only.

| File | Content |
|---|---|
| `score_scan.py` | scores a scan of the main sheet: finds the four corner marks, rectifies the sheet onto the target's 1024 × 1024 raster (0.2219 mm/px), evens out the light, measures paper and ink on the sheet, then scores with the simulation's own functions |
| `path_rules.py` | counts the strokes on the main sheet and checks the path rules (colouring in, scrubbing) from the trial's `proprio.csv` and `spec.json`, for one episode (`events.jsonl` marks where each begins); its definitions are in its header |
| `rcb_brush.py`, `rcb_brush_score.py` | the RoboPaint scorer of Embodied First Exam, copied unchanged from [github.com/mll-lab-nu/embodied-first-exam](https://github.com/mll-lab-nu/embodied-first-exam), `embodied_first_exam/benchmarks/robopaint/`, commit `e0bbb7d5baf7dd9f868f9c336970ed0efb18c541` (MIT licence, the same copyright holders as this repository). Only its picture-scoring functions are used; the simulator parts are never loaded |
| `requirements.txt` | `pip install -r requirements.txt` (numpy, scipy, pillow, svgpathtools, matplotlib, pinned; tested on Python 3.13); no simulator, no GPU |
| `instance.json`, `target.png` | the graders' instance: the scene with the YAM, the success rule and the outlines of the target's 9 parts (`truth`); the target picture next to it |
| `reference/reference_joint_trajectory.npy` | the reference solution of the simulation: 2211 × 6 joint targets (rad) at 20 Hz, 110.5 s (the brush inked at the start, 6 dips, 6 strokes) |
| `reference/tip_trajectory_base_mm.csv` | its brush-tip path per control step, with the phase (air, dip, stroke n) |
| `reference/stroke_summary.csv` | per stroke: start and end on the sheet, tip path, time, press depth and mark width |
| `reference/limits.json` | its largest joint speed, acceleration and jerk, against the YAM's speed limits of SOP §2 and its joint limits (all within) |

## Use

```bash
pip install -r requirements.txt
# 1. strokes and path rules of episode 1 from the robot's record (--surface-z: the site table's paper.surface_z_mm)
python3 path_rules.py --trial <data>/T017 --instance instance.json --surface-z 0.3 --episode 1
# 2. that episode's scan, with the strokes counted in step 1 and checked on the judges' camera W1
python3 score_scan.py --scan T017_e1.png --instance instance.json --strokes 6
```

`path_rules.py` writes `<data>/T017/path_rules_e1.json` (`episode`, `strokes_counted`, `strokes_ok`, `path_mm`,
`mark_width_mm`, `colouring_in`, `scrubbing`, `path_rules_ok`, and each stroke's start and end time for finding it in
the recordings); without `--episode` it takes the last episode and writes `path_rules.json`. On the simulation's
reference solution it gives 6 strokes, 1188 mm of path, 7.8 mm average width.

`score_scan.py` writes `T017_e1_score/result.json` (`picture_rule_ok`, `metrics`, `success_picture_and_count`,
`warnings`) and `overlay.png` (black = both, green = target not covered, red = ink off the target). A sharp photo taken
straight down also works when no scanner is at hand.

## The reference solution's frame

The reference files use the simulation's robot-base frame: origin at the YAM's base on its riser, x forward, y to the
robot's left, z up, mm; the sheet frame of `stroke_summary.csv` has its origin at the main sheet's far-left corner, X
to the robot's right, Y towards the robot. In the task frame of the SOP: x = −y_base, y = x_base − 300,
z = z_base + 80; and x = X − 113.59, y = 113.59 − Y. It was tuned in simulation and has never run on a real arm:
never replay it on hardware without checking it against the arm's limits and the workspace.
