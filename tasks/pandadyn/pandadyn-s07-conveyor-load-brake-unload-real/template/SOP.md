# Conveyor load, brake and unload (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM arm stands at a table with a short belt conveyor, a carriage on a straight rail
and a small open box (the dock). An orange cube lies on the belt. When the robot first breaks a light beam over the
belt, the belt starts carrying the cube and the carriage starts running along its rail. The robot must pick the cube
off the running belt, set it on the running carriage and let go, grip the carriage's handle (which stops the carriage),
pick the cube up again and put it in the dock, all within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S07, at its start; there the belt and the carriage move from the first instant) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S07 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 480 mm straight in front of the YAM's base frame.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−480, 0, 0): the base stands on the table top (±2 mm), clamped, and faces +x.
- Print `files/print/layout_sheet_A1_1to1.pdf` (A1, 100 % scale; its scale bar must measure 200 ± 1 mm), tape it flat
  with its origin cross at the origin and its x arrow along +x. It carries the footprints of the conveyor, the beam
  post and arch, the rail and the dock, and the part's start mark.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame | −480 | 0 | 0 | ±2 mm, facing +x ±0.5° |
| Robot TCP at the start pose (between the fingers, 130 mm beyond the flange) | −260 | −200 | 150 | ±2 mm |
| Conveyor: belt centre line, belt top | −260 | −330 to −70 | 74 | ±2 mm, belt along y |
| Part (cube) centre, resting on the stopped belt | −260 | −260 | {{ 74 + part.size_mm / 2 }} | ±2 mm, faces along the axes ±3° |
| Start beam (centre line of the light beam) | −260 | −355 to −25 | 122 | ±2 mm |
| Rail centre line | −40 | −370 to 370 | | ±2 mm, along y |
| Carriage centre (tray floor top) | −40 | −157 | 64 | y ±2 mm (the controller's start position), z ±1 mm |
| Handle | −164 to −136 | carriage centre ± 18 | 61 to 137 | ±1 mm |
| Dock, open box, inside 130 × 120 mm, centre | −300 | 220 | floor top 15, rim 55 | ±2 mm, edges along the axes |

The carriage's end of travel (the controller's soft limit) is at y = 290 (simulation: the rail's end stop at 300, a
failure within 5 mm of it). Lifted means the TCP at z = 155 or higher.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view. No sunlight on the beam's receiver.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped. After a `/reset` the gripper opens on
   the way home, so a part still held falls: wait until the robot has stopped.
2. Press HOME on the device controller (`files/BUILD.md`): the belt stops, and the carriage drives back slowly to its
   start position (y = −157) and stops there; its light goes off.
3. Take the part from wherever it is (belt, catch tray, carriage, dock, table) and check it (no crack, no dent; use the
   spare if it is damaged). Put it on the belt with its upstream face on the start line marked on the conveyor's side
   rails (y = −278), centred across the belt (the gap to each belt edge equal, ±2 mm), faces along the axes. Nothing
   else is on the belt, the carriage or in the dock.
4. Check that the conveyor, the beam post and arch, the rail and the dock sit on their marks on the layout sheet and
   that the sheet has not moved.
5. Step back out of every camera's view, keeping your hands out of the beam, and press ARM on the controller (outside
   the scene): its light turns amber. If it turns red at once, the beam is broken or misaligned: fix it and press
   HOME, then ARM again. Check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any I2RT YAM, or any 6-joint arm with a parallel two-finger gripper, that meets the requirements below. Reference: an
