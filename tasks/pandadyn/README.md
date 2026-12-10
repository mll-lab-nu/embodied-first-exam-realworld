# Panda Dynamic Scenes (real robot)

## Overview

Twenty-five tasks of Panda Dynamic Scenes, MLL Lab's suite of continuous, multi-stage dynamic manipulation tasks, run
on real I2RT YAM arms: the thirteen D tasks on two YAM arms and the twelve S tasks on one. In each, something moves by itself or is set moving (a falling or flying ball, a sliding
puck, a moving cart, a conveyor, a pendulum, a swinging gate), and the AI must finish a sequence of states in order
within 30 s of real time from the robot's first motion. Each task keeps the simulated task's scene, waypoints and goal
geometry, stated for two judges who score the trial from its recordings and from the robot's own record of its TCPs.
The same families run in simulation in [Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam)
(`tasks/pandadyn/`).

| | |
|---|---|
| upstream | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), in `mll-lab-nu/embodied-first-exam` at `b2280d8` |
| robot | per task, the arms that meet its SOP §2: two I2RT YAM arms (D01–D13) or one I2RT YAM arm (S01–S12), each YAM gripper holding or carrying the task's printed tool; joint position targets at 100 Hz |
| mode | `real`: live episodes on the robot, ended by the AI; 3 resets, only the last episode judged |
| instance | one start state per task, the simulation's frozen instance (SOP §1) |
| score | two blind judges, from the recordings and the task's record check (`files/tools/`), by the task's SOP §4 |

## Upstream and license

