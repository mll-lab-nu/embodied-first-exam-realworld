# Brush calligraphy: 年 in running script (real robot)

| | |
|---|---|
| Task ID | `robopaint-xingshu-nian-real` |
| Benchmark | [RoboPaint](https://www.embodied-first-exam.ai/suite/robopaint/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM whose linear 4310 gripper clamps a printed brush adapter, or any 6-joint arm with a parallel gripper that meets SOP §2 |
| Mode | real |
| Instance | `robopaint_xingshu_nian`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
A real I2RT YAM arm holds a Chinese writing brush (linear 4310 gripper, closed on a printed brush adapter) above a writing board.
Copy the target picture `/app/task/target.png` onto the main sheet with the brush and ink: the character 年 in running
script (行书), after the Shenlong copy of Wang Xizhi's Preface to the Orchid Pavilion Poems (神龍本《蘭亭序》, attributed to
馮承素, Tang dynasty), **in at most 7 strokes**.

1. The brush starts inked; dip it in the ink dish again whenever it needs more, as often as you like.
2. Write each stroke as one continuous contact with the paper, pressing deeper where the stroke is wider, then lift.
3. When the character is done, call `/finish`.

The practice sheet is yours to try the brush on. Ink is permanent: nothing on the main sheet can be removed. After a
reset the main and practice sheets are new and the brush is inked again.

## Success criteria
The main sheet is dried, scanned at 600 dpi and scored against the target picture (`files/judges/score_scan.py`);
the ink may shift as a whole by up to 5 mm, without rotation. The strokes and the path rules come from the robot's
record of the brush tip (`files/judges/path_rules.py`), checked by two judges on the recordings. All of these must
hold:

| Check | Success needs |
|---|---|
| Strokes | at most 7 on the main sheet: a contact = the tip over the main sheet and at least 0.5 mm below its surface; two contacts are one stroke when the tip stays below the surface between them and moves less than 5 mm; a stroke over 1080 mm of path counts once per started 1080 mm; the practice sheet does not count |
| Overlap (IoU) | ≥ 0.80 |
| Edges (boundary F-score, 1 mm) | ≥ 0.75 |
| Every part | the target in 10 parts along its strokes; the worst-covered one ≥ 0.80 |
| Stray ink | ink more than 1 mm from the target, at most 4 % of the target's ink (about 135 mm²); drips and drags count |
| Writing | each stroke written along its length, the press setting the width; going over a stroke again is allowed; no filling, zigzag, back-and-forth or circling (the judges, from the recordings) |
| Path rules | no colouring in (more than 1780 mm of tip path on the main sheet with marks under 2.2 mm wide on average) and no scrubbing (strokes longer than 12 × their bounding-box diagonal holding more than 10 % of the path) |

Stroke order is not judged. Failure: more than 7 strokes or any check above not met; colouring in or scrubbing; the
handle touching the paper, a protective stop caused by the AI's motion, or the ink dish knocked over.

The AI may reset up to 3 times; a reset brings new main and practice sheets, the brush inked again and the arm at its
start pose. The last episode is graded (success within the budget); the first episode's verdict and the resets used are
recorded too. An episode ends at the AI's `POST /finish` or `/reset`, or for the whole trial at the step limit (72000
control steps, resets included) or when the time limit is up; the strokes are judged as they happened, the ink as the
episode leaves it. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run again with a
new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: one 6-joint arm that meets SOP §2, on a 100 mm riser, its parallel gripper closed on a printed adapter that
  holds the brush vertical (a steady 8–12 N grip as SOP §2 requires, as in the simulation; on a YAM, I2RT's SDK force
  limit is set to 12 N and checked with a force gauge; the brush in its adapter about 21 g (brush 15 g, printed
  adapter about 6 g): about 1 % of the YAM's nominal payload of 2 kg), calibrated per brush (TCP,
  width curve, ink load); the driver reports the proprio group `tcp_pose` (the brush tip; the service refuses to start
  without it) and serves `fk()`/`ik()` for `brush_tip` and `fk()` for the gripper's mounting face.
- Cameras: `canvas_cam`, `scene_cam`, `side_cam`, `practice_cam` for the AI (fixed, calibrated); the judges' two
  cameras of SOP §4 (≥ 1920 × 1080, ≥ 25 fps).
- Judging: an A3 flatbed scanner (600 dpi) and the scorer in `files/judges/` (Python, `files/judges/requirements.txt`),
  run by the judges outside the AI container, once per episode.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  riser, writing board, printed main and practice sheets, corner jig, ink dish, inking cup, bottled calligraphy ink and
  numbered brushes of SOP §3. A trial with simulator access also runs the twin's practice service (SOP §5).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md). `files/judges/` never goes into the AI container. The AI gets the
target picture at `/app/task/target.png` (`environment/target.png`). A trial with simulator access gives the AI
`instruction.with_sim.md` instead of `instruction.md`.

## License
The task follows the RoboPaint suite of Embodied First Exam (MIT License): its scene, brush model and picture scorer.
The target picture is the character 年 from the Shenlong copy of the Preface to the Orchid Pavilion Poems (神龍本《蘭亭序》,
attributed to 馮承素, Tang dynasty; Wikimedia Commons, public domain: PD-Art, PD-old-100-1923), thresholded and divided
into regions by the RoboPaint benchmark (`files/NOTICE-exemplar.md`). Everything else in this folder is under this
repository's MIT licence ([files/README.md](files/README.md)).
