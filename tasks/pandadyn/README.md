# Panda Dynamic Scenes (real robot)

## Overview

Two tasks of Panda Dynamic Scenes, MLL Lab's suite of continuous, multi-stage dynamic manipulation tasks for Franka
Panda arms, run on real Franka arms. In both something moves by itself (a ball rolling in a tray, a swinging
pendulum), and the AI must finish a sequence of states in order within 30 s of real time from the robot's first
motion. Each task keeps the simulated task's scene, waypoints and goal geometry, stated for two judges who score the
trial from its recordings and from the robot's own record of its TCPs. The same families run in simulation in
[Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam) (`tasks/pandadyn/`).

| | |
|---|---|
| upstream | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), in `mll-lab-nu/embodied-first-exam` at `b2280d8` |
| robot | Franka arms with Franka Hands that meet each task's SOP §2 (reference: Franka Emika Panda, FER); joint position targets at 100 Hz |
| mode | `real`: live episodes on the robot, ended by the AI; 3 resets, only the last episode judged |
| instance | one start state per task, the simulation's frozen instance (SOP §1) |
| score | two blind judges, from the recordings and the task's record check (`files/tools/`), by the task's SOP §4 |

## Upstream and license

- Upstream: Panda Dynamic Scenes, an original suite of Embodied First Exam
  ([mll-lab-nu/embodied-first-exam](https://github.com/mll-lab-nu/embodied-first-exam) at `b2280d8`), MIT License.
- The simulation images in each task's `files/images/` are rendered from the simulated task and show the Franka Panda
  model shipped with [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache License 2.0).
- Everything else here (3D-print models, layout sheets, record checks) is made for these tasks and is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What both tasks share:
- **Real time.** The real world does not pause between the AI's calls, so the simulation's 25 s horizon becomes 30 s
  of real time from the robot's first motion, timed by the judges from the recordings.
- **Judging.** The simulation checks each phase after every 1 ms physics step. Here the judges look for the same
  states, in order, on the recordings; the paths of the tray's or bar's centre (waypoints, exit or dock, floor) are
  checked from the robot's own record of its TCPs by the task's record check. The holds are 1 s each.
- **Resets.** 3, as in the simulation, but a person rebuilds the scene while the AI's clock keeps running. On `/reset`
  the arms drive straight home, so the AI is told how to leave the scene first.
- **Speed.** The joint speed limits in `/spec` are about half the Panda's maximum (the simulation's servo allows 65 %).
- **Safe area.** Each TCP is kept in a box (SOP §2); the AI is told the box, and a row outside it is not run.
- **Pauses.** The operator's "Pause" holds the robot while the scene keeps moving, so a pause inside the judged part
  of the episode voids the trial.
- **What the AI gets.** The two static RGB cameras (`overview`, `closeup`) and the robot's proprioception with
  `tcp_pose`; no depth, no object poses, no success signal.

### `d04_shared_tray_transport_discharge`

- In the simulation the ball starts at the tray's centre and the environment pushes it along +x (0.007 N s, about
  0.2 m/s) the moment the tray reaches B. A real push of that kind needs a device in the middle of the tray, which no
  simple, repeatable setup gives. In the real scene the ball starts against the tray's +x wall (where the push would
  send it), and after B the arms must bring it back to the centre and hold it there at rest for 1 s.
- The ball's states are judged on video; the tray's path (waypoints, exit point, floor) is checked from the robots' own
  record, where the tray's centre is the midpoint of the two forks.
- Grippers: in the simulation each fork is fixed to its hand and the action has 16 values (two grippers included).
  Here each Franka Hand clamps its fork for the whole trial, and the action is the 14 arm joints.
- Holds: states 1, 3 and 5 each last 1 s (simulation 0.35 s, 0.4 s and 0.7 s); in state 3 the ball moves less than 5 mm
  relative to the tray (simulation: below 0.07 m/s relative to the tray).