I2RT YAM with its stock linear two-finger gripper (linear_4310), as in the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, clamped to the table | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the stock fingers, stroke at least 60 mm; a target narrower than a 36 mm object grips it with a steady force (8–15 N, as the simulation's cap of 15 N per finger; set and checked as in "Grip force setting" below), and the part does not slip when lifted; the fingertips reach 17 ± 2 mm below the TCP | {{ robot.gripper }} |
| Reach | the TCP reaches the belt (z = 90) along y −300 to −80, the carriage's handle and tray anywhere along y −160 to 290, and the dock down to z = 35, gripper pointing down | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets and the gripper opening. The driver smooths the targets for the arm's own controller (e.g. a jerk-limited filter), so that a sudden change cannot trip a protective stop | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingers, 130 mm beyond the flange, in the frame of section 1) and the gripper opening (the state column "gripper", m); the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6, 0.1 m/s for the gripper; the TCP kept inside x −380 to 100, y −380 to 340, z 25 to 400 mm (the driver's `workspace`: a target outside it is not run); the YAM's motor current limits and collision detection on; an e-stop within the operator's reach | |

**Grip force setting.** The simulation limits each finger's drive to 15 N (`FINGER_FORCE` in the PandaDyn image's
`robots/yam_limits.py`), so the part is squeezed with at most 15 N. On a YAM driven through I2RT's SDK, set its
gripper force limit to 15 N: `limit_gripper_force=15.0` instead of the 50.0 that `get_yam_robot` passes
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/get_robot.py#L610). The SDK turns this force F into a motor torque of F × 0.096 m / 6.57 rad + 0.3 N m
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L807-L818, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L924-L930, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/config/linear_4310.yml#L55-L61):
0.096 m is the jaws' whole stroke (both fingers together) over 6.57 rad of motor travel, so F is the squeeze between
the jaws, the force with which each finger presses on the part, the same quantity as the simulation's cap per finger.
The SDK applies the limit only once the gripper has stalled on an object, and it computes the torque from this model
(the 0.3 N m is its allowance for friction) without measuring the force. So check it: close the gripper on a force
gauge (a target narrower than the gauge); once steady it must read 8–15 N; if it does not, change
`limit_gripper_force` until it does. On another gripper, set its force so that the same check passes.

**During the trial** the operator stands outside the robot's reach, next to the e-stop and the device controller, and
does not reach into the scene. Press the e-stop at once if the arm moves towards anything outside the scene, the part
is flung towards a person, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). If a
device misbehaves (the belt or the carriage does not start when the beam is broken, runs at a wrong speed, or does not
stop on the grip), press STOP on the controller and "Void". Do not press "Pause" while an attempt is running, except
for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the carriage, the rail and the dock |

## 3. Objects

Build them per `files/BUILD.md`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Part | 1 (+1 spare) | cube, {{ part.size_mm }} mm, matte orange, {{ part.mass_g }} ± 3 g, edges rounded 1 mm | PLA print, about 50 % gyroid infill (`files/BUILD.md`) |
| Belt conveyor | 1 | belt 100 mm wide, dark grey or black, rough top (rubber or PVC); flat top from y = −330 to −70 at z = 74; frame no wider than x −340 to −180; driven by a stepper at {{ conveyor.speed_mm_s }} ± 3 mm/s; a catch tray under its downstream end | built from 2020 aluminium extrusion, two crowned rollers, a NEMA 17 stepper (`files/BUILD.md`), or a bought mini belt conveyor of the same size |
| Start beam | 1 | an infrared break-beam pair: emitter on a post at the belt's upstream end, receiver in an arch past its downstream end, beam at z = 122 over the belt's centre line | 5 mm IR break-beam sensor pair (e.g. Adafruit 2168), a printed post and arch |
| Carriage and rail | 1 | a belt-driven linear stage along y at x = −40, travel y −160 to 290 at least; on it a matte blue tray (inside 170 × 110 mm, floor 5 mm, walls 9 mm high and 5 mm thick, floor top at z = 64) and a grey handle (28 × 36 × 76 mm) whose two ±y faces are grip-sensing plates; a status light at the rail's +y end; carriage {{ carriage.speed_mm_s }} ± 1 mm/s | MGN12 rail on 2020 extrusion, GT2 belt, NEMA 17 stepper, printed tray and handle with two microswitches (`files/BUILD.md`) |
| Device controller | 1 | starts the belt and the carriage when the beam is broken (within 20 ms), stops the carriage within 0.1 s when both handle plates are pressed, and at y = 290 otherwise; buttons ARM, HOME, STOP; lights for the states | Arduino-class board, two stepper drivers (e.g. TMC2209), 24 V supply (`files/BUILD.md`) |
| Dock | 1 | open box, inside 130 × 120 mm, walls 5 mm, inner floor top 15 mm above the table, rim 55 mm above the table, matte blue, a circle of radius 40 mm drawn on its floor around the centre; fixed to the table | PLA print or plywood painted matte blue |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), matte light grey or white | lab's own |
| Layout sheet | 1 + 1 spare | A1 matte paper; the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheet_A1_1to1.pdf` |

Before the first trial, and after anything is rebuilt, the checks of `files/BUILD.md` section 4 must pass (speeds, the
start on the beam, the stop on the grip, the soft limit). The measured speeds are this site's `conveyor.speed_mm_s`
and `carriage.speed_mm_s`.

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1400 above (−150, 0), looking straight down | the part on the belt and the fingers closing on it, the part on the tray, the fingers on the handle, the dock's circle, the carriage's status light |
| W2 front | (700, −60, 220), level, looking along −x | the heights: the part lifted above the belt and the tray, the fingers on the handle above the tray's rim, the part settling in the dock |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`):

