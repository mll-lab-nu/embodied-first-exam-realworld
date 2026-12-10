# Load, switch and recover (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM arm stands beside two belts. When the robot presses a start button, a short
conveyor carries a cube (the part) under the gripper, and a wide, slow lane belt carries an open cart towards a
switch, a pivoting blade that sends the cart into one of two lanes. The robot must pick the part off the running
conveyor, drop it into the moving cart, push the switch over so that the cart goes into the lane nearer to the
robot, and lift the part out of the cart again before the cart runs far down that lane, all within 30 s of its first
motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S08 on one YAM arm, at its start; there the cart rolls on the table and the lanes are two angled rails) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S08 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 290 mm straight in front of the YAM's base frame and 60 mm to its right.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−290, 60, 0): the base stands on the table top (±2 mm) and faces +x.
- Mark the frame on the table with masking tape before building the scene: the origin cross, the x axis from
  x = −400 to 250 and the y axis from y = −550 to 600, measured from the robot's base frame with a steel tape.
  Every footprint below is measured from these lines.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame | −290 | 60 | 0 | ±2 mm, facing +x ±0.5° |
| Robot TCP at the start pose (between the fingertips, gripper pointing down, fingers fully open, closing along y) | −130 | −130 | 200 | ±3 mm |
| Part conveyor: belt centre line; carrying surface from y −255 to its end | −160 | −255 to −5 | belt top 115 | ±2 mm; belt along y ±0.5° |
| Part conveyor frame (no part of it lower than z = 80 inside x −210 to −110) and its two legs | −210 to −110; legs at −230 | −270 to 10; legs at −260 and −60 | 80 to 115 | ±3 mm |
| Part, a {{ part.size_mm }} mm cube, centred on the belt, faces along the axes | −160 | −180 | {{ 115 + part.size_mm / 2 }} | ±2 mm, ±3° |
| Lane belt: carrying surface | −170 to 170 | −500 to 560 | belt top 30 | ±2 mm; belt along y ±0.3° |
| Side guides (inner faces) | ±170 | −500 to 560 | 32 to 70 | ±2 mm |
| Entry guide walls (inner faces) | ±75 | −320 to −120 | 32 to 70 | ±1 mm |
| Cart: centre of its floor's top surface (outside 140 × 120) | 0 | −410 | 45 | ±3 mm, square to the axes ±2° |
| Switch axis (vertical); blade 140 × 12 straight along y, tip at y = 160; handle on the tip | 0 | 300 (tip 160) | blade 32 to 58, handle top 82 | ±1 mm; blade at 0° ±1° |
| Switch stops | ±34° (±0.60 rad) from straight | | | ±1° |
| Divider (from the axis to the end bar) | −6 to 6 | 312 to 560 | 32 to 70 | ±1 mm |
| End bar across the belt | −170 to 170 | 560 to 580 | 32 to 70 | ±3 mm |
| Marks on the near (−x) side guide's top | −170 | 105, 230, 430 (and the cart's start, −410) | 70 | ±1 mm |
| Start button: post (20 × 20 mm) with a red cap, 30 mm across | −235 | −160 | cap top 140 | ±2 mm |

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange,
blue or yellow objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that both belts are stopped
   (the controller's lamp is off). After a `/reset` the gripper opens on the way home, so a part still held falls: wait
   until the robot has stopped, then pick the part up wherever it lies. Press the controller's STOP button if a belt is
   still running.
2. Check that the conveyor, the lane belt, the switch assembly and the start button sit on their tape marks, and that
   nothing has been knocked.
3. Turn the switch's blade back to straight: its pointer on the 0 line of the angle scale on top of the axis.
4. Put the cart on the lane belt, open side up, with the centre lines on its ±x walls at the y = −410 marks on both side
   guides, centred between the guides: 100 ± 3 mm from each (use the 100 mm gauge block, then remove it).
5. Put the part on the conveyor, centred on the belt, faces along the axes, its centre at the y = −180 mark on the
   conveyor's frame.
6. Press ARM on the controller: its lamp turns amber. From now on, the start button starts the belts.
7. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

One I2RT YAM arm that meets the requirements below. Reference: an I2RT YAM with its stock linear gripper, as in the
simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one 6-joint YAM, base as in section 1, clamped to the table top | {{ robot.model }} |
| Gripper | the stock parallel two-finger gripper, stroke 94 mm, stock fingers; a target narrower than the 36 mm cube grips it with the gripper's own force (up to about 50 N, the default force limit of I2RT's SDK, https://doc.i2rt.com/products/yam; i2rt publishes no rated gripping force), and the cube does not slip | {{ robot.gripper }} |
| Reach | the TCP reaches the start button, the part on the conveyor, the cart's entry lane, the switch's handle and the near lane up to y = 430, gripper pointing down; a fingertip presses the button's cap with 3 N | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets and the gripper opening (m). The driver smooths the targets for the arm's own motor controllers (e.g. a jerk-limited filter), so that a sudden change cannot trip a motor's protection | |
| State | the driver reports the group `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1), and in `joint_pos` the measured gripper opening (m) as the column `gripper`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial; joint 4 is at −1.581 rad, inside the YAM's own limit (−1.693 rad): a driver that stops joint 4 at −π/2 must allow it | {{ robot.home_pose }} |
| Safety | the YAM's joint limits (`/spec`); speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6, 0.1 m/s for the gripper opening; the motors' current limits on; the TCP kept inside x −260 to 120, y −450 to 450, z 50 to 400 mm (the driver's `workspace`: a target outside it is not run); an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop and the controller's STOP button,
and does not reach into the scene. Press the e-stop at once if the arm moves towards anything outside the scene, a
part is flung towards a person, or a part of the scene breaks; then press "Fail" (the AI's motion caused it) or "Void"
(it did not). Press STOP on the controller if the cart jams (the belts also stop by themselves 40 s after they
started). Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the conveyor's end, the cart's path and the switch |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Part | 1 (+1 spare) | cube, {{ part.size_mm }} mm, {{ part.mass_g }} ± 3 g, matte orange, edges not rounded more than 1 mm | PLA print of `files/stl/part_cube_36.stl` (3 walls, 30 % infill); or a 36 mm beech-wood cube painted matte orange |
| Cart | 1 (+1 spare) | open box, outside 140 (x) × 120 (y), walls 5, the floor's top 15 mm above its underside, walls 12 mm above the floor; flat underside; matte blue; black centre lines on the outside of both ±x walls; {{ cart.mass_g }} ± 10 g | PETG/PLA print of `files/stl/cart.stl` |
| Part conveyor | 1 | belt 80 mm wide (at least 60), matte grey or black, carrying surface 250 mm long ending at y = −5, top at z = 115; frame no lower than z = 80 inside x −210 to −110 (it reaches over the lane belt's side guide), on two legs at x = −230; stepper-driven at {{ belts.part_speed_mm_s }} mm/s | built per `files/BUILD.md` §2 (2020 extrusion, two printed pulleys, a flat belt, a NEMA 17 stepper) |
| Lane belt | 1 | flat belt, carrying surface 340 × 1060 mm (x −170 to 170, y −500 to 560), top at z = 30, matte grey or black, rough enough to carry the cart without slip; side guides along both edges up to z = 70; stepper-driven at {{ belts.lane_speed_mm_s }} mm/s | built per `files/BUILD.md` §3 (2020 frame, two Ø 25 mm rollers, an endless PVC belt made to length, a NEMA 17 stepper) |
| Entry guide walls | 2 | 200 × 3 mm aluminium or printed walls, inner faces at x = ±75, y −320 to −120, 2 mm above the belt up to z = 70, held from the side guides | prints of `files/stl/entry_wall_bracket.stl` and 3 mm aluminium strip, per `files/BUILD.md` §3 |
| Switch | 1 | yellow blade 140 × 12 × 26 mm on a vertical 6 mm shaft at its downstream end; orange handle block 32 × 24 × 24 mm on the tip; turns stiffly (0.3–1.0 N at the handle), stops at ±34°; angle scale (0, ±29°, ±34°) on top of the axis | prints of `files/stl/switch_blade.stl` and `files/stl/switch_hub.stl`; shaft, bearing and friction washer per `files/BUILD.md` §4 |
| Divider and end bar | 1 + 1 | divider 12 mm wide from the switch axis to the end bar, 2 mm above the belt up to z = 70, carrying the switch's bearing at its upstream end; end bar across the belt at y = 560 | 2020 and 1020 aluminium extrusion, per `files/BUILD.md` §4 |
| Start button and belt controller | 1 | the start button (a momentary arcade push button, 30 mm red cap, actuation under 3 N, travel about 3 mm) on a 2020 post, cap top at z = 140; the controller starts both belts when the button is pressed while armed, runs them 40 s, then stops; ARM and STOP buttons; a lamp: off, amber (armed), green (running) | Arduino Nano, two TMC2209 stepper drivers, per `files/BUILD.md` §5 |
| Table | 1 | flat and rigid, at least 1200 × 900 mm, covering x −450 to 250 and y −560 to 620, matte light grey or white | lab's own |

## 4. Success

The judges watch three recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (−60, 30), looking straight down | the whole scene: the start button and the controller's lamp, the part on the conveyor, the cart and its centre lines against the marks, the switch's blade and its angle scale |
| W2 side | (900, −100, 200), level (±0.3°), looking along −x | the part above the conveyor: its centre above the image's centre row is above z = 200 |
| W3 side | (900, 330, 145), level (±0.3°), looking along −x | the part over the near lane: its centre above the image's centre row is above z = 145; the gap between the part and the cart |

Level the side cameras with a mark on a rod at their height, 1 m in front of them: it must appear on the image's centre
row (±3 px).

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`):

