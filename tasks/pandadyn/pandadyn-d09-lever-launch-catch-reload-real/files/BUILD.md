# D09: building the task's objects

All sizes in mm. World frame (SOP section 1): origin on the table top under the basket's centre, x from the left arm
towards the right arm, y to the left arm's left, z up; z = 0 is the table top. The layout is in
`images/layout_top_view.png`.

What you build:
- the **launcher**: a printed stand fixed to the table, a printed lever on a 4 mm steel shaft in two ball bearings,
  with the basket at its −x end and a sprung strike pad on its side arm;
- the **tools**: the mallet (left arm) and the cup (right arm), each held on its gripper's housing by a clamp bracket;
- the **sliding box** on its **stage**: a linear rail along y with a belt drive, a stepper motor and a small controller
  that moves the box on a fixed sine without a break;
- the **ball**.

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `lever.stl` | 1 (+1 spare) | yellow | 212 × 137 × 32 | lever frame: origin on the hinge axis, x along the beam (basket at −x), y = the hinge axis, z up, the lever level |
| `strike_pad.stl` | 1 (+1 spare) | red | 36 × 50 × 12 | origin at the pad's centre |
| `launcher_stand.stl` | 1 | grey | 130 × 130 × 140 | world frame: drawn where it stands (hinge axis at (120, 0, 130)) |
| `mallet_tool.stl` | 1 | grey | 165 × 161 × 160 | tool frame: origin = the mallet's centre, x forward, z up; the TCP is at (−120, −130, 75) |
| `cup_tool.stl` | 1 | blue | 227 × 150 × 115 | tool frame: origin = the centre of the cup's inside floor, x away from the right arm's base, z up; the TCP is at (−120, 0, 40) |
| `sliding_box.stl` | 1 | green | 160 × 160 × 77 | box frame: origin = the centre of its inside floor, z up; the belt clamp on the +x side |
| `ball_36mm.stl` | 1 (+1 spare) | orange | Ø 36 | centre at the origin |

What the parts make:

- **Lever**: beam 180 long (x −120 to 60), 50 wide, 16 thick, centred on the hinge axis; the 4.1 mm bore for the shaft
  runs along y through the origin. Basket at x −152 to −88: inside 54 × 54, floor 5 thick with its top 12 above the
  axis, walls 12 high above the floor's top and 5 thick. Strike arm: x 22 to 58, from the beam along −y to y = −105,
  16 thick, with a 6.5 mm hole at (40, −105) for the pad's screw.
- **Strike pad**: 36 × 50 × 12, with a 6.5 mm hole, a 11.5 mm counterbore 4 deep on top for the screw head and a 12 mm
  pocket 4 deep underneath for the spring.
- **Launcher stand**: foot plate 130 × 130 × 5; pedestal x 88 to 146, y ±26, up to z = 70 (it carries the 2 mm rubber
  pad on which the lever's strike side lands at about 1.2 rad); two cheek columns behind the axis (x 90 to 115, y 27 to
  37 on each side) ending in bearing housings around the axis with 13 mm pockets, 5.2 deep from the inner faces, for
  the 624ZZ bearings; the rest stop (x 100 to 112, top at z = 122) on which the beam lies level.
- **Mallet tool**: the block 50 × 50 × 30 (print it at 100 % infill), and its adapter of 12 mm square bars: a riser at
  x −120, y −130 (centre) from z 29 up past the TCP height (z 75) to a mounting tab at z 139 to 145; a bar along x from
  the riser to x = 6 at z 29 to 41; a cross bar along y to y = −14; a post down onto the block's top near its −y edge.
  The tab (40 × 12 × 6, two 3.4 mm holes 26 apart) is where the clamp bracket holds the tool.
- **Cup tool**: inside 140 × 140, walls 55 high and 5 thick, floor 5. The adapter enters at the middle of the −x
  (back) wall: a 12 wide post 6 inside the wall from the floor up to z = 35, a bar from x −152 to −58 at z 29 to 41 (it
  sticks 12 into the cup), and a riser at x −120 from the bar up to the mounting tab at z 104 to 110.
