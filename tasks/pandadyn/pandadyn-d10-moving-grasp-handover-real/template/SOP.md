# Moving grasp handover (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

**The task in one paragraph.** Two YAM arms face each other. An orange bar lies on a stopped belt conveyor in front of
the left arm; a blue box (the slot) stands on a linear stage in front of the right arm. A robot presses a start button,
which sets the belt running and the slot sliding back and forth. The left gripper must grasp the bar while it rides
the belt, lift it and carry it, moving, through a point in the air; the right gripper takes it over while it keeps
moving; finally the right gripper lays it into the moving slot and lets go. All within 30 s of the robots' first
motion.

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (Panda Dynamic Scenes D10 on two YAM arms, at its start; there the belt, the bar and the slot already move) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The D10 scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame** (the simulation's own)
- Origin: on the table top, 340 mm in front of the left YAM's base frame and 60 mm to its left.
- x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top.
- Each YAM's base frame (the origin of its kinematic model, at the centre of the base's mounting face) stands at the
  height of the table top (±2 mm).
- Print `files/print/layout_sheet_A1_1to1.pdf` (A1, 100 % scale; its scale bar must measure 200 ± 1 mm), cut out the
  notch marked for the right arm's base, and tape it flat with its origin cross at the origin and its x arrow along +x.
  It carries the footprints of the conveyor, the stage and the button box, the bar's start marks, the slot's start
  mark and the presentation circle.

**Positions** (mm, at the start)

| Object | x | y | z | Tolerance |
|---|---|---|---|---|
| Left YAM (`yam-0`) base frame | −340 | −60 | 0 | ±2 mm, facing +x ±0.5° |
| Right YAM (`yam-1`) base frame | 480 | −40 | 0 | ±2 mm, facing −x ±0.5° |
| Left TCP (between the fingertips), pointing down, tilted 30° towards +x | −140 | −60 | 150 | ±3 mm |
| Right TCP, pointing down, tilted 30° towards −x | 280 | −40 | 200 | ±3 mm |
| Conveyor: belt centre line (along y) and belt top | −80 | from −220 or further back to the belt's end at 45 | 64 | x ±2 mm, end ±3 mm, top ±2 mm and level ±0.5°; belt running towards +y |
| Bar: centre (long sides along x) | −80 | −131 | 82 | ±3 mm, long sides along x ±2° |
| Slot: centre of its inner floor's top surface | 240 | −19 | 90 | ±3 mm; long sides along x ±1°; stage axis along y ±0.5° |
| Start button: top of the dome | 440 | −290 | 90 | ±3 mm |

The TCP positions follow from the start poses of section 2; the operator checks them, not sets them.

**Moving parts.** Both start at the same moment, when a robot presses the start button (`files/BUILD.md`, the
controller):
- the belt runs towards +y at {{ conveyor.speed_mm_s }} mm/s (±5 %), reached within 0.2 s;
- the slot's centre follows y = −19 + 200 · sin(0.175 · t) mm, t in seconds since the press (±5 mm): towards +y at
  35 mm/s at first, turning back at y = 181 after 9.0 s, through −19 again after 18.0 s, turning back at y = −219
  after 26.9 s. It keeps moving that way until the operator presses the controller's RESET.

Presentation point in the air (nothing marks it; listed so the operator knows where the bar will go), for the bar's
centre: (70, −50, 140). The sheet's 140 mm circle lies under it.

**Initial conditions (IC)**: one, the same for every trial (the simulation's frozen instance, seed 0, with the
differences listed in tasks/pandadyn/README.md, "Changes from upstream").

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people, screens or other orange
or blue objects in any camera's view.

**Setting the scene before every trial** (also after a `/reset`: the robots first drive back to their start poses)
1. Check that both robots are at their start poses (left: {{ robot.home_pose_left }}; right:
   {{ robot.home_pose_right }}) and stopped. After a `/reset` wait until both have stopped before you reach in.
2. Press RESET on the controller: the belt stops, the stage homes and drives the slot to its start mark (y = −19), and
   the ARMED lamp lights (about 20 s). Do not reach over the stage while it moves.
3. Fetch the bar wherever it is (slot, belt, table, floor); check it for cracks and that its lines are readable (use
   the spare if not).
4. Lay the bar on the belt, long sides along x: its two ends over the two end marks on the sheet (x −190 and 30), its
   two long faces at the two marks on the conveyor frame (y −148 and −114). It must lie flat and still.
