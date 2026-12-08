# Lever launch, catch and reload (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other. The left one carries a mallet, the right one an open cup
with a ball in it. Between them stands a launcher: a lever with a small basket at one end and a sprung strike pad on a
side arm. Beside it a green box slides back and forth on a motor-driven rail all the time. The right arm pours the ball
into the basket and moves away; the left arm strikes the pad so that the ball flies up; the cup catches it; the ball is
loaded and launched a second time, and must end up riding in the moving box, all within 30 s of the arms' first
motion. The mallet must never touch the ball.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D09 on two YAM arms, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D09 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, under the centre of the launcher's basket: 220 mm in front of the left arm's base and
  280 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each arm's base frame is the origin of its kinematic model, at the centre of the base's mounting face. The left arm
  stands on a 100 mm block, so its base frame is 100 mm above the table top; the right arm stands on the table.
- Mark the origin and the +x direction with a cross of masking tape and a 1 m line of tape along +x; measure every
  position below from them with a steel rule and a square.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left arm (`yam-0`) base frame, on its block | −220 | −280 | 100 | ±2 mm, facing +x ±0.5° |
| Right arm (`yam-1`) base frame | 480 | 260 | 0 | ±2 mm, facing −x ±0.5° |
| Launcher hinge axis (centre of the shaft) | 120 | 0 | 130 | ±2 mm; the shaft along y ±0.5° |
| Basket: centre of its floor's top surface, lever at rest on its rest stop | 0 | 0 | 142 | ±2 mm (follows from the stand) |
| Strike pad: centre of its top face, at rest | 160 | −105 | 181 | ±2 mm |
| Sliding box: centre of its inside floor, at the middle of its travel | 280 | −30 | 25 | x ±2 mm, z ±2 mm; the rail along y ±0.5° |
| Sliding box: its centre's travel (the ends of the sine) | 280 | −230 and 170 | | ±3 mm |
| Speed marks (red tape beside the rail, across it) | 245 to 315 | −203 and 143 | 0 | ±2 mm |
| Mallet centre | 160 | −170 | 220 | ±3 mm, faces along the axes ±2° |
| Cup point: centre of the cup's inside floor | 140 | 160 | 160 | ±3 mm, floor level ±1° |
| Ball on the cup's floor | 140 | 160 | {{ 160 + ball.diameter_mm / 2 }} | x, y ±10 mm, at rest |

The mallet and cup positions follow from the start poses of section 2 and the tool mounting (`files/BUILD.md`); the
operator checks them, not sets them.

Zones in the air (nothing marks them; listed so the operator knows where things will go): the clear point
(0, 0, 180), which the cup point must leave by more than 160 mm after each load; the ball's launch height, z = 200 for
its centre.

**The sliding box's motion.** The box stage (`files/BUILD.md`, section 5) moves the box's centre along y as
y = −30 + 200 · sin(0.2 rad/s · t) mm: one cycle in 31.4 s, at most 40 mm/s at the middle of the travel, slowing to a
stop at each end. It runs without a break from before the first trial to after the last: do not stop it between trials
or for a `/reset`. Between the two red speed marks the box moves faster than 20 mm/s.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream"), except the sliding box's place in its cycle,
which is wherever it is when the AI starts.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other
orange, red, green or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each tool sits in its bracket as mounted (`files/BUILD.md`,
   section 4): the bracket screws tight, the mallet's faces along the axes, the cup level, both grippers fully open.
   After a `/reset` the ball may be anywhere, even moving in the box: wait until both robots have stopped before you
   reach into the scene.
2. Check the launcher: the lever lies on its rest stop (basket level), the strike pad stands up at rest (its top at
   z = 181 ± 2), nothing is in the basket, the stand sits on its marks.
3. Check the box stage: the box is moving along its rail, smoothly, between its two ends; the stage's lamp shows
   "running". If it has stopped, restart it (`files/BUILD.md`, section 5) and let it run one full cycle (32 s) before
   you go on. Take nothing out of the box while it moves except the ball.
