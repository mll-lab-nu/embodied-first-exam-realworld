# Cylinder rescue, guide route and oriented delivery (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM arm on a riser carries a small tray, open on one side, clamped to its gripper. An
orange cylinder lies on a short sloping lane behind a gate. The robot presses a start pad with the tray: the gate drops,
the cylinder rolls off the lane and the robot catches it in the tray. It settles the cylinder lying left to right, puts
it into a guide channel near its entry, lets it roll out of the channel's far end, catches it again, and lays it into a
pocket that slides back and forth on a linear stage, all within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S11 on one YAM arm, at its start; there the cylinder is already rolling) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S11 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 300 mm in front of the YAM's base frame and 50 mm to its left.
- x forward (away from the arm), y to the arm's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−300, −50, 150): the base stands on a riser 150 mm tall (±2 mm) and faces +x.
- There is no layout sheet: mark the origin and the x axis on the table with tape, then place each part with a steel
  rule and a square from the origin, by the table below (±3 mm unless stated).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame, on the riser (riser 160 × 160, x −380 to −220, y −130 to 30) | −300 | −50 | 150 | ±2 mm, facing +x ±0.5° |
| Tray: centre of its floor's top surface, at the start pose | 100 | 0 | 90 | ±3 mm, level ±1°, open side towards −x |
| Lane: top surface, slab 200 × 100 × 16 | −180 to 20 | 0 to 100 | 108 at x = −180, 100 at x = 20 | ±1 mm in z |
| Lane support block, under the lane | −180 to −100 | 0 to 100 | 0 to the lane's underside | |
| Gate finger (up), in the lane's slot | −135 | 50 | up to 15 above the lane | |
| Cylinder centre, against the gate finger, axis along y | −160 | 50 | {{ 107 + cylinder.diameter_mm / 2 }} | y ±2 mm, axis along y ±3° |
| Start pad lid (50 × 50), centre | 100 | −40 | top 70 | ±2 mm |
| Pad's red LED, on a short arm of the pad's housing | 180 | −40 | 40 | ±5 mm |
| Release box (Arduino, drivers, RESET button) | beyond 400, or off the table | | | out of the arm's reach |
| Guide channel: inside, floor top | −180 to 20 | 180 to 320 | 150 at x = −180, 146 at x = 20 | ±1 mm in z |
| Guide channel: entry wall | −196 to −180 | 172 to 328 | top 180 | |
| Guide support block, under the channel | −196 to −80 | 172 to 328 | 0 to the channel's underside | |
| Pocket: centre of its floor's top surface, at rest | −40 | −240 | 90 | ±2 mm; edges along the axes |
| Linear stage rail (along x), centre line | −310 to 230 | −240 | below the pocket | |

Goal-related places (nothing marks them): the channel's entry zone (centre x < −80) and its exit end (x = 20); the pocket's
travel, centre x from −120 to 40.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the tray sits on the gripper
   as mounted (`files/BUILD.md`): level, open side towards −x, its centre at (100, 0, 90) ±3 mm. If the cylinder is in
   the tray or anywhere else, wait until the robot has stopped before you take it.
2. Check that the lane, the channel, their support blocks, the pad and the stage sit on their marks.
3. Press the release box's "RESET" button: the gate finger rises, the LED goes out, and the stage drives the pocket to
   its home switch and then to its rest position (centre x = −40); wait until it stops (about 10 s).
4. Put the cylinder on the lane, axis along y, against the gate finger, centred on the lane's middle line (the drawn
   line at y = 50). It must stay there by itself.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

One I2RT YAM arm (6 joints, linear_4310 gripper) that meets the requirements below. Reference: the I2RT YAM, as in the
simulation; other arms do not qualify, as the tray's offset and the reach are set for the YAM's kinematics.

