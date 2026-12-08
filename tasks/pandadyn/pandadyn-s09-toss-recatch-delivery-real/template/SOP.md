# Toss, recatch and delivery (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM arm stands on a riser. A shallow blue cup, open on one side, is clamped to its
gripper on a 400 mm side bar, and a small orange ball lies in the cup. A blue box slides back and forth on a rail in
front of the arm, driven by a stepper motor. The robot must bring the cup to a launch point, toss the ball up out of
the cup, move the cup sideways and catch the ball again, then drop it into the moving box, all within 30 s of its
first motion, without dropping the ball elsewhere and without touching anything but the ball.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S09, at its start; there the ball is still in flight towards the cup) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S09 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 400 mm straight in front of the YAM's base frame.
- x forward (away from the arm), y to the arm's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−400, 0, 190): the base stands on a riser whose top is 190 mm above the table top (±2 mm), and faces +x.
- Mark the origin and the x axis on the table with a fine pen or tape cross; measure every position below from it with a
  steel rule and a square.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame, on the riser (riser 200 × 200 mm: x −500 to −300, y −100 to 100) | −400 | 0 | 190 | ±2 mm, facing +x ±0.5° |
| TCP at the start pose (between the open fingertips; gripper pointing straight down) | −336 | 268 | 250 | ±3 mm |
| Cup frame: centre of the cup floor's top surface (level; open lip facing (0.5, 0.87, 0), 60° from +x) | 40 | 120 | 210 | ±3 mm, level ±1°, turned 60 ± 1° |
| Ball centre: on the cup floor, against the middle of the wall opposite the lip | {{ 40 - 0.5 * (60 - ball.diameter_mm / 2) }} | {{ 120 - 0.866 * (60 - ball.diameter_mm / 2) }} | {{ 210 + ball.diameter_mm / 2 }} | ±5 mm along that wall |
| Box: centre of its floor's top surface, at the middle of its travel (inside 150 × 150 mm, rim at z = 125) | 220 | −250 | 65 | x ±3 mm, z ±2 mm, edges along the axes |
| Rail of the box (linear module), its axis along y | 220 | −560 to +60 (about) | 0 to about 60 | axis along y ±0.5° |

The cup's position follows from the start pose of section 2 and the cup's mounting (`files/BUILD.md`); the operator
checks it, not sets it.

Goal points in the air (nothing marks them; listed so the operator knows where the cup will go): the launch point
(210, 211, 176) for the cup's frame, within 25 mm. The box moves by itself along y: its centre follows
y = −250 + 200 · sin(2π t / 31.4 s), from y = −450 to −50, at most 40 mm/s.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, with the cup level and the fingers
   fully open, clear of the cup's bar. After a `/reset` the ball may have fallen: wait until the robot has stopped
   before you pick it up. Check the cup's mounting (acceptance check (c) in `files/BUILD.md`, by eye: the cup level,
   its bar straight, the clamp tight); use the spare ball if the ball is chipped.
2. Check that the riser and the rail sit on their marks and that the box sits square on its carriage.
3. On the stage controller, press START (`files/BUILD.md`, section 5): the box drives to the middle of its travel
   (y = −250) if it is not there, waits 2 s, and then starts sliding towards +y along its sine. It keeps going for the
   whole trial; do not stop it before the trial ends. After a `/reset`, press STOP and then START again.
4. Put the ball on the cup floor against the middle of the wall opposite the open lip, using tweezers or two fingers,
   without pushing the cup. It must stay there by itself; if it rolls, the cup is not level: check the mounting
   before you go on.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any I2RT YAM arm that meets the requirements below. Reference: an I2RT YAM (6 joints, linear_4310 gripper), as in the
