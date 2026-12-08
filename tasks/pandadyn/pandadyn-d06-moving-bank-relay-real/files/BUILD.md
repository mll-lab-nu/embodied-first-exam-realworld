# D06: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`. Below, d = (0.71, −0.71) is the
direction from the bank board towards its drive, and M = (−40, −32) the middle of the board's stroke.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Paddle with adapter and grip block | 2 | grey | see below | paddle frame = the paddle's centre: x normal to the faces (away from the hand), y along the length, z up |
| Puck body | 1 (+1 spare) | red | 44 × 44 × 21, three blind holes underneath for the ball units, on a 30 mm circle around the centre, 120° apart | 60 % infill, so that the puck with its units weighs as in the site table |
| Posts | 4 | grey | 24 (x) × 50 (y) × 60 tall | 100 % infill or hollow and filled with dry sand: at least 100 g each |
| Side rail | 1 | grey | 480 (x) × 16 (y) × 70 tall | in two 240 halves, butted; or MDF/hardwood |
| Backstop | 1 | grey | 20 (x) × 140 (y) × 70 tall | |
| Bank board | 1 | yellow | 80 long × 12 thick × 29 tall, a pocket in one 12 × 29 end for the push rod (10 × 10, 20 deep, centred), two 1 mm recesses underneath for the glide pads | 100 % infill; with the pads its top is 35 above the table |
| Rod bracket | 1 | any | joins the push rod's far end to the drive's carriage (two M3 screws into the carriage, a 10 × 10 socket for the rod at its height) | |
| Launch ramp (acceptance check only) | 1 | any | a slope 44 wide with side walls, rising 13 from the table over 120 | gives the puck 0.5 m/s |

Paddle, in its paddle frame (sizes as in the simulation): the paddle 12 (x) × 100 (y) × 50 (z); a 12 × 12 bridge from its
back face to x = −44, at z 9 to 21; a 12 × 12 post at x = −50 from z = −5 to 35; a horizontal bar 12 wide along x from
−132 to −38, its top at z = 35 + 6; the grip block, 30 (x) × 34 (y) × 36 (z), centred at (−120, 0, 40) on the bar's end,
with the saddle plate on its top. With the gripper closed on the block (the TCP at the block's centre), the paddle frame
is at (0.12, 0, 0.04) m in the TCP frame and its z axis points opposite to the TCP's z axis (the paddle stands upright
when the gripper points down). Grip block: its two 34 × 36 faces, 30 apart, carry 1.5-deep recesses shaped like the
YAM's fingertip pads (measure them on the lab's gripper: about 20 × 20), so that the closed fingertips sit in them (form
fit). The saddle bears against the underside of the gripper housing between the fingers and has two slots for cable
ties around the housing.

Print settings: 0.2 mm layers, 4 walls, 40 % gyroid for the paddles (about 110 g each), as stated above for the others.

### Bought

| Item | Qty | Use |
|---|---|---|
| Miniature ball transfer unit, 8 mm steel ball, press-fit or M6 body, ball standing out about 3 | 3 per puck (+3 spare) | under the puck: it rolls almost freely in any direction |
| PTFE glide pads, self-adhesive, about 15 × 15 × 3 | 2 | under the bank board |
| Aluminium square tube 10 × 10 × 1, 300 long | 1 | the push rod (cut to fit) |
| MGN12H linear rail, 300 long, with one carriage | 1 | the drive's rail |
| 2040 aluminium extrusion, 340 long, with end plates | 1 | the rail's base, lying flat on the table |
| Pancake NEMA 17 stepper motor (body 20 to 25 long, about 0.15 N m), GT2 20-tooth pulley (5 mm bore), GT2 idler (20 teeth, 5 mm bore), GT2 6 mm belt 0.8 m, 2 belt clamps | 1 set | the drive (the pancake motor keeps it under 40 tall) |
| Arduino Nano (or compatible) with USB cable, 5 V USB supply; TMC2209 stepper driver module (StepStick); 12 V 2 A power supply; toggle switch; microswitch (end stop) | 1 each | the drive's control |
| 3 mm melamine-faced hardboard, enough to cover the table (only if the table top is not smooth and hard) | 1 | the rolling surface |
| Double-sided tape (strong, thin), masking tape, black 3 mm tape or marker | 1 roll each | posts, rail, backstop, drive, marks, the goal line |
| Cable ties 3.6 × 200 | 1 pack | paddle saddles |

Tools: kitchen scale (1 g), steel rule, square, calipers, digital angle gauge or spirit level (1°), tape measure,
stopwatch (phone), a phone for slow-motion video, M3/M5 hex keys.