```
python3 files/tools/s08_record_check.py <trial folder> --until-s <seconds> --part-mm {{ part.size_mm }} --part-speed {{ belts.part_speed_mm_s }}
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete; without
it the check runs up to the deadline. It prints the robot's first motion, the **deadline** (first motion + 30 s, also
as a frame number in each recording), the end of the judged part (`judged_until`), where the gripper closed on the part
over the conveyor, opened over the cart's lane and closed again over the near lane, and whether each of its checks
holds. It judges nothing after `judged_until`.

**Definitions**
- **Gripped**: both fingers press the part, and it does not slip.
- **The cart's centre**: the middle of its floor's top surface, read from the centre lines on its walls against the
  marks on the near side guide (W1).
- **Turned**: the blade's pointer on the angle scale at or beyond the 29° line towards +x (the blade's tip towards +x),
  i.e. against or within 5° of its +x stop.
- **Start of the belts**: the robot presses the start button; the controller's lamp turns green and both belts move
  (W1). The 30 s still count from the robot's first motion (the record check's `first_motion` frame).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and `judged_until` holds the robot while the belts keep
  running, so it changes the task: mark such a trial "Void" (the record check's `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the part gripped while it still rides the conveyor (its centre not yet past the conveyor's end, `pickup_grip`); then, still gripped, its centre above z = 200 (W2) | video + record check |
| 2 | the part let go (no finger touches it) and lying in the cart (on its floor or leaning on a wall), while the cart moves with the belt (`release_in_lane`) | video + record check |
| 3 | after state 2, a finger touches the blade or its handle; then the blade is turned (29° or more, tip towards +x) and stands still, while the cart's centre is still before the y = 105 mark | video |
| 4 | the cart has touched the blade and passed it on its −x side, into the near lane, its centre past the y = 230 mark | video |
| 5 | after state 4, for 1 s: the part gripped (`recover_grip`, `hold_after`), its centre above z = 145 (W3), not touching the cart; the cart's centre still before the y = 430 mark | video + record check |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the cart touches the blade, or its centre passes the y = 105 mark, before state 3;
- before state 4, the cart stops moving with the belt (held, pushed back or blocked) for more than 0.1 s;
- after state 2, the part falls out of the cart onto the belt or the table before state 5;
- the cart's centre passes the y = 430 mark before state 5 is complete;
- ⚑ any part of the robot touches anything but the start button's cap, the part, the cart, and the blade with its
  handle (only the fingers may touch those): the button's post, the conveyor or its frame, the lane belt, the guides,
  the divider, the end bar, the table;
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others

- The belts stop by themselves 40 s after they started. After the trial ends, press STOP if they are still running
  and leave the scene as it is until the service has stopped recording.
- A belt that slips, stalls or does not start when the button is pressed while armed, or a cart that jams on a guide
  without the robot touching it, is a fault of the scene: "Void", and check the belts with `files/BUILD.md` §6 before
  the next trial.