4. Put the ball on the cup's floor near its centre (±10 mm). It must lie still.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two arms with at least 6 joints that meet the requirements below. Reference: two I2RT YAM arms with the I2RT linear
two-finger gripper, as in the simulation. One arm is not enough: the ball is loaded, struck and caught by different
tools.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1 (the left one on a rigid 200 × 200 × 100 mm block), facing each other | {{ robot.model }} |
| Tools | each gripper's housing carries its tool in a printed clamp bracket (`files/BUILD.md`, section 4): the mallet on the left arm, the cup on the right; each tool's adapter runs between the open fingers. The grippers stay fully open for the whole trial; the driver ignores the two gripper values of the action | {{ robot.gripper }} |
| Payload | each arm carries its tool (about 200 g with its bracket) and, on the right, the ball, at the speeds the task needs (strikes and catches at up to about 1 m/s) | |
| Reach | the mallet reaches onto the strike pad (mallet centre down to z = 115); the cup reaches over the basket tipped about 95° to pour, beside the strike pad and above the sliding box to catch and release, and the area outside the clear zone | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper (ignored here), left arm (`yam-0`) first. The driver smooths the targets for the arm's own controller (e.g. a jerk-limited filter), so that a sudden change cannot trip a protective stop | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the joint limits of the maker's model (i2rt YAM URDF); speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −60 to 200, y −400 to −100, z 190 to 450, right x −150 to 350, y −20 to 350, z 120 to 450 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 250 mm; one e-stop for both arms within the operator's reach, and the box stage's stop button next to it | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the ball or a tool is flung towards a person, the arms move towards each other or
anything outside the scene, a tool turns in its bracket, or a part breaks; then press "Fail" (the AI's motion caused
it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in
section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the launcher, the cup and the sliding box |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the launcher, the strike pad and the box |

**Resets.** On `/reset` the robot service moves both arms straight to their start poses, all joints together, at half
the speed limits. Watch every reset: if a tool would hit the launcher, the box or the other arm, press the e-stop, then
"Void" (the reset move is not the AI's).

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Mallet tool | 1 | solid block 50 × 50 × 30 mm (grey), on a 12 mm square adapter that puts its centre 120 mm ahead of the TCP, 130 mm to the side and 75 mm below it (section 2 of `files/BUILD.md`); about 200 g with its bracket | PLA/PETG print of `files/stl/mallet_tool.stl` (block at 100 % infill) |
| Cup tool | 1 | open square cup, inside 140 × 140 mm, walls 55 mm high and 5 mm thick, 5 mm floor, matte blue, with its adapter; about 200 g with its bracket | PLA/PETG print of `files/stl/cup_tool.stl` |
| Clamp brackets | 2 | hold each tool's mounting tab rigidly against its gripper's housing, the adapter between the open fingers | made for the lab's gripper (`files/BUILD.md`, section 4) |
| Lever | 1 | beam 180 × 50 × 16 mm with the basket (inside 54 × 54, walls 12 mm) and the strike arm (36 mm wide, out to y = −105); matte yellow; {{ lever.mass_g }} ± 10 g with the pad, spring and screw | print of `files/stl/lever.stl`, a 4 mm steel shaft, 2 × 624ZZ bearings |
| Strike pad | 1 | 36 × 50 × 12 mm, matte red, on a compression spring (about 0.08 N/mm), its top 45 mm above the strike arm's centre, about 30 mm travel | print of `files/stl/strike_pad.stl`, M6 screw, spring (`files/BUILD.md`) |
| Launcher stand | 1 | pedestal with a 130 × 130 mm foot plate, two bearing cheeks, the rest stop that holds the lever level, a 2 mm rubber pad on the pedestal top (the swing stop) | print of `files/stl/launcher_stand.stl`; fixed to the table |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g, not bouncy | {{ ball.source }} |
| Sliding box and its stage | 1 | open box, inside 150 × 150 mm, walls 60 mm, floor top 25 mm above the table, matte green, on a belt-driven rail along y at x = 280 that moves it on the sine of section 1 | print of `files/stl/sliding_box.stl`; the stage per `files/BUILD.md`, section 5 (rail, stepper, belt, controller, `files/firmware/d09_box_stage.ino`) |
| Robot block | 1 | rigid, 200 × 200 × 100 mm (±0.5 mm in height), under the left arm's base, both clamped to the table | aluminium or stacked plywood, the lab's own |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), matte light grey or white | lab's own |
| W2 aiming post | 1 | a post exactly 200 mm tall with a thin black line across its top, for aiming the judges' side camera (section 4) | a 20 × 20 mm aluminium extrusion cut to 200.0 mm, or a print |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (100, 0), looking straight down | the basket and the cup (loads, the catch), the strike pad and the mallet, the sliding box with its two speed marks |
| W2 side | (40, 1100, 200), level, looking along −y | the launcher from the side: the ball leaving the basket and its height, the lever, the mallet's strike, the cup's rim during the catch |

W2 is level at z = 200, so every point at z = 200 lies on its image's middle row: before the first trial stand the
aiming post at (0, 0) and turn the camera until the post's top line lies on the image's middle row; then take the post
away. A ball whose centre is above the middle row is above z = 200.

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`), computes the cup
point from the right TCP and the mallet's centre from the left TCP:

```
python3 files/tools/d09_record_check.py <trial folder> --load-s <S1> <S2> --until-s <S>
```

`--load-s` takes the moments, in seconds after the robots' first motion, at which the judges saw the first and the
second load complete; the check reports whether the cup point got more than 160 mm from the clear point after each
(`clear_1`, `clear_2`) and when. `--until-s` is the moment at which they saw state 6 complete. It prints the robots'
first motion, the **deadline** (first motion + 30 s, also as a frame number in each recording), the end of the judged
part, the intervals in which the cup is outside the clear zone, and whether the operator paused.

**Definitions**
- **Load**: the ball rests in the basket (it may touch only the basket and the lever), not touching the cup, the lever
  lying on its rest stop (level), for 0.5 s.
- **Clear**: the cup point more than 160 mm from (0, 0, 180) (`clear_1`, `clear_2` of the record check).
- **Launch**: the mallet hits the strike pad or the lever, and then the ball leaves the basket, touches nothing, and its
  centre rises above z = 200 (above the middle row of W2).
- **Catch**: after a launch the ball drops into the cup from above its rim, inside its walls, without having touched
  the table, and stays in the cup for 0.5 s (it may roll inside).
- **In the moving box**: the ball lies on the box's floor inside its walls, not bouncing, moving with the box; the box's
  centre is between the two red speed marks (so it moves faster than 20 mm/s).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 6's completion (or the deadline) holds the
  robots while the ball and the box keep moving, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 6 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | a load; after it, the cup clear | video (load), record check (`clear_1`) |
| 2 | after state 1: a launch | video (W2) |
| 3 | a catch | video |
| 4 | a load again; after it, the cup clear | video (load), record check (`clear_2`) |
| 5 | after state 4: a launch | video (W2) |
| 6 | the ball in the moving box for 1 s | video (W1) |

The task succeeds at the moment state 6 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the mallet touches the ball, at any time;
- ⚑ the cup touches anything but the ball, the lever and the strike pad (the launcher's stand, the sliding box, the
  table); the mallet touches anything but the lever and the strike pad; any other robot part touches anything; the two
  arms or their tools touch each other;
- a state is missing or out of order, or state 6 is not complete by the deadline.

A ball that falls on the table or the floor is not a failure by itself, but nothing may touch it there; the AI can
still `/reset`. If the box stage stops or stutters during the judged attempt, the trial is void.

## Others

- The box stage is part of the scene: switch it on and let it run before the first trial of a session, and switch it
  off after the last. If it stops during a trial, press "Void" and restart it per `files/BUILD.md`.
- Spare parts: keep a second ball, a second strike pad with its spring and a second lever at hand; a cracked basket or
  a bent pad screw is replaced before the next trial, and the lever's mass checked again.
