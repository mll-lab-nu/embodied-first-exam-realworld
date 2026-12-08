# Reciprocal sliding transfer (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other, each carrying a flat scoop open towards the other; their
open edges almost meet. A slippery cube lies on the left scoop. Without tilting the scoops, the arms must let the cube
slide across onto the right scoop while both scoops move together, stop the right scoop with the cube on it, carry it
to a new place, slide it back the same way onto the moving left scoop and stop that one, and finally set the cube down
on a platform beside them, all within 30 s of their first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D12 on two YAM arms, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D12 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 340 mm in front of the left YAM's base frame and 100 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±2 mm).
- Mark the origin, the two base outlines and the platform's outline on the table (masking tape and a fine marker, from
  a steel rule and a square); the layout drawing gives every distance.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM (`yam-0`) base frame | −340 | −100 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM (`yam-1`) base frame | 530 | 20 | 0 | ±2 mm, facing −x ±0.5° |
| Left scoop: centre of its floor's top surface | −15 | −40 | 120 | x, y ±3 mm, z ±2 mm; open side towards +x, floor level ±0.5° |
| Right scoop: centre of its floor's top surface | 175 | −40 | 117 | x, y ±3 mm; z 3 ± 1 mm below the left one's; open side towards −x, floor level ±0.5° |
| Gap between the two open edges | 20 | | | ±3 mm |
| Cube centre | 25 | −40 | {{ 120 + cube.size_mm / 2 }} | x, y ±2 mm; sides along x and y ±3° |
| Output platform: centre of its top face (200 × 150, sides along x and y) | 180 | −220 | 65 | ±3 mm, fixed to the table |

The scoop positions follow from the start poses of section 2, which put them where this table says; the operator
checks them, not sets them.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other blue or
yellow objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each scoop sits on its gripper as mounted (`files/BUILD.md`):
   level, open sides facing each other, the gap between the open edges 20 ± 3 mm. After a `/reset` the cube may lie on
   either scoop, on the platform or on the table: wait until both robots have stopped before you reach in.
2. Wipe both scoop floors and the cube with a dry lint-free cloth (dust raises the friction).
3. Put the cube on the left scoop on its marked square: 40 mm from the scoop's centre towards the open edge, on the
   scoop's centre line, sides parallel to the walls. It must stay there by itself; if it creeps towards the open edge,
   the left scoop is not level: check its mounting before you go on.
4. Check that the platform sits on its outline.
5. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two 6-joint arms that meet the requirements below. Reference: two I2RT YAM arms with their linear grippers, as in
the simulation. One arm is not enough: the cube passes between two moving scoops.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1, facing each other | {{ robot.model }} |
| Tools | one scoop on each gripper, fixed to the gripper's housing by its clamp bracket (`files/BUILD.md`), the adapter between the open fingers; the grippers stay fully open, and the driver ignores the gripper values of the action | {{ robot.gripper }} |
| Reach | each scoop's centre reaches x −150 to 310 mm level at heights 80–130 mm along the line y = −40; the left one also reaches over the platform, (60, −220) at a height of 95 mm | |
| Speed | each scoop can move level at 0.3 m/s along x and stop within a few centimetres without a protective stop | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper, left arm (`yam-0`) first. The driver smooths the targets for the motors' own controllers, so that a sudden change cannot trip a fault | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −310 to 20, y −260 to 40, z 120 to 220 mm, right x 130 to 460, y −90 to 60, z 120 to 220 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 400 mm, so that the scoops cannot overlap; the motors' current limits on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the cube or a scoop is flung towards a person, the arms move towards each other or
anything outside the scene, a scoop turns on its gripper, or a part breaks; then press "Fail" (the AI's motion caused
it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in
section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the scoops and the platform |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the scoops, the cube and the platform |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Scoops | 2 | matte blue; floor 170 × 170 × 5 mm, walls 25 mm high and 5 mm thick on three sides (inside 160 × 160), open on the fourth; adapter post and bar at the middle of the back wall; floor covered with low-friction film; {{ scoop.mass_g }} ± 15 g each with film and adapter | PETG prints of `files/stl/scoop.stl` (adapter included); film: {{ film.source }} |
| Clamp brackets | 2 | fix each scoop's adapter rigidly to its gripper's housing, the adapter between the open fingers | PETG prints (`files/BUILD.md`, section 1), M3 screws and nuts |
| Cube | 1 (+1 spare) | matte yellow, {{ cube.size_mm }} mm with the film, {{ cube.mass_g }} ± 3 g, sharp edges; all six faces covered with the same film; slides on a scoop floor tilted by about 3–6° | PLA print of `files/stl/cube_36mm.stl`, faces covered with the film |
| Output platform | 1 | 200 (x) × 150 (y) × 65 mm, rigid, top flat and level, brown or natural wood colour, no film; fixed to the table | MDF or plywood box, or PLA/PETG print of `files/stl/platform.stl` |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), its top level with both arms' base frames (±2 mm); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1300 above (80, −100), looking straight down | the cube on each scoop and its place, the gap and the hand-overs, the platform |
| W2 side | (80, −900, 300), aimed at (80, −40, 120) | the cube's contact with each scoop (arrival, lifts during a hand-over), the platform |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and takes each
scoop's centre as its TCP + R · (0.12, 0, 0.04) m and its tilt as the angle of the floor's normal from vertical, which
holds while the scoop sits on its gripper as mounted:

