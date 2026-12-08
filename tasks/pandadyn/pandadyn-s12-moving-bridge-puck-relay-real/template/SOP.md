# Moving bridge puck relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM arm carries a paddle fixed to its gripper. At the robot's first control step a
small scene controller starts three devices: a kicker sends a puck sliding along the source lane towards the paddle, a
bridge beside that lane turns slowly, and a gate across the exit lane opens and closes in a fixed cycle. The robot must
strike the puck back onto the turning bridge while it still slides fast, let the bridge carry it onto the exit lane,
touch it there, then strike it again through the gate's doorway while the gate is wide open and across the goal line,
all within 30 s of the start.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S12, at its start; there the puck already slides towards the paddle) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S12 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 300 mm straight in front of the YAM's base frame and 100 mm to its left.
- x to the arm's right, y forward (away from the arm), z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (100, −300, 0): the base stands on the table top (±2 mm) and faces +y.
- Print `files/print/layout_sheet_A1_1to1.pdf` (A1, 100 % scale; its scale bar must measure 200 ± 1 mm), tape it flat
  with its origin cross at the origin and its x arrow along +x. It carries the footprints of the arm's base, the lanes,
  the bridge's motor mount, the kicker stand, the gate servo, the backstop and the lamp, and the puck's start.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame | 100 | −300 | 0 | ±2 mm, facing +y ±0.5° |