```
python3 files/tools/s07_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete; without
it the check runs up to the deadline. It prints the robot's first motion (the arm's or the gripper's), the **deadline**
(first motion + 30 s, also as a frame number in each recording), the end of the judged part (`judged_until`), every
grip (the fingers closed on a 36 mm object) with the TCP's heights, and whether each of its checks holds. It judges
nothing after `judged_until`.

**Definitions**
- **Gripped**: both fingers touch the object and hold it (the record shows an opening of 30–39 mm).
- **Lifted**: the part gripped and the TCP at z = 155 or higher (`lift_1`, `lift_2`).
- **At rest**: moving less than 5 mm in 1 s.
- **The carriage running / stopped**: its status light is green while it runs, blue once the grip on the handle has
  stopped it, red when it has reached the end of its rail.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and `judged_until` holds the robot while the belt and
  the carriage keep moving, so it changes the task: mark such a trial "Void" (the record check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the fingers close on the part while it rides the running belt (no finger has stopped it on the belt first), then the part is lifted (`lift_1`) | video + record check |
| 2 | the part rests on the tray and no finger touches it, while the carriage is still running (light green) | video |
| 3 | both fingers grip the handle and touch nothing else of the carriage; the carriage has stopped (light blue); the part is on the tray within 70 mm of the tray's centre in x and in y; for 1 s (`handle_hold`: the hand at rest with it) | video + record check |
| 4 | the part gripped again and lifted (`lift_2`), touching nothing but the fingers | video + record check |
| 5 | the part rests on the dock's floor, its centre inside the drawn circle (within 40 mm of the dock's centre), no finger touching it, at rest for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the carriage reaches the end of its rail (light red) before state 4;
- ⚑ the part falls off the carriage, out of the fingers or onto the table at any time after state 1;
- ⚑ after the carriage has stopped, the hand pushes or pulls it along its rail (it moves again, or the handle visibly
  bends);
- ⚑ any part of the robot touches the belt, the conveyor, the beam's post or arch, the rail, the dock or the table (only
  the fingers may touch anything, and only the part and the carriage's tray and handle);
- a state is missing or out of order (e.g. the part runs off the belt's end before it is gripped), or state 5 is not
  complete by the deadline (`within_deadline`).

## Others

The devices start on the beam, not on the robot's first motion: the 30 s still count from the first motion, so time the
robot spends before it breaks the beam counts against it.
