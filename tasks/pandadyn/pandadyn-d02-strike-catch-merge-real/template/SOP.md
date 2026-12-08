# Strike, catch and merge (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms stand on the table: the left one, at the table's front edge beside the
ends of two sloping ball lanes, holds a flat paddle; the right one holds an open square cup. The cup presses a start
button; a release box then opens the first lane's gate 0.25 s later and the second lane's 3.83 s later. Each ball rolls
down and flies off its lane's end; the paddle must touch it in the air. The cup catches the first ball, carries it away,
catches the second ball too, and puts both into a basin, all within 30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D02 on two YAM arms, at its start; there the gates open by themselves at 0.25 s and about 3.8 s, with no button) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D02 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- x along the table's front edge, towards the right arm (whose base faces −x); y away from the front edge; z up; z = 0
  at the table top.
- Origin: on the table top, 420 mm towards +y and 50 mm towards −x from the left YAM's base frame.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±1 mm).
- Mark the origin and the positions below on the table with a steel rule, a square and masking tape (fine marker
  crosses on the tape).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM base frame | 50 | −420 | 0 | ±2 mm, facing 60° from +x towards +y ±0.5° |
| Right YAM base frame | 460 | 80 | 0 | ±2 mm, facing −x ±0.5° |
| Paddle centre | 140 | −170 | 200 | ±3 mm; faces vertical, normal along (0.83, 0.56, 0), length rising along (−0.28, 0.41, 0.87), ±2° |
| Cup: centre of its floor's top surface | 270 | −120 | 50 | x, y ±3 mm, z ±2 mm; level ±1°, adapter towards +x |
| Lane 1 (first ball, orange): floor centre line, from its upper end to its open lower end | −220 → 60 | −90 | 310 → 220 | ±2 mm |
| Lane 2 (second ball, green): the same | −220 → 60 | 90 | 310 → 220 | ±2 mm |
| Gates: the shutters' uphill faces | −165 | ±90 | (closed: on the floor) | ±2 mm |
| Balls: resting against their closed gates | about −190 | ±90 | about 317 | (set by the gate) |
| Start button: centre of its top | 270 | −120 | 40 | ±2 mm (5 mm under the cup's underside) |
| Basin: centre of its inner floor (inside 160 × 160, floor top 5) | 300 | 240 | 5 (rim 80) | ±3 mm, sides along the axes |

The tool positions follow from the start poses of section 2; the operator checks them, not sets them.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange,
green or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each tool sits in its gripper as mounted (`files/BUILD.md`
   section 4): the saddle's cable ties tight, the tool not turned. Take the balls out of the cup or the basin, or pick
   them up from the table or the floor.
2. Re-arm the release box: press its "arm" button; both gates close and its LED turns green.
3. Put the orange ball on lane 1 (y = −90) and the green ball on lane 2 (y = 90), each on the floor just above its gate;
   each rolls against its gate and stays there.
4. Check that the lanes, the start button and the basin sit on their marks and that the button's cable is taped down
   clear of both arms.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two I2RT YAM arms (6 joints, the standard linear gripper) that meet the requirements below. Reference: two I2RT
YAM arms, as in the simulation. Other 6-joint arms do not qualify: the scene's geometry, the tools' mounts and the start
poses are made for the YAM's kinematics and reach.

| | Requirement | This site |
|---|---|---|
| Arms | two arms bolted or clamped to the table top, bases as in section 1 | {{ robot.model }} |
| Grippers | each holds one tool by its grip block, closed for the whole trial; the grippers are not part of the AI's action | {{ robot.gripper }} |
| Reach | the paddle reaches both lanes' ends; the cup reaches the button, the catch points beyond the lanes' ends and the basin | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 12 joint targets, left arm first. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot make a joint jump | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −150 to 350, y −400 to 200, z 180 to 500 mm, right x 100 to 500, y −300 to 400, z 75 to 450 mm (the driver's `workspace`: a target outside it is not run); the YAM's current limits and collision detection on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if a tool turns or slips in its gripper, an arm moves towards the lanes, the other arm
or anything outside the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not).
Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the lanes, the cup and the basin |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the lanes' ends, the paddle, the cup |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddle | 1 | matte grey, 140 × 50 × 12 mm, on a side adapter to a grip block (the TCP when gripped) 120 mm behind the paddle's centre, 140 mm towards its upper end and 40 mm off it; {{ paddle.mass_g }} ± 15 g | PETG print (`files/BUILD.md` section 1) |
| Cup | 1 | matte blue open box, inside 140 × 140 mm, walls 55 mm high and 5 mm thick, floor 5 mm; adapter from the middle of one wall to a grip block 120 mm behind the cup's centre and 40 mm above its floor's top; {{ cup.mass_g }} ± 15 g | PETG print |
| Balls | 2 (+1 spare each) | {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g, one matte orange, one matte green, low bounce | {{ ball.source }} |
| Lanes with gates, release box and start button | 1 set | two straight channels (floor 70 mm wide, walls 22 mm high, 8 mm thick, 300 mm long) on stands, each with a shutter gate lifted by a servo; Arduino Nano, 2 servos, a 30 mm low push button in a 60 × 60 × 35 mm box, an "arm" button and LED, 5 V USB supply | `files/BUILD.md` sections 1–2; sketch `files/tools/d02_release_box.ino` |
| Basin | 1 | matte blue open box, inside 160 × 160 × 75 mm deep, floor 5 mm, on the table; fixed with double-sided tape | PETG print or cut plywood/MDF, painted |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (150, 0), looking straight down | the lanes, the balls' paths, the cup from above and the balls in it, the basin |
| W2 side | (100, 1300, 300), level, looking along −y | the lanes' ends, the balls in the air, the paddle's strikes, the catches |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`) and computes the
paddle's and the cup's centres from the TCPs:

```
python3 files/tools/d02_record_check.py <trial folder>
python3 files/tools/d02_record_check.py <trial folder> --compare <seconds> <seconds>
```

Without options it prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in
each recording) and any pauses. `--compare S1 S2` (seconds after the first motion, read off the video: the first
catch, then the moment to check) prints how far the cup's centre moved between them.

**Definitions**
- **Struck in the air**: the paddle touches the ball after it has left the end of its lane and before it touches anything
  else (W2, at 60 fps: the ball's path bends at the paddle).
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 6's completion (or the deadline) holds the
  robots while the balls keep rolling, so it changes the task: mark such a trial "Void".

They look for the 6 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the paddle strikes the first (orange) ball in the air | video (W2, `closeup`) |
| 2 | the cup catches the first ball | video |
| 3 | with the first ball in it, the cup's centre is more than 60 mm from where it was at that catch | record check `--compare` + video |
| 4 | the paddle strikes the second (green) ball in the air | video |
| 5 | the cup catches the second ball, the first ball still in it | video |
| 6 | both balls lie in the basin, not touching the cup, for 1 s | video (W1) |

The task succeeds at the moment state 6 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the first ball leaves the cup between its catch and the second ball's catch;
- a ball comes to rest anywhere but in the cup or the basin before state 6;
- ⚑ the arms or tools touch each other; the paddle or the cup touches anything but the balls and (the cup's underside)
  the start button; any other robot part touches anything (the lanes, the basin, the table);
- a state is missing or out of order, or state 6 is not complete by the deadline.
