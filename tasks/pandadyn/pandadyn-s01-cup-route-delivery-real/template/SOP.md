# Cup catch, route pour, rebound recatch and cart delivery (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM on a pedestal holds a square cup. A ball hangs in a dropper high above the cup.
When the robot first breaks a light beam beside the cup, a small controller drops the ball and starts a cart sliding to
and fro on a rail. The robot must catch the ball, pour it into the farther of two level channels, let it roll off the
channel's end and bounce off a tilted steel plate, catch it again in the air and put it into the moving cart, all
within 30 s of its first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S01, at its start; there the ball is already in flight and the cart already moving) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S01 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 550 mm straight in front of the YAM's base frame.
- x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−550, 0, 300): the base stands on a rigid pedestal at the table's −x edge, its mounting face 300 mm above the table
  top (±1 mm), facing +x.
- Mark the origin and the x axis on the table (a cross of tape), and the footprints of the pedestal, the channel and
  plate stands, the dropper post, the two beam posts and the cart rail, at the positions below
  (`files/images/layout_top_view.png` is to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame (on the pedestal) | −550 | 0 | 300 | ±2 mm, facing +x ±0.5° |
| Cup: centre of its inner floor's top surface (at the start pose) | −250 | −320 | 230 | ±3 mm, level ±1°, turned −47.6° ±1° about z |
| TCP at the start pose (between the fingertips) | −331 | −231 | 270 | ±2 mm |
| Ball centre, held in the dropper | −250 | −329 | 848 | ±2 mm |
| Dropper tube (outside Ø 50), axis; latch flap under it at z = 827 to 830 | −250 | −329 | 833 to 893 | ±2 mm, vertical ±1° |
| Dropper post (20 × 20 mm), centre | −250 | −620 | 0 to 913 | ±5 mm; its arm along +y at z = 893 to 913 |
| Beam posts (20 × 20 mm), centres | −60 | −540 and −240 | 0 to 280 | ±3 mm; the beam at z = 230 ± 3, along y |
| Near channel: centre line of its floor (inside 100 wide, walls 45 high) | −300 | 208 to −100 | 320 at y = 208, 319 at y = −100 | x ±2 mm, z ±1 mm; level across ±0.3° |
| Far channel: the same | −140 | 208 to −100 | 320 at y = 208, 319 at y = −100 | the same |
| Rebound plates (110 × 130 mm, tilted 20° to face −y): top centre | −300 and −140 | −148 | 248 | ±2 mm, tilt 20° ±1° |
| Cart: centre of its inner floor's top (inside 150 × 150) | −298 | −360 | 80 (rim 140) | ±3 mm, walls along the axes |
| Cart rail: centre line | −620 to −20 | −360 | — | ±2 mm, along x ±0.5° |

The cup's position follows from the start pose of section 2; the operator checks it, not sets it. At the start the
cup's corner nearest +y comes within about 5 mm of the near rebound plate's lower edge (as in the simulation): check
that they do not touch. The cart is put at
its start by the scene controller (section 3) when the operator arms it.

After the beam fires the cart's centre follows x = −298 + 200 sin(0.2 t) mm (t in s from the trigger): from −298
towards +x at 40 mm/s, to −98 at 7.9 s, back to −498 at 23.6 s.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0: the farther
channel is the designated one; with the differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the cup sits in the fingers
   as mounted (`files/BUILD.md`): level, the grip block's pockets around the fingertips. After a `/reset` wait until the
   robot has stopped before you reach into the scene.
2. Take the ball from wherever it is (cart, channel, table); wipe it if it is dusty. Check that the pedestal, the
   channels, the plates, the dropper, the beam posts and the rail sit on their marks.
3. On the scene controller press ARM: the cart drives to its start (centre at x = −298) and stops, the latch closes,
   the LED turns on. If the LED does not turn on, press ARM again (a press while armed disarms it).
4. Put the ball into the dropper tube from above (a step stool may be needed; keep out of the arm's reach); it rests
   on the latch. Check that the robot is clear of the beam: the controller's LED must stay steady (it blinks once the
   beam has fired; then disarm, reset the ball and arm again).
5. Step back out of every camera's view, and out of the beam; check that no tool, hand or spare part is in view. Press
   "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1, on a rigid pedestal | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the cup's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the cup reaches its start, the high end of both channels (cup floor up to z = 380, tilted up to 90°), the space below the rebound plates and the whole cart path at y = −360, x −500 to −100, TCP pointing down | |
| Payload | the cup with its adapter ({{ cup.mass_g }} g) and the ball, and the ball's impact at about 3.4 m/s | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −500 to 50, y −560 to 300, z 170 to 700 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the cup is flung, turns in the fingers or breaks, or the arm moves towards anything
outside the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause" while an
attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the channels' low ends, the rebound plates and the cart |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`, the scene controller's program in
`files/tools/scene_controller.ino`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cup tool | 1 (+1 spare) | blue square cup, inside 140 × 140 mm, walls 28 mm high and 5 mm thick, floor lined with 2 mm EVA foam (foam top = the cup frame's origin); dark-grey adapter: post on the −x wall, bar, grip block with two fingertip pockets; {{ cup.mass_g }} ± 15 g | PLA/PETG print of `files/stl/cup_tool.stl`, 2 mm EVA foam |
| Ball | 1 (+1 spare) | matte orange, hard, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g; bounces off the steel plate as in `files/BUILD.md` §6 | {{ ball.source }} |
| Channels | 2 | U-channel, inside 100 mm wide, floor 10 mm, walls 45 mm high and 8 mm thick, 320 mm long with a 70 mm end wall at the high end; matte grey; on two stands each, floor top 320 mm above the table | prints of `files/stl/channel_half_low.stl` and `channel_half_high.stl` per channel, joined; 4 × `files/stl/channel_saddle.stl` on 2020 posts |
| Rebound plates | 2 | 110 × 130 mm, 3 mm stainless or mild steel, top centre at z = 248, glued on a printed head on a 2020 post that tilts it 20° to face −y | steel plate cut to size; prints of `files/stl/rebound_head.stl` |
| Cart and rail | 1 | open box, inside 150 × 150 mm, walls 5 mm and 60 mm above its floor, floor lined with 2 mm EVA foam (foam top at z = 80), matte blue; on a printed sled on a 600 mm MGN12 rail at y = −360, belt-driven by a NEMA 17 stepper at the +x end | `files/BUILD.md` §3; prints of `files/stl/cart.stl` and `files/stl/sled.stl` |
| Dropper | 1 | tube, inside Ø 40, outside Ø 50, 60 mm long, on a 20 × 20 arm from a 913 mm 20 × 20 post (weighted base); a servo latch under its lower end | print of `files/stl/dropper_tube.stl`, 2020 extrusion, MG90S servo |
| Beam | 1 | IR break-beam pair (e.g. Adafruit 2168, 5 mm, range up to 500 mm) on two 280 mm 20 × 20 posts, beam at z = 230 | bought; 2020 extrusion |
| Scene controller | 1 | Arduino Uno or Nano, stepper driver (TMC2209 or A4988), 12 V and 5 V supplies, ARM button and LED in a box | `files/BUILD.md` §4, `files/tools/scene_controller.ino` |
| Pedestal | 1 | rigid, top 300 mm above the table (±1), at least 200 × 200 mm, clamped at the table's −x edge | 4040 aluminium frame with a 10 mm aluminium top plate |
| Table | 1 | flat and rigid, covering x −650 to 100 and y −650 to 300 at least, matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 side | (−220, −1200, 300), level, looking along +y | the ball's fall and both catches, the channels' low ends, the bounce off the plate, the cart |
| W2 high | (200, 0, 1300), aimed at (−200, −150, 250) | the pour into the channel (which channel the ball touches), the ball rolling, the cart and the ball in it |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
cup frame's origin from the TCP:

```
python3 files/tools/s01_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 5 complete. The
check prints the robot's first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording), the end of the judged part (`judged_until`), and whether each of its checks holds. It judges nothing after
`judged_until`.

**Definitions**
- **Catch**: the ball, after flying free (touching nothing) for at least 25 ms, drops into the cup from above, over its
  open top, and then stays in it, touching nothing but the cup, for 0.5 s.
- **In the cart**: the ball lies in the cart, touches nothing but the cart, and moves less than 5 mm relative to the
  cart, for 1 s.
- **Cart speed**: from the trigger (the frame where the ball leaves the latch, minus {{ controller.release_delay_s }} s)
  the cart follows x = −298 + 200 sin(0.2 t) mm; it moves at more than 20 mm/s for t < 5.2 s and from 10.5 s to
  20.9 s. The judges take t from the video.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robot while the ball and the cart keep moving, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | a catch of the ball released by the dropper | video |
| 2 | the ball, no longer touching the cup, touches the floor of the far channel (x = −140) with its centre at y > 120 | video |
| 3 | the ball, after rolling off that channel's low end, touches that channel's rebound plate with its centre at y < −100 and z > 235 | video |
| 4 | a catch of the ball after it left the rebound plate | video |
| 5 | the ball is in the cart, not touching the cup, for 1 s, while the cart moves at more than 20 mm/s | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robot does after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- the ball touches the near channel (x = −300) between states 1 and 2, or the table or the cup between states 2 and 3;
- ⚑ the ball falls to the table, or out of the scene, at any other time;
- ⚑ any robot part (the cup included) touches anything but the ball: a channel, a rebound plate, the dropper, a beam
  post, the cart, the rail, the pedestal, the table;
- ⚑ the cup moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm); the cup's floor goes below z = 150 (`tool_floor`);
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

## Others

- If the beam fires while the operator sets the scene (the LED blinks), disarm, put the ball back and arm again before
  "Reset done". A beam fired by anything but the robot after "Reset done" voids the trial.
- The controller's serial output (115200 baud) prints the trigger and release times; it is not needed for judging.
