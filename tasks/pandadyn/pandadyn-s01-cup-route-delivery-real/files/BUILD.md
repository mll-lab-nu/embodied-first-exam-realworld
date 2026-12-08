# S01: building the task's objects

All sizes in mm. World frame: origin on the table top, x forward (away from the robot), y to the robot's left, z up;
z = 0 is the table top. The layout is in `images/layout_top_view.png` (to scale).

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `cup_tool.stl` | 1 (+1 spare) | blue cup, the adapter may be any dark colour | 211 × 150 × 57 | cup frame: origin = centre of the inner floor's top surface with the 2 mm foam in (the printed floor's top is at z = −2), z up. The grip block's centre (= the YAM's TCP) is at (−120, 0, 40) |
| `ball_36mm.stl` | 1 (+1 spare) | orange | Ø 36 | centre at the origin |
| `channel_half_low.stl`, `channel_half_high.stl` | 2 each | grey | 116 × 160 × 55 / 80 | origin = centre of the floor's top at the half's low (−y) end |
| `channel_saddle.stl` | 4 | any | 120 × 40 × 36 | origin = centre of the saddle's top |
| `rebound_head.stl` | 2 | grey | 110 × 126 × 82 | origin = centre of the tilted face (under the steel plate); the post's axis vertical through it |
| `cart.stl` | 1 | blue | 160 × 160 × 65 | origin = centre of its bottom face |
| `sled.stl` | 1 | any | 120 × 120 × 57 | origin = centre of its bottom face (on the carriage) |
| `dropper_tube.stl` | 1 | grey | 69 × 77 × 60 | origin = centre of the tube's lower end |

What the parts make:

- **Cup tool**: a square cup, inside 140 × 140, walls 5 thick and 28 above the foam; a post 12 × 12 on the middle of
  the −x wall (6 into the cup, up to 41 above the foam), a bar back to a grip block 32 (x) × 20 (y) × 32 (z) whose
  centre is 120 behind and 40 above the cup frame's origin. The two 20-apart faces of the block carry 1.5-deep pockets,
  28.5 wide, open towards the top and closed 2.7 above the block's lower face: the YAM's fingertips (27.4 wide) sit in
  them. Closed in the pockets the fingers are 17 apart. A 140 × 140 piece of 2 mm EVA foam lies on the floor.
- **Channels**: each made of a low half and a high half (the high half has the 70 mm end wall), joined end to end:
  320 long, floor 116 wide and 10 thick, walls 8 thick and 45 above the floor, inside 100 wide.
- **Rebound plates**: a 3 mm steel plate, 110 × 130, glued (epoxy) on the tilted face of a rebound head on a 2020 post.
  Steel on a rigid post gives the hard bounce the task needs (the simulation's plate: restitution 0.9).
- **Cart**: open box, inside 150 × 150, walls 5, floor 3, walls 62 above the floor's top. With the 2 mm foam on the
  floor and the part on the 75 mm sled, the foam's top is at z = 80 and the rim at z = 140.
- **Dropper tube**: inside Ø 40, outside Ø 50, 60 tall; a block on +x with an M5 hole for the end of the 2020 arm, and a
  pocket on +y for an MG90S servo standing upright, its shaft down at the tube's lower end. A flap (3 mm plywood or a
  3 mm print, 60 × 50) on the servo horn swings under the tube's mouth: closed, it carries the ball; opened (90°), the
  mouth is clear.

### Bought

