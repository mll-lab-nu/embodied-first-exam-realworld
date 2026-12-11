# RoboPaint (real robot)

## Overview

Eight brush-calligraphy tasks of RoboPaint, Embodied First Exam's painting and writing suite, run on a real arm: one
I2RT YAM on a riser holds a Chinese writing brush vertical above a writing board, with a main sheet, a practice sheet
and an ink dish. The AI copies a target picture onto the main sheet with the brush and ink: an ensō, 永 in regular
script, four characters in running script and two in cursive script. Each task keeps the simulation's scene, brush
model and picture scorer: the main sheet is dried, scanned and scored against the target, and two judges count the
strokes and check the writing from the recordings and the robot's record of the brush tip. The RoboPaint suite runs in
simulation in [Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam) (`tasks/robopaint/`), where
each of these tasks has a twin on the same YAM, brush and adapter.

| | |
|---|---|
| upstream | [RoboPaint](https://www.embodied-first-exam.ai/suite/robopaint/) (Wang et al., 2026), in `mll-lab-nu/embodied-first-exam` at `b2280d8` |
| robot | one 6-joint arm with a parallel gripper that meets each task's SOP §2; reference an I2RT YAM whose linear 4310 gripper clamps a printed brush adapter; 6-value joint action at 20 Hz (the gripper is not part of it) |
| mode | `real`: live episodes on the robot, up to 3 resets, ended by the AI; a trial with simulator access adds practice on the simulated twin before the live run |
| instance | one start state per task: the brush inked, fresh sheets, the arm at its start pose (SOP §1) |
| score | the scan scorer and the stroke and path-rule tool in `files/judges/`, checked by two blind judges, by the task's SOP §4 |

## Upstream and license

- Upstream: RoboPaint, an original suite of Embodied First Exam
  ([mll-lab-nu/embodied-first-exam](https://github.com/mll-lab-nu/embodied-first-exam) at `b2280d8`), MIT License. The
  picture-scoring code in `files/judges/` is RoboPaint's.
- Target pictures: the ensō is Taidō Sōtō's *Ensō* (19th century, Minneapolis Institute of Art 2001.267.2, public
  domain); 永 is rendered from Make Me a Hanzi (`skishore/makemeahanzi@bddc96d`), derived from the Arphic fonts and
  distributed under the Arphic Public License (the task's `environment/NOTICE-exemplar.md` and `ARPHICPL.TXT`); the
  running-script characters come from the Shenlong copy of Wang Xizhi's 蘭亭序 (Wikimedia Commons
  `File:神龍蘭亭序全.JPG`, PD-Art / PD-old-100-1923; the scroll writes 脩 for 修); the cursive-script characters from
  Zhang Xu's 古詩四帖 (Wikimedia Commons `File:張旭 古詩四帖.jpg`, PD-old-70). Each task's `files/NOTICE-exemplar.md`
  or `environment/NOTICE-exemplar.md` gives its source.
- The simulation renders in `files/images/` show the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT, copyright 2025
  i2rt robotics).
- Everything else here (print files, the brush adapter, the judges' tools made for these tasks) is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What every task shares:
- **Robot and brush.** One I2RT YAM on a 100 mm riser, its base 300 mm behind the main sheet's centre. Its linear 4310
  gripper closes on a printed 20 × 24 × 30 mm adapter with the brush glued in (a Palette Exchange RS-5000 Mini, size
  1: 30 mm tuft, 190 mm handle), the tip 295 mm below the gripper's mounting face. The grip is a steady 8–12 N, as the
  simulation's squeeze of 12 N: I2RT publishes no rated gripping force, so its SDK force limit is set to 12 N
  (`limit_gripper_force=12.0`, not the default 50.0) and checked with a force gauge (SOP §2). Brush and adapter weigh
  about 21 g (brush 15 g, printed adapter about 6 g): about 1 % of the YAM's nominal payload of 2 kg. The simulated twins model the same arm, gripper force,
  adapter and brush. Each real brush is calibrated (TCP, width curve, ink load; SOP §2) to the simulation's brush model
  (mark width about 1.187 × press − 0.3 mm, no wider beyond a 15 mm press).
- **Scene.** The suite's sheets, ink and target pictures, on a 600 × 400 mm writing board that the YAM reaches with
  the brush vertical; the simulation holds the ink on a plate, here a dish on a riser.
- **Ink.** Every episode starts with the brush inked (dipped and blotted by the operator; in the simulation the brush
  starts loaded). The simulated brush never runs dry, re-points its tuft on every dip and has no paper physics (no
  bleeding); a real brush and paper differ. Raw xuan paper (生宣) is not used: the ink spreads beyond the simulated mark.
- **Long strokes.** One `/submit` runs at most 10 s of motion; a longer stroke takes several calls, and between them
  the brush rests on the paper, where the ink keeps spreading (the simulation does not model it). The AI is told.
- **Press limit.** The tip may not go more than 16 mm below the paper surface, and the gripper's mounting face stays
  at least 255 mm above the board; deeper rows are refused.
- **Resets.** Up to 3: new main and practice sheets, the brush inked again, the arm back at its start pose. The last
  episode is the verdict (success within the budget); the first episode's verdict and the resets used are recorded too.
- **Simulator access.** A trial may give the AI `instruction.with_sim.md`: before the live run it may practise on a
  perturbed simulated copy of the task (the twin's practice service), which closes when the live clock starts;
  practice and the live run share the time limit and are timed apart. The operator's steps are in each SOP's section 5.
- **Judging.** Every episode's main sheet is dried and scanned at 600 dpi; the scorer rectifies the scan onto the
  target's raster, measures paper and ink on the sheet itself and scores with the simulation's own scorer functions
  (checked on simulated print-and-scan images of every task's reference: every verdict equalled the simulation's).
  Strokes and the path rules come from the robot's record of the brush tip (`path_rules.py`, per episode) and are
  checked by the judges on the recordings; on every reference solution its stroke count equals the simulation's.
- **What the AI gets.** Four fixed RGB cameras (`canvas_cam` above the main sheet, `practice_cam`, `scene_cam`,
  `side_cam`), the robot's proprioception with the brush tip's `tcp_pose`, `/kinematics` for `brush_tip` and the
  gripper, and the target picture at `/app/task/target.png`; no success signal.

### `robopaint_kaishu_yong`

- The character 永 in regular script: the outlines of the first character of the simulated task 永字八法, with its
  scene and scoring rules; at most 5 strokes, every stroke ≥ 0.80 covered, overlap ≥ 0.80.

### `robopaint_enso_taido`

- Harder than the characters, with the same scene, brush, adapter and scorer: one contact only (lifting, pausing to
  re-dip or adding a stroke fails); the press must change continuously around the ring, from about 15 mm down to a
  1 mm taper; a stricter picture rule (overlap ≥ 0.92, each of 14 ring sections ≥ 85 % covered). In simulation,
  writing along the ring's centre line with the press set from the width scores 0.79, and the same corrected for the
  hairs' trailing 0.90: both fail.
- One dip must carry ink for the whole ring (about 480 mm of tip path): checked in the brush calibration (SOP §2).

### `robopaint_xingshu_shan`

- The character 山 in running script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 4 strokes, the target in 5 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 1200 mm of path with marks under 3.06 mm.

### `robopaint_xingshu_feng`

- The character 風 in running script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 6 strokes, the target in 9 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 2150 mm of path with marks under 2.42 mm.

### `robopaint_xingshu_he`

- The character 和 in running script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 6 strokes, the target in 7 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 1850 mm of path with marks under 1.93 mm.

### `robopaint_xingshu_nian`

- The character 年 in running script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 7 strokes, the target in 10 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 1780 mm of path with marks under 2.2 mm.

### `robopaint_caoshu_wen`

- The character 文 in cursive script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 2 strokes, the target in 9 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 810 mm of path with marks under 1.37 mm.

### `robopaint_caoshu_zhen`

- The character 真 in cursive script, with the exemplar, outlines, scene and scoring rules of the simulated
  RoboPaint task of the same character: at most 3 strokes, the target in 12 parts each at least 80 %
  covered, overlap ≥ 0.80; colouring in fails above 1610 mm of path with marks under 1.75 mm.

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position`, 6 values (the YAM's joints; the gripper stays closed on the brush adapter and is not part
  of the action), rows `dt` apart (a multiple of 0.05 s), at most 10 s per call. Targets outside the joint limits are
  clipped; a row faster than a joint's speed limit, outside the safe area or below the press limit is not run, nor any
  row after it.
- Observations: the four cameras above (fixed, calibrated); the proprioception `joint_pos`, `tcp_pose` (the brush
  tip), `joint_vel`, `joint_effort`. `/kinematics` serves fk and ik for `brush_tip` and fk for `gripper`.
- `/reset` (up to 3): the arm goes to its start pose and the operator resets the scene (SOP §1).
- Not given: the scorer, the outlines of the graders' instance, any success signal. Each instruction gives the board's
  frame, the sheets, the ink dish, the brush and its model, and how the target picture maps onto the sheet.

## Grading

The judges score each episode by the task's SOP §4 ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)):
`files/judges/path_rules.py` counts the strokes and checks the path rules from the trial's `proprio.csv`,
`events.jsonl` and `spec.json`, the judges compare the strokes with the front camera's recording, and
`files/judges/score_scan.py` scores the dried, scanned main sheet. `files/judges/` never goes into the AI container
(`make_task.py --out` leaves it out). The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and
`verdict.txt` `pending_judges`, a placeholder Harbor needs; the verdict goes into the trial sheet, with the first
episode's verdict and the resets used in its `notes`. Every task has `[metadata] end_judgement = "history"`: the
strokes and the path rules count as they happen, the ink on the main sheet as the episode leaves it. A robot, camera
or network fault, or a scene set up wrong, voids a trial; it is run again.

## Tasks

| Task | Family | Goal | Strokes | Step limit | end_judgement |
|---|---|---|---|---|---|
| [`robopaint-kaishu-yong-real`](robopaint-kaishu-yong-real/README.md) | `robopaint_kaishu_yong` | write 永 in regular script after the target picture | at most 5 | 72000 | `history` |
| [`robopaint-enso-taido-real`](robopaint-enso-taido-real/README.md) | `robopaint_enso_taido` | write a Zen brush circle (ensō) after Taidō Sōtō | exactly 1 | 72000 | `history` |
| [`robopaint-xingshu-shan-real`](robopaint-xingshu-shan-real/README.md) | `robopaint_xingshu_shan` | write 山 in running script after the Shenlong 蘭亭序 | at most 4 | 72000 | `history` |
| [`robopaint-xingshu-feng-real`](robopaint-xingshu-feng-real/README.md) | `robopaint_xingshu_feng` | write 風 in running script after the Shenlong 蘭亭序 | at most 6 | 72000 | `history` |
| [`robopaint-xingshu-he-real`](robopaint-xingshu-he-real/README.md) | `robopaint_xingshu_he` | write 和 in running script after the Shenlong 蘭亭序 | at most 6 | 72000 | `history` |
| [`robopaint-xingshu-nian-real`](robopaint-xingshu-nian-real/README.md) | `robopaint_xingshu_nian` | write 年 in running script after the Shenlong 蘭亭序 | at most 7 | 72000 | `history` |
| [`robopaint-caoshu-wen-real`](robopaint-caoshu-wen-real/README.md) | `robopaint_caoshu_wen` | write 文 in cursive script after Zhang Xu's 古詩四帖 | at most 2 | 72000 | `history` |
| [`robopaint-caoshu-zhen-real`](robopaint-caoshu-zhen-real/README.md) | `robopaint_caoshu_zhen` | write 真 in cursive script after Zhang Xu's 古詩四帖 | at most 3 | 72000 | `history` |

Every task: 1 h for the AI (the step limit is the whole hour at 20 Hz, so in practice only the time limit binds), up
to 3 resets, the four cameras above.
