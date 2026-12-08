# D01: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Cup | 2 | blue | open box, inside 120 × 120, walls 5 thick and 28 high above the floor's top, floor 5 | the cup frame is the centre of the floor's top surface |
| Cup adapter with grip block | 2 | grey | bar 16 wide × 12 tall from the middle of one cup wall, 63 long beyond the wall's outer face; grip block 30 (x) × 34 (y) × 36 (z) at its end; saddle plate on top of the block | printed in one piece with the cup (cup floor on the bed) or bolted to it with 2 × M4 |
| Release holder | 1 | grey | box 70 × 70 × 60, a vertical bore Ø 42 through it; a trapdoor flap 46 × 46 × 4 on the servo horn under the bore; a clamp for the beam's end | the ball rests on the flap, its centre 18 above the flap's top |
| Start-button box | 1 | grey | 80 × 80 × 65 tall, a Ø 60 hole in the top for the button; base flange with 2 holes for screws or tape | button top at z = 110 when the button is fitted |
| Cart | 1 | blue | open box, inside 150 × 150, walls 5 thick and 60 high above the floor's top, floor 5; 4 × M3 holes in the floor on the rail carriage's pattern | floor top 40 above the table once on the carriage |

What the cup's adapter must give: with the gripper closed on the grip block (the TCP at the block's centre), the cup's
frame is at (0.12, 0, 0.04) m in the TCP frame (120 along the TCP's x, 40 along its z), i.e. 120 from the TCP along
the adapter and 40 below it when the gripper points straight down, and the cup's z axis points opposite to the TCP's (up when the
gripper points down). Grip block: its two 34 × 36 faces, 30 apart, carry 1.5-deep recesses shaped like the YAM's
fingertip pads (measure them on the lab's gripper: about 20 × 20), so that the closed fingertips sit in them (form
fit). On top of the block, a saddle: a plate that bears against the underside of the gripper housing between the
fingers, with two slots for cable ties around the housing.

Print settings: 0.2 mm layers, 4 walls, 30 % gyroid infill for the cup and adapter (about 150 g each with the adapter),
3 walls 15 % for the other parts. Cup: no supports (floor on the bed); adapter bar on supports if printed in one piece.

### Bought

| Item | Qty | Use |
|---|---|---|
| Ball, Ø 36, about 20 g, matte orange, low bounce (or a PLA print, 3 walls, 20 % infill, sanded) | 1 + 1 spare | the ball |
| 2020 aluminium extrusion, 1000 long (post) and 600 long (beam), corner bracket, M5 T-nuts and screws, a heavy foot plate (or a clamp to the table's −y edge) | 1 set | the holder's post and beam |
| Arduino Nano (or compatible) with USB cable, 5 V 2 A USB supply | 2 | the release box, the cart drive |
| MG90S metal-gear micro servo | 1 | the trapdoor |
| 60 mm arcade push button (momentary, microswitch) | 1 | the start button |
| 12 mm momentary push button, green LED with 330 Ω resistor | 1 each | arm button and armed lamp on the release box |
| 3-core cable, 3 m; heat-shrink; small project box for the Nano | 1 set | release box wiring |
| MGN12H linear rail, 500 long, with one carriage | 1 | the cart's rail |
| 2040 aluminium extrusion, 520 long, with end plates | 1 | the rail's base, lying flat on the table |
| NEMA 17 stepper motor (about 0.4 N m), GT2 20-tooth pulley (5 mm bore), GT2 idler (20 teeth, 5 mm bore), GT2 6 mm belt 1.2 m, 2 belt clamps | 1 set | the cart's drive |
| TMC2209 stepper driver module (StepStick), 12 V 2 A power supply, toggle switch, microswitch (end stop) | 1 each | the cart's drive |
| Cable ties 3.6 × 200, double-sided tape (strong, thin), masking tape | 1 pack each | cup saddles, button box and rail to the table, marks |

Tools: kitchen scale (1 g), steel rule, square, calipers, plumb line, digital angle gauge or spirit level (1°),
stopwatch (phone), M3/M5 hex keys.

## 2. The release holder and the start button

1. Stand the post upright beyond the table's −y edge at x = 30 (on its foot plate, or clamped to the table's edge), and
   fix the beam to it along +y with the corner bracket, its top 900 above the table top.
2. Clamp the holder to the beam's end so that its bore is plumb over (30, −65) (plumb line through the bore, ±3) and
   the trapdoor's top is 862 above the table (so the ball's centre is at 880 ± 3).