| | Requirement | This site |
|---|---|---|
| Arm | one YAM, base on the riser as in section 1 | {{ robot.model }} |
| Gripper and tool | the stock gripper, held fully open by the driver for the whole trial (not part of the AI's action); the receiver tray clamped on the gripper housing (`files/BUILD.md`), with the tray's centre at TCP + R · (0.12, −0.12, 0.08) m (±3 mm) and its frame turned half a turn about the TCP's x axis | {{ robot.gripper }} |
| Reach | the tray reaches the lane's end, the channel's entry and exit and the pocket's whole travel, at the heights the task needs | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the URDF's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; the TCP kept inside x −420 to 220, y −460 to 340, z 90 to 450 mm (the driver's `workspace`: a target outside it is not run); the motors' current or collision limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the tray turns on the gripper or comes loose, the arm moves towards anything outside
the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause"
while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the lane's end, the tray at the start and the pocket |

## 3. Objects

Build them per `files/BUILD.md` (parts lists, printing, assembly, the release box's wiring and sketch, acceptance
checks).

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cylinder | 1 (+1 spare) | matte orange, rounded ends (a capsule), {{ cylinder.diameter_mm }} mm across, {{ cylinder.length_mm }} mm long end to end; {{ cylinder.mass_g }} ± 3 g | PLA print, 2 walls, light infill, weighed (`files/BUILD.md`) |
| Receiver tray with adapter and clamp | 1 (+1 spare tray) | matte blue tray, inside 110 × 110 mm, floor 5 mm, walls 30 × 5 mm on three sides, open on its −x side; grey adapter of 12 mm square bars to a two-piece clamp around the gripper housing; {{ tool.mass_g }} ± 20 g in all | PETG prints, M3 screws |
| Lane with gate | 1 | grey slab 200 × 100 × 16 mm, smooth top, a 6 × 30 mm slot for the gate finger at x = −135; on a support block under x −180 to −100, top sloping 8 mm down towards +x | PETG print or MDF; MG90S servo under the slot |
| Start pad | 1 | grey 50 × 50 mm lid on a light spring (about 1 N, 10 mm travel), closes a microswitch after 3 mm; top at z = 70 | PETG print, lever microswitch, spring |
| Release box | 1 | Arduino Nano, the servo, a stepper driver, a red LED next to the pad, a RESET button; opens the gate and starts the pocket at the pad's press | parts in `files/BUILD.md`; sketch `files/tools/s11_release_box.ino` |
| Guide channel | 1 | grey channel, inside 140 × 200 mm, floor 10 mm, side walls 8 × 22 mm, an entry wall 16 mm thick reaching 30 mm above the floor, open exit; floor top 150 at the entry and 146 at the exit; on a support block under x −196 to −80 | PETG print (two halves) or MDF and acrylic; support block MDF or print |
| Pocket on linear stage | 1 | matte blue open box, inside 150 × 150 mm, walls 5 × 60 mm, floor top at z = 90, on the carriage of a belt-driven linear stage along x, travel at least 200 mm, NEMA 17 stepper with a home switch | PETG print of the pocket; stage per `files/BUILD.md` |
| Riser | 1 | rigid, 160 × 160 mm top, 150 mm tall (±2 mm), clamped to the table; the YAM's base bolted on it | aluminium plate on 2020 extrusion, or a solid block |
| Table | 1 | flat and rigid, at least 1000 × 1000 mm, covering x −450 to 400 and y −450 to 450, matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (−40, 0), looking straight down | the cylinder in the tray and in the pocket, its axis (left to right), the channel from above, the pad's LED |
| W2 side | (−40, 1000, 200), level, looking along −y | the cylinder rolling off the lane, the channel's entry and exit, the drop into the tray, the heights, any touch of the table; the pad's LED |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
tray's centre and corners from the TCP:

```
python3 files/tools/s11_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete; without
it the check runs up to the deadline. It prints the robot's first motion, the **deadline** (first motion + 30 s, also as
a frame number in each recording), the end of the judged part (`judged_until`), the moment the tray first came down on
the start pad (`pad_press`, a hint: the LED decides), and whether each of its checks holds. It judges nothing after
`judged_until`. Its `tray_clearance` check is only a hint: when it fails, look closely at the video at that moment for a
touch of the tray on the lane, the channel, the riser or the table.

**Definitions**
- **In the tray**: the cylinder lies on the tray's floor inside its walls (seen in W1, its centre within 55 mm of the
  tray's centre along both of the tray's axes) and touches the tray.
- **Left to right**: seen in W1, the cylinder's long axis within 11° (0.2 rad) of the y axis: its two ends' x differ by
  less than 15 mm.
- **At rest in** the tray or the pocket: the cylinder moves less than 5 mm relative to it, for 1 s.
- **Pocket sliding**: the pocket's speed above 20 mm/s, i.e. its centre more than 11 mm from either turning point
  (x = 40 and x = −120); at its 40 mm/s peak this holds for 4.2 s of each half cycle. Judge it from the time since the
  LED lit: the pocket slides fast enough from 0 to 2.1 s, then from 4.2 to 8.4 s, 10.5 to 14.7 s, 16.8 to 20.9 s, 23.0
  to 27.2 s and 29.3 to 33.5 s after the press (stage as accepted in `files/BUILD.md`).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and `judged_until` holds the robot while the cylinder
  and the pocket keep moving, so it changes the task: mark such a trial "Void" (the record check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the cylinder is in the tray and touches the lane no more | video (W2, W1) |
| 2 | in the tray, left to right, at rest in the tray for 1 s | video (W1) |
| 3 | it has touched the channel with its centre less than 100 mm from the entry end (x < −80); later its centre passes the exit end (x = 20) while the tray does not touch it | video (W2) |
| 4 | in the tray again, left to right, not touching the channel, at rest in the tray for 1 s | video (W1, W2) |
| 5 | for 1 s: in the pocket, lying on its floor, touching only the pocket, left to right, at rest in the pocket, and the pocket sliding | video (W1) + the LED's time |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ after state 1, the cylinder touches the table, the floor or the start pad;
- ⚑ any part of the robot other than the tray touches anything; the tray touches anything but the cylinder and the
  start pad's lid (the riser, the lane, the channel, the pocket, the stage, the table);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

**After the end**: note in the trial sheet the time of the LED's lighting in W1 (frame number) and whether the gate
dropped and the stage started; a gate or stage that did not start at the press is a device fault (Void).