| Item | Qty | Use |
|---|---|---|
| 2 mm EVA foam sheet, A4 | 1 | cup floor (140 × 140) and cart floor (150 × 150) |
| Steel plate 110 × 130 × 3 (stainless or mild steel, edges deburred) | 2 | rebound plates |
| 2020 aluminium extrusion: 4 × 280 (channel posts), 2 × 160 (rebound posts, cut to length in §3), 2 × 280 (beam posts), 1 × 913 (dropper post), 1 × 330 (dropper arm); corner brackets, feet clamped or weighted | 1 set | stands, posts and arm |
| MGN12 linear rail, 600 mm, with one MGN12H carriage; aluminium flat bar 600 × 40 × 5 | 1 | cart rail |
| NEMA 17 stepper (≥ 0.4 N m), GT2 20-tooth pulley, GT2 idler, 1.3 m GT2 6 mm belt, brackets | 1 set | cart drive, motor at the +x end beyond x = −20 |
| Microswitch (normally open) on a bracket at the rail's +x end | 1 | home switch |
| Arduino Uno or Nano, TMC2209 (or A4988), 12 V 2 A and 5 V 2 A supplies, MG90S servo, push button, LED with 330 Ω, small box | 1 set | scene controller |
| IR break-beam pair, 5 mm (e.g. Adafruit 2168, range up to 500 mm) | 1 | the beam |
| Epoxy, M3 and M5 screws and T-nuts, double-sided tape, table clamps | | assembly |
| Pedestal: rigid frame 200 × 200 (at least), top 300 ± 1 above the table, the YAM's base bolted on, clamped at the table's −x edge | 1 | robot base |

Tools: kitchen scale (1 g), steel rule, calipers, spirit level or digital angle gauge (0.1°), feeler gauges, phone
camera at 60 fps (or faster).

## 2. Printing

