# Impact release, interception and passage relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM on the table holds an upright paddle. When the robot first breaks a light beam
across a raised deck, a small controller lets a cue ball roll down a short ramp and along the deck. The robot must
strike the cue ball into the long tail of a gate, so that the gate swings open and lets a ball roll down a sloping
chute; then hit that ball through a passage between two walls, touch it again and stop it in a target circle, all
within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S04, at its start; there the cue is a sliding block, already moving) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S04 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 150 mm in front of the YAM's base frame and 50 mm to its left.
- x to the robot's right, y forward (away from the robot), z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (50, −150, 0): the base is clamped on the table top, facing +y.
- Mark the origin and the x axis on the table (a cross of tape), and the footprints of the arm's base, the deck's legs,
  the latch post, the chute stands, the beam posts and the passage walls, the passage's centre line, the line 105 mm
  into the passage, the target circle and the gate's 26° line, at the positions below
  (`files/images/layout_top_view.png` is to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame (on the table) | 50 | −150 | 0 | ±2 mm, facing +y ±0.5° |
| Paddle centre (at the start pose), upright, turned 11.5° about z | 200 | 150 | 160 | ±3 mm, upright ±1°, turn ±1° |
| TCP at the start pose (between the fingertips) | 200 | 150 | 210 | ±2 mm |
| Deck top (level ±0.1°), curbs 14 high at its −x end and +y edge | −330 to 450 | 20 to 210 | 97 | ±2 mm, z ±1 mm |
| Launch ramp, its low edge on the deck at x = 360 | 360 to 450 | 122 to 182 | 97 to 108.5 | ±2 mm, ridges along x ±0.5° |
| Cue ball centre, at rest on the ramp against the finger | 430 | 152 | 121 | ±2 mm |
| Chute floor's top, centre line (inside 60 wide, walls 12 high) | −300 to 50 | −60 | 120 at x = −300, 12 at x = 50 | ±2 mm, z ±1 mm |
| Latch pivot (vertical axis); gate plate across the chute towards −y, tail over the deck towards +y | −185 | 0 | 102 | ±1 mm, axis vertical ±0.5° |
| Ball centre, at rest against the gate | −233 | −60 | 118 | follows from the chute and the gate |
| Gate's 26° line (tape on the table, under the tip's path) | −131 | −150 to −100 | 0 | ±1 mm |
| Beam posts (20 × 20, 140 tall), centres | 200 | −10 and 240 | 0 to 140 | ±3 mm; the beam at z = 125 ± 2, along y |
| Passage walls (20 × 130 × 60), centres, long sides along (0.343, −0.939) | 372 and 269 | −275 and −313 | 0 to 60 | ±2 mm, ±0.5° |
| Passage entry (start of its centre line, tape) | 298 | −233 | 0 | ±2 mm |
| Line 105 mm into the passage (tape, 90 long, across it) | 334 | −332 | 0 | ±2 mm |
| Target circle (tape), radius 50 | 367 | −437 | 0 | ±2 mm |

The paddle's position follows from the start pose of section 2; the operator checks it, not sets it.

The cue ball, released {{ controller.release_delay_s }} s after the beam fires, passes x = 328 at 0.35 ± 0.05 m/s
about 1.0 s after the trigger, rolling straight along y = 152 (checked in `files/BUILD.md` §6).

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0; with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the paddle sits in the
   fingers as mounted (`files/BUILD.md`): upright, the grip block's pockets around the fingertips. After a `/reset`
   wait until the robot has stopped before you reach into the scene.
2. Pick up the cue ball and the ball from wherever they are; wipe them if they are dusty. Check that the deck, the
   ramp, the chute, the latch post, the beam posts and the walls sit on their marks.
3. Close the gate: turn it back until the magnets snap it shut (plate across the chute, tail along +y over the deck).
   Set the ball on the chute's floor about 30 mm above the gate and let it roll against the gate: it must rest there
   and the gate must stay shut.
4. On the scene controller press ARM: the finger goes down across the ramp, the LED turns on. If the LED does not turn
   on, press ARM again (a press while armed disarms it). Set the cue ball on the ramp between the ridges, against the
   finger.
5. Check that the robot is clear of the beam: the controller's LED must stay steady (it blinks once the beam has fired;
   then disarm, put the cue ball back and arm again). Step back out of every camera's view, and out of the beam; check
   that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, clamped to the table | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the paddle's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the paddle upright, TCP pointing down: over the deck from x = −100 to 450 (paddle centre down to z = 110), along the chute's exit and the passage (x 100 to 450, y −60 to −480, paddle centre down to z = 30) | |
