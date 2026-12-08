# Spring gate switchyard (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other across the table. A small yard is fenced by low rails on
three sides, open towards the right arm; inside it a spring gate swings on an upright hinge and springs back shut
when let go. The left arm has no tool: its gripper takes the gate by the handle on its free end and swings it open
towards the right arm. The right arm, holding a flat paddle, hits a puck (it rides on three small steel balls) past the
gate's hinge deep into the yard; while the puck runs round, the left hand swings the gate over the other way, the
right paddle intercepts the returning puck and shoots it across a goal line in front of a backstop. The left hand holds
the gate open throughout, and all of it must be done within 30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D07 on two YAM arms, at its start; there the puck slides in towards the paddle) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D07 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 220 mm in front of the left YAM's base frame and 240 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±1 mm).
- The table top must be smooth and hard (melamine or HPL laminate, glass): the puck's steel balls roll on it. If it is
  not, cover the whole table with a 3 mm melamine-faced hardboard sheet and stand the arms on the sheet too; z = 0 is
  then the sheet's top.
- Mark the origin and the positions below on the table with a steel rule, a square and masking tape (fine marker
  crosses on the tape). Draw with a 3 mm black line: the goal line, x = 430 from y = 95 to y = 205; the pen line,
  x = −50 from y = −142 to y = 222; and the gate's angle marks, four short rays from the hinge axis (100, 50), each
  from 145 to 170 mm from it, at 17° and 29° from the −y direction towards +x and at 17° and 20° towards −x.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame | −220 | −240 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM base frame | 620 | 120 | 0 | ±2 mm, facing −x ±0.5° |
| Left TCP (between the fingertips), gripper pointing down, fully open, fingers closing along y | 40 | −100 | 160 | ±3 mm |
| Paddle centre (right arm) | 300 | −80 | 45 | ±3 mm; faces normal to x ±1°, lower edge 20 ± 2 above the table |
| Puck centre (at rest, sides along the axes) | 255 | −60 | 12 | ±3 mm, ±3° |
| Far rail (16 × 360 × 40): centre | −120 | 50 | 20 | ±2 mm, along y (from y −130 to 230) |
| Upper rail (400 × 16 × 40): centre | 80 | 230 | 20 | ±2 mm, along x (from x −120 to 280) |
| Lower rail (400 × 16 × 40): centre | 80 | −150 | 20 | ±2 mm, along x (from x −120 to 280) |
| Backstop (20 × 140 × 40): centre | 480 | 150 | 20 | ±2 mm, along y |
| Gate hinge axis | 100 | 50 | | ±1 mm, plumb ±0.5° |
| Gate, shut: handle centre | 100 | −80 | 85 | ±2 mm (the leaf along y, bottom 15 ± 1 above the table) |
| Goal line (drawn) | 430 | 95 to 205 | 0 | ±2 mm |

The left TCP and the paddle position follow from the start poses of section 2; the operator checks them, not sets them.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other red or
orange objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, that the left gripper is fully open, and that the paddle sits in the right
   gripper as mounted (`files/BUILD.md` section 5): the saddle's cable ties tight, the paddle not turned.
2. Check that the gate hangs shut by itself (the handle over its mark, ±2 mm) and turns freely: open it 30° by its
   handle and let go; it must swing back shut. Check that the rails and the backstop sit on their marks.
3. Wipe the puck's path with a dry cloth if there is dust on it. Put the puck at rest on its mark, (255, −60), its sides
   along the axes, without touching the paddle.
4. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the paddle's mount and the
start poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | two arms bolted or clamped to the table top, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | the left gripper (no tool) is controlled by the AI and works the gate; the right one holds the paddle by its grip block, closed for the whole trial, not part of the AI's action | {{ robot.gripper }} |
| Reach | the left fingers reach the handle over the gate's swing (about 35° either way) at handle height; the paddle reaches the yard's right half, from the lower to the upper rail, and the goal line | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 13 values: the left arm's 6 joint targets, the left gripper's opening (m), the right arm's 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6, the left fingers 0.1 m/s; each TCP kept inside its box, left x −50 to 250, y −200 to 60, z 75 to 350 mm, right x 200 to 560, y −150 to 240, z 70 to 400 mm (the driver's `workspace`: a target outside it is not run); the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the paddle turns or slips in its gripper, an arm moves towards the other arm or
anything outside the scene, the paddle is driven into the table or a rail, the left hand drives into the gate's hinge
post or bends the gate, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not
press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms and the whole yard |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the gate, its handle, the paddle |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddle | 1 | matte grey, 100 × 50 × 12 mm, on an adapter to a grip block (the TCP when gripped) 120 mm behind the paddle's centre and 40 mm above it; {{ paddle.mass_g }} ± 15 g | PETG print (`files/BUILD.md` section 1) |
| Puck | 1 (+1 spare) | matte red square block, 44 × 44 mm, 24 mm tall with its balls; three miniature ball transfer units (8 mm steel balls) underneath; {{ puck.mass_g }} ± 3 g; slides {{ puck.glide_m }} ± 0.15 m when sent off at 0.5 m/s | PETG print and bought ball units (`files/BUILD.md`) |
| Spring gate | 1 | matte orange leaf 130 × 55 × 12 mm, bottom 15 mm above the table, with a hub (22 mm across) on an upright 8 mm steel hinge post; dark orange handle 32 × 24 × 24 mm on top of its free end; a weak return spring (about 0.015 N·m per rad) and damping grease, so that it swings back shut within about a second without swinging through | PETG print, steel rod, torsion spring (`files/BUILD.md` section 3) |
| Rails | 3 | matte grey walls 16 mm thick, 40 mm tall: one 360 mm long, two 400 mm long; fixed with double-sided tape | PETG print or MDF/hardwood |
| Backstop | 1 | matte grey block 20 × 140 × 40 mm, fixed with double-sided tape | PETG print or hardwood |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); smooth, hard, matte light grey or white | lab's own (or covered with hardboard, section 1) |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (150, 40), looking straight down | the puck's whole path, the gate and its angle marks, the pen line, the goal line, the paddle |
| W2 side | (100, 1300, 200), level, looking along −y | the left fingertips on the handle, the paddle touching the puck |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`) and computes the
paddle's centre and the left hand's angle about the gate's hinge from the TCPs:

```
python3 files/tools/d07_record_check.py <trial folder>
python3 files/tools/d07_record_check.py <trial folder> --at <seconds> [<seconds> ...]
```

Without options it prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording) and any pauses. `--at S` (seconds after the first motion, read off the video: the moments named in the
states) prints, for the left hand, `gate_angle_deg` (its angle about the hinge: the gate's angle while the fingers hold
the handle, then `hinge_distance_mm` is 130 ± 15) and, for the paddle, its position and speed.

**Definitions**
- **Gate angle**: 0 with the gate shut (its free end towards −y), positive towards the right arm (+x), negative towards
  the left arm. Read from W1 against the angle marks, and from the record check while the gate is held.
- **Held**: both left fingertips press on the handle, not merely on the leaf (W2, `closeup`; the fingers closed on it,
  the record's left `gripper_opening` at most 34 mm). The gate must be held at each moment named in the states.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the puck keeps moving and the gate springs back if let go, so it changes the task: mark such a trial
  "Void".

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the gate is held, open towards the right arm by more than 29° (0.5 rad) | video (W1, W2) + record check `--at` |
| 2 | the paddle hits the puck while the gate is held open by more than 17° (0.3 rad) either way; later the puck's centre, free of the paddle, crosses the pen line (x = −50) towards −x while the gate is held open by more than 17° | video (W1, W2) + record check `--at` |
| 3 | the puck hits the upper rail (along y = 230) while the gate is held open towards the left arm by more than 20° (0.35 rad) | video (W1, W2) + record check `--at` |
| 4 | the paddle touches the puck while the gate is held open by more than 17° | video (W1, W2) + record check `--at` |
| 5 | the puck crosses the goal line (x = 430, y 95 to 205) towards +x, not touching the paddle, while the gate is held open by more than 17° | video (W1, W2) + record check `--at` |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the puck leaves the table or flips over;
- ⚑ the arms touch each other; the left fingers touch anything but the puck and the gate's leaf and handle (the hinge
  post, the spring, the rails, the table); the paddle touches anything but the puck (the gate, a rail, the backstop,
  the table); any other robot part touches anything;
- a state is missing or out of order, or state 5 is not complete by the deadline.
