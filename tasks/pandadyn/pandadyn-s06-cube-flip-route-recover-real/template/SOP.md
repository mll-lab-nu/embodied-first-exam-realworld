# Cube flip, chute run, downstream intercept and pocket delivery (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** One YAM on the table holds a small pusher blade. An orange cube stands on a raised
launch surface; past its edge a chute runs down to a pocket. The robot must tip the cube over with a short push so that
it finishes the tip on its own, push it onto the chute, let it slide, meet it from the downhill side near the chute's
lower end while it still slides, and bring it to rest in the pocket with the same face on top, all within 30 s of its
first motion. Nothing in the scene moves by itself: there is no scene controller.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes S06, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The S06 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 330 mm in front of the YAM's base frame and 80 mm to its left.
- x to the robot's left (down the chute), y towards the robot, z up; z = 0 at the table top.
- The YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) is at
  (−80, 330, 0): the base is bolted or clamped on the table top, facing −y.
- Mark the origin and the x axis on the table (a cross of tape), and the footprints of the robot's base, the launch
  surface, the chute and the pocket, at the positions below (`files/images/layout_top_view.png` is to scale).

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| YAM base frame | −80 | 330 | 0 | ±2 mm, facing −y ±0.5° |
| Blade centre (at the start pose) | −30 | 0 | 160 | ±3 mm, level ±1°, pushing faces normal to x ±1° |
| TCP at the start pose (between the fingertips) | −150 | 130 | 200 | ±2 mm |
| Launch surface (280 × 180, top) | −120 to 160 | −90 to 90 | 115 | ±2 mm, level ±0.3° |
| Cube centre (44 mm, black dot on the −x face) | 35 | −2 | 137 | ±2 mm, faces square to the axes ±2° |
| Chute: floor centre line, high end (2 mm below the launch surface's +x edge, butting against it) | 160 | 0 | 113 | ±1 mm |
| Chute: floor centre line, low end | 360 | 0 | 10 | ±1 mm; slope 27.25° ±0.3°, level across ±0.3° |
| Pocket (inside 120 × 120, open towards −x): centre of the floor's top | 410 | 0 | 10 | ±2 mm, walls along the axes |

The blade's position follows from the start pose of section 2; the operator checks it, not sets it.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0; with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robot first drives back to its start pose)
1. Check that the robot is at its start pose ({{ robot.home_pose }}) and stopped, and that the pusher sits in the
   fingers as mounted (`files/BUILD.md`): level, the grip block's pockets around the fingertips. After a `/reset` wait
   until the robot has stopped before you reach into the scene.
2. Take the cube from wherever it is; wipe it, the launch surface and the chute floor with a dry cloth if dusty (dust
   changes how the cube slides). Check that the launch surface, the chute and the pocket sit on their marks.
3. Set the cube on its footprint on the launch surface, the black dot facing −x (away from the chute), its faces square
   to the tape marks.
4. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any 6-joint arm that meets the requirements below. Reference: one I2RT YAM with its linear 4310 parallel gripper, as in
the simulation.

| | Requirement | This site |
|---|---|---|
| Arm | one arm, base as in section 1 | {{ robot.model }} |
| Gripper | parallel two-finger gripper with the YAM's fingertips (27 mm wide), closed on the pusher's grip block for the whole trial at its full squeeze; the gripper is not part of the AI's action | {{ robot.gripper }} |
| Reach | the blade reaches all around the cube on the launch surface (blade centre up to z = 200), the whole chute from its downhill side, and the pocket, TCP pointing down | |
| Payload | the pusher ({{ tool.mass_g }} g) and the 50 g cube's push | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is the 6 joint targets. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the driver reports `tcp_pose` (7 values: x, y, z, qw, qx, qy, qz of the TCP, between the fingertips, 130 mm beyond the flange, in the frame of section 1) and `gripper_opening`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); the TCP kept inside x −350 to 450, y −200 to 450, z 40 to 450 mm (the driver's `workspace`: a target outside it is not run); motor current limits on; an e-stop within the operator's reach | |

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the pusher turns in the fingers or breaks, or the arm moves towards anything outside
the scene; then press "Fail" (the AI's motion caused it) or "Void" (it did not). Do not press "Pause" while an attempt
is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (900, −1000, 850) ±20 | (20, 0, 180) ±20: the whole scene |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the launch surface's edge, the chute and the pocket |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Pusher tool | 1 (+1 spare) | blue blade 8 × 50 × 12 mm; dark-grey side adapter (12 mm square bars and post) to a grip block with two fingertip pockets; {{ tool.mass_g }} ± 10 g | PETG or PLA print of `files/stl/pusher_tool.stl` |
| Cube | 1 (+1 spare) | matte orange, {{ cube.size_mm }} mm, sharp edges, {{ cube.mass_g }} ± 3 g; a black dot (Ø 15 mm) in the middle of the −x face; slides on the chute as in `files/BUILD.md` §5 | {{ cube.source }} |
| Launch surface | 1 | rigid box 280 × 180, top at z = 115, its top covered with 1 mm orange silicone rubber sheet; the cube tips on it rather than sliding (`files/BUILD.md` §5) | plywood or MDF box, rubber sheet |
| Chute | 1 | inside 100 wide, walls 8 thick and 22 above the floor, floor 225 long at 27.25°, on its own ribs; floor lined with {{ chute.lining }}; ticks every 20 mm along the slope on both walls | print of `files/stl/chute.stl` |
| Pocket | 1 | tray, inside 120 × 120, floor top z = 10, walls 5 thick and 12 high, open on −x; matte blue | print of `files/stl/pocket.stl` |
| Table | 1 | flat and rigid, covering x −250 to 550 and y −250 to 450 at least, matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 60 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 side | (180, −900, 110), level, looking along +y | the cube's tilt during the flip (the tip is about the y axis), the chute's ticks, the slide, the blade meeting the cube, the pocket |
| W2 high | (150, −200, 900), aimed at (150, 0, 80) | which face is on top (the black dot), the cube in the pocket, the blade's position along the chute |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`) and computes the
blade's centre from the TCP:

```
python3 files/tools/s06_record_check.py <trial folder> --until-s <seconds>
```

`--until-s` is the moment, in seconds after the robot's first motion, at which the judges saw state 4 complete. The
check prints the robot's first motion, the **deadline** (first motion + 30 s, also as a frame number in each
recording), the end of the judged part (`judged_until`), and whether each of its checks holds. It judges nothing after
`judged_until`.

