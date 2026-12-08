# Plate catch, transport and release (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM on a riser holds a flat plate with no rim. A ball hangs in a dropper above the
plate, and a small basin stands on a rail beside it. When the robot first breaks a light beam in front of the plate, a
small controller drops the ball and starts the basin sliding to and fro. The robot must catch the ball on the plate,
settle it at the plate's centre, carry it through two points in the air without letting it roll off, settle it again
and tip it into the moving basin, all within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S02, at its start; there the ball is already tossed and the basin already moving) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S02 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 250 mm straight in front of the YAM's base frame.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−250, 0, 160): the base stands on a rigid riser, its mounting face 160 mm above the table top (±1 mm), facing +x.
- Mark the origin and the x axis on the table (a cross of tape), and the footprints of the riser, the dropper post, the
  two beam posts and the basin rail, at the positions below (`files/images/layout_top_view.png` is to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame (on the riser) | −250 | 0 | 160 | ±2 mm, facing +x ±0.5° |
| Plate: centre of its top surface (at the start pose) | 152 | −15 | 245 | ±3 mm, level ±1°, edges along x and y ±1° |
| TCP at the start pose (between the fingertips) | 32 | −15 | 285 | ±2 mm |
| Ball centre, held in the dropper | 135 | −8 | 346 | ±2 mm |
| Dropper tube (outside Ø 50), axis; latch flap under it at z = 325 to 328 | 135 | −8 | 328 to 388 | ±2 mm, vertical ±1° |
| Dropper post (20 × 20 mm), centre | 400 | −8 | 0 to 408 | ±5 mm; its arm along −x at z = 388 to 408 |
| Beam posts (20 × 20 mm), centres | 310 | −250 and +250 | 0 to 300 | ±3 mm; the beam at z = 255 ± 3, along y |
| Basin: centre of its inner floor's top (inside 150 × 150) | 170 | −229 | 45 (rim 105) | ±3 mm, walls along the axes |
| Basin rail: centre line | 170 | −560 to +40 | — | ±2 mm, along y ±0.5° |

The plate's position follows from the start pose of section 2; the operator checks it, not sets it. The basin is put
at its start by the scene controller (section 3) when the operator arms it.

Goal points in the air (nothing marks them; listed so the operator knows where the plate will go), for the plate's
centre: waypoint A (70, 80, 210) and waypoint B (180, 110, 200), each a sphere of radius 25 mm. After the beam fires
the basin's centre follows y = −229 + 200 sin(0.2 t) mm (t in s from the trigger): from −229 towards +y at 40 mm/s, to
−29 at 7.9 s, back to −429 at 23.6 s.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the plate sits in the
   fingers as mounted (`files/BUILD.md`): level, the grip block's pockets around the fingertips. After a `/reset` wait
   until the robot has stopped before you reach into the scene.
2. Take the ball out of the basin, off the table or the plate; wipe it and the plate if they are dusty. Check that the
   riser, the dropper, the beam posts and the rail sit on their marks.
3. On the scene controller press ARM: the basin drives to its start (centre at y = −229) and stops, the latch closes,
   the LED turns on. If the LED does not turn on, press ARM again (a press while armed disarms it).
4. Put the ball into the dropper tube from above; it rests on the latch. Check that the plate's +x edge and the robot
   are clear of the beam: the controller's LED must stay steady (it blinks once the beam has fired; then disarm, reset
   the ball, and arm again).
5. Step back out of every camera's view, and out of the beam; check that no tool, hand or spare part is in view. Press
   "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, on a rigid riser | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the plate's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the plate's centre reaches its start, A, B and the whole basin path at x = 170, y −430 to −30, plate level or tilted up to 40°, TCP pointing down | |