## 2. The course

1. Make sure the table top is smooth, hard and level (spirit level ±0.2°: a slope makes the puck drift). Otherwise cover
   the whole table with the hardboard sheet, melamine side up, taped at its edges, and stand both arms and the drive on
   it.
2. Tape the posts, the side rail and the backstop down on their marks (SOP section 1), sides along the axes.
3. Draw the goal line, x = 420 from y = 105 to 215.

## 3. The bank board and its drive

1. The drive's rail lies beside the board's line, 40 behind it (on its −y side), so that the push rod runs along the
   line next to the rail, not over it. Lay the 2040 extrusion flat on the table along d, its centre line 40 from the
   line through M along d, its near end at (24, −152) and its far end at (264, −392) (both ±3), and fix it with
   double-sided tape or two clamps at its ends. Screw the MGN12H rail along its top centre, from 20 to 320 along the
   extrusion.
2. Fit the pancake motor, shaft up, on the far end plate, and the idler on the near end plate, both with the pulleys at
   belt height; run the belt round them and clamp both ends to the carriage. The carriage's stroke is ±90 about its
   middle, which is 300 from M along d (carriage centre at (144, −272)); fit the end-stop microswitch so that the
   carriage presses it 20 beyond the far end of its stroke.
3. Stick the glide pads under the board, near its ends. Push the rod into the board's pocket (a drop of glue) and its
   other end into the bracket, which reaches over from the carriage to the rod's line (an L: from the carriage's top
   across to the rod, at the rod's height, 15 to 25 above the table); screw the bracket to the carriage. Cut the rod so
   that, with the carriage at its middle, the board's centre is at M (±2), the board on its pads with its faces normal
   to (0.71, 0.71) (±1°), its long axis on the line through M along d. The rod lies along the board's mid-plane, 1
   behind its front face's plane, and runs beside the extrusion (14 clear of it) at every point of the stroke.
4. Wire the TMC2209 (STEP D2, DIR D3, EN D4, MS1 and MS2 to ground for 1/8 microsteps, current about 0.4 A), the end
   stop to D5 and ground and the switch to D6 and ground; flash `tools/d06_bank_drive.ino` (40 steps per mm for a
   20-tooth GT2 pulley at 1/8). Run the cables away from the table's −y edge, taped down, clear of both arms.
5. Behaviour: switched on, the carriage homes slowly against the end stop, moves to the middle of its stroke and then
   runs offset = 90 · sin(2π t / 9.42 s) for as long as the switch stays on; the board's centre moves between
   (24, −96) and (−104, 32). Switched off, it stops where it is. If the board moves the wrong way at the start, set
   `DIR_SIGN` to −1.
6. Mark the stroke on the table (SOP section 1): the board's centre at both ends of its stroke, and two lines across its
   path 10 inside them, long enough to be seen from above behind the board.

## 4. The puck

Press the three ball transfer units into the body's holes (a drop of glue if press-fit is loose), balls down, all three
standing out by the same amount (±0.2) so that the puck sits level and its body is 3 above the table.

## 5. Mounting a paddle on its YAM gripper

The paddle is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the paddle under the hand: the grip block between the open fingertips, its recessed faces towards them, the
   paddle upright on the side of the hand towards the other arm.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the paddle's end (about 10 N in each direction), the paddle must not move in the gripper.
5. Check the paddle at its start position (SOP section 1, ±3), its faces normal to x (±1°) and its lower edge's height
   (left 20 ± 2, right 15 ± 2 above the table). If a check fails: open the ties and the gripper, seat the block again.

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Paddle mass, with adapter and block | as in the site table ± 15 g | kitchen scale |
| Puck mass | as in the site table ± 3 g | kitchen scale |
| Puck glide | set on the launch ramp's top (13 above the table) and let go, it slides on the table as far as the site table's `puck.glide_m` (0.8 m) ± 0.15 m from the ramp's foot (mean of 5) and keeps its line within ±30 over 0.5 m | tape measure; release by lifting a finger, never push |
| Posts, rail, backstop | on their marks ± 2; a post does not move when the puck is launched into it from the ramp | rule; look |
| Bank board | centre at both stroke ends (24, −96) and (−104, 32) ± 3; 10 cycles take 94.2 ± 1.5 s; it runs smoothly (no stalls or lost steps: after 10 minutes it still reaches both end marks ± 3) | rule; stopwatch |
| Bank rebound | the puck, launched from the ramp at the stopped board (45° to its face), bounces off it and does not stick or climb | look (slow-motion video) |
| Each paddle, start pose | as in section 5, step 5 | section 5 |
