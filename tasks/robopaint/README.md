# RoboPaint (real robot)

## Overview

Two brush-calligraphy tasks of RoboPaint, Embodied First Exam's painting and writing suite, run on a real arm: one
7-joint arm holds a Chinese writing brush vertical above a writing board, with a main sheet, a practice sheet and an ink
dish. The AI copies a target picture onto the main sheet with the brush and ink. Each task keeps the simulation's
scene, brush model and picture scorer: the main sheet is dried, scanned and scored against the target, and two judges
count the strokes and check the writing from the recordings and the robot's record of the brush tip. The RoboPaint
suite runs in simulation in [Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam)
(`tasks/robopaint/`).

| | |
|---|---|
| upstream | [RoboPaint](https://www.embodied-first-exam.ai/suite/robopaint/) (Wang et al., 2026), in `mll-lab-nu/embodied-first-exam` at `b2280d8` |
| robot | one 7-joint arm that meets each task's SOP §2; reference a Franka Emika Panda (FER) whose stock Franka Hand clamps a printed brush adapter; 8-value joint action at 20 Hz (the gripper value is not executed) |
| mode | `real`: one live episode on the robot, no reset, ended by the AI |
| instance | one start state per task: a clean brush, fresh sheets (SOP §1) |
| score | the scan scorer and the stroke and path-rule tool in `files/judges/`, checked by two blind judges, by the task's SOP §4 |

## Upstream and license

- Upstream: RoboPaint, an original suite of Embodied First Exam
  ([mll-lab-nu/embodied-first-exam](https://github.com/mll-lab-nu/embodied-first-exam) at `b2280d8`), MIT License. The
  picture-scoring code in `files/judges/` is RoboPaint's.
- Target pictures: the ensō is Taidō Sōtō's *Ensō* (19th century, Minneapolis Institute of Art 2001.267.2, public
  domain); 永 is rendered from Make Me a Hanzi (`skishore/makemeahanzi@bddc96d`), derived from the Arphic fonts and
  distributed under the Arphic Public License (the task's `environment/NOTICE-exemplar.md` and `ARPHICPL.TXT`).
- Everything else here (print files, the brush adapter, the judges' tools made for these tasks) is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What both tasks share:
- **Robot and brush.** In the simulation a rigid stick on the Panda holds the brush; here the stock Franka Hand clamps
  a printed adapter with the brush glued in, calibrated per brush (TCP, width curve, ink load; SOP §2) to the
  simulation's brush model (mark width about 1.187 × press − 0.3 mm, no wider beyond a 15 mm press).
- **Brush and paper.** The simulated brush never runs dry, re-points its tuft on every dip and has no paper physics (no
  bleeding); a real brush and paper differ. Raw xuan paper (生宣) is not used: the ink spreads beyond the simulated mark.
- **Long strokes.** One `/submit` runs at most 10 s of motion; a longer stroke takes several calls, and between them
  the brush rests on the paper, where the ink keeps spreading (the simulation does not model it). The AI is told.
- **Press limit.** The tip may not go more than 16 mm below the paper surface, and the flange stays at least 140 mm
  above the board; deeper rows are refused.
- **Judging.** The main sheet is dried and scanned at 600 dpi; the scorer rectifies the scan onto the target's raster,
  measures paper and ink on the sheet itself and scores with the simulation's own scorer functions (checked on
  simulated print-and-scan images: every verdict equalled the simulation's). Strokes and the path rules come from the
  robot's record of the brush tip (`path_rules.py`) and are checked by the judges on the recordings.
- **What the AI gets.** Four fixed RGB cameras (`canvas_cam` above the main sheet, `practice_cam`, `scene_cam`,
  `side_cam`), the robot's proprioception with the brush tip's `tcp_pose`, `/kinematics` for `brush_tip`, and the
  target picture at `/app/task/target.png`; no success signal.

### `robopaint_kaishu_yong`

- The character 永 in regular script is the first character of the simulated task 永字八法, with the same outlines,
  size, scene and scoring rules; 永 alone is not a simulated task. At most 5 strokes; the thresholds are those of SOP
  §4 (overlap ≥ 0.80, every stroke ≥ 0.80 covered).

### `robopaint_enso_taido`

- The ensō was set up and solved in the RoboPaint simulation (same scene, brush and scorer as 永字八法), but it is not a
  simulated task of the suite.
- Harder than 永, with the same scene, brush, adapter and scorer: one contact only (lifting, pausing to re-dip or adding
  a stroke fails); the press must change continuously around the ring, from about 15 mm down to a 1 mm taper; a stricter
  picture rule (overlap ≥ 0.92, each of 14 ring sections ≥ 85 % covered). In simulation, writing along the ring's
  centre line with the press set from the width scores 0.79, and the same corrected for the hairs' trailing 0.90: both
  fail.
- One dip must carry ink for the whole ring (about 480 mm of tip path): checked in the brush calibration (SOP §2).

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position`, 8 values (the 7 joints and the gripper, which is not executed: it stays closed on the
  brush adapter), rows `dt` apart (a multiple of 0.05 s), at most 10 s per call. Targets outside the joint limits are
  clipped; a row faster than a joint's speed limit, outside the safe area or below the press limit is not run, nor any
  row after it.
- Observations: the four cameras above (fixed, calibrated); the proprioception `joint_pos`, `tcp_pose` (the brush
  tip), `joint_vel`, `joint_effort`. `/kinematics` serves fk and ik for `brush_tip`.
- Not given: the scorer, the stroke outlines of the graders' instance, any success signal. Each instruction gives the
  board's frame, the sheets, the ink dish, the brush and its model, and how the target picture maps onto the sheet.

## Grading

The judges score each trial by the task's SOP §4 ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)):
`files/judges/path_rules.py` counts the strokes and checks the path rules from the trial's `proprio.csv` and
`spec.json`, the judges compare the strokes with the front camera's recording, and `files/judges/score_scan.py` scores
the dried, scanned main sheet. `files/judges/` never goes into the AI container (`make_task.py --out` leaves it out).
The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and `verdict.txt` `pending_judges`, a
placeholder Harbor needs; the verdict goes into the trial sheet. Both tasks have `[metadata] end_judgement =
"history"`: the strokes and the path rules count as they happen, the ink on the main sheet as the episode leaves it.
A robot, camera or network fault, or a scene set up wrong, voids a trial; it is run again.

## Tasks

| Task | Family | Goal | Strokes | Step limit | end_judgement |
|---|---|---|---|---|---|
| [`robopaint-kaishu-yong-real`](robopaint-kaishu-yong-real/README.md) | `robopaint_kaishu_yong` | write 永 in regular script after the target picture | at most 5 | 72000 | `history` |
| [`robopaint-enso-taido-real`](robopaint-enso-taido-real/README.md) | `robopaint_enso_taido` | write a Zen brush circle (ensō) after Taidō Sōtō | exactly 1 | 72000 | `history` |

Every task: 1 h for the AI (the step limit is the whole hour at 20 Hz, so in practice only the time limit binds), one
episode, no reset, the four cameras above.
