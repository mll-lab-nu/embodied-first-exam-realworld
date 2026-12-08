# S03: building the task's objects

All sizes in mm. World frame: origin on the air table's top surface, x forward (away from the robot), y to the
robot's left, z up; z = 0 is the air table's top surface. The layout is in `images/layout_top_view.png` (to scale).

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `paddle_tool.stl` | 1 (+1 spare) | blue paddle, the adapter may be any dark colour | 142 × 100 × 77 | paddle frame: origin = the paddle's centre, x normal to its faces, z up. The grip block's centre (= the YAM's TCP) is at (−120, 0, 40) |
| `puck.stl` | 1 (+1 spare) | orange | 44 × 44 × 24 | origin = centre of its bottom face |
| `blocker_bar.stl` | 1 | blue | 104 × 133 × 133 | origin = the bar's bottom centre; the stem's flange on top, square to x and y; the bar turned −34.4° about z |
| `blocker_carriage.stl` | 1 | any | 60 × 40 × 24 | origin = centre of its bottom face; bores along y at x = ±20, 13 above the bottom |
| `rod_hanger.stl` | 2 | any | 70 × 20 × 30 | origin = centre of its top face (against the beam); rod bores along y at x = ±20, 15 below the top |
| `cradle_wall.stl` | 2 | any dark colour | 50 × 16 × 8 | origin = the wall's inner bottom edge, middle |
| `striker.stl` | 1 | grey | 30 × 40 × 187 | origin = centre of the head; the pivot bore (608 bearing) 163 above it |

What the parts make:

- **Paddle tool**: the paddle 12 (x) × 100 (y) × 50 (z); a bridge 12 × 12 from its back face (x −44 to −6, z 9 to 21)
  to a post 12 × 12 (x −56 to −44, z −5 to 35), and a bar 12 × 12 (x −132 to −38, z 29 to 41) back to a grip block
  32 (x) × 20 (y) × 32 (z) whose centre is 120 behind and 40 above the paddle's centre. The two 20-apart faces of the
  block carry 1.5-deep pockets, 28.5 wide, open towards the top and closed 2.7 above the block's lower face: the YAM's
  fingertips (27.4 wide) sit in them. Closed in the pockets the fingers are 17 apart.
- **Blocker**: the bar is a closed shell (1.2 mm walls) 30 × 140 × 62 with a column inside under its stem; the hollow
  stem rises to a flange 71 above the bar's top, screwed under the carriage (4 × M3). The carriage carries two LM8UU
  ball bushings (pressed in) on the two rods. Bar, stem, carriage and bushings together: about 110 g.
- **Striker**: a pendulum arm 12 × 20 with a 608 bearing in its upper hub, on an 8 mm shaft (an M8 bolt) through a
  bracket on its post; the head 30 × 40 × 20 has a pocket for 30 g of steel (two M8 nuts, glued), about 50 g in all.

### Bought

| Item | Qty | Use |
|---|---|---|
| Aluminium plate 820 × 700 × 6 (or cast acrylic 8 mm), flat within 0.3 mm | 1 | air table top |
| Plywood 12 mm: plenum box 800 × 680 × 50 inside, with 3 internal ribs as plate supports | 1 set | air table plenum |
| 12 V DC centrifugal blower (about 30–40 m³/h, ≥ 500 Pa), 12 V 5 A supply, speed controller | 1 | air supply |
| Cast acrylic, opaque, 16 × 70: green 200 long; grey 340 long; orange 20 × 70 × 200 (backstop) | 3 | rails |
| 8 mm steel rod (hardened, h6), 390 long | 2 | blocker rods |
| LM8UU linear ball bushing | 2 | blocker carriage |
| 8 mm shaft collar | 1 | start collar on the +x rod |
| Polyurethane foam pad 30 × 30 × 10 | 1 | the blocker's stop at 170 mm |
| 608 ball bearing, M8 × 40 bolt, washers, nyloc nut | 1 set | striker pivot |
| 2020 aluminium extrusion: 450 (overhead beam), 2 × 200 (overhead post, striker post), 2 × 100 (sensor posts); corner brackets; weighted feet or clamps | 1 set | posts and beam |
| Through-beam photoelectric sensor pair, M18, range ≥ 1 m, NPN "dark-on" output, 12–24 V | 1 | the beam |
| Arduino Uno or Nano, MG90S servo, 5 V 2 A supply, push button, LED with 330 Ω, small box | 1 set | scene controller |
| Smooth tape (PTFE or polyester), 50 mm | 1 | over the air holes under the cradle |
| M3, M4, M5 screws, T-nuts, epoxy | | assembly |
| Riser: rigid frame 200 × 200 (at least), top level with the air surface (±1), the YAM's base bolted on | 1 | robot base |

Tools: kitchen scale (1 g), steel rule, calipers, digital angle gauge (0.05°), drill press with a 1 mm drill, phone
camera at 60 fps (or faster).

## 2. The air table

1. Drill the plate with 1 mm holes on a 20 mm grid over its whole area, 20 mm from its edges (about 1400 holes);
   deburr the top side flat (a fine sanding block) so that no hole edge stands up.
2. Build the plenum: a closed plywood box, inside 800 × 680 × 50, three ribs across it to support the plate (each with
   large holes so that air passes), sealed with silicone. The blower's outlet enters through the bottom near one
   corner, behind a baffle (a 150 × 150 plate 20 mm above the inlet) so that the air spreads.
3. Screw the plate on the box (M4 every 100 mm around the edge, foam tape between them as a seal). Place it on the lab
   table so that its top surface spans x −200 to 620, y −360 to 340, and level it with shims to ±0.05° in x and y.
4. Bolt the riser beside the −x edge so that the YAM's base frame is at (−300, −80, 0): its mounting face level with
   the plate's top (±1).
5. With the blower on, a puck set down anywhere must float, and a puck pushed off at about 0.3 m/s must cross the table
   without visibly slowing and without swerving. Set the blower's speed to the lowest that does this (less noise, less
   drift).
