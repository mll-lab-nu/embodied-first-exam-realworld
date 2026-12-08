# S02: building the task's objects

All sizes in mm. World frame: origin on the table top, x forward (away from the robot), y to the robot's left, z up;
z = 0 is the table top. The layout is in `images/layout_top_view.png` (to scale).

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `plate_tool.stl` | 1 (+1 spare) | white plate, the adapter may be any dark colour | 246 × 220 × 60 | tool frame: origin = centre of the plate's top surface, +x away from the adapter, z up. The grip block's centre (= the YAM's TCP) is at (−120, 0, 40) |
| `ball_36mm.stl` | 1 (+1 spare) | orange | Ø 36 | centre at the origin |
| `basin.stl` | 1 | blue | 160 × 160 × 65 | origin = centre of its bottom face |
| `sled.stl` | 1 | any | 120 × 120 × 22 | origin = centre of its bottom face (on the carriage) |
| `dropper_tube.stl` | 1 | grey | 69 × 77 × 60 | origin = centre of the tube's lower end |

What the parts make:

- **Plate tool**: a flat plate 220 × 220 × 8 with no rim; a web 14 (x) × 30 (y) rising from the middle of its −x edge
  into a grip block 32 (x) × 20 (y) × 32 (z), whose centre is 120 behind and 40 above the plate's top centre. The two
  20-apart faces of the block carry 1.5-deep pockets, 28.5 wide, open towards the top and closed 2.7 above the block's
  lower face: the YAM's fingertips (27.4 wide) sit in them, and the lip under their ends keeps the block from sliding
  out. Closed in the pockets, the fingers are 17 apart.
- **Basin**: open box, inside 150 × 150, walls 5, floor 3; walls 62 above the floor's top. With the 2 mm foam on the
  floor and the part on the 40 mm sled, the foam's top is at z = 45 and the rim at z = 105.
- **Sled**: a block screwed onto an MGN12H carriage (4 × M3 on a 20 × 20 square, counterbored from the top), a slot
  underneath for the GT2 belt, clamped by two M3 screws.
- **Dropper tube**: inside Ø 40, outside Ø 50, 60 tall; a block on +x with an M5 hole for the end of the 2020 arm, and
  a pocket on +y for an MG90S servo standing upright, its shaft down at the tube's lower end. A flap (3 mm plywood or a
  3-mm print, 60 × 50) screwed to the servo horn swings under the tube's mouth: closed, it carries the ball; opened
  (90° turn), the mouth is clear.

### Bought

| Item | Qty | Use |
|---|---|---|
| 1 mm self-adhesive EVA foam sheet, white (craft foam), A4 | 1 | plate top; the 70 mm circle and a 6 mm centre cross drawn with a fine black marker |
| 2 mm EVA foam sheet | 1 | basin floor (150 × 150) |
| MGN12 linear rail, 600 mm, with one MGN12H carriage | 1 | basin rail |
| Aluminium flat bar 600 × 40 × 5, and 4 table clamps or double-sided tape | 1 | rail base, on the table at x = 170 |
| NEMA 17 stepper (≥ 0.4 N m), GT2 20-tooth pulley, GT2 idler, 1.3 m GT2 6 mm belt, motor and idler brackets | 1 set | basin drive, motor at the −y end beyond y = −560 |
| Microswitch (normally open), on a bracket at the rail's −y end | 1 | home switch |
| Arduino Uno or Nano, TMC2209 (or A4988) driver board, 12 V 2 A supply, 5 V 2 A supply for the servo | 1 set | scene controller |
| MG90S servo | 1 | dropper latch |
| IR break-beam pair, 5 mm (e.g. Adafruit 2168, range up to 500 mm) | 1 | the beam |
| 2020 aluminium extrusion: 2 × 300 mm (beam posts), 1 × 408 mm (dropper post), 1 × 270 mm (dropper arm), corner brackets, weighted or clamped feet | 1 set | posts and arm |
| Push button, LED with 330 Ω resistor, small box | 1 | ARM button, status |
| Riser: rigid block 200 × 200 (at least), top 160 ± 1 above the table, with the YAM's base bolted to it and the riser clamped to the table | 1 | robot base |

Tools: kitchen scale (1 g), steel rule, calipers, spirit level or digital angle gauge (1°), stopwatch (or a phone
video at 60 fps).

## 2. Printing

