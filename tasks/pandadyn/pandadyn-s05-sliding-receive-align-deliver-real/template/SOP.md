# Sliding receive, align and deliver (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM on the table holds a shallow tray, open on one side. A small cube waits at the
top of a slippery lane that slopes down by about 6°. When the robot first breaks a light beam under the tray, a small
controller opens a latch, the cube slides down the lane and off its end, and a platform starts sliding to and fro on a
rail. The robot must receive the cube on the tray, make it slide to a mark on the tray by moving the level tray, carry
it through two waypoints, move along with the platform at a match point and put the cube onto the platform, all within
30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S05, at its start; there the lane is level and the cube already sliding) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S05 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 280 mm in front of the YAM's base frame and 50 mm to its left.
- x to the robot's left (along the lane, towards its exit), y towards the robot, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at (−50, 280, 0):
  the base is clamped on the table top, facing −y.
- Mark the origin and the x axis on the table (a cross of tape), and the footprints of the robot base, the lane, the
  rail, the two beam posts and the platform at its start, at the positions below (`files/images/layout_top_view.png` is
  to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame (on the table) | −50 | 280 | 0 | ±2 mm, facing −y ±0.5° |
| Tray: centre of its floor's top surface (at the start pose) | 240 | −60 | 100 | ±3 mm, level ±1°, walls along the axes ±1°, open side towards −x |
| TCP at the start pose (between the fingertips) | 120 | 60 | 140 | ±2 mm |
| Lane: exit edge (top surface, centre) | 102 | 0 | 75 | ±2 mm; the edge along y ±0.5° |
| Lane: high end (inner face of the end wall), top surface | −258 | −55 to 55 | about 113 | the slope set in `files/BUILD.md` §6 (about 6°), level across ±0.3° |
| Lane guide strips (8 high, 6 wide), inner faces | −258 to 60 | −22 and 28 | on the lane top | ±1 mm |
| Cube centre, held by the latch | −230 | 3 | 18 above the lane top | its +x face on the closed flap |
| Latch flap (closed), its −x face | −212 | −12 to 48 | 4 to 49 above the lane top | ±1 mm; servo bracket on the lane's +y margin |
| Platform: centre of its top surface (280 × 160) | −309.2 | −160 | 90 | ±2 mm, edges along the axes |
| Rail (MGN12, 600 mm): centre line | −610 to −10 | −160 | carriage top 33 | ±2 mm, along x ±0.5° |
| Beam posts (20 × 20 mm, 110 tall), centres | 300 | −300 and 100 | 0 to 110 | ±3 mm; the beam at z = 85 ± 2, along y |

The tray's position follows from the start pose of section 2; the operator checks it, not sets it. The platform is put
at its start by the scene controller (section 3) when the operator arms it.

After the beam fires the platform's centre follows x = −309.2 + 200 sin(0.2 t) mm (t in s from the trigger): from
−309.2 towards +x at 40 mm/s, to −109.2 at 7.9 s, back to −509.2 at 23.6 s. The match point is the platform's centre
+ (340, 0, 8).

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0: cube at y = 3,
platform offset −9.2 mm; with the differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the tray sits in the fingers
   as mounted (`files/BUILD.md`): level, the grip block's pockets around the fingertips. After a `/reset` wait until the
   robot has stopped before you reach into the scene.
2. Take the cube from wherever it is (platform, tray, table); wipe it and the tray's film with a dry cloth if dusty.
   Check that the lane, the rail and the beam posts sit on their marks.
3. On the scene controller press ARM: the platform drives to its start (centre at x = −309.2) and stops, the flap
   closes, the LED turns on. If the LED does not turn on, press ARM again (a press while armed disarms it).
4. Put the cube on the lane against the closed flap, between the guide strips, a face with a dot on top. Check that the
   robot is clear of the beam: the controller's LED must stay steady (it blinks once the beam has fired; then disarm,
   put the cube back and arm again).
5. Step back out of every camera's view, and out of the beam; check that no tool, hand or spare part is in view. Press
   "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, clamped on the table | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the tray's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the tray reaches the lane's exit (floor top down to z = 60), both waypoints and the match point from x = −169 to 231 at y = −160, level, TCP pointing down | |