5. Check that the conveyor, the stage and the button box sit on their marks, that the button is up, the ARMED lamp is
   on and nothing lies on the belt or in the slot.
6. Step back out of every camera's view; check that no tool, hand or spare part is in view. Press "Reset done".

## 2. Robot

Any two 6-joint arms with parallel grippers that meet the requirements below. Reference: two I2RT YAM arms with their
linear parallel grippers, as in the simulation.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, bases as in section 1, facing each other | {{ robot.model }} |
| Grippers | parallel jaws, at least 94 mm stroke, fingers closing along y at the start; can hold the 34 mm wide bar firmly enough to carry it at 0.1 m/s | {{ robot.gripper }} |
| Reach | the left TCP reaches the bar on the belt and the presentation point, the right TCP the start button, the presentation point and the slot over its whole travel (y −220 to 180), gripper pointing down tilted up to 30° | |
| Control | joint position targets at 100 Hz (control period 10 ms, as in the simulation); the action is 14 values, each arm's 6 joints and its gripper opening in m, left arm (`yam-0`) first. The driver smooths the targets for the arms' own controllers | |
| State | the driver reports the group `tcp_pose` (14 values: left then right TCP, between the fingertips, 130 mm beyond the flange, each x, y, z, qw, qx, qy, qz in the frame of section 1) and the measured gripper openings in `joint_pos`; the robot service refuses to start without `tcp_pose` | |
| Start pose | the same before every trial | left: {{ robot.home_pose_left }}; right: {{ robot.home_pose_right }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most half the maker's: 2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6, the gripper 0.1 m/s; each TCP kept inside its box, left x −300 to 120 and y −300 to 150, right x 0 to 520 and y −360 to 300, both z 80 to 350 mm (the driver's `workspace`: a target outside it is not run); the driver stops both arms (a fault) if the two TCPs come closer than 80 mm; one e-stop for both arms within the operator's reach | |

**During the trial** the operator stands outside both robots' reach, next to the e-stop, and does not reach into the
scene or touch the controller. Press the e-stop at once if an arm moves towards the other arm, the stage or anything
outside the scene, or a part breaks; then press "Fail" (the AI's motion caused it) or "Void" (it did not). If the belt
or the stage does not start at the press, stops on its own, or moves another way than section 1 says, press "Void".
Do not press "Pause" while an attempt is running, except for safety (see "Pauses" in section 4).

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, {{ cameras.model }}, fixed; calibrated in the
frame of section 1)

| Name | Position (mm) | Aimed at (mm) |
|---|---|---|
| `overview` | (1250, −1500, 1100) ±20 | (20, 0, 180) ±20: both arms, the conveyor, the slot and the button |
| `closeup` | (600, −600, 650) ±20 | (100, 0, 130) ±20: the conveyor's end, the handover and the slot |

## 3. Objects

Build them per `files/BUILD.md`; the 3D-print files are in `files/stl/`.

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Bar | 1 (+1 spare) | matte orange, 220 × 34 × 36 mm, {{ bar.mass_g }} ± 3 g; a black line, 2 mm wide, along the middle of each 220 × 36 face; black ticks every 20 mm across the top and both long faces, the centre tick longer | {{ bar.source }} |
| Belt conveyor | 1 | belt {{ conveyor.belt_width_mm }} mm wide, top 64 ± 2 mm above the table, flat top from y = −220 or further back to its end at y = 45; nothing above the belt top within 60 mm of its edges (the bar overhangs them); runs towards +y at {{ conveyor.speed_mm_s }} mm/s, switched by the controller | a low DIY conveyor (`files/BUILD.md`), or a bought mini belt conveyor that meets these numbers |
| Slot | 1 | matte blue open box, inside 250 × 130 mm, 60 mm deep, walls and floor 5 mm; inner floor's top at z = 90 | print of `files/stl/slot_box.stl` on a riser fitted to the stage's carriage |
| Linear stage | 1 | carriage travel at least 420 mm along y (slot centre y −230 to 190), at least 40 mm/s, positioned to ±1 mm; stepper-driven, with a home switch | a bought belt-driven linear module, NEMA 17, 500 mm stroke (`files/BUILD.md`) |
| Start button and controller | 1 | dome push button, {{ button.diameter_mm }} mm, switching at {{ button.travel_mm }} mm and about {{ button.force_n }} N, in a black box (button top 90 mm above the table); a microcontroller that starts the belt and the stage at the press | parts list and sketch: `files/BUILD.md`, `files/firmware/d10_devices.ino` |
| Table | 1 | flat and rigid, at least 1240 × 960 mm, covering x −540 to 700 and y −480 to 480 (as in the simulation), its top level with both arms' base frames (±2 mm); matte light grey or white | lab's own |
| Layout sheet | 1 + 1 spare | A1 matte paper; the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheet_A1_1to1.pdf` |

## 4. Success

The judges watch two recordings made by cameras that are never shown to the AI (≥ 1920 × 1080, recorded at 30 fps),
plus the AI's own two cameras:

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 top | 1500 above (70, −50), looking straight down | the bar on the belt, the presentation circle, the handover, the slot's travel and the button |
| W2 side | (100, −1100, 125), level, looking along +y | the fingers on the bar, the bar's height (the picture's middle row is z = 125 at every depth), the bar in the slot |

They also run the record check on the trial folder; it reads the robot's own record (`proprio.csv`):

```
python3 files/tools/d10_record_check.py <trial folder> --grip-s G --grip-offset-mm D [--overlap-s A B]
    [--release-s R] [--press-s P] [--drop-s Q] [--until-s S]