6. Cover the holes under the cradle (x 460 to 510, y −139 to −91) with one layer of smooth tape: the puck rests there
   without floating until the striker hits it.

## 3. Rails, blocker, striker, beam

1. **Rails.** Drill two M5 holes into the underside of each acrylic bar, tap them, and screw the bars to the plate from
   below at the positions of SOP §1 (the green return rail at x −148 to −132, the grey bank rail at y −238 to −222, the
   orange backstop at x 510 to 530). Seal around the screws so the plenum stays closed.
2. **Blocker.** Stand the 200 mm overhead post at (290, 420) beyond the plate's +y edge and bolt the 450 mm beam on its
   top along −y, its underside at z = 163 (shim the post), its centre line at x = 290. Screw the two rod hangers under
   the beam at y = −20 and y = 320 (M5 into T-nuts) and slide the rods through them, the rods at x = 270 and 310,
   z = 148, level within 0.1°. Put the carriage on the rods before the second hanger. Screw the bar's flange under the
   carriage: the bar's bottom 2 ± 0.5 above the plate, its centre at (290, 60) when the carriage's −y face is at y = 40.
   Fix the shaft collar on the +x rod against the carriage's −y face (the start: the carriage cannot move further
   towards −y). Glue the foam pad on the +x rod's hanger side so that the carriage stops on it after 170 mm. Put a red
   mark (paint, 2 mm wide) around the +x rod at y = 105 (65 mm beyond the carriage's start). Check: pushed by a finger
   to about 0.2 m/s, the carriage runs freely to the foam pad and stays there (no visible bounce back).
3. **Cradle and striker.** Screw the two cradle walls on either side of the puck's mark (inside faces at y = −139 and
   −91, x 460 to 510). Stand the striker post at (565, −155), its bracket carrying the pivot bolt along y at
   (522, −115, 176); hang the striker on it: at rest its head hangs at x 507 to 537, z 3 to 23, and just touches a puck
   centred at (485, −115). Mount the MG90S on the post's bracket so that its horn, at `LATCH_DEG`, holds the striker's
   arm swung back by about 15° (head towards +x), and at `RELEASE_DEG` clears it. A screw in the bracket under the
   cocked arm is the cocking stop: it sets the angle, hence the puck's speed (SOP §3, "Striker calibration").
