# S04: building the task's objects

All sizes in mm. World frame: origin on the table top, x to the robot's right, y forward (away from the robot), z up;
z = 0 is the table top. The layout is in `images/layout_top_view.png` (to scale).

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `paddle_tool.stl` | 1 (+1 spare) | blue paddle, the post and block may be any dark colour | 32 × 100 × 87 | tool frame: origin = the paddle's centre, x normal to its faces, z up along the post. The grip block's centre (= the YAM's TCP) is at (0, 0, 50) |
| `cue_ball_30mm.stl` | 1 (+1 spare) | orange | Ø 30, with a Ø 20.4 void at its centre | centre at the origin |
| `ball_36mm.stl` | 1 (+1 spare) | orange | Ø 36 | centre at the origin |
| `launch_ramp.stl` | 1 | grey (housing any dark colour) | 90 × 90 × 40 | origin = centre of the ramp's low edge, on the deck; the slope rises towards +x |
| `chute_half.stl` | 2 | grey | 183 × 76 × 22 | origin = centre of the floor's top at the half's upper end, x down the slope |
| `chute_stand_high.stl`, `chute_stand_mid.stl` | 1 each | any | 30 × 76 × 108 / 60 | origin = centre of the stand's bottom face; the top slopes 17.1° down towards +x |
| `latch_gate.stl` | 1 (+1 spare) | orange | 32 × 267 × 65 | origin = the pivot, z up: the plate towards −y, the tail towards +y |
| `latch_base.stl` | 1 | grey | 60 × 60 × 79 | origin = centre of its bottom face, under the pivot |
| `passage_wall.stl` | 2 | orange | 20 × 130 × 60 | origin = centre of its bottom face |

What the parts make:

- **Paddle tool**: a paddle 12 thick, 100 wide and 50 tall; a 14 × 14 post from its top edge up to a grip block
  32 (x) × 20 (y) × 32 (z) whose centre is 50 above the paddle's centre. The two 20-apart faces of the block (normal to
  the paddle's width) carry 1.5-deep pockets, 28.5 wide, open towards the top and closed 2.7 above the block's lower
  face: the YAM's fingertips (27.4 wide) sit in them. Closed in the pockets the fingers are 17 apart.
- **Cue ball**: a 30 mm PLA ball around a 20 mm steel ball: print it at 100 % infill, pause the print at the layer
  where the void is fully open (about 15.5 mm up), drop the steel ball in, resume. About 12 g of PLA and 33 g of steel:
  45 g, with its mass at the centre, like the simulation's 45 g cue (a block there).
- **Launch ramp**: a wedge, 90 long and 60 wide, its top rising from 0.5 at its low edge to 11.5 at its high end (7°),
  with two guide ridges 34 apart (4 above the slope) from 20 mm on; on its −y side a housing for an MG90S servo lying
  with its shaft towards −x. A finger (a 3 mm steel rod or a printed arm, 55 long) on the servo horn reaches across the
  ramp at x = 55 (in the ramp's frame), about 30 above the deck: shut, it holds the cue ball on the slope; opened (90°
  up), the ramp is clear.
- **Chute**: two halves joined end to end, 366 along the slope: floor 76 wide and 10 thick, walls 8 thick and 12 above
  the floor, inside 60. Mark a line across the wall tops every 20 mm (for the judges).
- **Latch**: the gate (plate 12 thick, 125 long towards −y, 45 tall; tail 6 thick, 130 long towards +y, 24 tall from
  1 above the pivot; tip block 32 × 24 × 24 at the plate's end; a hub Ø 18 from 20 below the pivot to 45 above it with
  a 623ZZ bearing pocket at each end and a 5 × 2 magnet pocket in its lower face) turns on an M3 × 75 screw fixed in the
  base (flange 60 × 60 × 5 with four M5 holes, post 32 × 32 up to z = 55, block 26 × 26 up to z = 79 with an M3 insert
  hole and the matching 5 × 2 magnet pocket).

### Bought

| Item | Qty | Use |
|---|---|---|
| Steel ball, 20 mm (bearing ball) | 2 | cue ball cores |
| Deck: 780 × 190 × 10 acrylic or melamine-faced board, matte blue (paint or vinyl), four legs (2020 extrusion 87 long with levelling feet, or printed blocks) | 1 | deck, top at z = 97 |
| Aluminium flat bar 15 × 6: 780 long (+y curb) and 190 long (−x curb), screwed on edge | 1 set | curbs 14 above the deck's top |
| 623ZZ ball bearing (3 × 10 × 4) | 2 | latch pivot |
| M3 × 75 screw (smooth shank through the bearings), M3 heat-set insert, M3 nut, washers | 1 set | latch pivot |
| Neodymium disc magnet 5 × 2 mm | 2 | latch detent |
| MG90S servo | 1 | launch finger |
| 2020 aluminium extrusion, 2 × 140, corner brackets, feet clamped or weighted | 1 set | beam posts |
| IR break-beam pair, 5 mm (e.g. Adafruit 2168, range up to 500 mm) | 1 | the beam |
| Arduino Uno or Nano, 5 V 2 A supply, push button, LED with 330 Ω, small box | 1 set | scene controller |
| Epoxy, M3 and M5 screws, double-sided tape, table clamps, 3 mm coloured tape | | assembly and marks |
| YAM table clamp or base plate bolted to the table | 1 | robot base at (50, −150, 0) |

Tools: kitchen scale (1 g), steel rule, calipers, machinist's level or digital angle gauge (0.05°), feeler gauges,
phone camera at 60 fps (or faster), a protractor.

## 2. Printing

Layer height 0.2 mm (balls 0.15 mm), 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn, except the
chute stands (as drawn, no supports needed) and the gate (on its side, the plate flat on the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Paddle tool | 4 | 5 / 5 | 40 % gyroid | none | about 80 g |
| Cue ball | — | — | 100 % | tree supports under the lower half | pause for the steel ball (section 1); sand off the support marks; it must roll straight |
| Ball | — | — | 100 % (about 30 g) | tree supports under the lower half | sand off the support marks; it must roll straight |
| Launch ramp | 3 | 5 / 5 | 30 % | none | the slope's surface must be smooth: sand off ridges |
| Chute halves | 3 | 4 / 4 | 20 % | none | the floor's top must be smooth: sand off ridges |
| Chute stands, latch base | 3 | 4 / 4 | 30 % | none | |
| Latch gate | 3 | 4 / 4 | 15 % (light) | none | about 30 g; it must turn freely on its bearings |
| Passage walls | 3 | 4 / 4 | 15 % | none | or cut from wood |

## 3. Assembly

1. **Deck.** Stand the deck on its legs over x = −330 to 450, y = 20 to 210, its top at z = 97 ± 1, level within 0.1°
   in both directions (a 30 mm ball set down anywhere on it must stay put or creep less than 20 mm in 5 s). Screw the
   curbs on: the 190 mm one along the −x end (x = −330 to −318), the 780 mm one along the +y edge (y = 204 to 210),
   their tops 14 above the deck.
2. **Launch ramp.** Tape it on the deck, its low edge at x = 360, its centre line on y = 152, the ridges along x within
   0.5°. Fit the servo and the finger; the finger, shut, must cross the ramp at x = 415, with the cue ball resting
   against it at x = 430.
3. **Chute.** Glue the two halves end to end (epoxy, floors flush; a strip of 100 × 40 × 3 aluminium under the joint).
   Set the high stand under x = −280 and the middle stand under the joint (x = −125), both centred on y = −60; lay the
   chute on them, its centre line on y = −60, its upper end at x = −300 (floor top z = 120 ± 1), its low end at x = 50
   resting on a 1.5 mm strip on the table (floor top z = 12 ± 1). Tape the stands and the low end down.
4. **Latch.** Press the two bearings into the gate's hub and the magnets into the hub and the base (opposite poles
   facing, so that they attract). Screw the base's flange to the table (or clamp it) with the pivot at (−185, 0). Put
   the gate on with the M3 × 75 screw, through both bearings into the insert, locked with the nut: pivot height
   z = 102 ± 1 (shim under the flange), the hub's lower face 3 above the base. Shut, the plate crosses the chute square
   to it and the tail lies over the deck, 6 above its top.
5. **Passage walls and marks.** Stand the two walls on their marks (section 1 of the SOP), tape or screw them down.
   Tape the passage's centre line from the entry (298, −233), the line across it 105 from the entry, the target circle
   (radius 50 at its inner edge) around (367, −437), and the gate's 26° line at x = −131 from y = −150 to −100.
6. **Beam.** The two 140 mm posts at (200, −10) and (200, 240), the emitter on one and the receiver on the other, both
   at z = 125 ± 2, aimed at each other along y.

## 4. The scene controller

Wire it as the header of `tools/scene_controller.ino` says (beam receiver on pin 2, ARM button on pin 6, LED on 13,
servo on 9; this task has no stepper) and upload it with the Arduino IDE. The program in this folder already holds this
task's constants:

| Constant | Value | Why |
|---|---|---|
| `USE_RELEASE`, `USE_STAGE` | true, false | the launch finger; no moving stage |
| `RELEASE_DELAY_MS` | 500 | the site table's `controller.release_delay_s` × 1000: the cue ball then passes x = 328 about 1.0 s after the trigger |
| `RELEASE_HOLD_MS` | 1500 | the finger stays up until the cue ball is well down the deck |
| `LATCH_DEG`, `RELEASE_DEG` | set in the dry run so that the finger, shut, crosses the ramp at about 30 above the deck, and opened, clears the ball's path by 10 | |

## 5. Mounting the paddle tool on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the paddle upright under the hand with the grip block between the fingertips, the pockets facing the fingers
   (the fingers close along the paddle's width).
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the paddle is upright within ±1°; its centre is at (200, 150, 160) ± 3 and its faces are turned 11.5° ± 1°
   about z (normal to (0.980, 0.199, 0)); the gripper opening reads 17 ± 1 mm. Push the paddle's lower edge sideways
   and along its faces with about 10 N: it must not move in the fingers. If a check fails, open the gripper, seat the
   block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Paddle tool mass | 80 ± 10 g (the site table's `paddle.mass_g`) | kitchen scale |
| Cue ball | Ø 30 ± 0.3, 45 ± 3 g; rolled along the level deck it runs straight | calipers in three directions; scale |
| Ball | Ø 36 ± 0.5, 30 ± 2 g; rolled along a level table it runs straight | calipers; scale |
| Launch | 10 triggers: the cue ball leaves the finger 0.50 ± 0.03 s after the beam is broken, passes x = 328 at 0.35 ± 0.05 m/s (tape marks at x = 378 and 278: 0.25–0.33 s between them) about 1.0 s after the trigger, and stays within 10 mm of y = 152 until x = −100 | phone video at 60 fps, from above; the beam receiver's LED in view. Too slow or too fast: shim under the ramp's high end, or sand it |
| Gate holds | the ball set on the chute 30 mm above the gate rolls against it and stays; the gate stays shut | 5 times |
| Gate opens | the cue ball rolled by hand into the middle of the tail (y = 80) at about 0.3 m/s swings the gate beyond 26°, and the ball rolls past the open gate down the chute within 1 s of the hit; it then leaves the chute's low end at 0.8–1.2 m/s | 5 times; phone video at 60 fps from above. If the gate does not open far enough, use weaker magnets or a larger gap; if it does not hold the ball, a smaller gap |
| Chute | floor top z = 120 ± 1 at x = −300 and 12 ± 1 at x = 50, centre line y = −60 ± 2, level across within 0.3° | steel rule, angle gauge |
| Ball on the table | the ball rolled by hand at 0.3 m/s on the table between the passage and the target rolls at least 1 m before it stops (the table is smooth enough) and does not curve more than 20 mm over 500 mm | 3 times |
| Paddle on the YAM | upright ±1°, centre (200, 150, 160) ± 3, does not move under 10 N | section 5, step 4 |
| Beam | at x = 200 ± 3, z = 125 ± 2; the paddle at the start pose does not break it, lowering the paddle by 15 mm does | the controller's LED |