```
python3 files/tools/d12_record_check.py <trial folder> --until-s <s> --arrive1 <s> --after2-s <s> --arrive2 <s> --after4-s <s>
```

All times are in seconds after the robots' first motion, read off the video frame by frame: `--arrive1` and
`--arrive2` the moment the cube first touches the receiving scoop in each hand-over (right, then left); `--after2-s`
and `--after4-s` the ends of states 2 and 4; `--until-s` the moment state 5 was complete. Without them the check runs
up to the deadline and reports the checks that need them as missing. It prints the robots' first motion, the
**deadline** (first motion + 30 s, also as a frame number in each recording), the end of the judged part
(`judged_until`), and whether each of its checks holds. It judges nothing after `judged_until`.

**Definitions**
- **On a scoop**: the cube rests on that scoop's floor and touches it.
- **Arrival**: the moment the cube first touches the receiving scoop. Then the receiving scoop moves horizontally at
  0.2 m/s or faster and the two scoops' horizontal velocities differ by at most 0.05 m/s (`arrival1`, `arrival2`, over
  ±30 ms around the given time).
- **Braked**: within 1.5 s of the arrival the receiving scoop slows below 0.02 m/s and then stays below it for at
  least 0.5 s (`brake1`, `brake2`).
- **At rest on a scoop**: the cube does not move relative to the scoop (less than 2 mm).
- **Tilt**: until state 4 is complete, both scoops stay within 2.1° of level (`tilt`).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the cube may still be sliding, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the cube on the left scoop has slid more than 28 mm towards its open edge from its start: its leading face has reached the open edge (start: 42 mm from it), the cube still on the left scoop | video |
| 2 | an arrival on the right scoop (`arrival1`); then, braked (`brake1`), the cube on the right scoop only, within 65 mm of its centre along both scoop axes (inside the white square drawn on its floor), at rest on it, for 0.5 s | video + record check |
| 3 | the cube on the right scoop, and the right scoop's centre more than 60 mm from where it was at the end of state 2 (`relocate`) | record check + video |
| 4 | an arrival on the left scoop (`arrival2`); then, braked (`brake2`), the cube on the left scoop only, inside the white square on its floor, at rest on it, for 0.5 s | video + record check |
| 5 | the cube on the platform's top, touching neither scoop, its centre within 65 mm of (180, −220) (inside the circle drawn on the platform), at rest, for 1 s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- a scoop tilted more than 2.1° from level before state 4 is complete (`tilt`);
- the cube touching neither scoop for more than 0.1 s (6 frames at 60 fps) before state 4 is complete;
- ⚑ the cube falls off the scoops, or lands anywhere but on the platform's top;
- ⚑ the arms or scoops touch each other; any robot part other than the scoops touches the cube; a robot part or a
  scoop touches the platform or the table;
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).