Layer height 0.2 mm (ball 0.15 mm), 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn, except the rebound
head (its tilted face on the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Cup tool | 4 | 5 / 5 | 40 % gyroid | none | about 160 g with the foam |
| Ball | 3 | — | about 55 % (tune to 20 ± 2 g) | tree supports under the lower half | sand off the support marks; it must roll straight |
| Channel halves | 3 | 4 / 4 | 15 % | none | the floor's top must be smooth: sand off ridges |
| Saddles, rebound heads | 4 | 5 / 5 | 40 % | none | |
| Cart | 3 | 4 / 4 | 15 % | none | |
| Sled | 4 | 5 / 5 | 15 % | none | |
| Dropper tube | 3 | 4 / 4 | 30 % | none | |

## 3. Assembly

1. **Channels.** Glue each channel's two halves end to end (epoxy, the floors flush; a 100 × 40 × 3 aluminium strip
   screwed under the joint stiffens it). Stand two 280 mm 2020 posts per channel at y = 150 and y = −40 on the channel's
   centre line (x = −300 and x = −140), saddles on top (saddle top at 290 + 20 = 310 ± 1, the channel floor's underside).
   Lay the channel on its saddles, the end wall at the +y end (its inner face at y = 208), and screw it to the saddles.
   Check: floor top 320 ± 1 at y = 208, 1.0 ± 0.5 lower at y = −100 (shim the y = −40 saddle); level across within
   0.3°. A ball set down at the high end of the floor must stay there or roll off slowly towards −y.
2. **Rebound plates.** Cut each 2020 post so that, with the head on it, the plate's top centre is at z = 248 ± 1
   (post about 160; measure the head as printed). Glue the steel plate on the head's tilted face, flush with its edges.
   Stand the posts at (−300, −148) and (−140, −148) (the post's axis under the plate's centre), the plate tilting down
   towards −y by 20° ± 1°.
3. **Cart rail.** Mark the line y = −360 from x = −620 to x = −20. Screw the MGN12 rail onto the flat bar and clamp or
   tape the bar along the line (rail centre on y = −360 ± 2, square to y within 0.5°). Screw the sled onto the
   carriage (sled top 75 ± 1 above the table); stick the cart on the sled, centred, walls along the axes; stick the
   2 mm foam on its floor.
4. **Cart drive.** Motor at the +x end (beyond x = −20), idler at the −x end, the belt under the sled through its slot,
   clamped with two M3 screws, taut. Mount the home switch at the +x end so that the sled closes it when the cart's
   centre is at x = −80 (170 mm on the +x side of the stage's centre at x = −250: `HOME_TO_CENTRE_MM`).
5. **Dropper.** The 913 mm post at (−250, −620), the 330 mm arm on its top along +y (top at z = 913), the tube on the
   arm's end with its axis over (−250, −329) and its lower end at z = 833 ± 1; the flap, closed, just under the mouth
   (its top at z = 830).
6. **Beam.** The two 280 mm posts at (−60, −540) and (−60, −240), the emitter on one and the receiver on the other,
   both at z = 230 ± 3, aimed at each other.

## 4. The scene controller

Wire it as the header of `tools/scene_controller.ino` says (beam receiver on pin 2, ARM button on pin 6, LED on 13,
servo on 9, stepper STEP/DIR/EN on 3/4/8, home switch on 5) and upload it with the Arduino IDE. The program in this
folder already holds this task's constants:

| Constant | Value | Why |
|---|---|---|
| `USE_RELEASE`, `USE_STAGE` | true, true | the dropper and the cart |
| `RELEASE_DELAY_MS` | 1000 | the site table's `controller.release_delay_s` × 1000 |
| `LATCH_DEG`, `RELEASE_DEG` | set in the dry run so that the flap closes the tube's mouth and fully clears it | |
| `AMPLITUDE_MM` | −200 | the simulation's stroke; the stage's positive direction is −x (towards the home switch's far side), so the cart first moves towards +x |
| `PERIOD_S` | 31.416 | 2π × 200 mm / 40 mm/s: peak speed 40 mm/s, as the simulation's cart |
| `START_MM` | 48.0 | the cart's centre at x = −298, 48 mm on the −x side of the stage's centre (x = −250) |
| `RUN_S` | 60 | |
| `STEPS_PER_MM` | 80 | GT2, 20 teeth, 1/16 microstep |
| `HOME_TO_CENTRE_MM` | 170 | section 3, step 4 |

Set the stepper's DIR so that a positive position is −x (swap one coil pair if it is not): homing then drives the
sled towards +x, onto the switch.

## 5. Mounting the cup tool on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the cup level under the hand with the grip block between the fingertips, the pockets facing the fingers, the
   cup on the far side of the block.
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the cup is level within ±1°; the centre of its foam floor is at (−250, −320, 230) ± 3 and its walls are turned
   −47.6° ± 1° about z; the gripper opening reads 17 ± 1 mm. Push the cup's rim up, down and sideways with about 10 N:
   it must not move in the fingers. If a check fails, open the gripper, seat the block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Cup tool mass, with the foam | 160 ± 15 g | kitchen scale |
| Ball | Ø 36 ± 0.5, 20 ± 2 g, round; rolled along a level table it runs straight | calipers in three directions; scale |
| Catch bounce | dropped from the latch into the level cup at its start, the ball rises less than 20 mm after its first touch and stays in the cup | phone video, side view |
| Channel roll | set down on the far channel's floor at y = 150 and pushed towards −y at about 0.3 m/s, the ball rolls off the low end without stopping; set down still, it does not roll towards +y | by hand, 5 times |
| Rebound | the ball dropped from 80 mm above the centre of a rebound plate bounces off towards −y and rises 15–35 mm above the point where it touched (restitution about 0.4–0.65) | phone video, side view, a ruler behind |
| Ball drop | 10 drops: the ball lands within 15 mm of the same point in the cup | look |
| Release timing | 10 triggers: the ball leaves the latch 1.00 ± 0.03 s after the beam is broken | phone video at 60 fps: the beam receiver's LED and the flap in view |
| Cart start and motion | after ARM, the cart's centre at (−298, −360) ± 2, rim 140 ± 1; after a trigger it reaches x = −98 ± 3 at 7.9 ± 0.2 s and comes back to x = −298 ± 3 at 15.7 ± 0.2 s | steel rule; phone video and a tape mark at x = −98 |
| Cup on the YAM | level ±1°, centre (−250, −320, 230) ± 3, does not move under 10 N | section 5, step 4 |
| Dropper and beam | tube axis over (−250, −329) ± 2, flap top z = 830 ± 1; beam at x = −60 ± 3, z = 230 ± 3 | steel rule, spirit level |
