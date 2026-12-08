# Moving ramp relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other across the table. The left one holds an open square cup
with a ball in it; the right one, on a low riser, holds a straight open channel on a side adapter. The cup pours the
ball into the channel's inlet half; the channel, swinging briskly, lets it run out of its outlet end, and the cup
catches it in the air. They do it twice, the channel at a clearly different angle the second time, and the cup then
puts the ball into a raised basin, all within 30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D05 on two YAM arms, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D05 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 360 mm in front of the left YAM's base frame and 80 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- The left YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on
  the table top (±1 mm); the right YAM's on a riser block, 80 ± 1 mm above the table top.
- Mark the origin and the positions below on the table with a steel rule, a square and masking tape (fine marker
  crosses on the tape).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame | −360 | −80 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM base frame (on its riser) | 500 | 140 | 80 | ±2 mm, facing −x ±0.5° |
| Cup: centre of its floor's top surface | −150 | −60 | 70 | x, y ±3 mm, z ±2 mm; level ±1°; turned 50° from +x towards +y ±1° |
| Channel: centre of its floor's top surface | 40 | 0 | 150 | x, y ±3 mm, z ±2 mm; level ±1°, along y, outlet end towards −y |
| Ball, on the cup's floor | about −146 | about −67 | 89 | within 20 mm of the cup's centre, at rest |
| Basin: centre of its inner floor (inside 150 × 150, floor top 80, rim 140) | −160 | 300 | 80 | ±3 mm, sides along the axes |

The tool positions follow from the start poses of section 2; the operator checks them, not sets them.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each tool sits in its gripper as mounted (`files/BUILD.md`
   section 3): the saddle's cable ties tight, the tool not turned. Take the ball out of the channel or the basin, or
   pick it up from the table or the floor.
2. Check that the basin sits on its marks.
3. Put the ball on the cup's floor near its centre (within 20 mm) and let it come to rest.
4. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the tools' mounts and the start
poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | the left arm bolted or clamped to the table top, the right one on an 80 mm riser block clamped or bolted to the table; bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | each holds one tool by its grip block, closed for the whole trial; the grippers are not part of the AI's action | {{ robot.gripper }} |
| Reach | the cup reaches the channel's inlet half, the points where the ball comes out of the outlet and the basin; the channel swings and turns about its start | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 12 joint targets, left arm first. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −450 to 150, y −350 to 350, z 80 to 450 mm, right x −50 to 450, y −250 to 350, z 120 to 450 mm (the driver's `workspace`: a target outside it is not run); the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if a tool turns or slips in its gripper, an arm moves towards the other arm or
anything outside the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do
not press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the cup, the channel and the basin |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the channel and the cup's working area |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cup | 1 | matte blue open box, inside 140 × 140 mm, walls 55 mm high and 5 mm thick, floor 5 mm; an adapter from the middle of one wall to a grip block 120 mm behind the cup's centre and 40 mm above its floor's top; {{ cup.mass_g }} ± 15 g | PETG print (`files/BUILD.md` section 1) |
| Channel | 1 | matte grey straight channel, 280 mm long, open at both ends; floor 72 mm wide and 8 mm thick, walls 40 mm high and 8 mm thick; a side adapter from the middle of one wall to a grip block 120 mm behind the channel's centre (along the channel), 200 mm to the side and 40 mm above its floor's top; the outlet end marked with a white stripe; {{ channel.mass_g }} ± 15 g | PETG print |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 3 g, low bounce | {{ ball.source }} |
| Basin | 1 | matte blue open box, inside 150 × 150 mm, walls 60 mm high, on a stand that puts its floor's top 80 mm above the table; fixed with double-sided tape | PETG prints or plywood/MDF, painted |
| Riser block | 1 | rigid block 80 ± 1 mm tall, at least 200 × 200 mm, top flat and level; clamped or bolted to the table; the right YAM bolted on top | the lab's own (aluminium plate, plywood) |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (0, 50), looking straight down | the ball in the cup and in the channel (where it first touches the channel), the basin |
| W2 side | (100, −1300, 250), level, looking along +y | the ball leaving the outlet, its flight and the catches |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`) and computes the
cup's centre, the channel's frame and its outlet end from the TCPs:

```
python3 files/tools/d05_record_check.py <trial folder>
python3 files/tools/d05_record_check.py <trial folder> --at <seconds> [<seconds> ...]
python3 files/tools/d05_record_check.py <trial folder> --compare <seconds> <seconds>
```

Without options it prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in
each recording) and any pauses. `--at S` (seconds after the first motion, read off the video: the moment the ball
leaves the outlet) prints the outlet's speed (`channel_outlet`, `speed_mm_s`); `--compare S1 S2` (the moments of the
two entries into the channel) prints how far the channel turned between them (`channel`, `turned_deg`).

**Definitions**
- **Into the inlet half**: the ball, no longer touching the cup, touches the channel at more than 45 mm from the
  channel's middle towards its inlet end (W1; the channel's middle is marked with a line across its floor).
- **Moving exit**: the ball leaves the channel over its outlet end while the outlet end moves at 100 mm/s or more
  (record check `--at`).
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 6's completion (or the deadline) holds the
  robots while the ball keeps rolling, so it changes the task: mark such a trial "Void".

They look for the 6 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the ball goes from the cup into the channel's inlet half | video (W1, `closeup`) |
| 2 | it leaves by the outlet end, the outlet moving at 100 mm/s or more | video (W2) + record check `--at` |
| 3 | the cup catches it | video |
| 4 | it goes into the inlet half again, the channel turned by at least 17° from its orientation at state 1 | video + record check `--compare` |
| 5 | it leaves by the outlet end, the outlet moving at 100 mm/s or more | video (W2) + record check `--at` |
| 6 | the cup catches it; then the ball lies in the basin, not touching the cup, for 1 s | video |

The task succeeds at the moment state 6 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- the ball leaves the outlet while the outlet moves slower than 100 mm/s, or leaves the channel any other way than over
  its outlet end;
- ⚑ the ball touches the table, the floor or a robot part other than the cup and the channel, or comes to rest anywhere
  but in the cup, the channel or the basin;
- ⚑ the arms touch each other; the cup and the channel touch each other or anything but the ball; any other robot part
  touches anything (the basin, the riser, the table);
- a state is missing or out of order, or state 6 is not complete by the deadline.