| Robot TCP at the start pose (between the fingertips, gripper pointing down) | −10 | −78 | 140 | ±2 mm |
| Paddle centre (upright, faces normal to x, holder on its +x side) | −130 | −78 | 100 | ±2 mm; lower edge at z = 75 |
| Source lane (top, white) | −220 to 60 | −130 to −45 | 34 | ±1 mm, edges along the axes |
| Puck centre (at rest, sides along the axes; +x face 3 mm from the lane's end) | 35 | −78 | 46 (bottom on the lane) | ±2 mm |
| Kicker pivot (servo shaft); arm pointing +y at the start, its face 5 mm from the puck | 70 | −150 | arm z 38 to 56 | ±1 mm, arm along y ±1° |
| Bridge axis (motor shaft); platform 200 × 100, long side along x at the start | 180 | −50 | top 32 | ±1 mm, ±2° |
| Exit lane (top, white) | 90 to 530 | 65 to 175 | 30 | ±1 mm, edges along the axes; its −y edge at least 2 mm outside the bridge's swept circle |
| Gate hinge (servo shaft); leaf closed along x = 370 | 370 | 180 | leaf 31.5 to 86.5 | ±1 mm, closed ±2° |
| Goal line (drawn) | 480 | 75 to 165 | 30 | ±1 mm |
| Backstop, 20 × 140 × 80 | 530 to 550 | 50 to 190 | 0 to 80 | ±2 mm |
| Start lamp (green, on a post) | −200 | 150 | 0 to 60 | ±5 mm |

Lines drawn on the exit lane's top (part of the lane, `files/BUILD.md`): the doorway line x = 370 (dashed), the goal
line x = 480 with ticks at y = 75 and 165 (±45 mm about the centre line y = 120), and two lines from the hinge at
57° (1.0 rad) and 11° (0.2 rad) from the closed leaf, towards +x: the gate angle marks. Ticks every 10 mm along the
source lane's +y edge (x −220 to 60) let the judges measure the puck's speed.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange,
yellow or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, the paddle tight in its clamp and
   upright (lower edge 75 ± 2 mm above the table, faces parallel to the source lane's end), the fingers open.
2. Check that the lanes, the bridge's motor mount, the kicker stand, the gate, the backstop and the lamp sit on their
   marks on the layout sheet and that the sheet has not moved.
3. Pick up the puck wherever it is. Check its PTFE sole (no tear or lifted edge; use a spare if it is damaged) and
   wipe the two lanes with a dry microfibre cloth: dust slows the puck.
4. Press **Arm** on the scene controller. It turns the bridge on to its next start position (at most 9 s), closes the
   gate and swings the kicker back to its start (pointing +y, across the end of the source lane); the green lamp goes
   off and the amber "armed" light comes on. Check that the bridge's end marks line up with their marks on the layout
   sheet (±2°) and that the gate lies on the doorway line.
5. Put the puck on the source lane on its outline: centre at (35, −78), sides along the axes, its +x face 5 mm from the
   kicker arm, not touching it.
6. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

The devices start at the robot's first control step (the driver sends the start to the controller, section 2) and stop
60 s later, or when the operator presses Arm.

## 2. Robot

Any I2RT YAM arm that meets the requirements below. Reference: an I2RT YAM with its linear gripper, as in the
simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one 6-joint YAM, base as in section 1 | {{ robot.model }} |
| Tool | the paddle (`files/BUILD.md`), clamped to the gripper housing so that it cannot turn or slip (a 10 N push on the paddle's edge moves it less than 1 mm); its holder runs between the fingers, which stay fully open (94 mm) for the whole trial and are not part of the action | {{ robot.tool }} |
| Reach | the TCP reaches the source lane, the bridge and the exit lane up to the goal line with the paddle upright and its lower edge 2–20 mm above the surfaces | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 arm joints. The driver keeps the gripper open, and smooths the targets for the arm's own controller so that a sudden change cannot trip a protective stop | |
| Start signal | at every `command()` the driver writes one byte `g` to the scene controller's USB serial port (`files/BUILD.md`, "The driver's start signal"); the controller starts the devices at the first one after Arm | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; the TCP kept inside x −330 to 580, y −230 to 260, z 90 to 400 mm (the driver's `workspace`: a target outside it is not run); the YAM's collision detection on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the paddle comes loose, the arm moves towards anything outside the scene, or a part
breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). If a device stalls or misses its start
(no green lamp at the robot's first motion, the bridge or the gate not moving), press "Void". Do not press "Pause"
while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the lanes, the bridge and the gate |

## 3. Objects

Build them per `files/BUILD.md`; the controller's program is
`files/firmware/s12_scene_controller/s12_scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddle | 1 | matte black plate 100 × 50 × 12 mm on a grey holder and a clamp for the gripper housing; plate centre 120 mm along the TCP's x axis and 40 mm along its z axis (beyond the fingertips) from the TCP; {{ paddle.mass_g }} ± 20 g in all | PETG/PLA prints (`files/BUILD.md`), M3 screws |
| Puck | 1 (+2 spares) | matte orange block 44 × 44 × 24 mm, 1 mm chamfer on the bottom edges, sole of PTFE tape; {{ puck.mass_g }} ± 2 g | PLA print, 0.13 mm PTFE adhesive tape on the sole |
| Source lane | 1 | 280 × 85 mm, top 34 mm above the table, covered with white PTFE film, ticks every 10 mm along its +y edge | PLA prints or MDF, 0.13 mm PTFE adhesive film |
| Kicker | 1 | grey arm 120 × 16 × 18 mm (z 38 to 56) on a micro servo whose shaft stands at (70, −150) | MG90S (or faster) micro servo, printed arm and stand |
| Bridge | 1 | matte blue platform 200 × 100 × 10 mm, top 32 mm above the table, turned at 0.35 rad/s by a geared stepper under its centre; end marks on its two short sides | PLA print; 28BYJ-48 (5 V) stepper with ULN2003 driver; printed motor mount |
| Exit lane | 1 | 440 × 110 mm, top 30 mm above the table, covered with white PTFE film; the doorway line, the goal line and the two gate angle lines drawn on it | PLA prints or MDF, 0.13 mm PTFE adhesive film |
| Gate | 1 | yellow leaf 120 × 55 × 12 mm with a red block 24 × 24 × 24 mm on top of its free end, on a micro servo whose shaft stands at (370, 180); about 25 g | MG90S (or faster) micro servo, printed leaf and hub |
| Backstop | 1 | dark grey wall 20 × 140 × 80 mm, fixed to the table | print or wood |
| Scene controller | 1 | Arduino Uno or Nano, ULN2003 board, Arm push button, amber "armed" LED, green start lamp (10 mm LED in a cap on a 60 mm post), 5 V 3 A supply; USB to the robot PC | `files/BUILD.md` |
| Table | 1 | flat and rigid, at least 1000 × 700 mm, covering x −300 to 600 and y −420 to 260, matte light grey or white | lab's own |
| Layout sheet | 1 + 1 spare | A1 matte paper; the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheet_A1_1to1.pdf` |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (160, 0), looking straight down | the puck's path on the lanes and the bridge (the 10 mm ticks for its speed), the gate's angle against the angle lines, the doorway and goal lines, the start lamp |
| W2 side | (160, 900, 200), aimed at (160, 0, 40) | the paddle's touches on the puck, the paddle's height above the lanes, the puck against the gate, from the side opposite the robot |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`):

```
python3 files/tools/s12_record_check.py <trial folder> --until-s <seconds> [--door-s <seconds>] [--goal-s <seconds>]
```

`--until-s` is the moment, in seconds after the start, at which the judges saw state 5 complete (the goal-line
crossing); without it the check runs up to the deadline. `--door-s` and `--goal-s` are the moments the puck's centre
crossed the doorway line and the goal line. It prints the start (the robot's first control step, when the controller
starts the devices), the **deadline** (start + 30 s, also as a frame number in each recording), the end of the judged
part (`judged_until`), and whether each of its checks holds. It judges nothing after `judged_until`. Its
`paddle_clearance` and `gate_profile` checks are only hints: `gate_profile` gives the angle the gate's program
commands at `--door-s` and `--goal-s`; the video, against the angle lines, decides.

**Definitions**
- **The start**: the robot's first control step in the judged attempt. The green lamp lights at that moment (in W1,
  within one frame of the record check's start frame); if it does not, the trial is void.
- **Touch**: the paddle touching the puck, seen in W2 (and W1).
- **Puck speed before the first touch**: in W1, the distance the puck's centre travels along the source lane in the
  3 frames (0.1 s) before the frame of the first touch, read from the 10 mm ticks: at least 25 mm.
- **Gate angle**: in W1, the leaf at or beyond the 57° line (open at least 1.0 rad), beyond the 11° line (more than
  0.2 rad).
- **Crossing a line**: the frame in which the puck's centre passes the line, heading +x; "within 55 mm of y = 120" at
  the doorway holds for a puck anywhere on the exit lane (its edges are at y = 65 and 175); "within 45 mm" at the goal
  line means its centre between the two ticks.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's start and `judged_until` holds the robot while the puck, the bridge
  and the gate keep moving, so it changes the task: mark such a trial "Void" (the record check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the paddle's first touch on the puck, the puck sliding at 0.25 m/s or faster before it | video (W1 ticks, W2) |
| 2 | after touching the bridge, the puck is on the exit lane and no longer touches the bridge | video |
| 3 | the paddle touches the puck | video |
| 4 | after at least one frame with a gap between the paddle and the puck, the paddle touches the puck again | video |
| 5 | the puck's centre crosses the doorway line heading +x with the gate open at least 57°, then the goal line heading +x between the ticks, not touching the paddle, with the gate open more than 11° (`gate_profile` as a hint) | video |

The task succeeds at the moment the puck crosses the goal line as in state 5, if that is before the deadline
(`within_deadline`). What the robot does after that is not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- the paddle's first touch on the puck comes when the puck slides slower than 0.25 m/s or has stopped;
- the puck touches the gate; its centre crosses the doorway line (on the exit lane) while the gate is open less than
  57°; it crosses the goal line touching the paddle or with the gate open 11° or less;
- ⚑ the puck falls off the table;
- ⚑ any part of the robot other than the paddle touches anything; the paddle touches anything but the puck (the lanes,
  the bridge, the kicker, the gate, the backstop, the table; `paddle_clearance` points to the moments to look at);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others
The devices run on fixed programs from the start, so the bridge's angle and the gate's angle at any time after the
start are the same in every trial (within the stepper's and the servos' accuracy). A device that misses its start, a
stalled bridge or a gate that stops cycling is a fault of the scene, not of the AI: the trial is void.
