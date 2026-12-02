# RoboARC (real robot)

## Overview

Three tasks of RoboARC, a benchmark of physical puzzles and dexterous everyday tasks, run on a real robot: two arms with
parallel two-finger grippers side by side at a table (reference: two I2RT YAM arms). The buzz wire asks for precise
guidance along a wire, the cast keyhole for taking two interlocked plates apart, the knot untying for handling a limp
rope. Each task keeps RoboARC's scene, object sizes and success conditions, stated for two judges who score the trial
from its recordings, a final photo and (buzz wire) an electrical touch log. The same families run in simulation in
[Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam) (`tasks/roboarc/`).

| | |
|---|---|
| upstream | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026) at `153eb8c` |
| robot | two arms with parallel grippers that meet each task's SOP §2; reference two I2RT YAM arms, 6 joints and a gripper each; 14-value joint action at 30 Hz |
| mode | `real`: live episodes on the robot, ended by the AI; 2 resets, only the last episode judged |
| instance | one start state per task (SOP §1), the `very easy` level of each family |
| score | two blind judges, from the recordings and the final photo, by the task's SOP §4 |

## Upstream and license

- Upstream: RoboARC, [mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) at `153eb8c`, MIT License.
- The renders in each task's `files/images/` show two YAM arms, from the I2RT YAM model; the MuJoCo Menagerie version
  of that model (`i2rt_yam`) is under the MIT licence, copyright 2025 i2rt robotics.
- The cast-keyhole puzzle is modelled after Hanayama's Cast Keyhole (design by Vesa Timonen); print the plates only for
  this task.
- Everything else here (3D-print models, templates, the touch-log check) is made for these tasks and is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What every task shares:
- **Robot.** Two I2RT YAM arms. The scene drawings, positions and renders come from the same RoboARC task placed in
  front of two YAM arms; that YAM version is not part of the public release, so the robot-relative positions differ
  from the public simulated tasks', which use one Franka Panda with a Robotiq 2F-85 (buzz wire) or two ALOHA 2
  (ViperX) arms (cast keyhole, knot untying).
- **Grasping.** Physical; the simulated buzz wire and cast keyhole grasp with an assisted grasp.
- **Resets.** Up to two (`/reset`, three episodes), only the last one judged; the simulated tasks have one episode.
  A person rebuilds the scene while the AI's clock keeps running.
- **Judging.** The judges check RoboARC's conditions on the recordings and a final photo taken straight from above
  after the end (with a gauge or a steel ruler), stated in physical terms that a person can see or measure. A success
  never ends the episode; the AI ends it with `/finish`.
- **Release.** Every task asks that the grippers have let go and the objects are at rest for at least 3 s in the 10 s
  recorded after the end.
- **What the AI gets.** The three RGB cameras (`cam_top` and one on each wrist) and the robot's proprioception; no
  depth, no object poses, no success signal.

### `buzz_wire_3d`

- A touch is judged by an electrical touch detector through the wire and the ring, isolated from the robot, which logs
  every touch; the AI is not told of touches, and a touch does not end the episode (in the simulation the first touch
  ends it as a failure).
- Same as in the simulation: the wire, ring and wand sizes (12.6 mm clearance), the touch rule (metal of the wand on the
  wire; the wooden handle may touch), the finish pose (ring at the finish end, within 5 mm and 10°, either side up) and
  the release with the wand at rest.

### `cast_keyhole`

- The separator: in the simulation it is an invisible plane, 5 mm beyond the gold piece's start position, so the gold
  piece need not move. Here it is a blue tape 30 mm from the square (the simulation's minimum distance) that crosses the
  gold plate by about 15 mm, so the gold plate must be moved too, and the AI is told so.
- Release: required here (both plates released and at rest); the simulation allows the silver piece to be held.

### `knot_untying`

- The start shape may differ from the public simulated task's (it comes from the YAM version of the scene).
- Judged by eye: the simulation measures what the judges check here. No crossing, and parts of the rope at least 16 mm
  apart along it lie at least one diameter apart (side by side and touching is the limit); flat means at most one
  diameter plus 3 mm high; released means no moving robot part within 1 mm of the rope.
- Same as in the simulation: the rope (8 mm thick, 989 mm long), physical grasping, the release and the rope at rest.

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position`, 14 values (each arm's 6 joints and its gripper, 0 closed to 1 open), rows `dt` apart (a
  multiple of 1/30 s), at most 10 s per call. Targets outside the joint limits are clipped; a row faster than a joint's
  speed limit or outside the safe area is not run, nor any row after it.
- Observations: cameras `cam_top` (fixed) and `cam_left_wrist`, `cam_right_wrist` (on link 6), 640 × 480 RGB,
  calibrated; the proprioception `joint_pos` and `tcp_pose` (link 6 of each arm). `/kinematics` serves fk and ik.
- Not given: object poses, the checks, any success signal. Each instruction gives the directions, the scene's objects
  with their sizes and where they start.

## Grading

Two judges score each trial from its recordings ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)), by
the task's SOP §4, and from the final photo; for the buzz wire also from the touch log
(`files/tools/touch_log_check.py`). The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and
`verdict.txt` `pending_judges`, a placeholder Harbor needs; the verdict goes into the trial sheet. `[metadata]
end_judgement` says how the episode is judged when it ends: `end`, the scene at that moment (cast keyhole, knot
untying); `history`, a touch counts as it happens and the rest on the scene at that moment (buzz wire). The last
episode runs from the operator's last "Reset done" to the end; an episode that ends during a reset fails. A robot,
camera or network fault, or a scene set up wrong, voids a trial; it is run again.

## Tasks

| Task | RoboARC family | Goal | Step limit | end_judgement |
|---|---|---|---|---|
| [`roboarc-buzz-wire-real`](roboarc-buzz-wire-real/README.md) | `buzz_wire_3d` | guide a ring along a bent wire without touching it, lay the wand at the finish | 27000 | `history` |
| [`roboarc-cast-keyhole-real`](roboarc-cast-keyhole-real/README.md) | `cast_keyhole` | take two interlocked plates apart: silver in a taped square, gold right of a taped line | 10800 | `end` |
| [`roboarc-knot-untying-real`](roboarc-knot-untying-real/README.md) | `knot_untying` | untangle a rope that crosses itself once, leave it flat and still | 16200 | `end` |

Every task: 1 h for the AI, up to 2 resets (the step limit counts the whole trial), the three cameras above, one start
state.
