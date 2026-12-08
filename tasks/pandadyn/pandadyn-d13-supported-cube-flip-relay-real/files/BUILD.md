# D13: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (files in `stl/`, all in mm; each file is one or more closed shells that the slicer merges)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `tray.stl` | 1 | light grey | 250 × 250 × 17 | tray frame: origin = centre of the floor's top surface, z up, x towards the side away from the left arm (the adapter's side is −x) |
| `tray_adapter.stl` | 1 | grey | 44 × 30 × 46 | in the tray frame, where it sits on the −x wall |
| `pusher.stl` | 1 | grey | 156 × 50 × 47 | pusher frame: origin = centre of the plate, x = the face normal (towards the face), z up |
| `cube_44mm.stl` | 1 (+1 spare) | white | 44 × 44 × 44 | centre at the origin |

What the parts make:

- **Tray**: inside 240 × 240, floor 5 thick, walls 12 high above the floor's top and 5 thick on all four sides.
  Needs a 256 × 256 bed (the part is 250 × 250).
- **Tray adapter** (as in the simulation): a post 12 wide that stands 6 inside the −x wall, from the floor up to 35;
  over the wall's top it joins a bar 12 × 12 that runs from 12 inside the wall (x −108) back to x −152, 29–41 above
  the floor; a 6-thick plate, 30 wide, covers the wall's outside face, so that the wall is clamped between the post
  and the plate. The bar's rear part (x −152 to −125) is where the clamp bracket holds it; it passes between the
  gripper's open fingers, 5 below the TCP.
- **Pusher** (as in the simulation): a plate 8 thick (x), 50 wide (y) and 12 tall (z); a 12 × 12 bridge from the back
  of the plate (x −4 to −64) at the plate's height; a 12 × 12 post at x −70 from z −6 up to 35; a 12 × 12 bar from
  x −152 to −58 at z 29–41, which passes between the open fingers, 5 below the TCP (the TCP is at (−120, 0, 40) in the
  pusher frame).
- **Cube**: 44 × 44 × 44, sharp edges (no chamfer; at most 1 mm radius after sanding).

### Clamp brackets (one per tool; drawn by the lab to its gripper)

The simulation fixes each tool rigidly to the gripper's housing, its bar between the open fingers. The real tools need
a bracket that does the same. We give its requirements, not a print file, because it must fit the lab's gripper
housing:
- it holds the bar's rear end (x −152 to −125 in the tool frame) in a 12.2 × 12.2 slot with two M3 screws across it,
  and rises from there, behind the fingers' travel, to a two-part collar that clamps around the gripper's housing above
  the fingers with 2–4 M3 screws (or uses the housing's own threaded holes, if it has any);
- with the bracket closed, the tool frame sits at (0.12, 0, 0.04) m in the TCP frame (TCP = between the fingertips,
  130 mm beyond the flange; for the tray: its floor centre 120 ahead of the TCP and 40 below it, the floor level when
  the gripper points straight down), ±1 mm and ±0.5°;
- the open fingers (about 94 apart) do not touch the bar or the bracket anywhere in their travel down to about 20 apart;
- PETG, 5 walls, 50 % infill; at most 50 g.

### Bought

| Item | Qty | Use |
|---|---|---|
| Self-adhesive rubber sheet, black, matte, 0.5–1 mm thick (EPDM, SBR or natural rubber), at least 240 × 240 | 1 | tray floor liner (grip for the cube: it must tip, not slide, when pushed near its top) |
| Matte vinyl sheet, red and blue (or matte paper squares glued with spray adhesive) | 1 each | the cube's red and blue faces |
| Thin white paint marker | 1 | the cube's start marks on the liner |
| M3 × 16 screws, M3 nuts | 8 + 8 | adapter to tray wall (2), brackets (2–4 each) |
| Two-part epoxy | 1 | adapter to tray wall |

Tools: kitchen scale (1 g), steel rule, calipers, square, digital angle gauge or spirit level (1°), 3.2 mm drill.

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle, PLA or PETG (PETG for the tools and brackets). Orientation: as the file is drawn
(the tray's bottom face on the bed; the cube on a face).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Tray | 3 | 3 / 3 | 10 % gyroid | none | about 160 g; flat within 1 mm over its floor (check with the steel rule) |
| Tray adapter | 5 | 5 / 5 | 60 % | under the bar | |
| Pusher | 5 | 5 / 5 | 60 % | under the bar | at most 60 g |
| Cube | 3 | 4 / 4 | about 40 % (tune for the mass) | none | 50 ± 3 g in PLA; 1 % of infill is about 1 g |

## 3. Assembly

1. Drill two 3.2 mm holes through the tray adapter's outer plate and the tray's −x wall, 10 either side of the wall's
   middle, 6 above the floor. Glue the adapter on with epoxy (post inside, plate outside, bar over the wall's top), put
   in the two M3 screws with their nuts inside the tray, and let it cure.
2. Cut the rubber liner to 240 × 240 (a snug fit between the walls), cut a 13 × 8 notch for the post, and stick it on
   the floor without bubbles. With the white marker draw two thin lines on it: a line along x through the tray's
   centre, and a 44 × 44 square whose centre is 20 to the +x side of the tray's centre (the cube's start).
3. Check the mass of the tray with liner and adapter (target as in the SOP, ± 15 g); adjust the tray's infill if needed.
4. Cover two adjacent faces of the cube (they share an edge) with the vinyl: one red, one blue, each a 42 × 42 square
   centred on its face. Leave the other four faces white.
5. Mount the tools (section 4), move the arms to the start pose, put the cube on its square.

## 4. Mounting a tool on its gripper

The tools are mounted once, before the trials, and stay mounted. The grippers are NOT part of the AI's action: the
driver keeps them fully open.

1. Move the arm to its start pose (SOP), gripper pointing down, fingers fully open.
2. Slide the tool's bar between the open fingers from behind, the tool's frame towards the other arm (tray: floor
   centre on the +x side of the left gripper; pusher: plate on the −x side of the right gripper, its face towards −x).
3. Close the bracket's collar around the housing and the slot around the bar; tighten the screws.
4. Check: the tray's floor level within ±1° in x and in y; its centre at (40, −35, 80) ± 3 (floor top 80 ± 2 above
   the table, i.e. its underside 75 ± 2); the pusher's centre at (200, 20, 140) ± 3, its face vertical and towards −x
   ±2°. Pushed gently by hand, neither tool moves on its gripper.
5. Command each gripper closed to 20 mm and open again (once, before the trials): the fingers must not touch the bar
   or the bracket.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Tray mass, with liner and adapter | as in the SOP's objects table | kitchen scale |
| Cube | 44 ± 0.5 each way, 50 ± 3 g, red and blue faces adjacent | calipers, scale |
| Liner grip | on the level tray, a push with a finger near the top edge of the cube's face tips it over; a push near the bottom slides it | by hand, 5 times each |
| Tools at the start pose | as section 4, step 4 | steel rule, angle gauge |
| Clearance | the open fingers touch neither tool | look |
