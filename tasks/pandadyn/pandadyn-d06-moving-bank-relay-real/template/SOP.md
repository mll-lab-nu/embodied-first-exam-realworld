# Moving bank relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other across the table, each holding a flat paddle near the
table top. A wall of posts with two gaps stands between them, with a side rail and a backstop; on the left arm's side a
belt drive slides a yellow bank board back and forth along a 45° line. A puck that slides almost freely (it rides on
three small steel balls) lies in front of the right paddle. The right paddle strikes it back through the first gap; it
banks off the moving board onto the left paddle; the right paddle strikes it back again through the second gap onto the
left paddle, now moved and turned; and the left paddle shoots it back through that gap across the goal line, all within
30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D06 on two YAM arms, at its start; there the puck slides in towards the right paddle and the board runs in a slot in the table) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D06 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 450 mm in front of the left YAM's base frame.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±1 mm).
- The table top must be smooth and hard (melamine or HPL laminate, glass): the puck's steel balls roll on it. If it is
  not, cover the whole table with a 3 mm melamine-faced hardboard sheet and stand the arms and the drive on the sheet
  too; z = 0 is then the sheet's top.
- Mark the origin and the positions below on the table with a steel rule, a square and masking tape (fine marker
  crosses on the tape, outside the puck's paths); draw the goal line, x = 420 from y = 105 to y = 215, with a 3 mm black
  line, and mark the bank board's stroke: its centre's two ends, (24, −96) and (−104, 32), and two lines across its
  path 10 mm inside them.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame | −450 | 0 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM base frame | 680 | 0 | 0 | ±2 mm, facing −x ±0.5° |
| Left paddle centre | −100 | 170 | 45 | ±3 mm; faces normal to x ±1°, lower edge 20 ± 2 above the table |
| Right paddle centre | 250 | −10 | 40 | ±3 mm; faces normal to x ±1°, lower edge 15 ± 2 above the table |
| Puck centre (at rest, sides along the axes) | 210 | −5 | 12 | ±3 mm, ±3° |
| Posts (24 × 50 × 60): centres | 160 | −85, 65, 85, 235 | 30 | ±2 mm, sides along the axes |
| Side rail (480 × 16 × 70): centre | 150 | 290 | 35 | ±2 mm, along x (from x −90 to 390) |
| Backstop (20 × 140 × 70): centre | 480 | 160 | 35 | ±2 mm, along y |
| Goal line (drawn) | 420 | 105 to 215 | 0 | ±2 mm |
| Bank board (80 × 12 × 32, yellow): middle of its stroke | −40 | −32 | 19 | ±2 mm; faces normal to (0.71, 0.71) ±1°; stroke 90 ± 2 each way along (−0.71, 0.71); one cycle 9.42 ± 0.15 s |
| Bank drive: push rod (from the board along its line, to its end at the carriage) | at most to (240, −310) | | ≤ 40 | moves with the board |
| Bank drive: extrusion with rail, motor and belt (beside the rod, 40 mm on its −y side) | from (24, −152) to (264, −392) | | ≤ 40 | ±3 mm, along the 45° line |

The paddle positions follow from the start poses of section 2; the operator checks them, not sets them. The board's
position at the start is not set: it runs all the time.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other red or
yellow objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each paddle sits in its gripper as mounted (`files/BUILD.md`
   section 4): the saddle's cable ties tight, the paddle not turned.
2. Check that the bank board is running (the drive's switch on, the board sliding smoothly between its end marks). If
   it was off, switch it on and wait until it has homed and runs its cycle (about 15 s). Never stop it between trials.
3. Check that the posts, the rail and the backstop sit on their marks (a hard hit can shift one: put it back).
4. Wipe the puck's path with a dry cloth if there is dust on it. Put the puck at rest on its mark, (210, −5), its sides
   along the axes, without touching the right paddle.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the paddles' mounts and the
start poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | two arms bolted or clamped to the table top, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | each holds one paddle by its grip block, closed for the whole trial; the grippers are not part of the AI's action | {{ robot.gripper }} |
| Reach | each paddle reaches its side of the post wall at puck height, the left one both rebound places and the second gap | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 12 joint targets, left arm first. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −350 to 120 and y −150 to 280, right x 200 to 620 and y −150 to 280, both z 70 to 400 mm (the driver's `workspace`: a target outside it is not run); the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if a paddle turns or slips in its gripper, an arm moves towards the other arm, the bank
drive or anything outside the scene, a paddle is driven into the table or a post, or a part breaks; then press "Fail"
(the AI's motion caused it) or "Void" (it did not). If the bank board stops or jams, press "Void". Do not press
"Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms and the whole course |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the post wall, the bank board, the paddles |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddles | 2 | matte grey, 100 × 50 × 12 mm, on an adapter to a grip block (the TCP when gripped) 120 mm behind the paddle's centre and 40 mm above it; {{ paddle.mass_g }} ± 15 g each | PETG print (`files/BUILD.md` section 1) |
| Puck | 1 (+1 spare) | matte red square block, 44 × 44 mm, 24 mm tall with its balls; three miniature ball transfer units (8 mm steel balls) underneath; {{ puck.mass_g }} ± 3 g; slides {{ puck.glide_m }} ± 0.15 m when sent off at 0.5 m/s | PETG print and bought ball units (`files/BUILD.md`) |
| Posts | 4 | matte grey blocks 24 × 50 × 60 mm, heavy enough not to move when hit (filled, about 100 g or more), fixed with double-sided tape | PETG print (100 % infill or filled with sand) or hardwood |
| Side rail | 1 | matte grey wall 480 × 16 × 70 mm, fixed with double-sided tape | PETG print in two parts, or MDF/hardwood |
| Backstop | 1 | matte grey block 20 × 140 × 70 mm, fixed with double-sided tape | PETG print or hardwood |
| Bank board and its drive | 1 | matte yellow board 80 × 12 × 32 mm on PTFE glide pads (bottom 3 mm above the table), on a push rod from a belt-driven linear rail along the 45° line; stepper motor, Arduino Nano, on/off switch; moves offset = 90 · sin(2π t / 9.42 s) mm about (−40, −32) | `files/BUILD.md` sections 1–3; sketch `files/tools/d06_bank_drive.ino` |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); smooth, hard, matte light grey or white | lab's own (or covered with hardboard, section 1) |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (80, 60), looking straight down | the puck's whole path, the gaps, the bank board and its stroke marks, the goal line, the paddles |
| W2 side | (80, −1300, 150), level, looking along +y | the paddles touching the puck and the board, the paddles' heights |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`) and computes each
paddle's centre from its TCP:

```
python3 files/tools/d06_record_check.py <trial folder>
python3 files/tools/d06_record_check.py <trial folder> --compare <seconds> <seconds>
```

Without options it prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording) and any pauses. `--compare S1 S2` (seconds after the first motion, read off the video: the puck hitting the
left paddle at state 2, then at state 4) prints how far each paddle moved and turned between them (`left_paddle`,
`moved_mm`, `turned_deg`).

**Definitions**
- **Brisk strike**: the puck leaves the right paddle towards −x while it is right of the post wall (its centre at
  x > 180), at 200 mm/s or more: in W1, its centre moves 20 mm or more in the first 0.1 s (6 frames) after it leaves the
  paddle.
- **Hits the left paddle**: the puck reaches the left paddle at 80 mm/s or more (W1: 8 mm or more in the last 0.1 s
  before the contact).
- **The board moves**: at the moment the puck touches the board, the board's centre is between the two lines 10 mm
  inside its stroke's ends (there it moves faster than 20 mm/s).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the puck and the board keep moving, so it changes the task: mark such a trial "Void".

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the right paddle strikes the puck briskly | video (W1) |
| 2 | the puck passes through the first gap (y −60 to 40) towards −x, then, touching nothing else, hits the moving bank board, then hits the left paddle | video (W1, W2) |
| 3 | the right paddle strikes the puck briskly again | video (W1) |
| 4 | the puck passes through the second gap (y 110 to 210) towards −x and hits the left paddle; the left paddle's centre is at least 35 mm from where it was at state 2 and turned by at least 14° | video + record check `--compare` |
| 5 | the left paddle hits the puck, which passes through the second gap towards +x and crosses the goal line (x 420, y 105 to 215) towards +x; the right paddle does not touch it after it has passed the gap | video (W1) |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the puck leaves the table or flips over;
- ⚑ the paddles or arms touch each other; a paddle touches anything but the puck (a post, the rail, the backstop, the
  bank board, the table); any other robot part touches anything, the bank drive included;
- a state is missing or out of order, or state 5 is not complete by the deadline.