Layer height 0.2 mm (ball 0.15 mm), 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn (its bottom face on
the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Plate tool | 3 | 4 / 4 | 20 % gyroid | none | needs a bed of at least 250 × 225 (the part is 246 × 220); about 190 g, with the foam about 200 g |
| Ball | 4 | — | about 80 % (tune to 25 ± 2 g) | tree supports under the lower half | sand off the support marks |
| Basin | 3 | 4 / 4 | 15 % | none | |
| Sled | 4 | 5 / 5 | 40 % | none | |
| Dropper tube | 3 | 4 / 4 | 30 % | none | |

## 3. The basin rail and its drive

1. Mark the line x = 170 on the table from y = −560 to y = +40. Screw the MGN12 rail onto the flat bar and clamp or tape
   the bar to the table along the line (rail centre on x = 170 ± 2, square to x within 0.5°).
2. Screw the sled onto the carriage; the sled's top must be 40 ± 1 above the table (bar 5 + rail and carriage 13 +
   sled 22). Stick the basin onto the sled with double-sided tape, centred, walls along the axes; stick the 2 mm foam on
   its floor.
3. Mount the motor at the −y end (beyond y = −560) and the idler at the +y end, run the belt under the sled through its
   slot and clamp it with the two M3 screws. The belt must be taut: pushed by hand, the sled must not move.
4. Mount the home switch at the −y end so that the sled closes it when its centre is at y = −450 (250 mm from the
   stage's centre at y = −200: the program's `HOME_TO_CENTRE_MM`). Measure it once: after homing and ARM, the basin's
   centre must be at y = −229 ± 2.

## 4. The scene controller

Wire it as the header of `tools/scene_controller.ino` says (beam receiver on pin 2, ARM button on pin 6, LED on 13,
servo on 9, stepper STEP/DIR/EN on 3/4/8, home switch on 5) and upload it with the Arduino IDE, with these constants:

| Constant | Value | Why |
|---|---|---|
| `USE_RELEASE`, `USE_STAGE` | true, true | the dropper and the basin |
| `RELEASE_DELAY_MS` | 1000 | the site table's `controller.release_delay_s` × 1000 |
| `RELEASE_HOLD_MS` | 400 | |
| `LATCH_DEG`, `RELEASE_DEG` | set in the dry run so that the flap closes the tube's mouth and fully clears it | |
| `AMPLITUDE_MM` | 200 | the simulation's stroke |
| `PERIOD_S` | 31.416 | 2π × 200 mm / 40 mm/s: peak speed 40 mm/s, as the simulation's basin |
| `START_MM` | −29.2 | the basin's centre at y = −229.2, 29.2 mm on the −y side of the stage's centre (y = −200) |
| `RUN_S` | 60 | |
| `STEPS_PER_MM` | 80 | GT2, 20 teeth, 1/16 microstep; change it for another pulley or microstep |
| `HOME_TO_CENTRE_MM` | 250 | section 3, step 4 |

Set the stepper's DIR so that a positive position is +y (swap one coil pair if it is not).

Mount the beam: the two 300 mm posts stand at (310, −250) and (310, 250), the emitter on one and the receiver on the
other, both at z = 255 ± 3, aimed at each other; the receiver's LED shows the beam. Mount the dropper: the post at
(400, −8), the arm along −x on top of it (its top at z = 408), the tube on the arm's end with its axis over
(135, −8) and its lower end at z = 328 ± 1; the flap, closed, lies just under the mouth (its top at z = 328).

## 5. Mounting the plate tool on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the plate level under the hand with the grip block between the fingertips, the pockets facing the fingers, the
   plate's free edge towards +x.
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the plate is level within ±1° along x and y; its top centre is at (152, −15, 245) ± 3; the gripper opening
   reads 17 ± 1 mm. Push the plate's +x edge up, down and sideways with about 10 N (a 1 kg weight's pull): it must not
   move in the fingers. If a check fails, open the gripper, seat the block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Plate tool mass, with the foam | 200 ± 15 g | kitchen scale |
| Ball | Ø 36 ± 0.5, 25 ± 2 g, round | calipers in three directions; scale |
| Ball bounce | dropped from the latch onto the level plate at its start, it rebounds less than 10 mm and comes to rest on the plate | phone video, side view |
| Ball drop | 10 drops: the ball lands within 15 mm of the same point on the plate (a mark on the foam) | look |
| Release timing | 10 triggers: the ball leaves the latch 1.00 ± 0.03 s after the beam is broken | phone video at 60 fps: the beam receiver's LED and the flap in view |
| Basin start | after ARM, the basin's centre at (170, −229) ± 2, the rim 105 ± 1 above the table | steel rule |
| Basin motion | after a trigger the basin reaches y = −29 ± 3 at 7.9 ± 0.2 s, back to y = −229 ± 3 at 15.7 ± 0.2 s | phone video and a tape mark at y = −29 |
| Plate on the YAM | level ±1°, centre (152, −15, 245) ± 3, does not move under 10 N | section 5, step 4 |
| Dropper and beam | tube axis over (135, −8) ± 2, flap top z = 328 ± 1; beam at x = 310 ± 3, z = 255 ± 3 | steel rule, spirit level |
