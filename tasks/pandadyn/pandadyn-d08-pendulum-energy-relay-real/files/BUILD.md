# D08: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `paddle.stl` | 2 | blade blue, the rest grey (or all blue, the adapter painted grey) | 158 × 140 × 126 | tool frame: origin = blade centre, +x = the blade normal pointing away from the arm's own base, z up. The YAM TCP is at (−120, 0, 40) |
| `pendulum_rod.stl` | 1 | grey | 30 × 18 × 233 | origin = the hinge axis (the axle's centre line), the axle bore along y, the rod hanging down along −z |
| `pendulum_ball.stl` | 1 (+1 spare) | orange | Ø 52 | origin = the hinge axis, as the rod: the ball's centre at (0, 0, −220) |
| `bearing_block.stl` | 1 | grey or black | 40 × 30 × 40 | origin = the hinge axis; the block spans y 14 to 44 |

What the parts make:

- **Paddle**: the blade (12 thick along x, 140 wide along y, 50 tall), a 12 × 12 bridge from the post to the blade's
  back face (x −64 to −6, z 9 to 21), a post (x −76 to −64, z −5 to 35), a bar (x −152 to −58, z 29 to 41) that runs
  between the open fingertips under the TCP, and a riser tab (x −140 to −100, 12 thick along y, from the bar's top up to
  z = 101) that goes up between the open fingers to the bracket. As in the simulation, the bar is at the TCP's height and
  the fingers stay open around it: closed below about 12 they would touch it.
- **Pendulum**: rod 18 × 18 with a hub Ø 30 × 18 around the axle bore (Ø 8.2); its end seats on the floor of the ball's
  socket (18.4 × 18.4, 26 deep), so that the ball's centre is 220 below the axle's centre line.
- **Bearing block**: two pockets Ø 22.1 × 7.2 for 608 bearings at its two y faces, a Ø 12 clearance bore between them,
  and an M6 hole from the top for a T-nut in the arm.

### Bought

| Item | Qty | Use |
|---|---|---|
| 2020 aluminium extrusion (20 × 20, slot 6), cut to 330 and 156 | 1 + 1 | post and arm |
| 2020 corner bracket with T-nuts and M5 screws | 2 | arm on top of the post, post on the foot plate |
| Aluminium plate 120 × 120 × 10 (or 15 mm plywood) with a centre M5 hole | 1 | foot plate |
| C-clamps (or bolts into the table) | 2 | foot plate to the table |
| 608 ball bearing (8 × 22 × 7), open or with the seals removed and degreased, light oil | 2 | the hinge |
| Steel shaft Ø 8 h6 × 64 | 1 | axle |
| Shaft collar Ø 8 | 1 | holds the axle at the block's +y face |
| M6 × 12 screw and an M6 T-nut for 2020 | 1 | bearing block under the arm |
| Two-part epoxy | 1 | hub on the axle, rod in the ball |
| 5 mm foam board, A3 | 1 (+1) | the angle board's backing |
| Double-sided foam tape (strong) | 1 roll | angle board on the post |
| Bracket parts for the paddles: see section 4 | 2 | each paddle to its gripper housing |

Tools: kitchen scale (1 g), steel rule, calipers, spirit level or digital angle gauge (0.5°), plumb line.

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle, PETG (paddles) or PLA. Orientation: paddle with the blade's front face (x = +6) on
the bed, the adapter growing upwards; rod standing on its hub's flat side (y = −9 face down); ball socket up, with a
brim; bearing block on its +y face.

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Paddle | 4 | 5 / 5 | 40 % gyroid | under the post and the bar's overhangs only | about 90–110 g; the bracket adds the rest of the site's paddle mass |
| Pendulum rod | 3 | 4 / 4 | 15 % | none | about 25–30 g; the bore must take the axle with a light push |
| Pendulum ball | 3 | 4 / 4 | 30–60 % | tree supports under the lower half | about 45 g; pick the infill so that rod + ball + hub reach the site's pendulum mass (75 ± 5 g) |
| Bearing block | 4 | 5 / 5 | 60 % | none | the bearings press in by hand |

## 3. Assembly

1. Fix the foot plate's centre on (120, 160) with its sides along x and y, clamped to the table. Stand the 330 post on
   it with a corner bracket; check it with the level: vertical ±0.5°, its centre at (120, 160) ± 3.
2. Put the 156 arm on top of the post along y, its −y end at y = 14 (it reaches to y = 170, over the post), joined with
   a corner bracket; its top face level ±0.5°, at z = 360.
3. Press the two bearings into the block. Screw the block under the arm's −y end with the M6 screw into a T-nut: its
   faces at y = 14 and 44, the bore's centre line at x = 120 ± 1, z = 320 ± 1 (measure from the table to the bore's
   centre).
