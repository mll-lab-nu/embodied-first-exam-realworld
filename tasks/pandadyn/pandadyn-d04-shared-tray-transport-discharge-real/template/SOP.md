# Shared tray transport and discharge (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other. Each holds a small open cradle (a fork), and the two forks
hold one tray by its two side tabs. A ball lies in the tray against one wall. Working together, the arms must carry the
tray through two points in the air, bring the ball to rest at the tray's centre, move the tray beside a basin and tip
the ball into the basin, all within 30 s of their first motion, without dropping the tray or spilling the ball
elsewhere.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D04 on two YAM arms, at its start; there the ball starts at the tray's centre and each fork is fixed to its gripper's housing) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D04 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 450 mm in front of the left YAM's base frame and 150 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±1 mm): both arms are bolted or clamped flat to the table, with no riser.
- Print `files/print/layout_sheet_A1_1to1.pdf` (A1, 100 % scale; its scale bar must measure 200 ± 1 mm), tape it flat
  with its origin cross at the origin and its x arrow along +x. It carries the basin's footprint and the projections
  of the start and goal positions.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame | −450 | −150 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM base frame | 590 | 150 | 0 | ±2 mm, facing −x ±0.5° |
| Left fork: centre of its cradle floor's top surface | −75 | −20 | 96 | x, y ±3 mm, z ±2 mm; open side towards +x, floor level ±1° |
| Right fork: centre of its cradle floor's top surface | 215 | −20 | 94 | x, y ±3 mm; z 2 ± 1 mm below the left fork's, so that the tray slopes slightly towards +x and the ball stays at the +x wall; open side towards −x, floor level ±1° |
| Tray: centre of its floor's top surface | 70 | −20 | 99 | ±3 mm, long sides along y |
| Ball centre: against the middle of the tray's +x wall, touching the rim's top edge | {{ 170 - (ball.diameter_mm ** 2 / 4 - 81) ** 0.5 }} | −20 | {{ 99 + ball.diameter_mm / 2 }} | y ±5 mm |
| Basin: centre of its inner floor's top surface (inside 200 × 200 mm) | 70 | −250 | 5 (rim 50) | ±3 mm, edges along the axes; standing on the table |

The fork positions follow from the start poses of section 2, which put the forks where this table says; the operator
checks them, not sets them.

Goal points in the air (nothing marks them; listed so the operator knows where the tray will go), for the tray's
centre: waypoint A (120, −60, 130) and waypoint B (20, 80, 130), each a sphere of radius 25 mm; the exit point
(70, 0), within 40 mm horizontally at any height. The tray's centre must stay at or above z = 45 mm.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each fork sits in its gripper as mounted (`files/BUILD.md`):
   cradle floors level, open sides facing each other. After a `/reset` the tray may have fallen off the forks (onto the table or into the basin): wait
   until both robots have stopped before you pick it up, and check the tray and its tabs for cracks (use a new print
   if one is damaged).
2. Check that the basin sits on its outline on the layout sheet and that the sheet has not moved.
3. Lay the tray in the forks: each tab flat on a cradle floor, the tray's long sides along y, the tray centred between
   the forks (the gap between each tab's end and its cradle's back wall equal on both sides, ±3 mm).
4. Put the ball against the middle of the tray's +x inner wall (the wall nearer the right arm), on the tray's centre
   line (±5 mm). It must stay there by itself; if it rolls away from the wall, the tray does not slope towards +x:
   check the forks' heights (section 1) before you go on.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the forks' mounts and the
start poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | two arms bolted or clamped to the table top, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | each holds one support fork by its grip block, closed for the whole trial (`files/BUILD.md` section 4) with the lab's usual close command, at most the SDK's default force limit of 50 N (i2rt states no rated gripping force); the grippers are not part of the AI's action | {{ robot.gripper }} |
| Load | each arm carries its fork (about 120 g) and half of the tray with the ball (about {{ (tray.mass_g + ball.mass_g) / 2 }} g), about {{ 120 + (tray.mass_g + ball.mass_g) / 2 }} g in all: about {{ round((120 + (tray.mass_g + ball.mass_g) / 2) / 20) }} % of the YAM's nominal payload of 2 kg (see Payload and grip sources below); the grip on the block holds the fork without turning when the tray is tilted 30° | |
| Reach | each fork reaches its start, A, B and the exit point at the heights the task needs (tray centre 45–200 mm), and the two forks can roll the tray about x by 30° at the exit point | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 12 joint targets, left arm first. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −350 to 0, right x 140 to 520, both y −200 to 200 and z 70 to 400 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 400 mm, so that the forks cannot meet; the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**Payload and grip sources.** The YAM's product page (https://i2rt.com/products/yam-6-dof-arm) states "Nominal
Payload: 2 kg", "Gripper Throw: 95 mm" and "Max. workspace range: 750 mm". i2rt publishes no rated gripping force. Its
SDK documentation (https://doc.i2rt.com/products/yam) says: "The SDK includes automatic gripper force limiting when the
gripper is clogged (stalled against an object). This is enabled by default with `limit_gripper_force=50.0` N." It
describes the linear_4310 gripper as having "Slightly more gripping force than the 3507".

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the tray is flung or falls towards a person, the arms move towards each other or
anything outside the scene, a fork turns in its gripper, or a part breaks; then press "Fail" (the AI's motion caused
it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in
section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the tray and the basin |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the tray and the basin |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files of the tray, the ball and the basin are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Support forks | 2 | open cradle, inside 70 × 70 mm, 5 mm floor, 18 mm walls on three sides; grip block (the TCP when gripped) 120 mm behind the cradle's centre and 40 mm above its floor, with a saddle plate on top; 120 ± 10 g each with its cable ties, as the simulation's fork (120 g) | PETG print (`files/BUILD.md` section 1) |
| Tray | 1 | matte blue, inside 200 × 240 mm, rim 9 mm, floor 5 mm, a 90 mm circle marked on its floor around the centre; two tabs, 60 mm wide and 8 mm thick, sticking out 44 mm beyond the walls from the middle of the 240 mm sides; {{ tray.mass_g }} ± 10 g with the tabs | prints of `files/stl/tray_body.stl` and 2 × `files/stl/tray_tab.stl`, joined with 4 M3 screws |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g, not bouncy | {{ ball.source }} |
| Basin | 1 | open box, inside 200 × 200 × 45 mm deep, walls and floor 5 mm, matte blue, standing on the table (inner floor top 5 mm, rim 50 mm above it); fixed to the table | print of `files/stl/basin.stl` |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), its top level with both arms' base frames (±2 mm); matte light grey or white | lab's own |
| Layout sheet | 1 + 1 spare | A1 matte paper; the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheet_A1_1to1.pdf` |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (70, −100), looking straight down | the ball on the tray (the 90 mm circle), the tray's path, the basin |
| W2 side | (70, −1000, 120), level, looking along +y | the tabs in the forks, the tray's height, the ball leaving the tray over its −y wall |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and takes the
tray's centre as the midpoint of the two forks (4 mm higher), which holds while both tabs sit in their forks:

```
python3 files/tools/d04_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robots' first motion, at which the judges saw state 5 complete; without
it the check runs up to the deadline. It prints the robots' first motion, the **deadline** (first motion + 30 s, also as
a frame number in each recording), the end of the judged part (`judged_until`), and whether each of its checks holds.
It judges nothing after `judged_until`. Its `fork_spacing` check is only a hint: when it fails, look closely at the
video for a tab leaving its cradle; it is not a failure by itself.

**Definitions**
- **Shared support**: each tab rests in its fork's cradle (touching it; it may slide inside it); neither tab has left its
  cradle.
- **Ball centred**: seen in W1 (from above), the ball's centre is inside the 90 mm circle on the tray floor (within
  45 mm of the tray's centre).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the ball keeps rolling, so it changes the task: mark such a trial "Void" (the record check's `no_pause`
  fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | shared support, the ball in the tray, for 1 s | video |
| 2 | with shared support, the tray's centre has passed within 25 mm of waypoint A, then within 25 mm of waypoint B (`waypoint_A`, `waypoint_B`) | record check + video |
| 3 | after state 2, with shared support: the ball is centred and does not roll (moves less than 5 mm relative to the tray) for 1 s | video |
| 4 | with shared support, the tray's centre is within 40 mm (horizontally) of the exit point (`exit`) | record check + video |
| 5 | the ball lies in the basin, does not touch the tray, and does not move for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the ball leaves the tray before state 4, or lands anywhere but the basin;
- ⚑ the tray falls out of a fork, or the tray's centre goes below z = 45 mm at any time (`tray_floor`);
- ⚑ the arms or forks touch each other; any robot part other than the forks touches the tray or the ball; a robot part
  or a fork touches the basin or the table;
- a state is missing or out of order, or state 5 is not complete by the deadline (the record check's `within_deadline`
  fails when the exit comes later than 1 s before it).
