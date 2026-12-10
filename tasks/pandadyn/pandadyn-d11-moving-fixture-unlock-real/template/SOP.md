# Moving fixture unlock (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other. A small printed fixture stands on a post: a channel with
a ball in it, closed at its end by an orange gate, and beside it a square socket. The gate is part of a spring latch
whose button lies at the bottom of the socket. The left arm grips the fixture by its handle and lifts it; while it is
still moving, the right arm pushes its square peg into the socket, presses the latch button down until the gate is
open, and pulls the peg out; the left arm holds the outlet over the top of a short chute, and the ball rolls out, down
the chute and into a basin, all within 30 s of the robots' first motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D11 on two YAM arms, at its start) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D11 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 400 mm in front of the left YAM's base frame and 20 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands at the
  height given below (±2 mm): the left one on the table top, the right one on a rigid riser 150 mm tall.
- Mark the origin, the two base outlines and the outlines of the stand, the chute legs and the basin on the table
  (masking tape and a fine marker, from a steel rule and a square); the layout drawing gives every distance.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM (`yam-0`) base frame | −400 | −20 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM (`yam-1`) base frame, on its riser | 360 | 300 | 150 | ±2 mm, facing −x ±0.5° |
| Fixture stand: centre of its top | −60 | −50 | 110 | ±2 mm; sides along x and y; its top slopes 1° down towards +x |
| Fixture: origin (centre of the channel floor's top surface) | −60 | −50 | 120 | ±2 mm; channel along +x ±1°, floor sloping 1° down towards the gate |
| Ball centre: on the channel floor, against the gate | {{ -40 - ball.diameter_mm / 2 }} | −50 | {{ 120 + ball.diameter_mm / 2 }} | ±2 mm |
| Peg tip | 80 | 130 | 230 | ±3 mm; peg vertical ±1° |
| Chute: top of its floor at the upper end / lower end | 65 / 225 | 50 | 62 / 45 | ±2 mm; centre line along x ±1° |
| Basin: centre of its inner floor's top surface | 270 | 50 | 5 | ±3 mm; sides along x and y |

The left TCP at the start is at (−172, −50, 185), 26 mm above the top of the fixture's handle, fingers open 32 mm; the
peg's position follows from the right arm's start pose. The operator checks them, not sets them.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other blue or
orange objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped, and that the peg sits on its gripper as mounted (`files/BUILD.md`): tip
   at (80, 130, 230), vertical. After a `/reset` the fixture may lie anywhere and the ball may have rolled away: wait
   until both robots have stopped before you reach in.
2. Check that the stand, the chute (on its legs) and the basin sit on their marks.
3. Check the fixture: the latch springs back up by itself when pressed down and let go (the gate's top 20 mm above the
   floor), nothing is cracked, the springs are hooked in.
4. Put the fixture on the stand: its floor on the stand's top, the handle towards the left arm, the gate's outer face
   in line with the stand's +x face (±2 mm; the gate's guide fingers pass beside the stand), the fixture centred on
   the stand in y (the walls overhang the stand by 16 mm on each side).