4. **Beam.** The two 100 mm sensor posts at (80, −400) and (80, 380), beyond the plate's edges; the emitter on one and
   the receiver on the other, their axes at z = 45 ± 3 (above the plate's top), aimed at each other along y. With the
   robot at its start pose the receiver must see the beam (its LED shows it).

## 4. The scene controller

Wire it as the header of `tools/scene_controller.ino` says (beam receiver's output on pin 2, ARM button on pin 6, LED
on 13, servo on 9; the sensors on their own 12–24 V supply with a common ground) and upload it with the Arduino IDE.
The program in this folder already holds this task's constants:

| Constant | Value | Why |
|---|---|---|
| `USE_RELEASE`, `USE_STAGE` | true, false | the striker only |
| `RELEASE_DELAY_MS` | 100 | the site table's `controller.release_delay_s` × 1000 |
| `RELEASE_HOLD_MS` | 400 | the horn swings back to `LATCH_DEG` after the striker has passed, ready for the next cocking |
| `LATCH_DEG`, `RELEASE_DEG` | set in the dry run so that the horn holds the cocked arm and then fully clears it | |

With the striker released, the puck rolls off the taped patch and floats towards −x: it passes x = 230 about 1 s after
the beam fired (0.1 s delay, about 0.2 s of the striker's swing, about 0.7 s of sliding).

## 5. Mounting the paddle tool on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the paddle upright under the hand with the grip block between the fingertips, the pockets facing the fingers,
   the paddle on the +x side of the block.
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the paddle is upright within ±1°, its faces normal to x within ±1°; its centre is at (30, −200, 45) ± 3; the
   gripper opening reads 17 ± 1 mm. Push the paddle's edge forwards, backwards and sideways with about 10 N: it must not
   move in the fingers. If a check fails, open the gripper, seat the block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Paddle tool mass | 80 ± 10 g (the site table's `paddle.mass_g`) | kitchen scale |
| Puck | 44 × 44 × 24 ± 0.3, 35 ± 2 g, bottom flat (no rocking on glass) | calipers; scale |
| Air table | level ±0.05° in x and y; a puck set down still at (200, 0) drifts less than 20 mm in 5 s | angle gauge; look |
| Glide | pushed off at about 0.3 m/s along y = 0 from x = 0, the puck reaches x = 450 with at least 90 % of its speed (time over two 100 mm stretches, x 50–150 and 350–450) | phone video from above, 60 fps |
| Rail bounce | the puck sent at about 0.3 m/s square onto each rail comes back at 0.15–0.25 m/s (restitution about 0.5–0.8; the simulation's 0.65 and 0.7) | phone video from above |
| Blocker | the carriage rests against the collar; pushed to about 0.2 m/s it runs to the foam pad and stays; a puck at 0.4 m/s hitting the bar's middle pushes it beyond the red mark | look; by hand |
| Striker | 10 shots after calibration: the puck crosses x = 330 to 230 at 350 ± 35 mm/s, within 10 mm of y = −115 | phone video from above |
| Trigger timing | 10 triggers: the striker leaves the latch 0.10 ± 0.03 s after the beam is broken | phone video at 60 fps: the receiver's LED and the horn in view |
| Paddle on the YAM | upright ±1°, centre (30, −200, 45) ± 3, does not move under 10 N | section 5, step 4 |
| Beam | at x = 80 ± 3, z = 45 ± 3; broken by a 12 mm plate anywhere along it | steel rule; the receiver's LED |
