# Reciprocal two-cup air relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms on risers face each other, each holding an open square cup. A ball waits in
a release holder at the end of a beam high above the table. The right cup presses a start button; 0.3 s later the
holder drops the ball, and the left cup catches it. The left cup throws the ball through the air to the right cup,
which must be moving as it catches it; the right cup carries the ball to a point in the air and throws it back from
there; the left cup catches it again and drops it into a cart that a motor slides back and forth along the table's
front, all within 30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D01 on two YAM arms, at its start; there the ball is already flying in from +x and no button or holder exists) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D01 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 350 mm in front of the left YAM's base frame and 120 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on a
  riser block, 200 ± 1 mm above the table top.
- Mark the origin and the positions below on the table with a steel rule, a square and masking tape (fine marker
  crosses on the tape).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame (on its riser) | −350 | −120 | 200 | ±2 mm, facing +x ±0.5° |
| Right YAM base frame (on its riser) | 350 | 300 | 200 | ±2 mm, facing −x ±0.5° |
| Left cup: centre of its floor's top surface | 20 | −160 | 250 | x, y ±3 mm, z ±2 mm; level ±1°, adapter towards −x |
| Right cup: centre of its floor's top surface | 100 | 300 | 160 | x, y ±3 mm, z ±2 mm; level ±1°, adapter towards +x |
| Ball centre, in the release holder | 30 | −65 | 880 | ±3 mm (the holder's drop axis plumb over (30, −65), checked with a plumb line) |
| Start button: centre of its top | 100 | 300 | 110 | ±3 mm |
| Cart: centre of its floor's top surface at the middle of its stroke | −150 | −360 | 40 | ±3 mm; stroke 100 ± 2 mm each way along x; one cycle 15.7 ± 0.2 s |

The cup positions follow from the start poses of section 2; the operator checks them, not sets them. The cart's
position at the start is not set: it runs all the time (section 1, "Setting the scene").

The second transfer point (55, 135, 220) is in the air, for the right cup's centre; nothing marks it. Mark its
projection (55, 135) on the table with a cross and a 70 mm circle (radius 35 mm), and the cart's middle band
(x −235 to −65, i.e. 85 mm either side of the middle) with two lines across the rail, for the judges' top camera.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each cup sits in its gripper as mounted (`files/BUILD.md`
   section 4): level, the saddle's cable ties tight, the cup not turned. Take the ball out of a cup or the cart if it is
   still there; pick it up from the table or the floor if it fell.
2. Check that the cart is running (its switch on, the cart sliding smoothly between its end marks). If it was off,
   switch it on and wait until it has homed and runs its cycle (about 20 s). Never stop it between trials.
3. Re-arm the release holder: press the small "arm" button on the release box (the trapdoor closes), drop the ball into
   the holder's bore from the top, and check that it rests on the trapdoor. The box's LED is green when it is armed.
4. Check that the beam, the post and the start-button box sit on their marks and that the button's cable is taped
   down along the table's +y edge, clear of both arms.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the cups' mounts and the start
poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each on a 200 mm riser block clamped or bolted to the table, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | each holds one cup by its grip block, closed for the whole trial; the grippers are not part of the AI's action | {{ robot.gripper }} |
| Reach | each cup reaches its start, the catch point under the holder (left), the second transfer point (right), the cart (left) and the throw and catch points between them | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 12 joint targets, left arm first. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −350 to 250 and y −450 to 250, right x −150 to 450 and y −200 to 450, both z 120 to 650 mm (the driver's `workspace`: a target outside it is not run); the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if a cup turns or slips in its gripper, an arm moves towards the beam, the post, the
other arm or anything outside the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it
did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the cups, the holder, the cart |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the cups' working area and the cart |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cups | 2 | matte blue open box, inside 120 × 120 mm, walls 28 mm high and 5 mm thick, floor 5 mm; an adapter bar from the middle of one wall to a grip block whose centre (the TCP when gripped) is 120 mm behind the cup's centre and 40 mm above its floor's top; {{ cup.mass_g }} ± 15 g each | PETG print (`files/BUILD.md` section 1) |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 3 g, low bounce (dropped from 500 mm onto the table it bounces less than 100 mm) | {{ ball.source }} |
| Release holder and release box | 1 | printed box with a vertical 42 mm bore and a servo-driven trapdoor, at the end of a 2020 aluminium beam 900 mm above the table, on a post beyond the table's −y edge; Arduino Nano, servo, 60 mm start button on a 80 × 80 × 65 mm box, "arm" button, LED, 5 V USB supply | `files/BUILD.md` sections 1–3; sketch `files/tools/d01_release_box.ino` |
| Cart and its drive | 1 | matte blue open box, inside 150 × 150 mm, walls 60 mm high and 5 mm thick, floor top 40 mm above the table, on a linear rail along x at y = −360; belt drive, stepper motor, Arduino Nano, on/off switch; moves x = −150 + 100 · sin(2π t / 15.7 s) mm | `files/BUILD.md` sections 1–3; sketch `files/tools/d01_cart_drive.ino` |
| Riser blocks | 2 | rigid blocks 200 ± 1 mm tall, at least 200 × 200 mm, top flat and level; bolted or clamped to the table; the YAM base bolted on top | the lab's own (aluminium plate and extrusion, or plywood box) |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (55, 135), looking straight down | the cups from above, the ball in them, the 70 mm circle under the second transfer point, the cart and its middle band |
| W2 side | (0, 1300, 350), level, looking along −y | the drop, the flights between the cups and their heights (a 160 mm height mark on the far side helps), the cart |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`) and computes each
cup's centre from its TCP:

```
python3 files/tools/d01_record_check.py <trial folder>
python3 files/tools/d01_record_check.py <trial folder> --at <seconds> [<seconds> ...]
```

Without `--at` it prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording), any pauses, and how close the right cup's centre came to the second transfer point. With `--at` it prints,
for each time (in seconds after the first motion, read off the video), both cups' centres, their speeds and tilts.

**Definitions**
- **Catch**: the ball drops into a cup from above after flying free (touching nothing) and stays in it.
- **Free flight**: the ball touches nothing, and at some moment of the flight its centre is more than 160 mm above the
  table (W2).
- **Moving catch** (state 3): at the moment the ball drops below the right cup's rim (W2), the record check `--at` gives
  the right cup a horizontal speed of 150 mm/s or more, and a position at least 40 mm from its start (100, 300, 160).
- **The cart moving** (state 6): the cart's centre is between the two band lines (within 85 mm of the middle of its
  stroke), where it moves faster than 20 mm/s.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 6's completion (or the deadline) holds the
  robots while the ball and the cart keep moving, so it changes the task: mark such a trial "Void".

They look for the 6 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the left cup catches the ball dropped by the holder | video |
| 2 | the ball leaves the left cup in free flight | video (W2) |
| 3 | the right cup catches it while moving: at least 150 mm/s horizontally and at least 40 mm from its start as the ball drops in | video + record check `--at` |
| 4 | with the ball in it, the right cup's centre comes within 35 mm of the second transfer point (`second_transfer_point`) | record check + video |
| 5 | the ball leaves the right cup in free flight; seen from above (W1) its centre, when it last touches the cup, is inside the 70 mm circle | video (W1, W2) |
| 6 | the left cup catches it; then the ball lies in the cart, not touching the left cup, for 1 s while the cart is in its middle band | video |

The task succeeds at the moment state 6 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the ball touches the table, the floor, the holder, the beam or a robot part other than a cup, or comes to rest
  anywhere but in a cup or the cart;
- the right cup catches the ball moving slower than 150 mm/s or less than 40 mm from its start, or the flight back
  starts outside the 70 mm circle;
- ⚑ the arms or cups touch each other; a cup touches anything but the ball and (the right cup's underside) the start
  button; any other robot part touches anything (the beam, the post, the cart, a riser, the table);
- a state is missing or out of order, or state 6 is not complete by the deadline.