5. Put the ball on the channel floor; it rolls against the gate and stays there. Check that the basin is empty.
6. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two 6-joint arms that meet the requirements below. Reference: two I2RT YAM arms with their linear grippers, as in
the simulation. One arm is not enough: one hand holds and moves the fixture while the other works the latch with the
peg.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1, facing each other; the right one on a rigid riser (its base 150 mm above the table top) | {{ robot.model }} |
| Grippers | the left one: parallel jaws, about 94 mm stroke, its opening part of the action; it must hold the fixture (with the ball, about {{ fixture.mass_g + ball.mass_g }} g, its centre of mass about 110 mm ahead of the handle) by the 16 mm handle without the fixture tilting in the fingers (`files/BUILD.md`, acceptance checks). The right one carries the peg, fixed to the gripper's housing by its clamp bracket (`files/BUILD.md`), the adapter between the open fingers; that gripper stays fully open, and the driver ignores its action value | {{ robot.gripper }} |
| Reach | the left TCP from the handle on the stand to over the chute's upper end, pointing down, its wrist turned a quarter turn; the peg vertical over the socket, its tip 110–250 mm above the table | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper opening, left arm (`yam-0`) first. The driver smooths the targets for the motors' own controllers, so that a sudden change cannot trip a fault | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1) and the measured gripper openings in `joint_pos`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; each TCP kept inside its box, left x −220 to 20, y −100 to 120, z 120 to 220 mm, right x 0 to 160, y 50 to 300, z 200 to 360 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 150 mm; on `/reset` the left gripper opens to 32 mm as the move home begins; the motors' current limits on; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene. Press the e-stop at once if the fixture or the ball is flung towards a person, the arms move towards each other
or anything outside the scene, the peg turns on its gripper, or a part breaks; then press "Fail" (the AI's motion
caused it) or "Void" (it did not). Do not press "Pause" while an attempt is running, except for safety (see "Pauses"
in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the fixture, the chute and the basin |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the fixture, the socket, the chute and the basin |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Fixture | 1 | grey body: channel 56 mm wide between walls 12 mm thick and 45 mm high, floor from x −70 to 20 (fixture frame), handle 16 × 34 × 39 mm on a stem behind it (with its rubber pads), square socket 28 × 28 mm on the +y side, its axis at (20, 65) and its mouth 90 mm above the floor; orange latch (gate 20 mm tall across the channel's end, button 22 × 22 mm under the socket, 33 mm below the mouth) sliding down in guides, held up by two small extension springs; {{ fixture.mass_g }} ± 5 g with latch, springs, screws and pads, balancing at x = −3 ± 5 mm (fixture frame), as in the simulation; the latch held 17 mm down needs {{ latch.force_n }} ± 0.3 N | PETG prints of `files/stl/fixture_body.stl` and `files/stl/fixture_latch.stl`, springs, M2 screws, rubber pads |
| Ball | 1 (+1 spare) | matte blue, {{ ball.diameter_mm }} mm, {{ ball.mass_g }} ± 2 g, not bouncy | {{ ball.source }} |
| Fixture stand | 1 | grey post 60 (x) × 48 (y) mm, top 110 mm above the table, sloping 1° down towards +x, on a 120 × 90 mm foot | PETG/PLA print of `files/stl/fixture_stand.stl`, taped to the table |
| Chute | 1 | open channel, inside 66 mm wide, walls 22 mm high, floor 161 mm long, on two legs (56 and 45 mm) | prints of `files/stl/chute.stl` and `files/stl/chute_legs.stl` |
| Basin | 1 | open box, inside 130 × 120 mm, walls 28 mm above a 5 mm floor, a 2 mm felt liner on its floor | print of `files/stl/basin.stl`, self-adhesive felt |
| Peg (right tool) | 1 | square rod 16 × 16 × 70 mm with its adapter bar, post and bridge; with its clamp bracket | PETG print of `files/stl/peg.stl`; bracket per `files/BUILD.md` |
| Riser | 1 | rigid block or frame for the right YAM, 150 mm tall, clamped or bolted to the table | lab's own (aluminium extrusion frame with a top plate, or a steel block) |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation); matte light grey or white | lab's own |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080), plus the AI's own two
cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1200 above (80, 20), looking straight down, 30 fps | the fixture's heading and the outlet over the chute (the chute's centre line is drawn on its floor), the ball in the chute and the basin |
| W2 side | (−20, 700, 130), level, looking along −y, 60 fps | the peg in the socket, the latch's white index line against the black mark (pressed 17 mm), the gate, the ball leaving the outlet and landing in the chute, the fixture's height |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`), computes the peg's
tip from the right TCP and, from the moment the left gripper closes on the handle, the fixture's pose from the left
TCP (assuming the handle does not slip in the fingers; if the video shows it slipping, judge from the video):

```
python3 files/tools/d11_record_check.py <trial folder> --exit-s <s> --until-s <s>
```

`--exit-s` is the moment, in seconds after the robots' first motion, at which the ball's centre passed the outlet (W2,
frame by frame); `--until-s` the moment state 5 was complete. `--grip-s` overrides the grip moment, if the automatic
one (the left gripper's opening down to 22 mm) is wrong. It prints the robots' first motion, the **deadline** (first
motion + 30 s, also as a frame number in each recording), the end of the judged part (`judged_until`), and whether each
of its checks holds. It judges nothing after `judged_until`.

**Definitions**
- **Gripped**: both left fingers touch the fixture's body (its handle, normally); a finger on the latch is a failure.
- **Depth**: how far the peg's tip is below the socket's mouth (the record check's `insert`, `latch_depth`,
  `withdraw`).
- **Gate open**: the latch pressed down more than 17 mm: in W2 the white index line on the latch's stem is at or below
  the black mark on the socket web.
- **Lined up** (`outlet`, at `--exit-s`): the outlet point (on the channel's centre line, at floor level, just beyond
  the gate) lies over the chute's floor between its upper end and 60 mm down it, within 8 mm of its centre line, at most
  70 mm above it, and the channel points down the chute within 15°, seen from above.
- **At rest in the basin**: the ball lies inside the basin, touching it, and does not move.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the ball may be rolling, so it changes the task: mark such a trial "Void" (the record check's `no_pause`
  fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the fixture gripped and off its stand, its origin more than 18 mm from its start, and moving (`lift`) | video + record check |
| 2 | the fixture gripped and moving faster than 3 mm/s, the peg's tip within 5 mm of the socket's axis at a depth of 10 to 35 mm, for 0.3 s (`insert`) | record check + video |
| 3 | the peg touches the latch button and has pressed it down more than 17 mm: the gate is open (`latch_depth`: a depth of 50 mm or more) | video + record check |
| 4 | the peg's tip more than 15 mm above the socket's mouth, the peg not touching the latch, the fixture still gripped (`withdraw`) | record check + video |
| 5 | the ball has left the fixture through the outlet while lined up (`outlet`); after state 4 it touches the chute; then it lies in the basin, at rest, for 1 s | video + record check |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- the ball leaves the fixture other than through the outlet while lined up (over a wall, over the top, or with the
  outlet not lined up: `outlet`);
- ⚑ the fixture is dropped, or its origin goes below z = 40 mm (`fixture_floor`);
- a left finger touches the latch; the peg touches anything but the fixture, the latch and the ball; ⚑ any other robot
  part touches anything (the stand, the chute, the basin and the table included); ⚑ the arms touch each other;
- a state is missing or out of order, or state 5 is not complete by the deadline (`order`, `within_deadline`: the
  withdrawal later than 1.7 s before the deadline leaves no time for the ball to roll down and rest 1 s).
