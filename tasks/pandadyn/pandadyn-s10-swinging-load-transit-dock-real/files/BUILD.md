# Building the S10 objects

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, x away from the robot, y to the
robot's left, z up. The stand, the obstacle and the dock are placed on the layout sheet
`print/layout_sheet_A2_1to1.pdf`; `images/layout_top_view.png` shows the whole scene from above.

What you build:
- the **carrier**: a bar (120 × 30 × 18) with a pendulum (a 12 × 12 rod and a 44 mm ball) hanging under its centre on
  an M3 screw running in two small ball bearings; the pendulum swings only along the bar's length;
- the **stand**: two 2020 aluminium posts in a printed base, each with a printed ledge head on top; the bar's two ends
  rest on the two ledges (top 351 above the table) at the start;
- the **obstacle** (orange box) and the **dock** (blue open box), taped to the table.

## 1. Parts list

Printed (`stl/`; every file is already turned the way it should lie on the print bed):

| File | Qty | Colour |
|---|---|---|
| `stl/carrier_bar.stl` | 1 (+1 spare) | matte blue-grey |
| `stl/pendulum_rod.stl` | 1 (+1 spare) | grey |
| `stl/pendulum_ball.stl` | 1 (+1 spare) | matte orange |
| `stl/ledge_head.stl` | 2 | any neutral colour (grey or black) |
| `stl/stand_base.stl` | 1 | any neutral colour |
| `stl/obstacle.stl` | 1 | matte orange |
| `stl/dock.stl` | 1 | matte blue |

Bought (per carrier, plus one stand):

| Part | Qty | Note |
|---|---|---|
| M3 × 25 button-head hex-socket screw, ISO 7380 (head ≤ 5.7 mm across, ≤ 1.65 mm tall) | 1 | the hinge axle. Not a cap-head (DIN 912) screw: its taller head sticks out past the bar's side faces |
| M3 nyloc nut, DIN 985 (5.5 mm across flats, 4 mm tall) | 1 | sits in a hexagonal pocket in one lug |
| 683ZZ ball bearing, 3 × 7 × 3 mm | 2 | pressed into the rod's top; needed to pass the free-swing check (c) |
| 2020 aluminium extrusion, slot 6 | 2 pieces, each **345.0 mm** long | both ends cut square; the two pieces equal within 0.3 mm |
| M5 × 10 button-head screw | 4 | clamp the posts in the base and the heads on the posts |
| M5 drop-in (roll-in) T-nut for 2020, slot 6 | 4 | |
| Double-sided carpet tape | | under the stand base, the obstacle and the dock |
| 5-minute epoxy or thick CA glue | | rod into ball |

Tools: 2 mm and 3 mm hex keys, kitchen scale (1 g or better), steel rule, small spirit level, fine black permanent
marker, a vice or clamp to press in the bearings, a 3 mm drill bit (by hand, to clean holes).

## 2. Print settings

PLA (PETG also works). 0.4 mm nozzle, 0.2 mm layers. 4 walls and 5 top / 5 bottom layers unless stated. The weights
are what the slicer should report for PLA; change the infill until it does.

| Part | Face on the bed (as in the file) | Infill | Supports | Slicer weight |
|---|---|---|---|---|
| carrier_bar | the bar's top face; the two lugs point up | about 50 % gyroid | none | 50–55 g |
| pendulum_rod | one side face, so the bearing pockets are vertical | 100 % | none | about 25 g |
| pendulum_ball | the small flat spot (0.5 mm) at the bottom; the square socket faces up | about 50 % gyroid | tree supports from the build plate only, under the lower half; none in the socket | 32–35 g |
| ledge_head (×2) | the ledge's top face (the post socket opens upward) | 40 % | none | about 25 g |
| stand_base | the plate's underside | 25 % | none | about 130 g |
| dock | the floor (open top up) | 15 % | none | about 190 g |
| obstacle | the top face (the open bottom faces up) | walls only: the walls are 3 mm, set at least 8 walls or 100 % | none | about 190 g |

After printing: remove supports, then push the M3 screw through the two lug holes of the bar and through the rod's
top. If it sticks, clean the hole with the 3 mm drill turned by hand.

## 3. Assembly

Carrier
1. Press one 683ZZ bearing into each side of the rod's top hole, pressing on the outer ring only (vice or clamp, with a
   flat plate), until it is flush with the rod's face. If a bearing is loose, fix it with a drop of CA on its outer
   ring only; keep glue out of the bearing.
