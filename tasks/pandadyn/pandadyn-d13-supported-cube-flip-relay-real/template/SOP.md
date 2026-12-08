# Supported cube flip relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other, offset sideways. The left one carries a shallow square
tray with a small cube on it; the right one carries a small pusher plate. The left arm brings the tray to a point in
the air; while the tray keeps moving, the pusher gives the cube a short push near its top and lets go, and the cube
tips over onto its side by itself, red face up. The tray carries the cube to a new place, the pusher tips it once more
the same way (blue face up), and the tray brings it to an output point and holds it there, all within 30 s of the
robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D13 on two YAM arms, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D13 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 330 mm in front of the left YAM's base frame and 120 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±2 mm).
- Mark the origin and the two base outlines on the table (masking tape and a fine marker, from a steel rule and a
  square); the layout drawing gives every distance.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM (`yam-0`) base frame | −330 | −120 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM (`yam-1`) base frame | 500 | 140 | 0 | ±2 mm, facing −x ±0.5° |
| Tray: centre of its floor's top surface (under the liner) | 40 | −35 | 80 | x, y ±3 mm, z ±2 mm; sides along x and y ±1°, floor level ±1° |
| Pusher: centre of the plate | 200 | 20 | 140 | ±3 mm; face towards −x ±2° |
| Cube centre | 60 | −35 | {{ 80 + cube.size_mm / 2 }} | x, y ±2 mm; sides along x and y ±3°; red face towards +x, blue face down |

The tray and pusher positions follow from the start poses of section 2, which put them where this table says; the
operator checks them, not sets them. The tray's liner adds about 1 mm to the floor; the cube stands on the liner.

Goal points in the air (nothing marks them; listed so the operator knows where the tray will go), for the tray's
centre: the presentation point (80, 15, 80) and the output point (−40, 160, 100), each within 25 mm.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other red or
blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each tool sits on its gripper as mounted (`files/BUILD.md`): the
   tray level, its sides along x and y; the pusher's face towards −x. After a `/reset` the cube may lie anywhere in the
   tray or have fallen: wait until both robots have stopped before you reach in.
2. Check the tray's position with the steel rule (its −x outer wall at x −85, its −y outer wall at y −160; floor level
   with a spirit level or angle gauge). If it is off by more than the tolerance, the tool has moved on its gripper:
   remount it (`files/BUILD.md`) before going on.
3. Put the cube on the tray, blue face down and red face towards +x (the right arm), its sides parallel to the tray's
   walls, its centre 20 mm to the +x side of the tray's centre and on the tray's centre line along x (the marks on the
   liner, `files/BUILD.md`).
4. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two 6-joint arms that meet the requirements below. Reference: two I2RT YAM arms with their linear grippers, as in
the simulation. One arm is not enough: the tray must keep moving while the other arm pushes the cube.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1, facing each other | {{ robot.model }} |
| Tools | the tray on the left gripper, the pusher on the right one, each fixed to the gripper's housing by its clamp bracket (`files/BUILD.md`), the adapter between the open fingers; the grippers stay fully open, and the driver ignores the gripper values of the action | {{ robot.gripper }} |
| Reach | the tray's centre reaches the presentation and output points level, at heights 60–160 mm; the pusher reaches over the whole tray at heights 110–170 mm, its face towards −x | |
| Payload | each arm carries its tool and bracket (tray side about 0.3 kg with the cube) at 0.12–0.25 m from the flange without a protective stop | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper, left arm (`yam-0`) first. The driver smooths the targets for the motors' own controllers, so that a sudden change cannot trip a fault | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −200 to 0, y −130 to 210, z 100 to 200 mm, right x 90 to 360, y −130 to 210, z 150 to 260 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 150 mm; the motors' current limits on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the cube or a tool is flung towards a person, the arms move towards each other or
anything outside the scene, a tool turns on its gripper, or a part breaks; then press "Fail" (the AI's motion caused
it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in
section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the tray and the pusher |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the tray, the cube and the pusher |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Tray (left tool) | 1 | matte light grey, inside 240 × 240 mm, 5 mm floor, walls 12 mm high and 5 mm thick; adapter post and bar at the middle of the −x wall, as in Robot Interface; floor lined with a 1 mm black rubber sheet carrying two thin white marks for the cube's start; {{ tray.mass_g }} ± 15 g with liner and adapter | PETG/PLA print of `files/stl/tray.stl` (needs a 256 × 256 bed), liner cut from a self-adhesive rubber sheet |
| Pusher (right tool) | 1 | plate 8 × 50 × 12 mm with its adapter bar, post and bridge, as in Robot Interface; at most 60 g | PETG print of `files/stl/pusher.stl` |
| Clamp brackets | 2 | fix each tool's adapter rigidly to its gripper's housing, the adapter between the open fingers | PETG prints (`files/BUILD.md`, section 3), M3 screws and nuts |
| Cube | 1 (+1 spare) | {{ cube.size_mm }} mm, {{ cube.mass_g }} ± 3 g, rigid, sharp edges (radius at most 1 mm); one face matte red and one adjacent face (sharing an edge with it) matte blue, the other four white | PLA print of `files/stl/cube_44mm.stl`, faces covered with matte vinyl squares |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), its top level with both arms' base frames (±2 mm); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080), plus the AI's own two
cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1300 above (20, 60), looking straight down, 30 fps | the face of the cube that is up, the cube's place on the tray, the tray's path |
| W2 side | (20, −900, 130), level, looking along +y, 60 fps | the pushes: the pusher's contact and release, the cube's tilt (half-way = 45°), the tray's height |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and takes the
tray's centre as the left TCP + R · (0.12, 0, 0.04) m, which holds while the tray sits on its gripper as mounted:

```
python3 files/tools/d13_record_check.py <trial folder> --until-s <s> --tip1 <s> <s> --tip2 <s> <s> --after2-s <s>
```

All times are in seconds after the robots' first motion, read off the video: `--until-s` the moment state 5 was
complete; `--tip1` and `--tip2` the pusher's first contact of the push that made each tip and the moment the cube
passed half-way; `--after2-s` the end of state 2. Without them the check runs up to the deadline and skips the checks
that need them. It prints the robots' first motion, the **deadline** (first motion + 30 s, also as a frame number in
each recording), the end of the judged part (`judged_until`), and whether each of its checks holds. It judges nothing
after `judged_until`.

**Definitions**
- **On the tray**: the cube rests on the tray's floor (or tips on it) and touches it; its centre stays less than
  115 mm from the tray's centre along both of the tray's axes, i.e. it never climbs onto a wall.
- **A tip** (seen in W2, slowed down): the pusher touches the cube, then leaves it while the cube is tilted by less
  than 45° and still turning; the cube passes 45° with no further pusher contact and falls onto its side; it then lies
  flat on the floor (within about 10°), the named face up (seen in W1). From that push's first contact until the cube
  passes 45°, the tray moves at 0.08 m/s or faster the whole time (`tip1_speed`, `tip2_speed`).
- **At rest**: the cube does not move relative to the tray (less than 2 mm), and does not rock.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the cube may still be tipping, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the cube on the tray, and the tray's centre within 25 mm of the presentation point (80, 15, 80) (`presentation`) | record check + video |
| 2 | a tip that puts the red face on top (`tip1_speed`); then the cube on the tray, red face up, at rest, for 0.5 s | video + record check |
| 3 | the cube on the tray, more than 25 mm (in W1, about half the cube's width) from where it lay at the end of state 2, not touching the pusher (the record check's `relocate` gives the tray's own displacement as a guide) | video |
| 4 | a second tip that puts the blue face on top (`tip2_speed`); then the cube on the tray, blue face up, at rest, for 0.5 s | video + record check |
| 5 | the cube on the tray, blue face up, at rest relative to the tray, and the tray's centre within 25 mm of the output point (−40, 160, 100) (`output`), for 1 s | video + record check |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the cube leaves the tray, or climbs onto a tray wall;
- the pusher touches the cube again after letting go and before the cube has passed 45°;
- the tray moves slower than 0.08 m/s at any moment of a tip (`tip1_speed`, `tip2_speed`);
- ⚑ the arms or tools touch each other; any robot part other than the tray and the pusher touches the cube; a robot
  part or a tool touches the table;
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).