- **Sliding box**: inside 150 × 150, walls 60 high and 5 thick, floor 5 (its top 25 above the table when mounted).
  Underneath: a 1 mm spacer pad with four 3.4 mm holes on a 20 × 20 square (the MGN12H carriage's pattern) and, at
  x = +14 to +26, a 12 mm deep belt clamp with a 2 mm slot for the belt's two ends.

### Bought

| Item | Qty | Use |
|---|---|---|
| Steel shaft (silver steel or ground rod), Ø 4 h6, 80 long | 1 | the lever's hinge |
| Ball bearing 624ZZ (4 × 13 × 5) | 2 (+1 spare) | in the stand's cheeks |
| M4 shaft collar, or two 4 mm e-clips with a grooved shaft | 2 | keep the shaft from sliding out |
| M6 × 60 button-head screw (ISO 7380) | 1 | the pad's guide: through the pad and the strike arm's end |
| M6 nyloc nut and washer | 2 + 2 | under the strike arm: hold the pad at its rest height |
| Compression spring, ID ≥ 6.5, OD ≤ 11.5, free length about 45, rate about 0.08 N/mm (0.06–0.10), solid length ≤ 12 | 1 (+1 spare) | the pad's spring (simulation: 80 N/m, 30 mm travel) |
| Sleeve, inner Ø ≥ 6.2, outer Ø 8 to 10, 7 long (printed, or cut from a tube) | 1 | on the screw inside the spring: stops the pad about 30 below its rest height |
| Rubber sheet, 2 mm, 50 × 40 | 1 | on the pedestal top: the lever's swing stop |
| M3 × 16 socket-head screws and nuts | 4 (+2 spare) | tool tabs to the clamp brackets |
| MGN12H linear guide: rail 600 long with one MGN12H carriage | 1 | the box stage |
| Aluminium flat bar 600 × 30 × 6 | 1 | under the rail, clamped or screwed to the table |
| NEMA 17 stepper motor (about 0.4 N m), with a GT2 20-tooth pulley (6 mm belt) | 1 | at the −y end of the rail |
| GT2 20-tooth idler (smooth or toothed, 6 mm belt, 5 mm bore) with an M5 screw | 1 | at the +y end |
| GT2 belt, 6 mm wide, about 1400 long | 1 | box to motor to idler to box |
| Stepper driver with STEP/DIR inputs (e.g. TMC2209 module, 1/16 microsteps) | 1 | |
| Arduino Nano or Uno (or any board that runs `firmware/d09_box_stage.ino`) | 1 | the stage's controller |
| Micro switch (lever type) | 1 | the home switch at the −y end |
| Push button, and an LED with a 1 kΩ resistor | 1 + 1 | start/stop, "running" lamp |
| 12 V DC power supply, 2 A | 1 | motor and driver |
| Block for the left arm: 200 × 200 × 100 (aluminium, or plywood glued and screwed), and clamps for it and both arm bases | 1 | the left arm's riser |
| Double-sided tape (strong, thin), masking tape, red tape (20 mm) | 1 roll each | stand to table; origin cross and x line; the two speed marks |
| Optional: rubber or plastic ball, Ø and mass as in the site table (± 0.5, ± 2 g), matte orange, not a bouncy super-ball | 1 | instead of the printed ball |

Tools: kitchen scale (1 g), steel rule, square, calipers, digital angle gauge or spirit level (1°), stopwatch.

## 2. Printing

Layer height 0.2 mm (ball 0.15 mm), 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn, except as noted.

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Lever | 3 | 4 / 4 | 15 % gyroid | none | on its bottom face (z = −8); the basket's floor bridges 1 mm above the beam: none needed. Adjust the infill to meet the lever's mass (section 6) |
| Strike pad | 3 | 4 / 4 | 20 % | none | upside down (the spring pocket up) |
| Launcher stand | 4 | 5 / 5 | 30 % | under the bearing housings | |
| Mallet tool | 4 | 5 / 5 | 100 % in the block (a modifier), 30 % elsewhere | tree supports | lying on its side (+y face down) so the bars print in their length |
| Cup tool | 3 | 4 / 4 | 15 % | under the bar and the tab | upright (floor on the bed); needs a 230 × 160 bed |
| Sliding box | 3 | 4 / 4 | 15 % | under the belt clamp | upside down (rim on the bed) |
| Ball | 4 | — | 100 % | tree supports under the lower half | sand off the support marks; about 30 g |

## 3. The launcher

1. Press the two 624ZZ bearings into the stand's pockets from the inside faces.
2. Push the shaft through one bearing, the lever's bore (basket towards −x, strike arm towards −y) and the other
   bearing; centre the lever between the cheeks (about 1 mm gap on each side) and glue the shaft in the lever's bore
   (CA glue or epoxy; the lever and the shaft turn together in the bearings). Fit a collar or e-clip on each end of the
   shaft outside the cheeks.
3. Stick the rubber sheet on the pedestal's top.
4. The pad: put the M6 screw down through the pad's counterbore, slide the 7 mm sleeve and the spring over it under
   the pad, pass the screw down through the strike arm's hole, and fit a washer and the nyloc nut under the arm.
   Tighten the nut until the pad's top is 45 above the strike arm's centre (43 above the arm's top face), i.e. at
   z = 181 with the lever level: the spring then holds the pad up against the screw head and nut, and the pad can go
   down about 30 until it meets the sleeve. Lock the position with the second nut.
5. Check: the lever lies on its rest stop (the beam level ±1°, the basket's floor top at z = 142 ± 2) and swings up
   freely by hand to the rubber stop and falls back onto the rest stop. Pressed down by a finger, the pad goes down
   about 30 and springs back.
6. Stand the launcher on its place (the hinge axis at (120, 0, 130), the shaft along y) and fix the foot plate to the
   table with double-sided tape, or with two small clamps on the plate's corners outside the lever's swing.

## 4. Mounting the tools on the grippers

The tools are fixed once, before the trials, and stay fixed. The grippers stay fully open; they are not part of the
AI's action (the driver ignores their values).

The clamp bracket depends on the lab's gripper and is made by the lab: a printed part that clamps around the gripper's
housing (two M3 or M4 screws across it, or the housing's own mounting holes if it has them) and holds the tool's tab
against the housing's underside between the two fingers, with two M3 screws through the tab. It must hold the tool
rigidly (pushed by hand with about 20 N at the mallet or the cup's far wall, the tool moves less than 1 mm and comes
back) and leave the fingers free: at full opening each finger is at least 5 from the adapter.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Mallet (left arm): hold the tool so that its riser stands between the fingers, the mallet towards +x and to the +y
   side of the hand; fix the tab in the bracket. With the arm at its start pose the mallet's centre must be at
   (160, −170, 220) ± 3, its faces along the world axes ±2° (its bottom at z = 205 ± 3, level).
3. Cup (right arm): the riser between the fingers, the cup towards −x of the hand (in front of the right arm), the
   adapter's wall nearest the arm; fix the tab. At the start pose the cup's inside floor centre must be at
   (140, 160, 160) ± 3 and level ±1° (angle gauge on the floor); its outer floor face is 5 lower.
4. Move each arm slowly by hand-guiding or jogging through a few poses and check that nothing of the fingers or the
   housing touches the tool's bars, and that the tool does not shift in its bracket.

## 5. The box stage

The stage moves the box's centre along y = −30 + 200 · sin(0.2 rad/s · t) mm, on the line x = 280, with the box's
floor top at z = 25: the box turns at y = −230 and y = 170, takes 31.4 s for a cycle and moves at most 40 mm/s.

1. Clamp or screw the flat bar to the table along x = 280 (its centre line), from y = −330 to 270; screw the MGN12H rail
   onto it, centred on the bar. The carriage's top is then 19 above the table.
2. Motor block at the −y end (y ≈ −360): the motor stands on a small printed or aluminium bracket with its shaft
   pointing down and the pulley's belt line about 13 above the table, beside the rail on its +x side (x ≈ 300). Idler
   at the +y end (y ≈ 300) at the same height and x. Keep both clear of the box's path (its outer edge reaches
   y = −310 and y = 250).
3. Screw the box onto the carriage (four M3 × 8 through its floor and spacer pad): its floor top is then 25 ± 2 above the
   table. Run the belt from the box's clamp round the motor pulley and the idler back to the clamp, tension it so that it
   does not sag, and clamp both ends in the slot.
4. Fix the home switch on the bar so that it closes when the box's centre is at y = −250 (20 beyond the −y end of its
   travel).
5. Wire the driver, the board, the switch, the button and the lamp as written at the top of
   `firmware/d09_box_stage.ino`; set the driver's motor current to about 0.8 A and 1/16 microsteps; upload the
   sketch. If the box moves the wrong way on homing, change `DIR_PLUS_Y`.
6. At power-on the stage homes slowly and parks the box at the middle of its travel (y = −30). A press on the button
   starts the sine (the lamp lights); a second press stops it at once. To restart after a stop, press again: it homes
   and starts from the middle.
7. Mark the two speed marks with red tape across the bar at y = −203 and y = 143 (the box's centre between them: faster
   than 20 mm/s).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Lever mass, with pad, spring, sleeve, screw, nuts and shaft | as in the site table ± 10 g | kitchen scale, before assembly in the stand (the shaft glued in). Outside: reprint with the infill changed |
| Lever at rest | lies level on its rest stop ±1°; basket floor top at z = 142 ± 2, its centre at (0, 0) ± 2 | angle gauge on the beam; rule |
| Lever swing | swings freely up to the rubber stop (about 1.2 rad) and falls back by itself | by hand |
| Strike pad | top at z = 181 ± 2, centre (160, −105) ± 2; pressed with 2.4 N (a 245 g weight) it goes down 30 ± 5 | rule; a weight on the pad |
| Ball | Ø as in the site table ± 0.5, mass ± 2 g, round, not bouncy (dropped from 300 onto the table it bounces back less than 30) | calipers; scale; rule |
| Each tool at the start pose | positions of section 4 ± 3, cup level ±1°, nothing loose in the bracket | section 4 |
| Each tool | mallet tool with bracket 200 ± 30 g, cup tool with bracket 200 ± 30 g | scale |
| Box stage | the box's centre turns at y = −230 ± 3 and 170 ± 3; a full cycle (end to end and back) takes 31.4 ± 0.3 s; floor top at z = 25 ± 2; the motion is smooth, without stalls | rule at the two ends; stopwatch over 3 cycles (94.2 ± 0.5 s) |
| Speed marks | at y = −203 and 143 ± 2 | rule |