2. Put epoxy in the ball's square socket and push the rod's plug in until the rod's 12 × 12 end sits on the flat seat
   inside the ball. Check: from the centre of the axle hole to the ball's far side = 171.5 ± 1 (= 150 to the ball's
   centre + 21.5: the ball's far side has a 0.5 mm flat). Keep the rod straight while the glue cures.
3. Trace the engraved centre groove on each long side face of the bar (the 120 × 18 faces) with the black marker, so the
   cameras can see the bar's centre.
4. Weigh: the bar together with its screw and nut, and the rod + ball with the bearings in. See check (b).
5. Press the nyloc nut into the hexagonal pocket of one lug, nylon ring facing out.
6. Put the rod's top between the two lugs (any way round), line up the holes, and push the screw in from the lug
   without the pocket, through both bearings, into the nut. Turn it with the 2 mm key until the head just touches the lug.
   Stop there: the lugs must not be pulled onto the rod. The rod has about 0.5 mm free play on each side and must swing
   without any rub. Screw head and nut stay inside the bar's 30 mm width, so the fingers touch only the bar.

Stand
7. Cut the two 2020 posts to 345.0 mm, ends square, and deburr them. Both must be equal within 0.3 mm.
8. Put two M5 T-nuts into the same slot of each post (drop in, turn a quarter): one about 30 mm from the bottom end,
   one about 15 mm from the top end.
9. Put the stand base on a flat table. Push each post down through a sleeve of the base until it stands on the table
   (the sleeves are open at the bottom), turn it so the T-nut slot faces the sleeve's screw hole, and turn an M5 × 10
   through the hole into the T-nut, only finger-tight for now (step 11 tightens it). The screw holes face the rear (−y):
   the plate reaches 50 mm behind the posts and only 30 mm in front of them.
10. Push a ledge head onto each post's top until the post touches the inside of the head's roof. Turn the heads so both
    ledges point forward (+y, the side opposite the base's screw holes) and are parallel. Tighten an M5 × 10 through
    each head's screw hole (at the back of the head) into the upper T-nut. Post bottom on the table + 345 post + 6 roof
    = ledge top at 351.

On the table
11. Tape the layout sheet as the SOP says. Put carpet tape under the stand base and press it onto its outline on the
    sheet (posts at x = −83 and 23, y = −215; the ledges point toward +y). Then push each post down until it stands on
    the sheet and tighten its lower M5 screw: the tape under the base must not lift the posts (ledge tops at 351).
12. Tape the obstacle (open side down) on its outline and the dock (open side up) on its outline.
13. Put the carrier on the ledges, bar along x: the pendulum hangs between the two ledges and swings along x; each bar
    end overhangs its ledge by 3 mm, and the bar's front face (+y) is 7 mm beyond the ledge tips. The bar's centre is
    then at (−30, −140, 360). With the robot at its start pose, bring the carrier in from +y under the open fingers (SOP
    section 1, "Setting the scene").

## 4. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Ledge height and level.** Measure from the table (the sheet) to the top of each ledge, at the ledge tip:
    351 ± 1 mm for both. Put the spirit level on the bar while it rests on the ledges: the bubble is centred.
    Too low: put a thin shim under that post (loosen the base screw first). Too high: file the post's bottom end.

(b) **Masses** (kitchen scale): bar with its screw and nut 55 ± 5 g (50–60 g); rod + ball with both bearings, glue
    cured, 60 ± 5 g (55–65 g). The slicer weights of section 2 give about 52–57 g and 59–62 g. If not, reprint the
    bar or the ball with the infill changed: 10 % of infill is about 5 g on the bar and 4 g on the ball.

(c) **Free swing.** Put the carrier on the ledges and hold the bar still (a 500 g weight on it, or press both ends
    down with two fingers). Hold a ruler behind the ball, pull the ball 40 mm to one side along x, and let it go
    without pushing. After 20 s the ball must still swing more than 10 mm to each side of its rest position (film it
    against the ruler if unsure). If it fails: the screw is too tight (back it off a quarter turn), a bearing is not
    flush or rubs, or the rod rubs a lug.

(d) **Hanging position.** With the carrier on the ledges and the ball still: the ball's bottom is 176.5 ± 2 mm above the
    table, straight under the bar's centre marks (ball centre at z = 198).