| Payload | the paddle ({{ paddle.mass_g }} g) and the impacts of the cue ball and the ball at up to about 1.5 m/s | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial; joint 4 is 0.024 rad from its lower limit there | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −100 to 550, y −550 to 280, z 80 to 400 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the paddle is flung, turns in the fingers or breaks, or the arm moves towards
anything outside the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause" while an
attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the deck's middle, the chute's exit and the passage's entry |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`, the scene controller's program in
`files/tools/scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddle tool | 1 (+1 spare) | blue paddle 12 × 100 × 50 mm; dark-grey 14 × 14 post up to a grip block with two fingertip pockets; {{ paddle.mass_g }} ± 10 g | PLA/PETG print of `files/stl/paddle_tool.stl` |
| Cue ball | 1 (+1 spare) | matte orange, hard, {{ cue.diameter_mm }} mm, {{ cue.mass_g }} ± 3 g; rolls straight | {{ cue.source }} |
| Ball | 1 (+1 spare) | matte orange, hard, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g; rolls straight | {{ ball.source }} |
| Deck | 1 | 780 × 190 mm rigid smooth plate (10 mm acrylic, or melamine-faced board), matte blue, top 97 mm above the table, level within 0.1°; 14 mm curbs at its −x end and +y edge | `files/BUILD.md` §3 |
| Launch ramp and finger | 1 | 90 × 60 mm wedge, 7° slope up to 11.5 mm, two guide ridges; MG90S servo with a finger across the ramp | print of `files/stl/launch_ramp.stl`, MG90S servo |
| Chute | 1 | 366 mm along its slope, floor 60 inside, walls 8 × 12, matte grey; on two stands | 2 prints of `files/stl/chute_half.stl`; prints of `chute_stand_high.stl` and `chute_stand_mid.stl` |
| Latch | 1 | gate plate 12 × 125 × 45, tail 6 × 130 × 24, tip block, matte orange; on two 623ZZ bearings on a grey post; magnet detent | prints of `files/stl/latch_gate.stl` and `latch_base.stl`; `files/BUILD.md` §5 |
| Passage walls | 2 | 20 × 130 × 60 mm, matte orange | prints of `files/stl/passage_wall.stl` (or wood) |
| Beam | 1 | IR break-beam pair (e.g. Adafruit 2168, 5 mm, range up to 500 mm) on two 140 mm 20 × 20 posts, beam at z = 125 | bought; 2020 extrusion |
| Scene controller | 1 | Arduino Uno or Nano, 5 V supply, ARM button and LED in a box | `files/BUILD.md` §4, `files/tools/scene_controller.ino` |
| Table | 1 | flat, rigid and level (±0.2°), covering x −400 to 600 and y −560 to 300 at least, matte light grey or white, smooth enough for a ball to roll | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 high | (100, −150, 1400), aimed straight down at (100, −150, 0) | the cue ball's path and the strike, the gate's angle against the 26° line, the ball in the chute, the passage, the 105 mm line and the target circle |
| W2 side | (1100, −300, 250), aimed at (0, −150, 80) | the paddle's touches on the cue ball and the ball, the ball leaving the chute, its speed in the target circle |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
paddle's centre from the TCP:

```
python3 files/tools/s04_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete. The
check prints the robot's first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording), the end of the judged part (`judged_until`), and whether each of its checks holds. It judges nothing after
`judged_until`.

**Definitions**
- **Gate angle**: from the gate's shut position, about its pivot. At 26° the centre of the tip block is over the 26°
  line (x = −131).
- **Rolls on down the chute**: the ball's centre is more than 125 × sin(gate angle) + 24 mm beyond the pivot in x (past
  the open gate's tip, clear of it) and the ball moves down the chute at 0.4 m/s or more (at least 40 mm in the next
  0.1 s; the chute's walls carry a mark every 20 mm). The 1 s runs from the cue ball's first touch on any part of the
  latch.
- **In the passage**: the ball's centre has passed the line 105 mm into the passage, between the lines of the walls'
  inner faces (45 mm on each side of the centre line), while it does not touch the paddle.
- **In the target**: the ball's centre is inside the circle (its contact point on the table within the tape circle's
  inner edge), it touches the table and moves slower than 35 mm/s (less than 6 mm in any 10 frames at 60 fps), for 1 s
  without a break. The paddle may touch the ball meanwhile.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the balls keep rolling, so it changes the task: mark such a trial "Void" (the record check's `no_pause`
  fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the paddle touches the cue ball after its launch | video |
| 2 | the cue ball hits the latch; the gate then opens beyond 26°; and within 1 s of that hit the ball rolls on down the chute | video |
| 3 | after the ball has rolled down the chute, the paddle touches it while its centre is at x > 100 | video |
| 4 | the ball, not touching the paddle, is in the passage | video |
| 5 | after the paddle has touched the ball again (after state 4), the ball is in the target for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the paddle touches the latch (gate, tail, tip block or post) at any time;
- 1 s passes after the cue ball's first hit on the latch without state 2;
- ⚑ the cue ball or the ball leaves the table;
- ⚑ any robot part (the paddle included) touches anything but the cue ball and the ball: the deck or its curbs, the
  ramp, the latch, the chute, a passage wall, a beam post, the table;
- ⚑ the paddle moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm); the paddle's centre goes below z = 25 (`tool_floor`);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others

- If the beam fires while the operator sets the scene (the LED blinks), disarm, put the cue ball back and arm again
  before "Reset done". A beam fired by anything but the robot after "Reset done" voids the trial.
- If the ball rolls past the gate while the scene is set (the gate did not hold it), check the magnets (`files/BUILD.md`
  §6) before the trial.
- The controller's serial output (115200 baud) prints the trigger and release times; it is not needed for judging.
