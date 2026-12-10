# Swinging load transit and dock (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** A carrier (a short bar with a pendulum hanging under it) rests on two ledges, just under
the open fingers of one YAM arm, which stands on a riser. The robot must lower its hand onto the bar, grip the bar and lift it, carry it past an
obstacle through two points in the air, stop at the second point and cancel the swing that the stop causes, then lower
it slowly until the pendulum's ball rests in a small box (the dock), all within 30 s of its first motion. The ball must
hang still whenever the task says "settled".

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S10 on one YAM arm, at its start; there the fingers start around the bar and the pendulum is already swinging) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S10 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 300 mm straight in front of the YAM's base frame.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−300, 0, 280): the base is bolted on a riser block whose top is 280 mm above the table top (±2 mm), and faces +x.
  The riser is bolted or clamped to the table, so the arm need not be levelled again between trials.
- Print `files/print/layout_sheet_A2_1to1.pdf` (A2, 100 % scale; its scale bar must measure 200 ± 1 mm), tape it flat
  with its origin cross at the origin and its x arrow along +x. It carries the footprints of the stand, the obstacle
  and the dock, and the line of the riser's front face.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame | −300 | 0 | 280 | ±2 mm, facing +x ±0.5° |
| Riser block (200 × 200 mm, top at z = 280) | −400 to −200 | −100 to 100 | 0 to 280 | ±3 mm, edges along the axes; top level ±0.2° |
| Ledge tops (two, under the ends of the bar) | −83 and +23 | −222 to −132 | 351 | ±1 mm, level |
| Carrier bar centre (resting on the ledges, long side along x) | −30 | −140 | 360 | ±2 mm, ±2° |
| Robot TCP at the start pose (between the fingertips, 50 mm above the bar's centre) | −30 | −140 | 410 | ±2 mm |
| Ball centre (hanging straight down, still) | −30 | −140 | {{ 348 - pendulum.length_mm }} | swing ≤ 2 mm |
| Obstacle, a box 80 × 120 × 110 mm | 40 to 120 | −60 to +60 | 0 to 110 | ±2 mm, edges along the axes |
| Dock, open box, inside 104 × 100 mm, centre | 70 | 190 | floor top 15, rim 70 | ±2 mm, edges along the axes |

Goal points in the air (nothing marks them; listed so the operator knows where the robot will go):
waypoint A (−50, 40, 380) and waypoint B (0, 150, 370), each a sphere of radius 35 mm for the bar's centre.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped. After a
   `/reset` the gripper opens on the way home, so a carrier still held falls: wait until the robot has stopped, then
   pick the carrier up and check it (free-swing check (c) in `files/BUILD.md`); use the spare if a part is cracked
   or bent.
2. Check that the stand, the obstacle and the dock sit on their marks on the layout sheet and that the sheet has not
   moved.
3. Put the carrier on the ledges, bar along x, pendulum hanging down between the ledges. Hold the bar by its two ends,
   bring it in from +y (the robot's left) under the open fingers (there are about 24 mm between the fingertips and the
   bar's top), and set it down: each end overhangs its ledge by 3 mm, and the bar's +y face is 7 mm beyond the ledge
   tips (±2 mm). Seen from the front and from the side, the bar's centre marks are straight under the gap between the
   fingertips. Nothing else touches it.
4. Stop the ball with one finger, let go, and wait until it hangs still (it moves less than 2 mm; about 10 s).
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any I2RT YAM that meets the requirements below. Reference: an I2RT YAM with its stock linear two-finger gripper
(linear_4310), as in the simulation. Other 6-joint arms do not qualify unless they have the same kinematics: the riser
height and the start pose are set for the YAM's reach with the gripper pointing down.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, bolted on the riser block | {{ robot.model }} |
| Gripper | the stock linear_4310 parallel gripper with its stock fingers (stroke 94 mm as controlled; i2rt gives a 95 mm throw); a target narrower than the 30 mm bar grips it with a steady force (8–15 N, as the simulation's cap of 15 N per finger; set and checked as in "Grip force setting" below), and the bar does not slip when the carrier (about {{ carrier.bar_mass_g + pendulum.mass_g }} g) swings; the fingertips reach 17 ± 2 mm below the TCP | {{ robot.gripper }} |
| Load | the carrier, about {{ carrier.bar_mass_g + pendulum.mass_g }} g: about {{ round((carrier.bar_mass_g + pendulum.mass_g) / 20) }} % of the YAM's nominal payload of 2 kg (see Payload and grip sources below) | |
| Reach | the TCP reaches the start, A, B and the dock down to z = {{ 15 + pendulum.ball_diameter_mm / 2 + pendulum.length_mm + 12 }} mm (the bar's height with the ball on the dock floor), gripper pointing down | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets and the gripper opening. The driver smooths the targets for the arm's own controller (e.g. a jerk-limited filter), so that a sudden change cannot trip a protective stop | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingers, 130 mm beyond the flange, in the frame of section 1) and the gripper opening (the state column "gripper", m); the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6, 0.1 m/s for the gripper; the TCP kept inside x −250 to 250, y −300 to 350, z 150 to 600 mm (the driver's `workspace`: a target outside it is not run); the YAM's motor current limits and collision detection on; an e-stop within the operator's reach | |

**Payload and grip sources.** The YAM's product page (https://i2rt.com/products/yam-6-dof-arm) states "Nominal
Payload: 2 kg", "Gripper Throw: 95 mm" and "Max. workspace range: 750 mm". i2rt publishes no rated gripping force. Its
SDK documentation (https://doc.i2rt.com/products/yam) says: "The SDK includes automatic gripper force limiting when the
gripper is clogged (stalled against an object). This is enabled by default with `limit_gripper_force=50.0` N." It
describes the linear_4310 gripper as having "Slightly more gripping force than the 3507".

**Grip force setting.** The simulation limits each finger's drive to 15 N (`FINGER_FORCE` in the PandaDyn image's
`robots/yam_limits.py`), so the part is squeezed with at most 15 N. On a YAM driven through I2RT's SDK, set its
gripper force limit to 15 N: `limit_gripper_force=15.0` instead of the 50.0 that `get_yam_robot` passes
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/get_robot.py#L610). The SDK turns this force F into a motor torque of F × 0.096 m / 6.57 rad + 0.3 N m
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L807-L818, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L924-L930, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/config/linear_4310.yml#L55-L61):
0.096 m is the jaws' whole stroke (both fingers together) over 6.57 rad of motor travel, so F is the squeeze between
the jaws, the force with which each finger presses on the part, the same quantity as the simulation's cap per finger.
The SDK applies the limit only once the gripper has stalled on an object, and it computes the torque from this model
(the 0.3 N m is its allowance for friction) without measuring the force. So check it: close the gripper on a force
gauge (a target narrower than the gauge); once steady it must read 8–15 N; if it does not, change
`limit_gripper_force` until it does.

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the carrier is flung or falls towards a person, the arm moves towards anything
outside the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not
press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the obstacle, B and the dock |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Carrier bar | 1 (+1 spare) | 120 × 30 × 18 mm, matte blue-grey, a centre line on both 120 × 18 mm side faces, hinge lugs under its centre; {{ carrier.bar_mass_g }} ± 5 g | PLA/PETG print of `files/stl/carrier_bar.stl` |
| Pendulum | 1 (+1 spare) | grey 12 × 12 mm rod, {{ pendulum.length_mm }} mm from the axle to the ball's centre; matte orange ball, {{ pendulum.ball_diameter_mm }} mm; rod + ball {{ pendulum.mass_g }} ± 5 g; swings freely about an axle along y, only along the bar's length; passes the free-swing check in `files/BUILD.md` | prints of `files/stl/pendulum_rod.stl` and `files/stl/pendulum_ball.stl`; M3 × 25 button-head bolt as the axle, in two 683ZZ bearings |
| Ledge stand | 1 | two ledges whose tops are level at z = 351 mm; rigid; only the two ledges reach under the bar's ends, the posts and base stay at least 30 mm from the swinging pendulum and the fingers | two 345 mm posts of 2020 aluminium extrusion, prints of `files/stl/stand_base.stl` and 2 × `files/stl/ledge_head.stl` |
| Obstacle | 1 | box 80 × 120 × 110 mm, matte orange, fixed to the table | print of `files/stl/obstacle.stl`, or wood painted matte orange |
| Dock | 1 | open box, inside 104 × 100 mm, inner floor top 15 mm above the table, rim 70 mm above the table, matte blue, fixed to the table | print of `files/stl/dock.stl` |
| Riser block | 1 | rigid block 280 ± 1 mm tall, top at least 200 × 200 mm, flat and level; bolted or clamped to the table at x −400 to −200, y −100 to 100; the YAM base bolted on top | the lab's own (aluminium plate and extrusion, or plywood box) |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), matte light grey or white | lab's own |
| Layout sheet | 1 + 1 spare | A2 matte paper; the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheet_A2_1to1.pdf` |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 side | (0, −900, 280), level, looking along +y | the swing along x (the only way the pendulum can swing), the ledges, the obstacle; at the dock, the rod's upper part above the obstacle (the obstacle and the dock's walls hide the docked ball) |
| W2 front | (900, 30, 280), level, looking along −x | the bar's height and path from the front, the obstacle and the dock; the pendulum end-on |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`), where the bar's
centre is the TCP:

```
python3 files/tools/s10_record_check.py <trial folder> --length-mm {{ pendulum.length_mm }} --ball-mm {{ pendulum.ball_diameter_mm }}
```

It prints the robot's first motion (the arm's or the gripper's), the **deadline** (first motion + 30 s, also as a frame
number in each recording), the end of the judged part (`judged_until`: state 5 complete as far as the record shows, or
the deadline), and whether each of its checks holds. It judges nothing after `judged_until`.

**Definitions**
- **Gripped**: both fingers press the bar on its centre marks (±10 mm), closed with the TCP at the bar's centre height,
  z = 360 ± 2 mm (`grip_height`; the fingertips' lower ends then are about 8 mm below the bar's underside), and the bar does
  not slip in the fingers. The record check finds the height from the gripper opening; if the record has no "gripper"
  column, the judges check it in W2.
- **Settled**: seen in W1 (the pendulum swings only along x, so W2 sees it end-on), the rod stays within ±2° of hanging
  straight down from the hinge, relative to the bar (the ball within ±5 mm), for 1 s. At the dock the judges look at the
  rod's upper part, above the obstacle.
- **On the dock floor**: no camera sees the ball touch the floor (the dock's walls hide its lower part), so the record
  decides: the bar's centre within 3 mm of z = {{ 15 + pendulum.ball_diameter_mm / 2 + pendulum.length_mm + 12 }}, the height at which the ball touches the floor with the rod
  hanging straight, and within 35 mm horizontally of the dock's centre (`dock_position`).
- **Near the dock**: the ball's lowest point below the dock's rim, and its centre within
  {{ 57 + pendulum.ball_diameter_mm / 2 }} mm in x and {{ 55 + pendulum.ball_diameter_mm / 2 }} mm in y of the dock's centre.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and `judged_until` holds the robot while the pendulum
  keeps moving, so it changes the task: mark such a trial "Void" (the record check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it, and the bar must be gripped in
all of them.

| State | Condition | Judged from |
|---|---|---|
| 1 | the carrier is lifted off the ledges (touches neither) and settled | video |
| 2 | the bar's centre has passed within 35 mm of waypoint A (`waypoint_A`) | record check |
| 3 | the bar's centre has stopped within 35 mm of waypoint B: below 25 mm/s for 0.2 s (`braked_at_B`) | record check |
| 4 | after state 3, settled again | video |
| 5 | for 0.5 s: the ball on the dock floor (`dock_position`), and settled; it went into the dock slowly (`slow_dock_entry`) | record check + video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the carrier slips out of the fingers or falls; the bar's centre goes below z = 160 mm (`bar_floor`);
- ⚑ the carrier or the pendulum touches the obstacle;
- ⚑ any part of the robot touches the pendulum, the ledges or stand, the obstacle, the dock or the table (only the
  fingers may touch anything, and only the bar);
- the fingers close on the bar with the TCP more than 2 mm above or below the bar's centre (`grip_height`): the
  record's TCP then does not stand for the bar's centre;
- while the ball is near the dock, the bar's centre (`slow_dock_entry`) or the ball (video, where it can be seen) moves
  faster than 50 mm/s;
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).
