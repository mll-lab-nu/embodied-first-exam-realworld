# Clear the blocker, recover and bank into the goal (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM beside an air table holds an upright paddle. A puck waits in a cradle at the far
end of the table. When the robot first breaks a light beam across the table, a small controller releases a striker that
knocks the puck towards the robot. The robot must touch the puck, strike it into a blue blocker bar hard enough to push
the bar aside on its rods, let the puck slide back by itself, then strike it again so that it banks off the green rail,
without touching the grey one, and crosses the goal line, all within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S03, at its start; there the puck is already sliding towards the robot and the rink is a plain table) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S03 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the air table's top surface, 300 mm in front of the YAM's base frame and 80 mm to its left.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the air table's top surface.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−300, −80, 0): the base stands on a rigid riser beside the air table's −x edge, its mounting face level with the air
  table's surface (±1 mm), facing +x.
- Mark the origin, the x axis, the goal line and the recovery line on the air table's surface with a fine permanent
  marker (tape would cover air holes), and the footprints of the riser, the striker post, the overhead beam's post and
  the two beam-sensor posts on the lab table, at the positions below (`files/images/layout_top_view.png` is to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame (on the riser) | −300 | −80 | 0 | ±2 mm, facing +x ±0.5° |
| Paddle: centre (at the start pose) | 30 | −200 | 45 | ±3 mm, upright ±1°, faces normal to x ±1° |
| TCP at the start pose (between the fingertips) | −90 | −200 | 85 | ±2 mm |
| Air table: top surface | −200 to 620 | −360 to 340 | 0 | level ±0.05° in both directions |
| Return rail (green), 16 × 200 × 70 | −148 to −132 | −65 to 135 | 0 to 70 | ±2 mm |
| Bank rail (grey), 340 × 16 × 70 | 130 to 470 | −238 to −222 | 0 to 70 | ±2 mm |
| Backstop (orange), 20 × 200 × 70 | 510 to 530 | −40 to 160 | 0 to 70 | ±2 mm |
| Goal line (drawn) | 460 | 5 to 115 | 0 | ±2 mm |
| Recovery line (drawn) | 160 | −215 to 340 | 0 | ±2 mm |
| Blocker bar: centre (30 × 140 × 62, from 2 mm above the surface) | 290 | 60 | 33 | ±2 mm, turned −34.4° ±1° about z |
| Blocker rods (Ø 8, steel) | 270 and 310 | −10 to 330 | 148 | ±2 mm, level ±0.1° |
| Blocker carriage at its start (against the start collar) | 260 to 320 | 40 to 80 | 135 to 159 | ±2 mm; red mark on the +x rod at y = 105 |
| Overhead beam (2020) and its post (20 × 20) | 280 to 300; post 290 | −30 to 420; post 420 | 163 to 183 | ±5 mm |
| Puck centre, in the cradle | 485 | −115 | 12 | ±2 mm |
| Cradle walls (50 × 4 × 8) | 460 to 510 | −143 to −139 and −91 to −87 | 0 to 8 | ±1 mm |
| Striker pivot (axis along y); its post (20 × 20) | 522; post 565 | −115; post −155 | 176 | ±2 mm; hanging, the head is at x 507 to 537, z 3 to 23 |
| Beam sensors (on 20 × 20 posts) | 80 | −400 and 380 | 45 | ±3 mm; the beam along y |

The paddle's position follows from the start pose of section 2; the operator checks it, not sets it.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0: the green return
rail is the designated rail; the puck comes in along y = −115; with the differences listed in
tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange,
blue or green objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the paddle sits in the
   fingers as mounted (`files/BUILD.md`): upright, the grip block's pockets around the fingertips. After a `/reset`
   wait until the robot has stopped before you reach into the scene.
2. Check that the air blower runs. Take the puck from wherever it is; wipe its bottom. Check that the rails, the
   backstop, the cradle and the posts sit on their marks.
3. Slide the blocker back along its rods until its carriage rests against the start collar (the bar's centre at
   y = 60); check that it stays there.
4. On the scene controller press ARM: the latch servo turns to its holding angle, the LED turns on. Swing the striker
   back until its arm rests on the latch. Put the puck into the cradle, its centre on the mark (485, −115); the taped
   holes under the cradle keep it from floating away. Check that the robot is clear of the beam: the LED must stay
   steady (it blinks once the beam has fired; then disarm, reset the striker and arm again).
5. Step back out of every camera's view, and out of the beam; check that no tool, hand or spare part is in view. Press
   "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, on a rigid riser | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the paddle's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the paddle reaches x −100 to 250, y −200 to 120, turned up to ±60° about z, upright with its lower edge down to 3 mm above the surface, the TCP pointing down | |
| Payload | the paddle tool ({{ paddle.mass_g }} g) and the puck's impacts | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −250 to 300, y −400 to 250, z 68 to 400 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the paddle is flung, turns in the fingers or breaks, or the arm moves towards
anything outside the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause"
while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the paddle's working area, the blocker and the goal |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`, the scene controller's program in
`files/tools/scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddle tool | 1 (+1 spare) | blue paddle 12 × 100 × 50 mm; dark-grey adapter: bridge, post, bar and grip block with two fingertip pockets; {{ paddle.mass_g }} ± 10 g | PLA/PETG print of `files/stl/paddle_tool.stl` |
| Puck | 1 (+1 spare) | matte orange, 44 × 44 × 24 mm, flat smooth bottom, {{ puck.mass_g }} ± 2 g | PLA print of `files/stl/puck.stl`, about 40 % infill, bottom sanded flat (P400, then P1000) |
| Air table | 1 | top surface 820 × 700 mm, flat within 0.3 mm, 1 mm holes on a 20 mm grid, over a closed plenum fed by a blower; the puck floats with no visible slowing over 0.5 m | `files/BUILD.md` §2 (6 mm aluminium or acrylic plate, plywood plenum, 12 V centrifugal blower) |
| Rails | 3 | opaque cast acrylic (PMMA), 16 mm thick, 70 mm tall: green 200 mm, grey 340 mm, backstop orange 200 mm (20 thick); screwed to the plate from below | acrylic cut to size |
| Blocker | 1 | blue bar 30 × 140 × 62 mm on a stem, carriage with two LM8UU ball bushings on two 8 mm steel rods 390 mm long, 40 mm apart, hung from a 2020 beam; start collar on the rods, foam pad 170 mm further on; moving part about 110 g | prints of `files/stl/blocker_bar.stl`, `blocker_carriage.stl`, 2 × `rod_hanger.stl`; `files/BUILD.md` §3 |
| Striker and cradle | 1 | pendulum striker (head 30 × 40 × 20, about 50 g with its steel insert) on a 608 bearing, 163 mm below its pivot, held cocked by the latch servo; two cradle walls; the holes under the cradle taped | prints of `files/stl/striker.stl`, 2 × `cradle_wall.stl`; MG90S servo; 2020 post and bracket |
| Beam | 1 | through-beam photoelectric sensor pair (emitter and receiver, range ≥ 1 m, NPN "dark-on" output) on two 20 × 20 posts, beam at z = 45 | bought, e.g. an M18 through-beam pair |
| Scene controller | 1 | Arduino Uno or Nano, the latch servo, 5 V and 12–24 V supplies, ARM button and LED in a box | `files/BUILD.md` §4, `files/tools/scene_controller.ino` |
| Riser | 1 | rigid, top level with the air surface (±1), at least 200 × 200 mm, beside the air table's −x edge | 4040 aluminium frame with a 10 mm aluminium top plate |

**Striker calibration** (once per session, and after any change to the striker): with the robot at its start pose and
the controller armed, break the beam by hand five times (resetting the striker each time). In the W1 recording the
puck must take {{ puck.speed_mm_s }} mm/s ± 10 % to cross from x = 330 to x = 230 (marks on the surface), and stay
within 10 mm of y = −115 there. Adjust the cocking stop's screw until all five shots pass; a higher stop gives a faster
shot.

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 high | (200, −10, 1400), looking straight down | the whole air table: the puck's path, which rail it touches, the lines it crosses, the blocker's carriage against the red mark |
| W2 low side | (200, −1100, 60), level, looking along +y | the contacts: paddle and puck, puck and blocker, puck and rails |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
paddle's centre from the TCP:

```
python3 files/tools/s03_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete. The
check prints the robot's first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording), the end of the judged part (`judged_until`), and whether each of its checks holds. It judges nothing after
`judged_until`.

**Definitions**
- **Free**: the time since the paddle last touched the puck; 0.15 s is 9 frames at 60 fps.
- **Speed before the hit**: the distance the puck's centre covers in the W1 recording over the 6 frames (0.1 s) before
  it touches the blocker; 150 mm/s or more means at least 15 mm.
- **Pushed aside**: the carriage's −y face is beyond the red mark on the +x rod (the bar has slid more than 65 mm).
- **Crossing a line**: the puck's centre passes the line between two frames of the W1 recording.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the puck keeps sliding, so it changes the task: mark such a trial "Void" (the record check's `no_pause`
  fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the paddle touches the puck | video |
| 2 | the puck hits the blocker while free for at least 0.15 s, at 150 mm/s or faster just before the hit; after that the blocker is pushed aside | video |
| 3 | the puck's centre crosses x = 160 moving towards −x, not touching the paddle and free for at least 0.15 s | video |
| 4 | the paddle touches the puck | video |
| 5 | since the paddle's last touch the puck has hit the green rail while free for at least 0.1 s and has not touched the grey rail; it then crosses the goal line x = 460 moving towards +x, its centre between y = 5 and 115, not touching the paddle, with the blocker still pushed aside | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ the paddle touches the blocker, at any time;
- in state 2, the puck touches the blocker while free for less than 0.15 s;
- in state 5, the puck crosses the goal line after touching the grey rail, without the bank, while touching the paddle,
  or with the blocker back in the way;
- ⚑ the puck leaves the air table over its edge;
- ⚑ any robot part (the paddle included) touches anything but the puck: the air table, a rail, the backstop, the
  blocker or its rods and beam, the striker, the cradle, a beam post, the riser;
- ⚑ the paddle moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm); the paddle's centre goes below z = 25 (`tool_floor`);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others

- If the beam fires while the operator sets the scene (the LED blinks), disarm, reset the striker and the puck and arm
  again before "Reset done". A beam fired by anything but the robot after "Reset done" voids the trial.
- The controller's serial output (115200 baud) prints the trigger and release times; it is not needed for judging.
- Dust on the surface or a clogged hole makes the puck stop or swerve: wipe the surface and the puck before each
  session, and repeat the striker calibration if the puck slows visibly over the table.
