# D02: building the task's objects

All sizes in mm. World frame: origin on the table top, x along the table's front edge towards the right arm, y away
from the front edge, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Paddle with side adapter and grip block | 1 | grey | paddle 140 × 50 × 12; adapter bar 16 × 12 from the paddle's upper end (its +y end in the paddle frame) running 120 back (paddle −x) and then to the grip block; grip block 30 × 34 × 36 with saddle | the paddle frame is its centre: x normal to the faces, y along the length, z along the height |
| Cup with adapter and grip block | 1 | blue | open box, inside 140 × 140, walls 5 thick and 55 high above the floor's top, floor 5; adapter bar 16 × 12 from the middle of one wall; grip block 30 × 34 × 36 with saddle | the cup frame is the centre of the floor's top surface |
| Lane | 2 | grey | channel 300 long (along its slope), floor 70 wide × 5 thick, two walls 8 thick and 22 high above the floor; two slots 12 wide across the walls at 60 from the upper end for the gate; screw tabs for the stands | print in two halves if the bed is short; glue the halves on a straight edge |
| Gate shutter | 2 | grey | 10 × 66 × 50, a pin hole at its top for the servo link | slides up and down in the lane's slots |
| Lane stands | 2 pairs | grey | upper stand: top 305 above the table; lower stand: top 215 above the table (the lane floor's underside) | or cut from plywood |
| Servo bracket | 2 | grey | holds an MG90S above each gate, its horn linked to the shutter by a 2 mm wire link | |
| Button box | 1 | grey | 60 × 60 × 35, a Ø 30 hole in the top for a low push button whose top stands at 40 | flange for double-sided tape |
| Basin | 1 | blue | open box, inside 160 × 160, walls 5 thick and 75 high above the floor's top, floor 5 | or plywood/MDF, painted |

What each tool's adapter must give: with the gripper closed on the grip block (the TCP at the block's centre), the
tool's frame is at (0.12, 0, 0.04) m (cup) or (0.12, 0.14, 0.04) m (paddle) in the TCP frame, and the tool's z axis
points opposite to the TCP's z axis (the cup is upright when the gripper points down). Grip block: its two 34 × 36
faces, 30 apart, carry 1.5-deep recesses shaped like the YAM's fingertip pads (measure them on the lab's gripper: about
20 × 20), so that the closed fingertips sit in them (form fit). On top of the block, a saddle: a plate that bears
against the underside of the gripper housing between the fingers, with two slots for cable ties around the housing.

Print settings: 0.2 mm layers, 4 walls, 30 % gyroid infill for the tools (paddle about 130 g, cup about 170 g with
adapters), 3 walls 15 % for the other parts.

### Bought

| Item | Qty | Use |
|---|---|---|
| Balls, Ø 32, about 12 g, one matte orange, one matte green, low bounce (or PLA prints, 2 walls, 15 % infill, sanded) | 2 + 2 spare | the balls |
| Arduino Nano (or compatible) with USB cable, 5 V 2 A USB supply | 1 | the release box |
| MG90S metal-gear micro servo, 2 mm steel wire for the links | 2 | the gates |
| 30 mm low momentary push button (dome, about 4 mm travel) | 1 | the start button |
| 12 mm momentary push button, green LED with 330 Ω resistor | 1 each | arm button and armed lamp |
| 3-core cable 2 m, small project box for the Nano | 1 set | wiring |
| M4 screws and nuts, double-sided tape (strong, thin), masking tape, cable ties 3.6 × 200 | 1 pack each | stands, lanes, button box, basin, saddles, marks |

Tools: kitchen scale (1 g), steel rule, square, calipers, digital angle gauge (0.1°), stopwatch (phone with slow
motion video), M4 hex key.

## 2. The lanes, gates and release box

1. Fix each lane on its two stands so that its floor's centre line runs from (−220, y, 310) to (60, y, 220), with
   y = −90 (lane 1) and y = 90 (lane 2): floor top 310 ± 2 above the table at x = −220 and 220 ± 2 at x = 60, the open
   lower end at x = 60 ± 2 (a slope of 17.8° ± 0.3°). Tape the stands to the table.
2. Put each shutter in its lane's slots so that it rests on the floor across the lane, its uphill face at x = −165, and
   fix the servo bracket above it. Link the servo horn to the shutter so that the servo lifts it straight up by 60.
3. Fit the 30 mm button in its box and stand the box with the button's top centre at (270, −120), top 40 ± 1 above
   the table. Run its cable along the table's front edge to the release box, taped down clear of both arms.
4. Wire the Nano: gate 1 servo to D9, gate 2 servo to D10 (servo power from the 5 V supply, common ground), start
   button to D2 and ground, arm button to D3 and ground, LED to D4 through 330 Ω. Flash `tools/d02_release_box.ino`.
5. Behaviour: on the arm button both shutters close and the LED turns green; the first press of the start button after
   that opens gate 1 0.25 s later and gate 2 3.83 s later, then ignores the button until the next arm press.

## 3. The basin

Stand the basin on the table with its inner floor's centre at (300, 240), sides along the axes, and fix it with
double-sided tape.

## 4. Mounting a tool on its YAM gripper

The tool is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), fingers fully open.
2. Hold the tool at the hand: the grip block between the open fingertips, its recessed faces towards them; the cup
   upright, its adapter towards the right arm's base; the paddle hanging below the hand on its side adapter.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the tool's far end (about 10 N in each direction), the tool must not move in the gripper.
5. Check the tool at its start position (SOP section 1, ±3) and orientation (cup level ±1°; paddle faces vertical ±2°).
   If a check fails: open the ties and the gripper, seat the block again.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Tool masses, with adapter and block | paddle and cup as in the site table ± 15 g | kitchen scale |
| Balls | Ø ± 0.5, mass ± 2 g, bounce less than 80 when dropped from 400 onto the table | calipers, scale, rule |
| Lanes | floor heights 310 ± 2 at x = −220 and 220 ± 2 at x = 60; ten releases of each ball leave the lane's end in 0.5–0.7 s after the gate opens and land within 20 of the same spot on the table | rule, angle gauge, slow-motion video, paper on the table |
| Release timing | gate 1 starts to lift 0.25 ± 0.03 s and gate 2 3.83 ± 0.03 s after the press | slow-motion video of the button and both gates (240 fps) |
| Start button | top centre at (270, −120, 40) ± 2; it presses with 2–6 N | rule; kitchen scale pressed by hand |
| Basin | centre (300, 240) ± 3, rim 80 ± 2 above the table | rule |
| Each tool, start pose | at its SOP position ± 3, orientation as in section 4 | section 4, step 5 |