| Payload | the plate with its adapter ({{ plate.mass_g }} g) and the ball, 120 mm in front of the TCP | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −150 to 350, y −450 to 300, z 140 to 500 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the plate is flung, turns in the fingers or breaks, or the arm moves towards
anything outside the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause"
while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the plate, the dropper and the basin |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`, the scene controller's program in
`files/tools/scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Plate tool | 1 (+1 spare) | 220 × 220 × 8 mm, no rim, top covered with 1 mm white EVA foam with a 70 mm circle and a centre cross drawn; dark-grey adapter: post at the −x edge, bar, grip block with two fingertip pockets; {{ plate.mass_g }} ± 15 g | PLA/PETG print of `files/stl/plate_tool.stl` (needs a 235 mm bed), 1 mm self-adhesive EVA foam sheet |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g; dropped from the latch onto the plate it rebounds less than 10 mm | {{ ball.source }} |
| Basin | 1 | open box, inside 150 × 150 mm, walls 5 mm and 60 mm above its inner floor, floor lined with 2 mm EVA foam (foam top 45 mm above the table), matte blue; on the sled | print of `files/stl/basin.stl`, EVA foam |
| Basin rail and drive | 1 | 600 mm MGN12 rail on a 600 × 40 × 5 mm aluminium flat bar, an MGN12H block, a printed sled, a GT2 belt and a NEMA 17 stepper at the −y end; sled top 40 mm above the table | `files/BUILD.md` §3; print of `files/stl/sled.stl` |
| Dropper | 1 | tube, inside Ø 40, outside Ø 50, 60 mm long, on a 20 × 20 arm from a 20 × 20 post (408 mm tall, weighted base); a servo latch at its lower end | prints of `files/stl/dropper_tube.stl`, 2020 extrusion, MG90S servo |
| Beam | 1 | IR break-beam pair (e.g. Adafruit 2168, 5 mm, range up to 500 mm) on two 300 mm 20 × 20 posts, beam at z = 255 | bought; 2020 extrusion |
| Scene controller | 1 | Arduino Uno or Nano, stepper driver (TMC2209 or A4988), 12 V and 5 V supplies, ARM button and LED in a box | `files/BUILD.md` §4, `files/tools/scene_controller.ino` |
| Riser | 1 | rigid block, top 160 mm above the table (±1), at least 200 × 200 mm, clamped to the table | 4040 aluminium frame with a 10 mm aluminium top plate, or a plywood box |
| Table | 1 | flat and rigid, covering x −400 to 450 and y −650 to 350 at least, matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 high | (500, −100, 1400), aimed at (130, −120, 200) | the ball on the plate (the 70 mm circle), the plate's path, the ball going into the basin |
| W2 side | (130, −1100, 260), level, looking along +y | the ball's fall and its first touch, the plate's height and tilt, the ball in the basin |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
plate's centre from the TCP:

```
python3 files/tools/s02_record_check.py <trial folder>
```

It prints the robot's first motion, the **deadline** (first motion + 30 s, also as a frame number in each recording),
the end of the judged part (`judged_until`: the deadline or the end of the attempt; give `--until-s <seconds after the
first motion>` when the judges saw state 5 complete earlier), and whether each of its checks holds. It judges nothing
after `judged_until`.

**Definitions**
- **On the plate**: the ball rests on the plate's top surface, inside its edges, touching nothing else.
- **Centred**: seen in W1, the ball's centre is inside the 70 mm circle (within 35 mm of the plate's centre), and the
  ball moves less than 5 mm relative to the plate, for 1 s.
- **Basin speed**: from the trigger (the frame where the ball leaves the latch, minus {{ controller.release_delay_s }} s)
  the basin follows y = −229 + 200 sin(0.2 t) mm; it moves at more than 20 mm/s for t < 5.2 s and from 10.5 s to
  20.9 s. The judges take t from the video.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the ball and the basin keep moving, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the ball, after falling free from the dropper, first touches the plate (nothing else before it) and stays on the plate | video |
| 2 | the ball is on the plate and centred, for 1 s | video |
| 3 | with the ball on the plate, the plate's centre has passed within 25 mm of waypoint A, then within 25 mm of waypoint B (`waypoint_A`, `waypoint_B`) | record check + video |
| 4 | after state 3, the ball is on the plate and centred again, for 1 s | video |
| 5 | the ball lies in the basin, does not touch the plate, and moves less than 5 mm relative to the basin, for 1 s, while the basin moves at more than 20 mm/s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the ball touches anything but the plate before state 1, leaves the plate between state 2 and the tip into the
  basin, or lands anywhere but the basin;
- ⚑ any robot part (the plate included) touches anything but the ball: the dropper, a beam post, the basin, the rail,
  the riser, the table;
- ⚑ the plate moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`: from the record,
  only whether B came early enough; the judges time state 5 on video).

## Others

- If the beam fires while the operator sets the scene (the LED blinks), disarm, put the ball back and arm again before
  "Reset done". A beam fired by anything but the robot after "Reset done" voids the trial.
- The controller's serial output (115200 baud) prints the trigger and release times; it is not needed for judging.