simulation. Other 6-joint arms do not qualify unless they have the same kinematics.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, on a rigid riser | {{ robot.model }} |
| Gripper and tool | the stock linear_4310 parallel gripper, held fully open (94 mm) for the whole trial; the toss cup is clamped to the gripper's housing (`files/BUILD.md`, section 4), so that the cup's frame is fixed to the TCP as section 1 and the AI's instruction say; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Load | the cup with its bar and clamp, {{ tool.mass_g }} g, hanging 400 mm to the side of the TCP, moved fast for the toss; the arm tracks the toss without a protective stop (the dry run checks it) | |
| Reach | the cup's frame reaches its start, the launch point and the box over its whole travel, the cup about level | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the arm's own controller, so that a sudden change cannot trip a protective stop | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the YAM's TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; the TCP kept inside x −450 to 250, y −400 to 500, z 170 to 550 mm (the driver's `workspace`: a target outside it is not run); the YAM's collision detection on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach and the cup's swing (the cup reaches 400 mm beyond
the gripper), next to the e-stop, and does not reach into the scene. Press the e-stop at once if the cup hits
something, the clamp slips on the housing, the arm moves towards anything outside the scene, or a part breaks; then
press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause" while an attempt is running,
except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the cup's working area and the box |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Toss cup | 1 (+1 spare cup print) | matte blue tray, inside 120 × 120 mm, floor 5 mm (3 mm print + 2 mm neoprene lining), walls 5 mm thick and 15 mm high above the lining, no wall on the +x side (the open lip); a socket for the bar on the middle of its +y wall | PETG/PLA print of `files/stl/toss_cup.stl`, 2 mm adhesive neoprene sheet |
| Cup bar and clamp | 1 | 15 × 15 mm square carbon-fibre (or aluminium) tube, 400 mm; a printed clamp that holds the tube's end between the open fingertips and bolts round the gripper's housing; the cup's frame at (0.06, 0.40, 0.04) m in the TCP's frame (flipped about x); cup, bar and clamp together {{ tool.mass_g }} ± 20 g | tube bought; clamp printed and fitted to the lab's gripper housing (`files/BUILD.md`, section 4) |
| Ball | 1 (+1 spare) | matte orange, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 1 g, not bouncy | {{ ball.source }} |
| Box | 1 | matte blue open box, inside 150 × 150 mm, walls 5 mm thick, 60 mm high above its floor; floor lined with 2 mm neoprene; floor top at z = 65 mm on the carriage | print of `files/stl/box.stl`, neoprene sheet, a spacer to the carriage (`files/BUILD.md`) |
| Box stage | 1 | linear module along y at x = 220, stroke at least 450 mm, the box's centre travelling y −450 to −50 along y = −250 + 200 · sin(2π t / 31.4 s), started by a button | belt-driven linear module with a NEMA 17 stepper, TMC2209 driver, Arduino Nano running `files/tools/s09_box_stage.ino` (`files/BUILD.md`, section 5) |
| Riser | 1 | rigid block 200 × 200 mm, top 190 ± 1 mm above the table, level; the YAM's base bolted on top; clamped to the table | aluminium plate + 2020 extrusion frame or plywood box (`files/BUILD.md`, section 3) |
| Table | 1 | flat and rigid, at least 1240 × 1200 mm, covering x −540 to 700 and y −700 to 500 (the simulation's table, extended towards −y for the rail), matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps,
for the toss), plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 front | (1300, 150, 260), level, looking along −x | the toss and the catch from the front: the ball's height above the cup, the cup's tilt and its sideways move; the box sliding |
| W2 top | 1500 above (50, −100), looking straight down | the ball in the cup and in the box, the box's two speed marks on the rail, the cup's path |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
cup's frame from the TCP (cup point = TCP + R · (0.06, 0.40, 0.04) m):

```
python3 files/tools/s09_record_check.py <trial folder> --toss-s <s> --catch-s <s> --until-s <s>
```

The three times are moments the judges read in the video, in seconds after the robot's first motion: `--toss-s` when
the ball leaves the cup floor in state 3, `--catch-s` when it comes down into the cup in state 4, `--until-s` when
state 5 is complete. A first run without them prints the robot's first motion, the **deadline** (first motion + 30 s),
both as frame numbers in each recording, the launch point check and the cup frame's height at state 2; the second run
checks the rest. It judges nothing after `judged_until`.

**Definitions**
- **In the cup**: seen in W2 (and W1), the ball lies on the cup floor inside the walls and moves less than 5 mm
  relative to the cup.
- **Toss**: the ball leaves the cup floor while it rises, with the cup's floor within 20° of level (`toss_level`); it
  then touches nothing for at least 0.06 s (4 frames at 60 fps); in W1 its centre rises at least 60 mm above the cup
  frame's height at state 2 (the record check prints it as `toss_min_ball_z_mm`; measure with the ball's
  {{ ball.diameter_mm }} mm diameter as the scale: 60 mm is about {{ 60 / ball.diameter_mm }} diameters), and its bottom
  clears the top of the cup's rim.
- **Caught**: after the toss, the ball, touching nothing, comes down into the cup from above, between its walls (not
  over the open lip), and then stays in the cup for 1 s.
- **Box moving**: the box's stage is running and the box's centre mark is between the two speed marks on the rail
  (y = −423 and −77): there its speed is above 20 mm/s.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the box keeps sliding, so it changes the task: mark such a trial "Void" (the record check's `no_pause`
  fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the ball in the cup, for 1 s | video |
| 2 | with the ball in the cup, the cup's frame has passed within 25 mm of the launch point (210, 211, 176) (`launch_point`) | record check + video |
| 3 | the toss (`toss_level`) | video + record check |
| 4 | the ball caught, with the cup's frame more than 30 mm horizontally from where it was at the toss (`recatch_displaced`) | video + record check |
| 5 | the ball in the box (on its floor, inside its walls), not touching the cup, the box moving, all for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline (`within_deadline`). What the
robot does after that is not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ any part of the robot or the cup touches anything but the ball: the box, its rail or carriage, the riser, the
  table;
- the ball falls on the table, the floor or the rail, or comes to rest anywhere but the cup or the box (in an attempt
  the AI can still reset, this is not a reason to press "Fail");
- a state is missing or out of order, or state 5 is not complete by the deadline.
