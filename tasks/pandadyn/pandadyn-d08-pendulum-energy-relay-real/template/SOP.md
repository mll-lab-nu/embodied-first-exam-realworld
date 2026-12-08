# Pendulum energy relay (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other, each with a flat paddle fixed to its gripper. Between them
a short pendulum (a rod with an orange ball) hangs from a stand. The left paddle pushes it so that it swings towards
the right arm; the right paddle catches it while it is still fast and brakes it, then pushes it back towards the left
arm; the left paddle touches it again, and the pendulum must end up hanging still, all within 30 s of the robots' first
motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D08 on two YAM arms, at its start; there the stand's hinge block sits on the axis and there is no angle board) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D08 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 360 mm in front of the left YAM's base frame and 150 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands on the
  table top (±2 mm). Mark the origin, the x axis and the post's foot with tape once, measured from the two bases.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM (`yam-0`) base frame | −360 | −150 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM (`yam-1`) base frame | 600 | 150 | 0 | ±2 mm, facing −x ±0.5° |
| Left blade centre | −40 | −20 | 100 | ±3 mm; upright, faces normal to x, ±1° |
| Right blade centre | 280 | 20 | 100 | ±3 mm; upright, faces normal to x, ±1° |
| Hinge axis (the axle's centre line) | 120 | −12 to 52 | 320 | x, z ±2 mm; along y ±0.5° |
| Ball centre, the pendulum hanging still | 120 | 0 | 100 | ±2 mm |
| Post centre (on its foot plate, top at z = 340) | 120 | 160 | 10 to 340 | ±3 mm, vertical ±0.5° |
| Angle board, front face (x −28.5 to 268.5, z 10 to 430) | | 146 | | ±2 mm; its lines meet at x = 120 ± 1, z = 337.5 ± 2 |

The blade positions follow from the start poses of section 2, which put the paddles where this table says; the
operator checks them, not sets them.

The angle board's lines are drawn as the judges' side camera W1 (section 4) sees them: at that camera's distance the
board, 146 mm behind the pendulum, looks smaller than the pendulum's plane, so the lines meet above the hinge axis, at
z = 337.5, where W1 sees the axis. Lines: 0° (black), 3.2° both ways (blue), 6° both ways (green), 6.9° towards −x
(red), 10.3° towards +x (purple); a 10 mm scale at the ball's height.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream"): the pendulum hangs still.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that each paddle sits on its gripper as mounted (`files/BUILD.md`):
   no play when you wiggle the blade gently, blade upright, both grippers fully open.
2. Check that the stand's foot is still clamped on its marks, the post upright, the angle board in place and
   undamaged, and that the axle turns freely.
3. Stop the pendulum with your hand and let go. Wait until it hangs still: in W1 (or by eye from the front) the rod on
   the board's 0° line within the width of the line, the ball not moving, for at least 5 s.
4. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two 6-joint arms with parallel grippers that meet the requirements below. Reference: two I2RT YAM arms with their
linear two-finger grippers, as in the simulation.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers and paddles | each gripper carries one paddle, fixed to its housing by a bracket (`files/BUILD.md`) so that the blade centre sits at (120, 0, 40) mm in the TCP frame (±2 mm, ±1°) with no play; the gripper stays fully open around the paddle's adapter, and the driver ignores its action value | {{ robot.gripper }} |
| Payload | each wrist carries its paddle ({{ paddle.mass_g }} g with the bracket) at the speeds below | |
| Reach | each blade reaches, gripper pointing down and blade upright, from its start to past the pendulum: blade centre x −40 to 200 (left) and 40 to 300 (right), y −40 to 40, z 60 to 160 | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper, left arm (`yam-0`) first; the two gripper values are ignored. The driver smooths the targets for each arm's own controller, so that a sudden change cannot trip a protective stop | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −250 to 80, right x 160 to 500, both y −60 to 60 and z 90 to 220 mm (the driver's `workspace`: a target outside it is not run), so that the blades stay above the table and clear of the stand and the angle board; the driver stops both arms (a fault) if the two TCPs come closer than 300 mm, so that the blades cannot meet; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if a paddle turns or slips on its gripper, a blade heads for the stand or the angle
board, the arms move towards each other or anything outside the scene, or a part breaks; then press "Fail" (the AI's
motion caused it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see
"Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the paddles and the pendulum |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the paddles and the pendulum |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Paddles | 2 | blade 12 × 140 × 50 mm, matte blue; adapter of 12 mm square bars, grey (a bar between the fingertips from 32 mm behind to 62 mm ahead of the TCP, a post and a bridge to the blade's back face) and a riser up to the bracket; {{ paddle.mass_g }} ± 20 g each with its bracket | PETG print of `files/stl/paddle.stl`; a bracket that clamps the riser to the gripper's housing, made to fit the lab's gripper (`files/BUILD.md`) |
| Pendulum | 1 | rod 18 mm square, matte grey, with a hub Ø 30 × 18 mm glued on the axle; ball Ø {{ pendulum.ball_diameter_mm }} mm, matte orange, its centre 220 ± 1 mm below the axle's centre line; rod, hub and ball together {{ pendulum.mass_g }} ± 5 g | prints of `files/stl/pendulum_rod.stl` and `files/stl/pendulum_ball.stl`, glued |
| Stand | 1 | post 330 mm and arm 156 mm of 20 × 20 mm aluminium extrusion (2020); foot plate 120 × 120 × 10 mm; bearing block with two 608 ball bearings; axle Ø 8 × 64 mm steel, with a shaft collar; matte grey or black; fixed to the table | bought extrusion, plate, bearings, axle and collar; print of `files/stl/bearing_block.stl` |
| Angle board | 1 + 1 spare | A3 print on a 5 mm foam board, matte | print `files/print/angle_board_A3_1to1.pdf` at 100 % (its scale bar must measure 100 ± 0.5 mm) |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), the arm bases fixed on it; matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 side | (120, −1000, 200) ±10, level, looking along +y | the swing in front of the angle board (the board's lines are drawn for this position), the blades edge-on, every touch of the pendulum |
| W2 top | 1200 above (120, 0), looking straight down | both blades, the ball, the stand and the angle board's edge: which blade touches the pendulum, blades near the stand |

They also run the record check on the trial folder; it reads the robots' own record (`proprio.csv`), computes each
blade's centre and corners from its TCP, and gives the paddles' speeds at the moments the judges name:

```
python3 files/tools/d08_record_check.py <trial folder> --until-s <seconds> --left-push <seconds> --right-push <seconds>
```

The times are in seconds after the robots' first motion: `--until-s` when the judges saw state 5 complete,
`--left-push` the left paddle's touch of state 1, `--right-push` the right paddle's touch of state 3. A first run
without them prints the first motion and the **deadline** (first motion + 30 s) as frame numbers of each recording;
`--frame-of <seconds>` gives the frames of any other moment. The check judges nothing after `judged_until`. Its
`table_clearance` and `stand_clearance` are hints: when one fails, look closely at the video for a touch; they are not
failures by themselves.

**Definitions**
- **Angle**: the rod's angle from hanging straight down, read in W1 against the angle board's lines (the rod's centre
  line on or beyond a line counts as reaching it).
- **Touch**: a blade and the rod or ball meet, seen in W1 (or W2): no gap between them, or the pendulum's motion
  changes at that frame.
- **Pushing**: at the touch, the paddle's blade centre moves faster than 30 mm/s over the 50 ms before it
  (`left_push_speed`, `right_push_speed`).
- **Ball speed**: from the ball's centre in W1 against the board's 10 mm scale: 22 mm in the 0.1 s (3 frames) before a
  touch is at least 0.22 m/s, the pendulum's 1 rad/s; below 0.1 m/s is less than 3.3 mm per frame.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the pendulum keeps swinging, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the left paddle, pushing, touches the pendulum; after that the rod swings beyond the 10.3° line towards +x | video + record check |
| 2 | the right paddle starts touching the pendulum while it still swings fast (its ball travelled at least 22 mm in the 3 frames before), the left paddle not touching it; within 0.5 s (15 frames) of that first touch, with the right paddle touching and the left one not, the ball slows below 0.1 m/s (less than 3.3 mm between frames) with the rod within the 6° lines. If the 15 frames pass or the left paddle touches it first, only a new first touch of the right paddle counts | video |
| 3 | the right paddle, pushing, touches the pendulum; after that, the right paddle no longer touching it, the rod passes the 6.9° line towards −x and still moves outwards in the next frame | video + record check |
| 4 | the left paddle touches the pendulum | video |
| 5 | the rod within the 3.2° lines, its ball moving less than 3 mm in any 3 frames, the right paddle not touching the pendulum (the left one may), for 1 s (30 frames) | video |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ a paddle touches anything but the pendulum's rod and ball (the stand, the axle, the bearing block, the angle
  board, the table, the other paddle); any other robot part touches anything; the arms touch each other;
- ⚑ the pendulum comes off its axle, or the stand moves;
- a state is missing or out of order, or state 5 is not complete by the deadline (the record check's
  `within_deadline`, with `--until-s`).

## Others

- The pendulum swings on ball bearings, the simulation's hinge has no friction: check once a day that, released from
  the 10.3° line, it still swings beyond the 3.2° line on both sides after 10 s (`files/BUILD.md`). If it does not,
  clean or replace the bearings before the next trial.
- A trial voided by a pause, a fault or a scene set up wrong is run again with a new trial id.
