# D07: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Paddle with adapter and grip block | 1 | grey | see below | paddle frame = the paddle's centre: x normal to the faces (away from the hand), y along the length, z up |
| Puck body | 1 (+1 spare) | red | 44 × 44 × 21, three blind holes underneath for the ball units, on a 30 mm circle around the centre, 120° apart | 60 % infill, so that the puck with its units weighs as in the site table |
| Gate leaf with hub and handle | 1 | orange (leaf), dark orange (handle) | see section 3 | one print, the handle painted or printed with a colour change |
| Spring collar | 1 | any | Ø 22 × 10, an 8.2 bore with an M3 set screw (nut trap), a 1 mm hole for the spring's upper leg | fixed on the post's top |
| Rails | 3 | grey | 16 (thick) × 40 tall: one 360 long, two 400 long | or MDF/hardwood |
| Backstop | 1 | grey | 20 (x) × 140 (y) × 40 tall | |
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

Print settings: 0.2 mm layers, 4 walls, 40 % gyroid for the paddle (about 110 g), 3 walls 15 % for the gate leaf (it
must be light: about 25 g with its handle), as stated above for the others.

### Bought

| Item | Qty | Use |
|---|---|---|
| Miniature ball transfer unit, 8 mm steel ball, press-fit or M6 body, ball standing out about 3 | 3 per puck (+3 spare) | under the puck: it rolls almost freely in any direction |
| Steel rod Ø 8 (silver steel or a linear shaft, h6), 95 long | 1 | the hinge post |
| Steel fender washer, 8.4 bore, Ø 40, 1.5 thick | 1 | the post's foot |
| Torsion spring, wire about 0.4 to 0.5, inner Ø about 9, legs 15 to 20 (from an assortment); or a spring wound from music wire on an 8 rod | 2 (one spare) | the return spring, about 0.015 N·m per rad |
| Silicone damping grease, heavy (e.g. 100 000 to 300 000 cSt) | 1 small tube | between the post and the hub: makes the gate return without swinging through |
| Two-part epoxy, M3 set screw and nut | 1 each | post in washer; collar |
| 3 mm melamine-faced hardboard, enough to cover the table (only if the table top is not smooth and hard) | 1 | the rolling surface |
| Double-sided tape (strong, thin), masking tape, black 3 mm tape or marker | 1 roll each | rails, backstop, the post's foot, marks and lines |
| Cable ties 3.6 × 200 | 1 pack | paddle saddle |

Tools: kitchen scale (1 g), steel rule, square, calipers, protractor, digital angle gauge or spirit level (1°), tape
measure, a phone for slow-motion video, stopwatch (phone).

## 2. The yard

1. Make sure the table top is smooth, hard and level (spirit level ±0.2°: a slope makes the puck drift). Otherwise cover
   the whole table with the hardboard sheet, melamine side up, taped at its edges, and stand both arms on it.
2. Tape the rails and the backstop down on their marks (SOP section 1), sides along the axes: the far rail's inner face
   at x = −112, the upper rail's at y = 222, the lower rail's at y = −142.
3. Draw the goal line (x = 430, y 95 to 205), the pen line (x = −50, y −142 to 222) and, once the gate stands, its four
   angle marks (SOP section 1; measure them from the post with a protractor).

## 3. The spring gate

Gate leaf, in the gate's frame (origin on the hinge axis at the leaf's bottom, y along the leaf towards its free end,
z up): the leaf 12 (x) × 130 (y) × 55 (z), from y = 0 to 130; at its hinge end a hub, a vertical tube Ø 22 around the
axis, 55 tall like the leaf, with an 8.4 bore (a sliding fit on the post: ream it); the handle, a block 32 (x) ×
24 (y) × 24 (z) centred at (0, 130, 70), joined to the leaf's top by a 10 × 10 neck 3 tall (the handle overhangs the
leaf's free end by 12). The leaf and its handle together weigh about 25 g.

1. Glue the rod upright into the washer's bore with epoxy (square ±0.5°, its top 92 above the washer's underside).
   Stick the washer to the table with thin double-sided tape so that the rod's axis is at (100, 50) ±1, plumb ±0.5°.
2. Slide a printed spacer ring (Ø 22, 8.4 bore, 13.5 thick) onto the post, down onto the washer, so that the leaf's
   bottom is 15 above the table. Grease the post where the hub turns with a thin film of damping grease.
3. Slide the hub onto the post. Put the torsion spring over the post on top of the hub, its lower leg in a 1 mm hole in
   the hub's top, then the collar, with the spring's upper leg in the collar's hole. Turn the collar until the gate,
   left alone, rests shut (the leaf along −y, the handle over (100, −80) ±2) and tighten the set screw. The spring
   should hold the gate shut with almost no preload.
4. The finished gate: the leaf's top 70 above the table, the handle's centre 85; the hub, spring and collar reach about
   92. The gate turns freely at least 85° either way (the rails do not stop it: the leaf is shorter than the distance
   to them).

## 4. The puck

Press the three ball transfer units into the body's holes (a drop of glue if press-fit is loose), balls down, all three
standing out by the same amount (±0.2) so that the puck sits level and its body is 3 above the table.

## 5. Mounting the paddle on the right YAM's gripper

The paddle is mounted once, before the trials, and stays mounted. The right gripper is NOT part of the AI's action
(the left gripper is, and carries nothing).

1. Move the right arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the paddle under the hand: the grip block between the open fingertips, its recessed faces towards them, the
   paddle upright on the side of the hand towards the left arm.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the paddle's end (about 10 N in each direction), the paddle must not move in the gripper.
5. Check the paddle at its start position (SOP section 1, ±3), its faces normal to x (±1°) and its lower edge 20 ± 2
   above the table. If a check fails: open the ties and the gripper, seat the block again.

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Paddle mass, with adapter and block | as in the site table ± 15 g | kitchen scale |
| Puck mass | as in the site table ± 3 g | kitchen scale |
| Puck glide | set on the launch ramp's top (13 above the table) and let go, it slides on the table as far as the site table's `puck.glide_m` (0.8 m) ± 0.15 m from the ramp's foot (mean of 5) and keeps its line within ±30 over 0.5 m | tape measure; release by lifting a finger, never push |
| Rails, backstop | on their marks ± 2; a rail does not move when the puck is launched into it from the ramp | rule; look |
| Gate, at rest | shut by itself: the handle's centre at (100, −80, 85) ± 2, the leaf's bottom 15 ± 1 above the table | rule |
| Gate, spring | turned 30° open by its handle (either way) and let go, it swings back to within 3° of shut in 0.3 to 1.5 s and does not swing more than 5° past shut (mean of 3, each way) | slow-motion video against the angle marks |
| Gate, grip | the left gripper, closed on the handle (across 32 or across 24), swings the gate 35° each way without the handle slipping, and the left `gripper_opening` then reads at most 34 mm | jog the left arm slowly; read the opening in the robot's state |
| Paddle, start pose | as in section 5, step 5 | section 5 |