- The right fork starts 2 mm lower than the left (the simulation's forks are level), so that the tray slopes slightly
  towards +x and the ball stays at the +x wall by itself.
- Safe area: besides the TCP boxes, the driver stops both arms if the TCPs come closer than 400 mm; the AI is told.

### `s10_swinging_load_transit_dock`

- In the simulation the pendulum is released from 0.25 rad at the start, so it is already swinging. In the real scene
  it hangs still: a real swing would die out while the AI is still writing its program, and no fixed holder can release
  it without standing in the ball's path. The swing comes from the robot's own motion, mainly from the stop at B.
- "Settled" is judged on video, in the side camera W1: the rod within ±2° of hanging straight down (the ball within
  ±5 mm) for 1 s (simulation: hinge angle below 0.07 rad and rate below 0.18 rad/s for 0.35 s or 0.5 s, about ±3–4 mm
  at the ball). States 1, 4 and 5 all hold for 1 s (simulation 0.35, 0.5 and 0.5 s). The positions and speeds of the
  bar's centre (waypoints, braking, floor, slow dock entry) are checked from the robot's own record, where the bar's
  centre is the TCP.
- The start pose is 50 mm higher, with the fingers 40 mm apart (simulation: the fingers around the bar, 32 mm apart).
  A person cannot set the carrier between the open fingers: along x, the only open way between them, its lugs and rod
  hit the ledges, and from below the bar does not fit between the ledges. So the operator slides it in under the
  fingers from +y, and the AI first lowers the hand onto the bar (about 0.5 s of the 30 s). It must close the gripper
  with the TCP at the bar's centre (±2 mm), because the record's TCP stands for the bar's centre (the record check's
  `grip_height`).
- State 1 asks for the carrier to be lifted off the ledges (simulation: gripped and settled).
- The ball on the dock floor: no camera can see it touch the floor (the dock's walls hide it), so the record decides:
  the bar's centre within 3 mm of the height at which the ball touches the floor (simulation: the ball supported by
  the floor, its height within 3 mm). The simulation's dock-entry speed rule is kept; there is no separate rule for
  touching the dock.
- On `/reset` the gripper opens on the way home, so the AI is told to put the carrier down first.

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position` at 100 Hz, rows `dt` apart (a multiple of 0.01 s), at most 10 s per call. D04: 14 values,
  the left arm's 7 joints then the right arm's (the grippers stay closed on the forks). S10: 8 values, the 7 joints and
  the gripper opening in m. Targets outside the joint limits are clipped; a row faster than a joint's speed limit or
  outside the safe area is not run, nor any row after it.
- Observations: cameras `overview` and `closeup` (fixed, 640 × 480 RGB, calibrated); the proprioception `joint_pos`,
  `joint_vel`, `tcp_pose` (and for D04 the grippers' opening). `/kinematics` serves fk and ik for the hand TCPs.
- Not given: object poses, the checks, any success signal. Each instruction gives the world frame, the arm bases, the
  scene's objects with their sizes and positions, the waypoints and the safe area.

## Grading

Two judges score each trial from its recordings ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)), by
the task's SOP §4, helped by the task's record check (`files/tools/<code>_record_check.py`), which reads the trial
folder's `proprio.csv`, `spec.json` and `events.jsonl`, picks the last episode and checks the TCP path against the task's
geometry and deadline. The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and
`verdict.txt` `pending_judges`, a placeholder Harbor needs; the verdict goes into the trial sheet. Both tasks have
`[metadata] end_judgement = "history"`: the five states count as they happen, in order, and the task succeeds when the
last one is complete within the 30 s; what the robot does after that is not judged. A robot, camera or network fault,
a pause inside the judged part, or a scene set up wrong voids a trial; it is run again.

## Tasks

| Task | Family | Goal | Arms | Step limit | end_judgement |
|---|---|---|---|---|---|
| [`pandadyn-d04-shared-tray-transport-discharge-real`](pandadyn-d04-shared-tray-transport-discharge-real/README.md) | `d04_shared_tray_transport_discharge` | carry a tray with a ball on two forks through two waypoints, re-centre the ball, tip it into a basin | 2 | 15000 | `history` |
| [`pandadyn-s10-swinging-load-transit-dock-real`](pandadyn-s10-swinging-load-transit-dock-real/README.md) | `s10_swinging_load_transit_dock` | grip a bar with a hanging pendulum, carry it past an obstacle, brake, settle and dock the ball | 1 | 15000 | `history` |

Every task: 1 h for the AI, up to 3 resets (the step limit counts the whole trial), the two cameras above, one start
state, 30 s of real time for the sequence.