3. Fit the servo so that, closed, the flap lies flat under the bore; open, it swings 90° down and away about an axis at
   the bore's edge, so the ball falls straight down without being pushed sideways.
4. Fit the 60 mm button in its box, stand the box with the button's top centre at (100, 300), z = 110 ± 3, and tape it
   down. Run the cable along the table's +y edge and up the post to the release box; tape it down clear of both arms.
5. Wire the Nano: servo signal to D9 (servo power from the 5 V supply, common ground), start button to D2 and ground,
   arm button to D3 and ground, LED to D4 through 330 Ω. Flash `tools/d01_release_box.ino`.
6. Behaviour: on the arm button the flap closes and the LED turns green; the first press of the start button after
   that opens the flap 0.30 s later (LED off) and then ignores the button until the next arm press.

## 3. The cart and its drive

1. Lay the 2040 extrusion flat on the table along x, centred on y = −360, from x = −460 to x = 60, and fix it with
   double-sided tape or two clamps at its ends. Screw the MGN12H rail along its top centre.
2. Fit the motor at the −x end (x ≈ −490, shaft vertical, the pulley at belt height) and the idler at the +x end, run
   the belt round them and clamp both ends to the carriage. Fit the end-stop microswitch so that the carriage presses it
   at x = −270 (cart centre), 20 beyond the stroke's end.
3. Screw the cart to the carriage (shim it so that the floor's top is 40 ± 2 above the table, walls along x and y).
4. Wire the TMC2209 (STEP D2, DIR D3, EN D4, 1/16 microsteps, current about 0.6 A), the end stop to D5 and ground and
   the switch to D6 and ground; flash `tools/d01_cart_drive.ino` (80 steps per mm for a 20-tooth GT2 pulley at 1/16).
5. Behaviour: switched on, the cart homes slowly against the end stop, moves to the middle of its stroke (x = −150) and
   then runs x = −150 + 100 · sin(2π t / 15.7 s) for as long as the switch stays on. Switched off, it stops where it is.

## 4. Mounting a cup on its YAM gripper

The cup is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the cup under the hand: the grip block between the open fingertips, its recessed faces towards them, the cup
   level and on the side the SOP says (left: the cup towards +x of the hand; right: towards −x).
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle up against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the cup's far rim (about 10 N up, down and sideways), the cup must not move in the gripper.
5. Check the cup level (±1° along x and y) and its centre over the SOP's start position (±3, measured from the
   table with the square). If a check fails: open the ties and the gripper, seat the block again.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Cup mass, with adapter and block | as in the site table ± 15 g | kitchen scale |
| Ball | Ø ± 0.5, mass ± 3 g, bounces less than 100 when dropped from 500 onto the table | calipers, scale, rule |
| Holder | ball centre at (30, −65, 880) ± 3; ten drops in a row all land within 10 of the same spot on the table | plumb line; a sheet of paper on the table, mark each drop |
| Release timing | the ball leaves 0.30 s after the press (± 0.05 s) | a phone's slow-motion video of the button and the holder (240 fps) |
| Start button | top centre at (100, 300, 110) ± 3; it presses with 3–8 N | rule; a kitchen scale pressed by hand |
| Cart | floor top 40 ± 2; middle at x = −150 ± 3; stroke 100 ± 2 each way; one cycle 15.7 ± 0.2 s (time 5 cycles) | rule, stopwatch |
| Each cup, start pose | level ± 1°, centre at its SOP position ± 3 | section 4, step 5 |
