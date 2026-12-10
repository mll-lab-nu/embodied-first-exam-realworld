# Building the S09 objects

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, 400 mm in front of the YAM's
base frame, x away from the arm, y to the arm's left, z up. `images/layout_top_view.png` shows the whole scene from
above.

What you build:
- the **riser**: a rigid block, top 190 above the table, that the YAM's base is bolted to;
- the **toss cup**: a shallow tray, open on one side, on a 400 mm square tube, clamped to the YAM's gripper housing;
- the **ball**: a 24 mm printed ball;
- the **box** on its **stage**: an open box on a belt-driven linear module that an Arduino moves along a sine.

## 1. Parts list

Printed (`stl/`; every file is already turned the way it should lie on the print bed):

| File | Qty | Colour |
|---|---|---|
| `stl/toss_cup.stl` | 1 (+1 spare) | matte blue |
| `stl/ball_24mm.stl` | 1 (+1 spare) | matte orange |
| `stl/box.stl` | 1 | matte blue |
| the gripper clamp (section 4; no file: it is fitted to the lab's gripper housing) | 1 | grey or black |

Bought:

| Part | Qty | Note |
|---|---|---|
| Square carbon-fibre tube 15 × 15 mm, wall about 1 mm, 400 mm long | 1 | the cup's bar (about 30 g); a 15 × 15 × 1 mm aluminium tube also works (about 65 g) |
| Adhesive neoprene (or EVA foam) sheet, 2 mm, soft | 1 small sheet | lines the cup floor (120 × 120) and the box floor (150 × 150), so that the ball does not bounce |
| M3 × 20 screw + nut | 2 | clamp the tube in the cup's socket |
| M4 screws and nuts, lengths as the clamp needs | 4 | close the gripper clamp |
| Belt-driven linear module, stroke ≥ 450 mm, carriage on rollers or a rail, NEMA 17 stepper, GT2 belt on 20-tooth pulleys (40 mm per turn), a limit switch at one end | 1 | the box stage (many makers sell such modules; or build one from 2040 extrusion, V-wheels, GT2 belt and pulleys) |
| TMC2209 (or A4988) stepper driver, Arduino Nano, 12–24 V power supply, two push buttons (START, STOP), LED | 1 each | the stage controller, `tools/s09_box_stage.ino` |
| Aluminium plate 200 × 200 × 10 mm (×2) and 4 pieces of 2020 extrusion, 170 mm, with M5 screws; or a plywood box 200 × 200 × 190 mm of 18 mm plywood | 1 set | the riser |
| Two C-clamps (or table bolts) | 1 set | riser and rail to the table |
| Double-sided carpet tape, a spirit level, steel rule, square, kitchen scale (1 g or better) | | |

## 2. Print settings

PETG (PLA also works). 0.4 mm nozzle, 0.2 mm layers, 4 walls and 5 top / 5 bottom layers unless stated.

| Part | Face on the bed (as in the file) | Infill | Supports | Slicer weight |
|---|---|---|---|---|
| toss_cup | the floor's underside | 30 % gyroid | under the tube socket only (it overhangs the +y wall) | about 75 g |
| ball_24mm | any (a 0.4 mm flat spot is fine; sand it smooth) | 100 % | tree supports from the plate | about 9 g |
| box | the floor's underside | 15 % | none | about 200 g |

## 3. Riser

1. Build a rigid block whose top is 190 ± 1 mm above the table and level (spirit level, both directions): two 10 mm
   plates joined by four 170 mm 2020 posts at the corners, or a plywood box. Drill the top plate for the YAM's base
   bolts (the hole pattern of the maker's base drawing).
2. Place it with its top centred at (−400, 0), its edges along the axes (x −500 to −300, y −100 to 100), clamp it to
   the table, and bolt the YAM on it, facing +x. The YAM's base frame (the centre of the base's mounting face) is
   then at (−400, 0, 190) ±2 mm.

## 4. The toss cup and its clamp on the gripper

The cup's frame (the centre of the cup floor's top, with the lining) must sit at (60, 400, 40) mm in the frame of the
YAM's TCP (the point between the fingertips, 130 mm beyond the flange; TCP z along the fingers, TCP y the direction in
which the fingers close), with the cup's z axis along −TCP z and its x axis (towards the open lip) along TCP x. With the
gripper pointing down, the cup is level and hangs 400 mm to the side of the TCP, 40 mm below it. Finger friction is
not relied on to hold a 400 mm lever (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by
default), so the bar is clamped to the gripper's housing, and the fingers stay fully open (94 mm) and do not touch it.

