# D12: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (files in `stl/`, all in mm; each file is one or more closed shells that the slicer merges)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `scoop.stl` | 2 | blue | 237 × 170 × 46 | scoop frame: origin = centre of the floor's top surface, +x towards the open side, z up; the adapter on the −x side |
| `cube_36mm.stl` | 1 (+1 spare) | yellow | 36 × 36 × 36 | centre at the origin |
| `platform.stl` | 1 | brown or natural (any) | 200 × 150 × 65 | origin = centre of its bottom face (on the table); or build it from MDF/plywood |

What the parts make:

- **Scoop** (as in the simulation): a floor 170 × 170, 5 thick, whose top is the scoop's frame; walls 25 high above the
  floor's top and 5 thick on the two sides along x and on the back (−x) side, inside 160 × 160; no wall on the +x
  side, where the floor simply ends 85 from the centre. Adapter: a post 12 wide, 6 inside the back wall, from the floor
  up to 35; over the wall's top it joins a 12 × 12 bar that runs from 12 inside the wall (x −68) back to x −152, 29–41
  above the floor. The bar's rear part (x −152 to −85) is where the clamp bracket holds it; it passes between the
  gripper's open fingers, 5 below the TCP (the TCP is at (−120, 0, 40) in the scoop frame).
- **Cube**: 36 × 36 × 36 with the film (print it at 35.7 to leave room for the film on two opposite faces), sharp
  edges.
- **Output platform**: a rigid block 200 (x) × 150 (y) × 65, top flat; its top is not covered with film (simulation:
  friction 0.4, which bare PLA, PETG, MDF or plywood give).

### Clamp brackets (one per scoop; drawn by the lab to its gripper)

The simulation fixes each scoop rigidly to the gripper's housing, its bar between the open fingers. The real scoops
need a bracket that does the same. We give its requirements, not a print file, because it must fit the lab's gripper
housing:
- it holds the bar's rear end (x −152 to −138 in the scoop frame, clear of the fingertips around x −120) in a 12.2 × 12.2 slot with two M3 screws across it,
  and rises from there, behind the fingers' travel, to a two-part collar that clamps around the gripper's housing above
  the fingers with 2–4 M3 screws (or uses the housing's own threaded holes, if it has any);
- with the bracket closed, the scoop frame sits at (0.12, 0, 0.04) m in the TCP frame (TCP = between the fingertips,
  130 mm beyond the flange: the floor's centre 120 ahead of the TCP and 40 below it, the floor level when the gripper
  points straight down), ±1 mm and ±0.3° (the task allows only 2.1° of tilt in all);
- the open fingers (about 94 apart) do not touch the bar or the bracket anywhere in their travel down to about 20 apart;
- PETG, 5 walls, 50 % infill; at most 50 g.

### Bought

| Item | Qty | Use |
|---|---|---|
| Skived PTFE film tape, 0.1–0.15 mm, silicone adhesive, at least 50 mm wide (e.g. 3M 5490 or 5491, or any PTFE film tape) | 1 roll (about 1.5 m) | low-friction surface on both scoop floors and on all six faces of the cube |
| White paint marker, fine (1 mm) | 1 | marks on the scoop floors and the platform |
| M3 × 16 screws, M3 nuts | 8 + 8 | brackets (2–4 each) |
| Double-sided tape (strong, thin) | 1 roll | platform to table |

Tools: kitchen scale (1 g), steel rule, calipers, square, digital angle gauge (0.1°), craft knife, a clean cloth.

**Friction.** The simulation uses a friction coefficient of 0.05 between the cube and the scoops (and nearly none at the
table): the cube slides when a scoop accelerates or brakes and stays put when it moves steadily. PTFE on PTFE is the
closest common real pair (static about 0.05–0.1). The acceptance check below measures it by the angle at which the cube
starts to slide.

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle. Orientation: as the file is drawn (the scoop's floor on the bed).

| Part | Material | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|---|
| Scoop | PETG | 4 | 4 / 4 | about 60 % (tune for the mass) | under the bar only | 200 ± 15 g with film; the floor flat within 0.3 mm (check with the steel rule on edge) |
| Cube | PLA | 3 | 4 / 4 | about 45 % (tune for the mass) | none | 35 ± 3 g with film |
| Platform | PLA or PETG | 3 | 4 / 4 | 10 % | none | or an MDF/plywood box of the same size |

## 3. Assembly

1. Sand each scoop floor's top lightly flat (P240) if it has ridges; wipe it with isopropyl alcohol.
2. Cover each scoop floor with PTFE film in strips laid along x (the sliding direction), edges butted without overlap or
   gaps, from the back wall to the open edge; trim flush with the open edge; press out every bubble. Wrap the open
   edge by 3 mm under the floor, so that the cube does not catch on it.
3. Cover the cube's six faces with PTFE film squares, 35 × 35, edges flush, no overlap.
4. With the white marker draw on the film (thin lines; they do not change the sliding): on the left scoop, the cube's
   start square (36 × 36, centre 40 from the scoop's centre towards the open edge, on the centre line); on both scoops, a
   130 × 130 square around the scoop's centre (the 65 mm zone of states 2 and 4).
5. Fix the platform to the table on its outline (double-sided tape), its 200 sides along x. On its top draw a circle of
   radius 65 around its centre (180, −220) (state 5).
6. Mount the scoops (section 4), move the arms to the start pose, put the cube on its square.

## 4. Mounting a scoop on its gripper

The scoops are mounted once, before the trials, and stay mounted. The grippers are NOT part of the AI's action: the
driver keeps them fully open.

1. Move the arm to its start pose (SOP), gripper pointing down, fingers fully open.
2. Slide the scoop's bar between the open fingers from behind, the open side towards the other arm (left scoop: open
   side +x; right scoop: open side −x).
3. Close the bracket's collar around the housing and the slot around the bar; tighten the screws.
4. Check with the angle gauge on the floor: level within ±0.5° along x and along y. Check the positions: left floor
   centre (−15, −40) ± 3 with its top at z 120 ± 2; right floor centre (175, −40) ± 3 with its top 3 ± 1 below the
   left one's; the gap between the open edges 20 ± 3. Pushed gently by hand, a scoop does not move on its gripper.
5. Command each gripper closed to 20 mm and open again (once, before the trials): the fingers must not touch the bar
   or the bracket.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Scoop mass, with film and adapter | as in the SOP's objects table | kitchen scale |
| Cube | 36 ± 0.5 each way with film, 35 ± 3 g | calipers, scale |
| Sliding angle | the cube, laid on a scoop floor (scoop off the robot, on a board), starts to slide when the floor is tilted by 3° to 6° (friction about 0.05–0.10); at 2° it stays put | angle gauge on the board, tilt slowly, 5 times; clean or replace the film if it sticks above 6° |
| Scoops at the start pose | as section 4, step 4 | steel rule, angle gauge |
| Clearance | the open fingers touch neither scoop | look |