**Definitions**
- **Tilt**: the angle of the cube's start-time vertical axis from the vertical, seen in W1 (the cube tips about y).
- **Flip**: the blade touches the cube, then lets go (no contact for more than 20 ms, at least 2 frames at 60 fps) while
  the tilt is more than 2° and less than 44° and still growing (the cube turns faster than 0.4 rad/s: more than 0.4° per
  frame at 60 fps); after that, with no blade contact, the tilt passes 45°. The flip is complete when the −x face (the
  dot) is on top within 10°, the cube touches the launch surface, moves slower than 50 mm/s and turns slower than
  0.3 rad/s. The judges take the tilt at the last contact frame from W1.
- **Slide speed** (state 3): the cube's travel along the chute over the last 50 mm (2.5 ticks) before the blade touches
  it, timed in W1: 0.33 m/s or faster = those 50 mm in at most 9 frames at 60 fps.
- **Slide length** (state 3): from state 2's frame, or from the blade's previous touch, the cube's travel along the
  chute, read from the ticks: at least 120 mm (6 ticks).
- **Still in the pocket**: the cube touches the pocket, its centre within 40 mm of (410, 0) horizontally, the dot on top
  within 10°, moving slower than 40 mm/s (less than 20 mm in the 0.5 s) and turning slower than 0.2 rad/s (less than 6°
  in the 0.5 s).
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 4's completion (or the deadline) holds the
  robot while the cube may still be sliding, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 4 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | a flip to the −x face, complete, the cube touching the launch surface, held for 0.5 s | video |
| 2 | the cube touches the chute with its centre at x > 180 and the −x face on top, parallel to the chute's floor within 20° | video |
| 3 | the blade touches the cube while the cube's centre is at x > 320, the cube touches the chute, the blade's centre is farther down the chute than the cube's centre, after a slide length of at least 120 mm, at a slide speed of 0.33 m/s or more | video |
| 4 | the cube still in the pocket for 0.5 s | video |

In state 3, a blade touch that does not meet all its conditions is not a failure: the slide length counts again from
that touch. The task succeeds at the moment state 4 is complete, if that is before the deadline. What the robot does
after that is not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- after a let-go that counts as a flip's, the blade touches the cube again before the tilt passes 45°;
- ⚑ the cube falls off the launch surface anywhere but onto the chute, falls out of the chute or the pocket, or lands on
  the table;
- ⚑ any robot part (the pusher included) touches anything but the cube: the launch surface, the chute, the pocket, the
  table;
- ⚑ the pusher moves in the fingers (the record check's `grip_held` fails when the gripper opening changes by more than
  2 mm); the blade's centre goes below z = 4 (`tool_floor`);
- a state is missing or out of order, or state 4 is not complete by the deadline (`within_deadline`).

## Others

- The chute's sliding friction decides whether state 3 is reachable at all; repeat the slide check of `files/BUILD.md`
  §5 at the start of every session (humidity and dust change it) and log the result with the trials.
- The black dot is there for the judges; the AI sees it too.