1. Cut a 2 mm neoprene square 120 × 120 and stick it on the cup floor: the floor's top is then 5 mm above its underside
   and the walls stand 15 mm above it.
2. Push the 400 mm tube into the cup's socket (33 mm deep, on the middle of the +y wall, axis 35 mm above the floor's
   top) and fix it with the two M3 screws through the socket and the tube.
3. The clamp (to design and print for the lab's gripper; we have not had a YAM gripper housing in hand to draw it):
   two printed halves that close round the gripper housing behind the fingers with four M4 screws, and a stiff printed
   arm that runs from the clamp down between the open fingertips (at least 5 mm from each finger over its whole
   stroke) to a pocket that takes the tube's free end. The clamp's form must fit the housing so that it cannot turn or
   slide on it (a thin rubber strip inside helps). In the TCP's frame the tube's centre line runs along y, from the
   cup (y = 400) to its free end at (60, 0, 5): the end lies 60 mm from the TCP along TCP x and 5 mm beyond it along
   the fingers, i.e. 35 mm above the cup floor's top. This is the simulation's side adapter.
4. Weigh the cup with its tube and the clamp: target 200 ± 20 g (the value `tool.mass_g` of `sites/reference.md`,
   which the AI is told).
5. Mount the clamp on the gripper, the robot at its start pose (SOP section 2), and check (c) below.

## 5. The box stage

1. Stick a 2 mm neoprene square 150 × 150 on the box floor.
2. Fix the linear module on the table with its axis along y at x = 220 (±3 mm, along y ±0.5°), its motor end at −y,
   so that the carriage can bring the box's centre from y = −450 to y = −50 with at least 10 mm to spare at each end.
   Clamp or screw it down: it must not move when the box reverses.
3. Fix the box on the carriage, edges along the axes, centred on the module's axis, on a spacer (printed or plywood)
   so that the box floor's top (the lining's top) is 65 ± 2 mm above the table. Draw a centre line across the box's
   +x outer wall (seen from above and from the front).
4. Mark the two speed marks on the module's +x side, at y = −423 and y = −77 (red tape, 2 mm wide lines): while the
   box's centre line is between them, the box moves faster than 20 mm/s.
5. Wire the controller as the sketch's header says (`tools/s09_box_stage.ino`), set the driver to 1/8 microstep and a
   current that the motor does not miss steps at, and load the sketch. Put the START and STOP buttons and the LED in
   a small box beside the table, outside every camera's view.
6. Power on: the stage homes towards −y and drives the box to its centre. Measure where the box's centre is, and set
   `HOME_TO_CENTRE_MM` so that it stops at y = −250 (±2 mm); check (e).

## 6. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Riser.** Top 190 ± 1 mm above the table and level; the YAM's base frame at (−400, 0, 190) ±2 mm, facing +x ±0.5°.

(b) **Masses** (kitchen scale): cup with tube and clamp 200 ± 20 g; ball 9 ± 1 g, 24 ± 0.2 mm across
    (calipers, in three directions).

(c) **Cup on the gripper.** Robot at its start pose: the cup floor's centre at (40, 120, 210) ±3 mm, level ±1° (spirit
    level on the lining, both directions), its open lip facing 60 ± 1° from +x; the fingers open 94 mm and not touching
    the clamp or the tube. Then put the ball on the floor at three places (centre, against the back wall, near the lip):
    it stays where it is put.

(d) **Bounce.** Drop the ball from 100 mm above the lined cup floor (cup at its start pose): it rises less than 10 mm
    and stays in the cup. The same on the lined box floor.

(e) **Stage.** After START the box waits 2 s at y = −250, then runs towards +y; it reaches y = −50 ± 3 mm after about
    7.9 s and y = −450 ± 3 mm after about 23.6 s; one full cycle takes 31.4 ± 0.2 s (time 5 cycles with a stopwatch),
    and the box is back at its centre within ±3 mm after them (no missed steps). STOP stops it at once.

(f) **The arm with the cup.** Once, with the robot service's dry run, move the cup at the arm's speed limits (e.g. a
    fast up-and-down of the cup by 100 mm with a stop at the top): no protective stop, and the clamp has not moved on
    the housing (check (c) again).
