# S06: building the task's objects

All sizes in mm. World frame: origin on the table top, x to the robot's left (down the chute), y towards the robot, z
up; z = 0 is the table top. The layout is in `images/layout_top_view.png` (to scale). Nothing in this scene moves by
itself: there is no scene controller.

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `pusher_tool.stl` | 1 (+1 spare) | blue blade, the adapter may be any dark colour | 142 × 165 × 58 | blade frame: origin = the blade's centre, x normal to its pushing faces, z up. The grip block's centre (= the YAM's TCP) is at (−120, 130, 40) |
| `cube_44mm.stl` | 1 (+1 spare) | orange | 44 × 44 × 44 | centre at the origin; the Ø 15, 1 mm deep recess for the black dot is on its −x face |
| `chute.stl` | 1 | grey | 210 × 116 × 138 | world frame: as it stands on the table (x 160 to 370, y −58 to 58) |
| `pocket.stl` | 1 | blue | 130 × 130 × 22 | origin = the pocket's centre (410, 0) at table level |

What the parts make:

- **Pusher tool**: the blade, 8 (x) × 50 (y) × 12 (z), centred at the origin; a side adapter of 12 × 12 bars: one
  along x at y = 130, z = 35 (x −126 to 6), one along y at x = 0, z = 35 (y 13 to 136), and a post at (0, 19) from the
  blade's bottom up to z = 41, which meets the blade's +y end and stands 2 proud of each pushing face (as in the
  simulation); a grip block 32 (x) × 20 (y) × 32 (z) centred 120 behind, 130 beside and 40 above the blade's centre.
  The two 20-apart faces of the block carry 1.5-deep pockets, 28.5 wide, open towards the top and closed 2.7 above the
  block's lower face: the YAM's fingertips (27.4 wide) sit in them. Closed in the pockets the fingers are 17 apart.
- **Cube**: 44, sharp edges. Fill the −x face's recess with a black dot (paint or a 15 mm round sticker).
- **Chute**: a straight run, floor 116 wide, walls 8 thick and 22 above the floor's lined top, inside 100 wide; the
  printed floor's top lies 1 below the run's line from (160, 0, 113) to (360, 0, 10): the 1 mm lining brings it up to
  the line. The high end is cut vertical at x = 160, to butt against the launch surface; the low end lies on the table;
  three triangular ribs and a back plate carry it. Draw (fine permanent marker) ticks every 20 along the slope on the
  top edges of both walls, from the high end.
- **Pocket**: floor 10 thick (its top at z = 10, flush with the chute's lined end), walls 5 thick and 22 above the
  table (12 above the floor), open on −x; the floor starts at x = 360, where the chute's floor ends, and the chute's low
  end lies between the side walls from x = 345 to 360.

### Bought

| Item | Qty | Use |
|---|---|---|
| Orange silicone rubber sheet, 1 mm, self-adhesive (or plain, glued with contact adhesive), 280 × 180 | 1 | launch surface top |
| Cork sheet, 1 mm, self-adhesive, 230 × 100 (and, for tuning, drawing paper 120 g/m² and P400 wet-and-dry abrasive paper) | 1 | chute lining |
| Plywood or MDF, 12 mm: a box 280 × 180 outside, 114 tall (top, four sides), glued and screwed | 1 | launch surface |
| Double-sided tape, table clamps or screws, black paint or 15 mm round black stickers | | assembly |

Tools: kitchen scale (1 g), steel rule, calipers, spirit level or digital angle gauge (0.1°), phone camera at 60 fps
(or faster), a board about 300 × 200 to tilt (for the friction checks).

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle, PLA or PETG (the pusher: PETG preferred). Orientation: as the file is drawn, except
the pusher (its blade's large face on the bed, the adapter up; supports under the bar) and the cube (a face on the bed;
the −x face, with its recess, up).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Pusher tool | 4 | 5 / 5 | 40 % gyroid | under the bars | about 50 g; the pockets must be clean |
| Cube | 3 | 5 / 5 | about 35 % (tune to 50 ± 3 g) | none | faces flat; sand off any elephant's foot so the edges stay sharp |
| Chute | 3 | 4 / 4 | 15 % | none | the floor's top must be flat (lay a straight edge on it: no gap over 0.3) |
| Pocket | 3 | 4 / 4 | 15 % | none | |

## 3. Assembly

1. **Launch surface**: glue and screw the box (top 280 × 180, 12 thick, on four 102-tall sides), stick the rubber
   sheet on its top without bubbles: top at z = 115 ± 1. Place it on its footprint (x −120 to 160, y −90 to 90), level
   within ±0.3°, and fix it to the table (double-sided tape or clamps on its sides).
2. **Chute**: stick the cork on the chute floor between the walls (100 × 225), edge to edge, no bubbles, cut flush at
   both ends. Push the chute's vertical high end against the launch surface's +x side, centred on y = 0; the lined
   floor's top edge must be 2 ± 0.5 below the rubber's top (shim under the ribs if needed). Check the slope with the
   angle gauge on the floor: 27.25° ± 0.3°, level across ± 0.3°. Fix the ribs to the table with double-sided tape.
3. **Pocket**: slide it over the chute's low end (the chute between its side walls), centre at (410, 0), its floor's
   top flush with the chute's lined end (± 0.5: no step up for the cube). Fix it with double-sided tape.
4. **Cube**: mark its start footprint on the rubber with two thin tape corners (x 13 to 57, y −24 to 20).

## 4. Mounting the pusher on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the pusher level under the hand with the grip block between the fingertips, the pockets facing the fingers,
   the blade towards −y of the block (towards the launch surface).
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the blade is level within ±1°; its centre is at (−30, 0, 160) ± 3 and its pushing faces are normal to x
   within ±1°; the gripper opening reads 17 ± 1 mm. Push the blade up, down and sideways with about 10 N: it must not
   move in the fingers. If a check fails, open the gripper, seat the block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

The simulation's frictions: cube on the launch surface 0.65, cube on the chute 0.47 while sliding (it slips just
below the 27.25° slope's tan 0.515, so a sliding cube speeds up at about 0.35 m/s² and reaches about 0.4 m/s at the
low end), and a little above 0.515 at rest.

| Check | Target | How |
|---|---|---|
| Pusher tool mass | 50 ± 10 g | kitchen scale |
| Cube | 44 ± 0.3 on every axis, 50 ± 3 g, black dot on the −x face | calipers; scale |
| Grip on the launch surface | the cube, on a board covered with the same rubber sheet, does not slide before the board is tilted to 30° (friction at least 0.58) | tilt the board slowly with the angle gauge on it, 3 times |
| Tip | the cube on the launch surface, pushed towards +x by the spare pusher held in the hand, its blade 30 above the rubber, tips over its +x lower edge without sliding | 5 times |
| Slide (the chute's lining) | 10 runs: the cube, −x face up, set at the chute's high end and nudged down the slope at about 0.1 m/s, slides to the low end without stopping; its centre covers the last 50 before x = 340 in 6 to 9 frames at 60 fps (0.33 to 0.5 m/s); the cube does not turn more than 10° about the chute's normal | W1 video and the wall ticks. If it stops or is slower: a smoother lining (drawing paper); if it is faster than 0.5 m/s: a rougher one (P400 abrasive paper). Record the lining in `chute.lining` |
| Rest (preferred, as in the simulation) | the cube set down gently, at rest, on the middle of the lined chute stays put or creeps less than 20 mm in 5 s | look |
| Pocket entry | after a slide run, the cube enters the pocket over the flush joint without catching | look |
| Pusher on the YAM | level ±1°, centre (−30, 0, 160) ± 3, does not move under 10 N | section 4, step 4 |
| Layout | launch surface top 115 ± 1, chute high end 2 ± 0.5 below it, slope 27.25° ± 0.3°, pocket centre (410, 0) ± 2 | steel rule, angle gauge |
