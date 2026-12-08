# D03: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Paddle with adapter and grip block | 2 | grey | see below | paddle frame = the paddle's centre: x normal to the faces (away from the hand), y along the length, z up |
| Puck body | 1 (+1 spare) | red | 44 × 44 × 21, three blind holes underneath for the ball units, on a 30 mm circle around the centre, 120° apart | 60 % infill, so that the puck with its units weighs as in the site table |
| Posts | 4 | grey | 32 (x) × 50 (y) × 70 tall | 100 % infill or hollow and filled with dry sand: at least 150 g each |
| Side rail | 1 | grey | 520 (x) × 16 (y) × 70 tall | in two 260 halves, butted; or MDF/hardwood |
| Backstop | 1 | grey | 20 (x) × 130 (y) × 70 tall | |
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
| 3 mm melamine-faced hardboard, enough to cover the table (only if the table top is not smooth and hard) | 1 | the rolling surface |
| Double-sided tape (strong, thin), masking tape, black 3 mm tape or marker | 1 roll each | posts, rail, backstop, marks, the goal line |
| Cable ties 3.6 × 200 | 1 pack | paddle saddles |

Tools: kitchen scale (1 g), steel rule, square, calipers, digital angle gauge or spirit level (1°), tape measure, a
phone for slow-motion video.

## 2. The course

1. Make sure the table top is smooth, hard and level (spirit level ±0.2°: a slope makes the puck drift). Otherwise cover
   the whole table with the hardboard sheet, melamine side up, taped at its edges, and stand both arms on it.
2. Tape the posts, the side rail and the backstop down on their marks (SOP section 1), sides along the axes.
3. Draw the goal line, x = 460 from y = −70 to 30.

## 3. The puck

Press the three ball transfer units into the body's holes (a drop of glue if press-fit is loose), balls down, all three
standing out by the same amount (±0.2) so that the puck sits level and its body is 3 above the table.

## 4. Mounting a paddle on its YAM gripper

The paddle is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the paddle under the hand: the grip block between the open fingertips, its recessed faces towards them, the
   paddle upright on the side of the hand towards the other arm.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the paddle's end (about 10 N in each direction), the paddle must not move in the gripper.
5. Check the paddle at its start position (SOP section 1, ±3), its faces normal to x (±1°) and its lower edge's height
   (left 12 ± 2, right 35 ± 2 above the table). If a check fails: open the ties and the gripper, seat the block again.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Paddle mass, with adapter and block | as in the site table ± 15 g | kitchen scale |
| Puck mass | as in the site table ± 3 g | kitchen scale |
| Puck glide | set on the launch ramp's top (13 above the table) and let go, it slides on the table as far as the site table's `puck.glide_m` (0.8 m) ± 0.15 m from the ramp's foot (mean of 5) and keeps its line within ±30 over 0.5 m | tape measure; release by lifting a finger, never push |
| Posts, rail, backstop | on their marks ± 2; a post does not move when the puck is launched into it from the ramp | rule; look |
| Each paddle, start pose | as in section 4, step 5 | section 4 |
