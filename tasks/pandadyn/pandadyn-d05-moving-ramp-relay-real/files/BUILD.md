# D05: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (PETG, matte; dimensions below, no STL files)

| Part | Qty | Colour | Size | Notes |
|---|---|---|---|---|
| Cup with adapter and grip block | 1 | blue | open box, inside 140 × 140, walls 5 thick and 55 high above the floor's top, floor 5; adapter bar 16 × 12 from the middle of one wall; grip block 30 × 34 × 36 with saddle | cup frame = the centre of the floor's top surface |
| Channel with side adapter and grip block | 1 | grey | see below | channel frame = the centre of the floor's top surface, x along the channel towards the outlet |
| Basin | 1 | blue | open box, inside 150 × 150, walls 5 thick and 60 high above the floor's top, floor 5 | |
| Basin stand | 1 | grey | a frame 160 × 160 × 75 tall (four corner posts and a top ring), the basin sits on it | basin floor top at 80 |

Channel, in its channel frame (sizes as in the simulation): floor 280 (x) × 72 (y) × 8, its top at z = 0; two walls 280
× 8 × 40 high standing beside the floor (inner faces 72 apart, centred at y = ±40, rising 40 above the floor's top); a 12 × 12 stub up
from the middle of the +y wall's top (x = 0, y = 40, z 0 to 36), a 12 × 12 bar from there along +y to y = 200 at
z = 35, a 12 × 12 bar from its end along −x to x = −120, and the grip block, 30 × 34 × 36, centred at (−120, 200, 40),
with the saddle plate on its top. With the gripper closed on the block (the TCP at the block's centre), the channel
frame is at (0.12, 0.20, 0.04) m in the TCP frame and its z axis points opposite to the TCP's z axis (the channel is
upright when the gripper points down). A white stripe, 10 wide, across the outlet end's floor (+x end) and a black
line across the floor at x = 0 (the middle), for the judges. Print it lying on its floor, in two 140 halves if the
bed is short (glue on a straight edge); 3 walls, 15 % infill, so that it weighs as in the site table.

Cup and channel grip blocks: their two 34 × 36 faces, 30 apart, carry 1.5-deep recesses shaped like the YAM's fingertip
pads (measure them on the lab's gripper: about 20 × 20), so that the closed fingertips sit in them (form fit). On top
of each block, a saddle: a plate that bears against the underside of the gripper housing between the fingers, with two
slots for cable ties around the housing. The cup's adapter gives the cup frame at (0.12, 0, 0.04) m in the TCP frame,
its z axis opposite to the TCP's.

Print settings: 0.2 mm layers, 4 walls, 30 % gyroid for the cup (about 170 g with adapter), as stated for the channel,
3 walls 15 % for the basin and stand.

### Bought

| Item | Qty | Use |
|---|---|---|
| Ball, Ø 36, about 35 g, matte orange, low bounce (or a PLA print, 4 walls, 60 % infill, sanded) | 1 + 1 spare | the ball |
| Riser block 80 tall (aluminium plate stack or plywood), clamps or bolts | 1 | under the right YAM |
| Cable ties 3.6 × 200, double-sided tape (strong, thin), masking tape | 1 pack each | saddles, basin stand, marks |

Tools: kitchen scale (1 g), steel rule, square, calipers, digital angle gauge or spirit level (1°).

## 2. The basin and the riser

1. Clamp or bolt the riser to the table under the right YAM's base position, top level ±0.2°, and bolt the YAM on it
   with its base frame at (500, 140, 80), facing −x.
2. Tape the basin stand to the table with the basin's inner floor centred at (−160, 300); set the basin on it, sides
   along the axes, floor top at 80 ± 2, and tape it down.

## 3. Mounting a tool on its YAM gripper

The tool is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the tool under the hand: the grip block between the open fingertips, its recessed faces towards them; the cup
   upright, its adapter on the side away from the channel; the channel upright and level beside the hand, across the
   table, its outlet end towards −y.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the tool's far end (about 10 N in each direction), the tool must not move in the gripper. The
   channel hangs 200 to the side of the hand: check it with particular care, since it loads the grip with a torque.
5. Check the tool at its start position (SOP section 1, ±3) and level (±1°). If a check fails: open the ties and the
   gripper, seat the block again.

## 4. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Tool masses, with adapter and block | cup and channel as in the site table ± 15 g | kitchen scale |
| Ball | Ø ± 0.5, mass ± 3 g, bounces less than 80 when dropped from 400 onto the table | calipers, scale, rule |
| Channel | floor flat (a straight edge shows no gap over 0.5), the ball rolls its full length without touching the walls when the channel is tilted 10° along its length | straight edge; angle gauge |
| Basin | centre (−160, 300) ± 3, floor top 80 ± 2, rim 140 ± 2 | rule |
| Each tool, start pose | at its SOP position ± 3, level ± 1° | section 3, step 5 |
