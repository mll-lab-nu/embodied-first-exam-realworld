# D04: building the task's objects

All sizes in mm. World frame: origin on the table top, x forward (from the left arm toward the right arm), y to the
left of x, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png` and on the A1 sheet
`print/layout_sheet_A1_1to1.pdf`.

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `tray_body.stl` | 1 | blue | 250 × 250 × 14 | tray frame: origin = centre of the floor's top surface, x across the two tab sides, z up |
| `tray_tab.stl` | 2 | blue | 44 × 60 × 8 | drawn where it sits on the +x side, in the tray frame; the −x tab is the same part turned 180° |
| `ball_36mm.stl` | 1 (+1 spare) | orange | Ø 36 | centre at the origin |
| `basin.stl` | 1 | blue | 210 × 210 × 50 | origin = centre of its outer bottom face |

### Printed from the dimensions below (no STL file: the saddle is fitted to the lab's gripper)

| Part | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| Support fork with its arm, grip block and saddle | 2 | grey | about 177 × 80 × 70 | fork frame: origin = centre of the cradle floor's top surface, +x toward the cradle's open side, z up. Grip block centre (= the YAM's TCP when gripped) at (−120, 0, 40) |

What the parts make:

- **Support fork** (sizes as in the simulation), in the fork frame: a square cradle, inside 70 × 70 (x −35 to 35,
  y −35 to 35), its floor 5 thick (z −5 to 0) and its walls 18 high above the floor's top and 5 thick on three sides
  (−x, +y, −y), open on +x; a 16 × 12 post behind the back wall (x −46 to −40) from z −5 up to 40; a horizontal arm 16
  wide (y) and 12 tall (z 28 to 40) from that post back to the grip block; the grip block, 34 (x) × 30 (y) × 36 (z),
  centred at (−120, 0, 40) (x −137 to −103, z 22 to 58), with the saddle on its top. The YAM's fingers close along y:
  the block's two 34 × 36 faces, 30 apart, carry 1.5-deep recesses shaped like the YAM's fingertip pads (measure them
  on the lab's gripper: about 20 × 20), so that the closed fingertips sit in them (form fit). The saddle is a plate on
  a short post from the block's top, which bears against the underside of the gripper housing between the fingers
  (its height fitted to the lab's gripper), with two slots for cable ties around the housing. With the gripper closed
  on the block (the TCP at the block's centre), the fork frame is at (0.12, 0, 0.04) m in the TCP frame and its z axis
  points opposite to the TCP's z axis (the cradle floor is level when the gripper points straight down).
- **Tray**: inside 200 (x) × 240 (y), walls 5, rim 9 above the floor's top, floor 5. On the floor: an engraved circle,
  radius 45 (line 1.5 wide, 0.6 deep), and a 6 mm cross at the centre; the judges use it to see whether the ball rests
  within 45 of the tray's centre. A tab sticks out from the middle of each 240-long side: 44 beyond the wall (49 from
  the inner wall face) × 60 × 8 thick, its bottom 4 below the floor's top, i.e. 1 above the floor's bottom. Each tab is
  a separate print: its 4-mm lower lip goes under a 20-long stub on the body and is held by two M3 screws.
- **Basin**: open box, inside 200 × 200 × 45 deep, walls and floor 5 (outside 210 × 210 × 50). It stands on the table:
  inner floor top 5 above the table, rim at 50.

### Bought

| Item | Qty | Use |
|---|---|---|
| M3 × 8 countersunk screw (ISO 10642 or DIN 7991), with a 2 mm hex key | 4 (+2 spare) | tabs to tray body |
| M3 hex nut (ISO 4032, 5.5 across flats) | 4 (+2 spare) | tabs to tray body |
| Double-sided tape (strong, thin) | 1 roll | basin to table |
| Cable ties 3.6 × 200 | 1 pack | fork saddles |
| Masking tape | 1 roll | layout sheet to table |
| Black permanent marker, fine | 1 | fill the engraved circle |
| Optional: rubber or plastic ball, Ø and mass as in the site table (± 0.5, ± 2 g), matte orange, not a bouncy super-ball | 1 | instead of the printed ball |

Tools: kitchen scale (1 g), steel rule, calipers, digital angle gauge or spirit level (1°), 3.3 mm drill bit (to clean
holes).

## 2. Printing

Layer height 0.2 mm (ball 0.15 mm), 0.4 mm nozzle, PLA or PETG. No skirt or brim on the tray body. Orientation: as the
file is drawn (its bottom face on the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Support fork | 4 | 5 / 5 | 40 % gyroid | under the arm and the block | PETG; the cradle's bottom flat on the bed; 110–130 g with the saddle and ties (simulation 120 g) |
| Tray body | 3 | 4 / 4 | 30 % gyroid | **only** under the two tab stubs (5 above the bed): "support on build plate only" | needs a 256 × 256 bed (the part is 250 × 250). About 210 g; with the tabs and screws about 250 g |
| Tray tab | 4 | 5 / 5 | 40 % | none | flat, countersunk holes on the bed side (as drawn) |
| Ball | 4 | — | 100 % | tree supports under the lower half | sand off the support marks; about 30 g |
| Basin | 3 | 4 / 4 | 15 % | none | |

## 3. Assembly

1. Clean the four M3 holes in the tray body and the tabs with the 3.3 mm drill bit if a screw does not pass freely.
2. Press an M3 nut into each of the four hexagonal pockets on top of the tray body's two stubs, flat side up, flush.
3. Put a tab under each stub: the tab's thin lip under the stub, the lip's end against the tray wall, the countersunk
   holes facing down. Screw in the M3 × 8 countersunk screws from below and tighten firmly. The screw heads must be
   flush with or slightly inside the tab's bottom face (nothing may stick out below it: the tab bottom rests on the
   fork's cradle floor). Instead of screws you may glue the lap (epoxy or CA glue, clamped); then keep the same fit.
4. Colour the engraved circle and cross on the tray floor with the black marker; wipe the surplus off the floor with
   alcohol, so that only the groove stays black.
5. Tape the layout sheet flat on the table as the SOP says (origin cross on the world origin, +x arrow along the left
   YAM's facing direction).
6. Stand the basin, open side up, on its solid outline on the sheet, its sides along x and y, and fix it with
   double-sided tape; tape the sheet down around the basin so that nothing can slide.
7. Mount the forks (Section 4), move the arms to the start pose, put the tray's tabs into the two cradles and the ball
   against the middle of the tray's +x inner wall.

## 4. Mounting a fork on its YAM gripper

The fork is mounted once, before the trials, and stays mounted. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers fully open.
2. Hold the fork under the hand: the grip block between the open fingertips, its recessed faces towards them (the
   fingers close along world y), the cradle's open side toward the other arm. Left arm: open side toward +x. Right
   arm: open side toward −x. The two open sides face each other.
3. Close the gripper on the block (the lab's usual close command, full force). The fingertips must sit in the
   recesses.
4. Push the saddle against the underside of the gripper housing and pull the two cable ties tight around the housing.
   Pushed by hand at the cradle (about 10 N in each direction), the fork must not move in the gripper.
5. Check the cradle floor: level within ±1° along x and along y (angle gauge on the floor), and its top at z = 96 ± 2
   for the left fork and 2 ± 1 lower for the right fork (measure from the table to the underside of the cradle floor:
   left 91 ± 2, right 2 ± 1 less than the left; the floor is 5 thick), so that the tray slopes slightly towards +x and
   the ball stays at the +x wall. Seen from above, the cradle centre must be over (−75, −20) for the left fork and
   (215, −20) for the right fork, ±3 (the fork outlines on the layout sheet). If a check fails: open the ties and the
   gripper, seat the block again, close.
6. Check that nothing of the fingers or the hand touches the cradle or the tray: the fingers hold only the block, and
   the cradle's back wall is about 60 in front of the block.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Tray mass, with both tabs, screws and nuts | 250 ± 10 g | kitchen scale. If outside, reprint the body with the infill changed: 1 % of infill is about 2.5 g (e.g. 26 % instead of 30 % for 10 g less) |
| Tray tabs | tab bottoms 4 below the floor's top, i.e. 1 above the floor's bottom | stand the tray on a flat table: a 0.7 mm feeler gauge slides under each tab's outer end, a 1.3 mm one does not |
| Ball | Ø as in the site table ± 0.5, mass as in the site table ± 2 g, round, not a bouncy super-ball | calipers in three directions; scale |
| Basin floor | inner floor top 5 ± 1 above the table (rim 50 ± 1) | steel rule: rim height from the table, minus 45 (the inner depth, measured inside) |
| Basin position | centre (70, −250) ± 3, sides along x and y | basin on its outline on the sheet |
| Each fork, start pose | cradle floor top at z = 96 ± 2 (left) and 2 ± 1 lower (right), level ±1°, open sides facing each other, centre over (−75, −20) / (215, −20) ± 3 | Section 4, step 5 |
| Each fork | 120 ± 10 g with its cable ties (the simulation's fork weighs 120 g); no crack between the arm and the cradle or the block; it does not move in the gripper when pushed (Section 4, step 4) | scale; look |