```

All times are seconds after the robots' first motion, read by the judges from the video: G when the left fingers
close on the bar; D where they hold it (the bar's centre tick is D mm towards +x from the middle between the fingers,
negative towards −x, read on the ticks to ±10 mm); A and B the start and end of the judged both-hands hold; R the
left fingers' last contact with the bar; P the press of the start button; Q the right fingers' last contact with the
bar; S when state 5 is complete. The check computes the bar's centre while the left gripper holds it (the bar is taken
as fixed in the left gripper from G on) and the bar's speed from the TCP that holds it; it prints the robots' first
motion, the **deadline** (first motion + 30 s, also as a frame number in each recording) and each of its checks.
Near a limit its numbers are a help, not the verdict: the judges decide from W1 and W2.

**Definitions**
- **Holds**: both fingers of that gripper touch the bar.
- **Bar's centre**: the middle of the bar, where its centre tick meets the black line.
- If the AI used `/reset`, only the last attempt (after the last "Reset done") is judged; the record check does the
  same.
- **Slot speed**: the slot moves slower than 20 mm/s only within 3.5 s of a turn (9.0 s and 26.9 s after the press);
  the judges find the turns on W1, or the check computes the slot's speed from P.
- **Pauses**: a pause between the judged attempt's first motion and state 5's completion (or the deadline) holds the
  robots while the belt and the slot keep moving, so it changes the task: mark such a trial "Void" (the record check's
  `no_pause` fails).

They look for the 5 states below, in order; each must occur after the one before it.

| State | Condition | Judged from |
|---|---|---|
| 1 | the left gripper closes on the bar while the bar rides the running belt (moving with it); then, still held by the left gripper, the bar's centre rises above z = 125 (`lift`) | video + record check |
| 2 | held by the left gripper, the bar's centre passes within 70 mm of the presentation point (70, −50, 140) while the bar moves faster than 15 mm/s (`presentation`) | record check + video (W1: over the circle) |
| 3 | both grippers hold the bar while it moves faster than 40 mm/s, for 0.3 s (`overlap`) | video + record check |
| 4 | the left fingers let go of the bar while it moves faster than 40 mm/s; then for 0.3 s the right gripper alone holds it, the left gripper open wider than 65 mm, the bar moving faster than 40 mm/s (`release`) | video + record check |
| 5 | the right fingers let go of the bar while the slot moves faster than 20 mm/s; then the bar lies in the slot, inside its walls and touching it, held by neither gripper, moves less than 10 mm relative to the slot, and the slot moves faster than 20 mm/s, all for 0.7 s (`slot_speed`) | video (W1, W2) + record check |

The task succeeds at the moment state 5 is complete, if that is before the deadline. What the robots do after that is
not judged.

**Failure** (press "Fail" at once for the ones marked ⚑)
- ⚑ after state 1 and until state 4 is complete, the bar's centre goes below z = 80 mm: it falls, or comes back down
  onto the belt (`bar_floor` while the left gripper holds it; W2 after that);
- ⚑ the arms touch each other; any robot part other than the fingers touches anything; the fingers touch anything but
  the bar and the start button (the belt, the conveyor, the slot, the stage, the table);
- the driver's proximity stop or a protective stop caused by the AI's motion;
- a state is missing or out of order, or state 5 is not complete by the deadline (`within_deadline`).

A drop in an earlier attempt that the AI reset is not a failure. Final photo: none needed.