- Upstream: Panda Dynamic Scenes, an original suite of Embodied First Exam
  ([mll-lab-nu/embodied-first-exam](https://github.com/mll-lab-nu/embodied-first-exam) at `b2280d8`), MIT License.
- The simulation images in each task's `files/images/` are rendered from the simulated task. They show the I2RT YAM
  model from [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License), in the YAM version of each simulated task
  (not part of the public release), rendered with [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache
  License 2.0).
- Everything else here (3D-print models, layout sheets, record checks) is made for these tasks and is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What every task shares:
- **Real time.** The robot does not pause between the AI's calls, so the simulation's horizon (25 s for most tasks,
  32 s or 35 s for a few) becomes 30 s of real time from the robot's first motion, timed by the judges from the
  recordings.
- **Judging.** The simulation checks each phase after every 1 ms physics step. Here the judges look for the same
  states, in order, on the recordings; the paths, speeds and turns of the carried tools and loads (waypoints, exits,
  floors) are checked from the robot's own record of its TCPs by the task's record check. Most holds are 1 s, a few
  0.3 s or 0.5 s (each task's block below).
- **Resets.** 3, as in the simulation, but a person rebuilds the scene while the AI's clock keeps running. On `/reset`
  the arms drive straight home, so the AI is told how to leave the scene first.
- **Robot.** Every task follows the YAM version of its simulated task (the public simulated tasks run on Franka
  Pandas): the arms' bases (on risers where the simulation has them), the tools and the scene
  are placed as there, in the simulation's own world frame. Each tool (cup, paddle, scoop, tray, channel, pusher) is a
  printed part that the gripper holds or that is clamped to the gripper housing; where the gripper only holds its
  tool, its value is not in the action or is ignored (each task's instruction says which).
- **Speed.** The joint speed limits in `/spec` are about half the arm's maximum (the simulation's servo allows 65 %):
  for the YAM 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6.
- **Safe area.** Each TCP is kept in a box (SOP §2); the AI is told the box, and a row outside it is not run.
- **Pauses.** The operator's "Pause" holds the robot while the scene keeps moving, so a pause inside the judged part
  of the episode voids the trial.
- **Moving things.** Where the simulation starts with something already moving, the real scene starts it with a simple
  device (a dropper, a launcher, a belt or linear stage, a kicker) triggered by the robot (a start button, a light
  beam, its first command) or started by the operator before "Reset done", or the object starts at rest. Each task's
  block below says which; the devices and their acceptance checks are in the task's `files/BUILD.md` where it has one.
- **What the AI gets.** The two static RGB cameras (`overview`, `closeup`, at the simulation's poses) and the robot's
  proprioception with `tcp_pose`; no depth, no object poses, no success signal.

### `d01_reciprocal_cup_relay`

- In the simulation the ball arrives at t = 0 on an arc. Here a servo trapdoor holds it 880 mm above (30, −65) and
  drops it straight down 0.30 s after the right cup presses a start button (the cup may touch the button).
- The cart is moved by a belt-driven linear module on the simulation's law, x = −150 + 100·sin(2πt/15.7 s); the
  operator starts it, so its phase at the first motion is not fixed and the AI must watch it.
- The catching cup's speed and travel and the transfer point come from the record check, at the simulation's
  thresholds; the ball rests in the moving cart for 1 s.

### `d02_strike_catch_merge`

- The simulation opens its lane gates at fixed times from t = 0. Here a release box opens them 0.25 s and 3.83 s after
  the right cup presses a start button.
- "Carried away" means the cup's centre is more than 60 mm from where it caught the first ball (record check). Both
  balls rest in the basin for 1 s.

### `d03_cooperative_puck_course`

- In the simulation the puck slides in from +x. Here it starts at rest 27 mm in front of the left paddle.
- The puck rides on ball transfer units: 55 g, its glide measured and given to the AI (simulation: 35 g, friction
  0.015). A hit is the paddle moving at 35 mm/s or more at contact (record check). Gaps and goal line as in the
  simulation.

### `d04_shared_tray_transport_discharge`

- In the simulation the ball starts at the tray's centre and the environment pushes it along +x (0.007 N s, about
  0.2 m/s) the moment the tray reaches B. A real push of that kind needs a device in the middle of the tray, which no
  simple, repeatable setup gives. In the real scene the ball starts against the tray's +x wall (where the push would
  send it), and after B the arms must bring it back to the centre and hold it there at rest for 1 s.
- The ball's states are judged on video; the tray's path (waypoints, exit point, floor) is checked from the robots' own
  record, where the tray's centre is the midpoint of the two forks.
- Both YAM bases stand on the table and the basin stands on the table on the tray's −y side, as in the YAM
  simulation; the ball is let out by rolling the tray about x over its −y wall.
- Grippers: in the simulation each fork is fixed to its gripper's housing and the action has 14 values (two grippers
  included). Here each YAM gripper is closed on its fork's grip block for the whole trial, and the action is the 12
  arm joints.
- Holds: states 1, 3 and 5 each last 1 s (simulation 0.35 s, 0.4 s and 0.7 s); in state 3 the ball moves less than 5 mm
  relative to the tray (simulation: below 0.07 m/s relative to the tray).
- The right fork starts 2 mm lower than the left (the simulation's forks are level), so that the tray slopes slightly
  towards +x and the ball stays at the +x wall by itself.
- Safe area: besides the TCP boxes, the driver stops both arms if the TCPs come closer than 400 mm; the AI is told.

### `d05_moving_ramp_relay`

- The right YAM stands on an 80 mm riser, as in the simulation; the printed channel weighs about 190 g (simulation
  350 g).
- The outlet speed (at least 100 mm/s) and the channel's turn (at least 17°) come from the record check. The
  simulation's horizon is 32 s; here 30 s.

### `d06_moving_bank_relay`

- In the simulation the puck slides in; here it starts at rest 12 mm in front of the right paddle.
- The bank board glides on PTFE pads, pushed along its length by a rod from a belt drive beside it, on the
  simulation's law (±90 mm, 9.42 s period); the operator starts it, so its phase is not fixed. The rod and the drive
  are new obstacles, and the AI is told where they are.
- "The board moves" means its centre is not within 10 mm of either stroke end, judged against marks on the table.

### `d07_spring_gate_switchyard`

- The left arm has no tool and its gripper is in the action: 13 values (simulation 14).
- In the simulation the puck slides in; here it starts at rest 17 mm in front of the paddle.
- The gate is a printed leaf on a steel post with a light torsion spring and damping grease, tuned by an acceptance
  check (simulation: 0.015 N·m/rad, frictionless). "Held" is judged on video (both fingertips on the handle); the
  gate's angle is read against marks on the table.
- The simulation's horizon is 35 s; here 30 s.

### `d08_pendulum_energy_relay`

- The pendulum hangs still at the start (simulation: started at up to 0.015 rad); its hinge turns on two bearings, so
  the swing dies out slowly (the simulation's hinge has no friction; an acceptance check sets the limit).
- States are judged on video against a printed angle board behind the pendulum; the brake becomes "the ball below
  0.1 m/s with the rod within 6° of straight down within 0.5 s", in place of the simulation's energy rule.

### `d09_lever_launch_catch_reload`

- The sliding box runs on a stepper-driven belt stage on the simulation's law, y = −30 + 200·sin(0.2 t) mm, all
  trial; its phase at the start is not fixed and the AI must find it from the cameras.
- The launcher's pad is sprung on a screw with a stop and the lever turns in bearings; printed stops replace the joint
  limits. A launch counts when the side camera W2 sees the ball fly free.
- Holds: load 0.5 s (simulation 0.1 s), catch 0.5 s (0.18 s), final ride in the box 1 s (0.7 s).

### `d10_moving_grasp_handover`

- In the simulation the belt, the bar (already riding at 80 mm/s) and the slot all move from the first step. Here
  everything stands still until a robot presses a start button with its fingertips; the press starts a belt conveyor
  and a linear stage (the slot on the simulation's law, from the press).
- The bar starts at rest at the seed-0 place; "gripped" is judged on video (both fingers touching); the bar's path is
  rebuilt from the TCP and the grip point read off tick marks on the bar.

### `d11_moving_fixture_unlock`

- The stand's top slopes 1° towards the gate, so the ball rests against the gate the same way every trial
  (simulation: a level floor with a seeded spread).
- The latch is one printed part with two small springs: about 0.5 N up, about 1.2 N to hold it down (simulation cap
  0.6 N). The fixture weighs about 120 g with its latch (simulation 165 g).
- Insertion, latch depth, withdrawal and lift come from the record check, which takes the fixture's pose from the left
  TCP when the gripper closes.

### `d12_reciprocal_sliding_transfer`

- The simulation's friction of 0.05 becomes self-adhesive PTFE film on both scoop floors and all six cube faces; an
  acceptance check requires the cube to slide at 3–6° and stay put at 2°.
- Arrival speed, velocity match, braking, relocation and tilt come from the record; the cube may be off both scoops for
  at most 0.1 s (simulation 0.09 s), judged on 60 fps video.

### `d13_supported_cube_flip_relay`

- The tray floor is lined with rubber, so the cube tips rather than slides (simulation friction 0.65). The cube's face
  towards the right arm is red and its bottom face blue, so the judges can see which face is up.
- "Flip complete" becomes: lying flat within about 10°, at rest on the tray. The release rule (the pusher leaves before
  45° while the cube still turns) is judged on 60 fps side video.

### `s01_cup_route_delivery`

- The ball is not thrown up at t = 0: it hangs in a dropper and falls from rest onto the catch point, released 1.0 s
  after the robot first breaks a light beam. The cart's belt stage starts the simulation's sine at that trigger. The
  dropper and the beam posts are new obstacles.
- The rebound plates are 3 mm steel (simulation restitution 0.9); the cup and cart floors are lined with foam. Holds:
  catch 0.5 s (simulation 0.18 s), cart 1 s (0.7 s).

### `s02_plate_catch_transport_release`

- The ball falls from rest out of a servo-latch dropper at the toss apex (simulation: tossed at t = 0 with a small
  sideways speed), 1.0 s after the robot breaks a light beam; the basin's belt stage starts its sine at that trigger.
- Holds 1 s (simulation 0.3 / 0.4 / 0.7 s); "centred" means within 35 mm and less than 5 mm relative motion; the
  waypoints (25 mm radius) are judged from the robot's record.

### `s03_clear_gate_hockey`

- The rink is a home-made air table level with the robot's base riser (simulation table friction 0.004).
- The incoming puck starts at rest in a cradle and is launched by a pendulum striker 0.1 s after the robot first breaks
  a light beam (simulation: already moving at 0.35 m/s at t = 0). The blocker hangs from a carriage on two rods under
  an overhead beam (a new obstacle); "pushed aside" is the carriage passing a red mark.
- The simulation's horizon is 35 s; here 30 s.

### `s04_impact_release_relay`

- The cue is a 30 mm ball rolling on the raised deck (the simulation's sliding block at friction 0.01 cannot be built),
  released down a short ramp 0.5 s after the robot first breaks a light beam, so that it passes the simulation's start
  point at about 0.35 m/s.
- A magnet holds the gate shut instead of the simulation's zero-preload spring; the deck curbs are 14 mm high
  (simulation 4 mm). The braking hold is 1 s (simulation 0.5 s).

### `s05_sliding_receive_align_deliver`

- The simulation's level lane with the cube already sliding becomes a PTFE-topped lane sloping about 6°: the cube
  starts at rest behind a servo latch and leaves the end at about the simulation's exit speed. A light beam starts the
  latch and the platform's stage.
- The tray floor and the cube are covered with PTFE (simulation friction 0.05). Holds: receive 0.3 s (simulation
  0.1 s), staging 0.5 s (0.3 s), transfer 1 s (0.5 s).

### `s06_cube_flip_route_recover`

- Nothing moves at t = 0, so there is no device. The launch surface has a silicone rubber top (simulation friction
  0.65) and the chute is lined with cork, chosen by a slide test against the simulation's 0.47.
- Tilt, turn rate and speed thresholds are the simulation's, read from 60 fps video against tick marks; the flip hold
  is 0.5 s (simulation 0.25 s).

### `s07_conveyor_load_brake_unload`

- In the simulation the belt and the carriage move from the first instant and the carriage coasts freely. Here both
  are stepper-driven at the simulation's speeds and start when the fingertips first break a light beam over the belt.
- Braking: the carriage's handle senses the grip (both fingers on its side plates) and stops the drive within 0.1 s.
  Reaching the rail's end before the cube is set on the carriage fails, as in the simulation.
- Holds 1 s (simulation 0.25 s and 0.5 s); "lifted" is judged from the record.

### `s08_load_switch_recover`

- The robot first presses a start button, which starts both belts (simulation: they move from the first step). The
  simulation's free-running cart rides a flat lane belt at its speed; the conveyor's rollers become a flat belt.
- The angled branch rails become a straight divider; the switch has stops and turns stiffly, and its angle is read
  against a line. The heights are judged from level side cameras, so this task has three judges' cameras.

### `s09_toss_recatch_delivery`

- The ball starts at rest in the cup (simulation: lobbed into it at the start); state 1 becomes "the ball in the cup,
  still relative to it, for 1 s".
- The cup hangs 400 mm to the side of the TCP, as in the simulation, on a carbon-fibre tube clamped to the gripper
  housing (about 200 g; simulation 350 g). The sliding box runs on a belt-driven module on the simulation's sine,
  started by the operator, so the AI must watch it.
- The toss is judged on 60 fps video and the record check (the ball leaves the cup floor, flies free for at least
  0.06 s and clears the rim).

### `s10_swinging_load_transit_dock`

- In the simulation the pendulum is released from 0.25 rad at the start, so it is already swinging. In the real scene
  it hangs still: a real swing would die out while the AI is still writing its program, and no fixed holder can release
  it without standing in the ball's path. The swing comes from the robot's own motion, mainly from the stop at B.
- "Settled" is judged on video, in the side camera W1: the rod within ±2° of hanging straight down (the ball within
  ±5 mm) for 1 s (simulation: hinge angle below 0.07 rad and rate below 0.18 rad/s for 0.35 s or 0.5 s, about ±3–4 mm
  at the ball). States 1 and 4 hold for 1 s (simulation 0.35 and 0.5 s); the dock hold of state 5 lasts 0.5 s, as in
  the simulation. The positions and speeds of the bar's centre (waypoints, braking, floor, slow dock entry) are checked
  from the robot's own record, where the bar's centre is the TCP.
- The YAM stands on a 280 mm riser, as in the YAM simulation (its pedestal), so that it reaches the bar from above.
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

### `s11_cylinder_rescue_route_deliver`

- In the simulation the cylinder is already rolling and the pocket already sliding. Here the cylinder rests behind a
  servo gate; the robot presses a start pad with the tray's underside, which drops the gate and starts the pocket on
  the simulation's law. The lane slopes 8 mm so the cylinder leaves its end at about the simulation's speed.
- Holds 1 s (simulation 0.3, 0.2 and 0.7 s); all states are judged on 60 fps video from a top and a side camera.

### `s12_moving_bridge_puck_relay`

- In the simulation everything moves from the first control step. Here a scene controller starts a servo kicker (the
  puck), a geared stepper (the bridge, 0.35 rad/s) and a micro servo (the gate's 2.6 s cycle) on the robot's first
  control step: the lab's driver sends it one byte with every command; a lamp marks the start for the judges.
- The puck starts at rest, fully on the lane (simulation: already moving at 0.55 m/s); the exit lane runs on to a
  backstop instead of ending in a drop. The simulation's horizon is 32 s; here 30 s.

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position` at 100 Hz, rows `dt` apart (a multiple of 0.01 s), at most 10 s per call. Each arm's 6 joints, with the gripper opening in m (0 to 0.094) for an arm whose
  gripper is used; 6 to 14 values, as each task's `/spec` lists them. Targets outside the joint limits are clipped; a row faster than a joint's speed limit or
  outside the safe area is not run, nor any row after it.
- Observations: cameras `overview` and `closeup` (fixed, 640 × 480 RGB, calibrated); the proprioception `joint_pos`,
  `joint_vel` (most tasks), `tcp_pose` (and the grippers' opening where it is used). `/kinematics` serves fk and ik for the hand TCPs.
- Not given: object poses, the checks, any success signal. Each instruction gives the world frame, the arm bases, the
  scene's objects with their sizes and positions, the waypoints and the safe area.

## Grading

Two judges score each trial from its recordings ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)), by
the task's SOP §4, helped by the task's record check (`files/tools/<code>_record_check.py`), which reads the trial
folder's `proprio.csv`, `spec.json` and `events.jsonl`, picks the last episode and checks the TCP path against the task's
geometry and deadline. The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and
`verdict.txt` `pending_judges`, a placeholder Harbor needs; the verdict goes into the trial sheet. Every task has
`[metadata] end_judgement = "history"`: the states count as they happen, in order, and the task succeeds when the
last one is complete within the 30 s; what the robot does after that is not judged. A robot, camera or network fault,
a pause inside the judged part, or a scene set up wrong voids a trial; it is run again.

## Tasks

| Task | Family | Goal | Arms | Step limit | end_judgement |
|---|---|---|---|---|---|
| [`pandadyn-d01-reciprocal-cup-relay-real`](pandadyn-d01-reciprocal-cup-relay-real/README.md) | `d01_reciprocal_cup_relay` | catch a dropped ball in the left cup, throw it to the moving right cup and back from a second point, then drop it into a moving cart | 2 | 15000 | `history` |
| [`pandadyn-d02-strike-catch-merge-real`](pandadyn-d02-strike-catch-merge-real/README.md) | `d02_strike_catch_merge` | strike two balls released down lanes with the paddle in the air, catch both in the cup, moving it between catches, and put both in a basin | 2 | 15000 | `history` |
| [`pandadyn-d03-cooperative-puck-course-real`](pandadyn-d03-cooperative-puck-course-real/README.md) | `d03_cooperative_puck_course` | hit a sliding puck with the paddles in turn, left, right, left, right, through three gaps of a post row and across a goal line | 2 | 15000 | `history` |
| [`pandadyn-d04-shared-tray-transport-discharge-real`](pandadyn-d04-shared-tray-transport-discharge-real/README.md) | `d04_shared_tray_transport_discharge` | carry a tray with a ball on two forks through two waypoints, re-centre the ball, tip it into a basin | 2 | 15000 | `history` |
| [`pandadyn-d05-moving-ramp-relay-real`](pandadyn-d05-moving-ramp-relay-real/README.md) | `d05_moving_ramp_relay` | pass a ball from a cup into a swinging channel and catch it from the outlet, twice with the channel turned the second time, then put it in a basin | 2 | 15000 | `history` |
| [`pandadyn-d06-moving-bank-relay-real`](pandadyn-d06-moving-bank-relay-real/README.md) | `d06_moving_bank_relay` | strike a puck off a motor-driven bank board onto the other paddle, again through the second gap onto the moved paddle, then shoot it across a goal line | 2 | 15000 | `history` |
| [`pandadyn-d07-spring-gate-switchyard-real`](pandadyn-d07-spring-gate-switchyard-real/README.md) | `d07_spring_gate_switchyard` | hold a spring gate open by its handle and swing it over while the paddle sends a puck round the yard, intercepts it and shoots it across a goal line | 2 | 15000 | `history` |
| [`pandadyn-d08-pendulum-energy-relay-real`](pandadyn-d08-pendulum-energy-relay-real/README.md) | `d08_pendulum_energy_relay` | push a hanging pendulum with one paddle, catch and brake it with the other, push it back, touch it again and let it hang still | 2 | 15000 | `history` |
| [`pandadyn-d09-lever-launch-catch-reload-real`](pandadyn-d09-lever-launch-catch-reload-real/README.md) | `d09_lever_launch_catch_reload` | pour a ball from a cup into a lever launcher, strike it up with a mallet and catch it, reload and launch again, then land the ball in a box that slides by itself | 2 | 15000 | `history` |
| [`pandadyn-d10-moving-grasp-handover-real`](pandadyn-d10-moving-grasp-handover-real/README.md) | `d10_moving_grasp_handover` | press a start button, grasp a bar off a running belt, carry it through a point, hand it over while it moves, lay it into a sliding slot | 2 | 15000 | `history` |
| [`pandadyn-d11-moving-fixture-unlock-real`](pandadyn-d11-moving-fixture-unlock-real/README.md) | `d11_moving_fixture_unlock` | grip a fixture off its stand, push a peg into its socket while it moves, press the latch open, pull the peg out, let the ball roll down a chute into a basin | 2 | 15000 | `history` |
| [`pandadyn-d12-reciprocal-sliding-transfer-real`](pandadyn-d12-reciprocal-sliding-transfer-real/README.md) | `d12_reciprocal_sliding_transfer` | slide a slippery cube from one level scoop onto the other while both move, brake, carry it, slide it back the same way, set it down on a platform | 2 | 15000 | `history` |
| [`pandadyn-d13-supported-cube-flip-relay-real`](pandadyn-d13-supported-cube-flip-relay-real/README.md) | `d13_supported_cube_flip_relay` | carry a cube on a moving tray, tip it twice with short pusher strokes (red face up, then blue), bring it to the output point | 2 | 15000 | `history` |
| [`pandadyn-s01-cup-route-delivery-real`](pandadyn-s01-cup-route-delivery-real/README.md) | `s01_cup_route_delivery` | catch a dropped ball in a cup, pour it into the far channel, let it roll off onto a rebound plate, catch it again in the air, put it into a moving cart | 1 | 15000 | `history` |
| [`pandadyn-s02-plate-catch-transport-release-real`](pandadyn-s02-plate-catch-transport-release-real/README.md) | `s02_plate_catch_transport_release` | catch a dropped ball on a plate, carry it through two waypoints, release it into a moving basin | 1 | 15000 | `history` |
| [`pandadyn-s03-clear-gate-hockey-real`](pandadyn-s03-clear-gate-hockey-real/README.md) | `s03_clear_gate_hockey` | touch an incoming puck, strike it into a sliding blocker bar, let it come back, strike it again to bank off the green rail into the goal | 1 | 15000 | `history` |
| [`pandadyn-s04-impact-release-relay-real`](pandadyn-s04-impact-release-relay-real/README.md) | `s04_impact_release_relay` | strike a rolling cue ball into a gate's tail so the gate releases a ball down a chute, hit that ball through a passage, stop it in the target circle | 1 | 15000 | `history` |
| [`pandadyn-s05-sliding-receive-align-deliver-real`](pandadyn-s05-sliding-receive-align-deliver-real/README.md) | `s05_sliding_receive_align_deliver` | receive a cube sliding off a lane on a level tray, slide it to the staging mark by moving the tray, carry it through two waypoints, match a moving platform and set the cube on it | 1 | 15000 | `history` |
| [`pandadyn-s06-cube-flip-route-recover-real`](pandadyn-s06-cube-flip-route-recover-real/README.md) | `s06_cube_flip_route_recover` | tip a cube onto its marked face with a short push, push it onto a chute, meet it from downhill near the chute's end while it still slides, bring it to rest in the pocket | 1 | 15000 | `history` |
| [`pandadyn-s07-conveyor-load-brake-unload-real`](pandadyn-s07-conveyor-load-brake-unload-real/README.md) | `s07_conveyor_load_brake_unload` | pick a cube off a running belt, set it on a running carriage, grip the carriage's handle to stop it, regrasp the cube and put it in a dock | 1 | 15000 | `history` |
| [`pandadyn-s08-load-switch-recover-real`](pandadyn-s08-load-switch-recover-real/README.md) | `s08_load_switch_recover` | press start, pick a cube off a running conveyor, drop it into a belt-carried cart, throw a switch so the cart takes the near lane, lift the cube back out | 1 | 15000 | `history` |
| [`pandadyn-s09-toss-recatch-delivery-real`](pandadyn-s09-toss-recatch-delivery-real/README.md) | `s09_toss_recatch_delivery` | bring a cup holding a ball to a launch point, toss the ball up, catch it again with the cup moved sideways, drop it into a sliding box | 1 | 15000 | `history` |
| [`pandadyn-s10-swinging-load-transit-dock-real`](pandadyn-s10-swinging-load-transit-dock-real/README.md) | `s10_swinging_load_transit_dock` | grip a bar with a hanging pendulum, carry it past an obstacle, brake, settle and dock the ball | 1 | 15000 | `history` |
| [`pandadyn-s11-cylinder-rescue-route-deliver-real`](pandadyn-s11-cylinder-rescue-route-deliver-real/README.md) | `s11_cylinder_rescue_route_deliver` | press a start pad that releases a cylinder down a lane, catch it in a tray, roll it through a guide channel, catch it again, lay it left to right into a sliding pocket | 1 | 15000 | `history` |
| [`pandadyn-s12-moving-bridge-puck-relay-real`](pandadyn-s12-moving-bridge-puck-relay-real/README.md) | `s12_moving_bridge_puck_relay` | strike a kicked puck onto a turning bridge, intercept it on the exit lane, strike it again through a cycling gate and across the goal line | 1 | 15000 | `history` |

Every task: 1 h for the AI, up to 3 resets (the step limit counts the whole trial), the two cameras above, one start
state, 30 s of real time for the sequence.