4. Slide the axle through both bearings from the −y side so that 26 stick out on that side (y −12 to 14) and put the
   shaft collar on it against the bearing at the +y face, leaving no end play.
5. Push the rod's hub onto the axle's free end, flush with the axle's end (hub y −9 to 9; axle end at y = −12 sticks out
   3), the rod hanging down. Glue it with epoxy; while the glue sets, the rod hangs plumb (a plumb line along it).
6. Glue the rod into the ball's socket (epoxy), its end on the socket's floor. When set: the ball's centre is
   220 ± 1 below the axle's centre line, i.e. its bottom 74 ± 1 above the table.
7. Laminate the angle board print on the foam board. Tape the board on the post's −y face, its front face at y = 146,
   its lower edge on the foot plate (z = 10), its left edge at x = −28.5; the lines' meeting point (the cross) at
   x = 120 ± 1, z = 337.5 ± 2, the 0° line vertical (plumb line).
8. Mount the paddles (section 4).

## 4. Mounting a paddle on its YAM gripper

The paddle is fixed once, before the trials, and stays fixed; the gripper is not part of the AI's action (the driver
holds it fully open and ignores its value).

1. Make one bracket per gripper that clamps the gripper's housing (above the fingers' travel) and holds the paddle's
   riser tab rigidly, e.g. a two-part printed collar around the housing closed with 2 × M3 screws and nuts, with a
   pocket for the riser tab and 2 × M3 screws through the tab (drill the tab Ø 3.2). Its shape depends on the lab's
   gripper housing; it must not touch the fingers anywhere in their travel. Cut the riser tab shorter if the bracket
   needs it. Mass: the paddle with its bracket within the site's paddle mass ± 20 g (≤ 260 g).
2. Move the arm to its start pose (SOP), gripper pointing down, fingers fully open.
3. Clamp the bracket on the housing with the paddle: the bar between the open fingertips along the TCP's x axis, the
   blade 120 ahead of the TCP (on the side away from the arm's own base) and its centre 40 below the TCP, the blade's
   width along the fingers' closing direction (world y). Left arm (`yam-0`): blade normal +x. Right arm (`yam-1`):
   blade normal −x. The two blades face each other.
4. Check, arm at its start pose: blade centre at (−40, −20, 100) for the left and (280, 20, 100) for the right, ±3
   (from the table and the tape marks); blade upright ±1° (angle gauge on its face) and its faces normal to x ±1°;
   nothing of the fingers touches the bar, post or riser; pushing the blade by hand (about 10 N) moves it by less than
   1 mm against the hand.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Pendulum mass (rod, hub, ball; without the axle) | site value ± 5 g (75 ± 5 g) | weigh rod and ball before gluing them to the axle, plus the glue (about 1 g) |
| Hanging position | ball centre at (120, 0, 100) ± 2: ball bottom 74 ± 2 above the table, straight under the axle's centre | steel rule; plumb line from the axle |
| Free swing | released from the 10.3° line (no push), the rod still passes the 3.2° lines on both sides after 10 s | film it with W1, count frames |
| Swing plane | the ball swings along x only: its y moves less than 2 at the 10.3° line | W2, or a rule under the ball |
| Angle board | lines meet at x = 120 ± 1, z = 337.5 ± 2; 0° line plumb; scale bar 100 ± 0.5 | rule, plumb line |
| Each paddle, start pose | blade centre as in section 4 step 4, ± 3; upright and normal to x, ± 1°; no play | section 4, step 4 |
| Each paddle | within the site's paddle mass ± 20 g; no crack at the bridge or the post | scale; look |