| Payload | the tray with its adapter ({{ tray.mass_g }} g) and the cube | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −650 to 450, y −250 to 350, z 70 to 400 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the tray is flung, turns in the fingers or breaks, or the arm moves towards anything
outside the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause" while an
attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the lane's exit, the tray's start and the platform's +x end |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`, the scene controller's program in
`files/tools/scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Tray tool | 1 (+1 spare) | blue tray, floor 190 × 190 × 5, inside 180 × 180, walls 30 high and 5 thick on +x, +y, −y, open on −x; floor covered with self-adhesive PTFE film (its top = the tray frame's origin); a 28 mm circle drawn around tray (30, 0) and a small cross at the origin; dark-grey adapter: post on the +y wall, two bars, grip block with two fingertip pockets; {{ tray.mass_g }} ± 15 g | PLA/PETG print of `files/stl/tray_tool.stl`, 0.13 mm PTFE film |
| Cube | 1 (+1 spare) | matte orange, {{ block.size_mm }} mm, {{ block.mass_g }} ± 3 g; a black 6 mm dot at the centre of each face; all six faces covered with PTFE tape | {{ block.source }} |
| Lane | 1 | board 360 × 110, top covered with 1 mm PTFE sheet, sides orange; 6 mm end wall at the high end; two guide strips 8 high; slope adjustable from 4° to 8° (about 6°, set in `files/BUILD.md` §6); latch servo bracket and flap at the high end | 12 mm plywood, PTFE sheet; prints of `files/stl/latch_bracket.stl` and `latch_flap.stl`, MG90S servo |
| Platform and rail | 1 | blue board 280 × 160 × 20, top at z = 90, on a printed sled on a 600 mm MGN12 rail at y = −160, belt-driven by a NEMA 17 stepper at the −x end | `files/BUILD.md` §3; print of `files/stl/sled.stl` |
| Beam | 1 | IR break-beam pair (e.g. Adafruit 2168, 5 mm, range up to 500 mm) on two 110 mm 20 × 20 posts, beam at z = 85 | bought; 2020 extrusion |
| Scene controller | 1 | Arduino Uno or Nano, stepper driver (TMC2209 or A4988), 12 V and 5 V supplies, ARM button and LED in a box | `files/BUILD.md` §4, `files/tools/scene_controller.ino` |
| Table | 1 | flat and rigid, covering x −700 to 450 and y −350 to 400 at least, matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 high | (100, −60, 1100), looking straight down | the cube on the tray (its slide, the staging mark and the dot on its top face), the platform and the cube on it |
| W2 side | (−100, −1100, 200), level, looking along +y | the lane's exit and the receive, the latch flap, the tray's height, the platform's motion |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
tray frame's origin from the TCP:

```
python3 files/tools/s05_record_check.py <trial folder> --until-s <s> --state1-s <s> --state2-s <s> --trigger-s <s>
```

All four times are in seconds after the robot's first motion, from the video: `--until-s` when state 5 was complete,
`--state1-s` and `--state2-s` when states 1 and 2 were complete, `--trigger-s` when the beam fired (the first frame in
which the latch flap moves; the controller opens it at once). The check prints the robot's first motion, the
**deadline** (first motion + 30 s, also as a frame number in each recording), the end of the judged part
(`judged_until`), and whether each of its checks holds: the waypoints (`A`, `B`), the tray's height (`tool_floor`),
level (`tray_level`) and push (`tray_push`) during state 2, the match with the platform (`match_receiver`), the grip,
the deadline and pauses. It judges nothing after `judged_until`.

**Definitions**
- **Rests on the tray**: the cube lies on the tray and moves less than 5 mm relative to the tray (from W1).
- **Within 14 mm of the staging mark**: the dot on the cube's top face lies inside the 28 mm circle, seen from W1.
- **Level**: the tray's z axis within 2.1° of vertical (`tray_level`).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the cube and the platform keep moving, so it changes the task: mark such a trial "Void" (the record
  check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the cube, having slid off the lane's end, rests on the tray, not touching the lane, its centre at x > 120, for 0.3 s | video |
| 2 | the TCP has accelerated horizontally at more than 0.54 m/s² and the cube has slid more than 25 mm on the tray from where it rested in state 1; then the cube rests on the tray within 14 mm of the staging mark for 0.5 s; the tray level from the end of state 1 to the end of state 2 | video; record (`tray_push`, `tray_level`) |
| 3 | with the cube on the tray, the tray frame's origin within 22 mm of waypoint A (130, −50, 130), later within 22 mm of B (220, −120, 130) | record (`A`, `B`); video for the cube |
| 4 | with the cube on the tray, the tray frame's origin within 12 mm of the match point while its velocity differs from the platform's by less than 50 mm/s | record (`match_receiver`); video for the cube |
| 5 | the cube lies on the platform, not touching the tray, its centre within 70 mm of the platform's centre in x and y, moving less than 5 mm relative to the platform, for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- from the end of state 1 to the end of state 4, the cube leaves the tray (falls off, or its centre more than 110 mm
  from the tray's centre in x or y);
- ⚑ the cube falls to the table, or out of the scene, at any time;
- ⚑ any robot part (the tray included) touches anything but the cube: the lane, the latch, the platform, the rail, a beam
  post, the table;
- ⚑ the tray moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm); the tray frame's origin goes below z = 30 (`tool_floor`);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others

- If the beam fires while the operator sets the scene (the LED blinks), disarm, put the cube back and arm again before
  "Reset done". A beam fired by anything but the robot after "Reset done" voids the trial.
- The controller's serial output (115200 baud) prints the trigger and release times; it is not needed for judging.
