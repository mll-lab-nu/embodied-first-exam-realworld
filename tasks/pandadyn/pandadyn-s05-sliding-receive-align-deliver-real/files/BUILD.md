# S05: building the task's objects

All sizes in mm. World frame: origin on the table top, x to the robot's left (along the lane, towards its exit), y
towards the robot, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png` (to scale).

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `tray_tool.stl` | 1 (+1 spare) | blue tray, the adapter may be any dark colour | 231 × 225 × 57 | tray frame: origin = centre of the floor's top surface (the PTFE film adds 0.13), z up, open side towards −x. The grip block's centre (= the YAM's TCP) is at (−120, 120, 40) |
| `block_36mm.stl` | 1 (+1 spare) | orange | 36 × 36 × 36 | centre at the origin; a 6 mm, 0.4 deep recess at each face's centre for the dot |
| `sled.stl` | 1 | any | 120 × 100 × 37 | origin = centre of its bottom face (on the carriage) |
| `latch_bracket.stl` | 1 | any | 40 × 26 × 62 | lane frame (below) |
| `latch_flap.stl` | 1 | dark grey | 12 × 66 × 47 | lane frame, closed |

The lane frame: origin on the lane's top surface, on its centre line (y = 0), at the closed flap's front (+x) face
minus 2 (the flap's mid-plane), x down the lane, z normal to the lane's top.

What the parts make:

- **Tray tool**: floor 190 × 190 × 5; walls 30 high and 5 thick on +x, +y and −y; the −x side open (the floor runs to
  its edge); a post 12 × 12 on the middle of the +y wall (6 into the tray, up to 36 above the floor); a bar along y from
  the post to y = 126 and a bar along −x (z 29 to 41) to a grip block 32 (x) × 20 (y) × 32 (z) whose centre is 120 to
  −x, 120 to +y and 40 above the tray frame's origin. The two 20-apart faces of the block carry 1.5-deep pockets, 28.5
  wide, open towards the top and closed 2.7 above the block's lower face: the YAM's fingertips (27.4 wide) sit in them.
  Closed in the pockets the fingers are 17 apart.
- **Cube**: 36 mm, the six dot recesses filled with black paint, then each face covered with one piece of 0.08 mm
  PTFE tape cut to 36 × 36 (no overlaps on the edges).
- **Latch**: the bracket's foot is screwed on the lane board's +y margin (y 35 to 55) at the high end; an MG90S servo
  sits in the upright's cut-out, shaft along −y, 45 above the lane's top. The flap is screwed to the servo horn: closed
  it hangs down across the cube's path (4 to 49 above the lane top, y −12 to 48); opened (turned 90°, its lower edge
  swinging towards +x and up) it lies flat 43 to 47 above the lane top, above the cube (36 high).

### Bought

| Item | Qty | Use |
|---|---|---|
| Self-adhesive PTFE film 0.13 mm, 200 × 200 | 1 | tray floor (190 × 190) |
| PTFE tape 0.08 mm, 50 mm wide, self-adhesive | 1 roll | cube faces |
| PTFE sheet 1 mm, 360 × 110 (or self-adhesive PTFE film 0.13 mm) | 1 | lane top |
| Plywood 12 mm: 360 × 110 (lane), 110 × 50 (end wall, glued at the high end, 6 thick strip or a 6 mm plywood piece), 2 × 320 × 8 × 6 strips (guides); plywood 18 mm + 2 mm PVC sheet, 280 × 160 (platform), blue | 1 set | lane and platform |
| Lane stand: two blocks under the lane (low end fixed, high end with an M8 levelling bolt), hinge or angle brackets | 1 set | lane slope |
| MGN12 linear rail, 600 mm, with one MGN12H carriage, on a 600 mm 2020 extrusion | 1 | platform rail |
| NEMA 17 stepper (≥ 0.4 N m), GT2 20-tooth pulley, GT2 idler, 1.3 m GT2 6 mm belt, brackets | 1 set | platform drive, motor at the −x end beyond x = −610 |
| Microswitch (normally open) on a bracket at the rail's −x end | 1 | home switch |
| Arduino Uno or Nano, TMC2209 (or A4988), 12 V 2 A and 5 V 2 A supplies, MG90S servo, push button, LED with 330 Ω, small box | 1 set | scene controller |
| IR break-beam pair, 5 mm (e.g. Adafruit 2168, range up to 500 mm) | 1 | the beam |
| 2020 aluminium extrusion, 2 × 110 (beam posts) with weighted feet | 1 set | beam posts |
| M3 and M4 screws, M4 heat-set inserts, double-sided tape, table clamps, black paint | | assembly |
| YAM base clamp plate, bolted to the table | 1 | robot base |

Tools: kitchen scale (1 g), steel rule, calipers, digital angle gauge (0.1°), stopwatch or phone camera at 60 fps (or
faster).

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn. The tray tool needs a bed of at
least 235 × 230; on a smaller bed print the adapter (from the post on) separately and bolt it to the wall with two M3
screws.

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Tray tool | 3 | 4 / 4 | 15 % gyroid | under the bar along −x | about 150 g with the film; the floor's top must be flat (±0.3) |
| Cube | 3 | 4 / 4 | about 60 % (tune to 35 ± 3 g with the tape) | none | sand the faces flat before taping |
| Sled | 4 | 5 / 5 | 15 % | none | |
| Latch bracket, flap | 3 | 4 / 4 | 30 % | none | |

## 3. Assembly

1. **Robot base.** Clamp the YAM's base on the table with its base frame at (−50, 280, 0), facing −y.
2. **Lane.** Cover the 360 × 110 board's top with the PTFE sheet (or film), smooth, no bubbles. Glue the end wall at the
   high end (inner face at x = −258) and the two guide strips (inner faces at y = −22 and y = 28, from x = −258 to
   x = 60); leave a 12 mm gap in the +y strip at the flap (x −216 to −204). Paint the board's sides orange. Stand the lane
   with its exit edge at x = 102 (edge along y ±0.5°), centred on y = 0, the top surface at the exit edge at z = 75 ± 1;
   the slope is set in §6.
3. **Platform rail.** Mark the line y = −160 from x = −610 to x = −10. Screw the MGN12 rail onto the 2020 extrusion and
   clamp the extrusion along the line (carriage top 33 above the table). Screw the sled onto the carriage (sled top
   70 ± 1 above the table) and the platform onto the sled (four M4 screws into the inserts), centred, edges along the
   axes: its top at z = 90 ± 1.
4. **Platform drive.** Motor at the −x end (beyond x = −610, below z = 65), idler at the +x end, the belt under the sled
   through its slot, clamped with two M3 screws, taut. Mount the home switch at the −x end so that the sled closes it
   when the platform's centre is at x = −580 (280 mm on the −x side of the stage's centre at x = −300:
   `HOME_TO_CENTRE_MM`).
5. **Latch.** Screw the bracket and the servo on at the high end; with the servo at `LATCH_DEG` the flap's −x face is at
   x = −212 (18 from the cube's centre at x = −230).
6. **Beam.** The two 110 mm posts at (300, −300) and (300, 100), the emitter on one and the receiver on the other, both
   at z = 85 ± 2, aimed at each other.

## 4. The scene controller

Wire it as the header of `tools/scene_controller.ino` says (beam receiver on pin 2, ARM button on pin 6, LED on 13,
servo on 9, stepper STEP/DIR/EN on 3/4/8, home switch on 5) and upload it with the Arduino IDE. The program in this
folder already holds this task's constants:

| Constant | Value | Why |
|---|---|---|
| `USE_RELEASE`, `USE_STAGE` | true, true | the lane's latch and the platform |
| `RELEASE_DELAY_MS` | 0 | the latch opens at the trigger; the cube then needs about 1.5 s to the lane's exit |
| `RELEASE_HOLD_MS` | 3000 | the flap closes again only after the cube has left the lane |
| `LATCH_DEG`, `RELEASE_DEG` | set in the dry run so that the closed flap hangs vertical and the open one lies flat | |
| `AMPLITUDE_MM` | 200 | the simulation's stroke; the stage's positive direction is +x |
| `PERIOD_S` | 31.416 | 2π × 200 mm / 40 mm/s: peak speed 40 mm/s, as the simulation's platform |
| `START_MM` | −9.2 | the platform's centre at x = −309.2, 9.2 mm on the −x side of the stage's centre (x = −300) |
| `RUN_S` | 60 | |
| `STEPS_PER_MM` | 80 | GT2, 20 teeth, 1/16 microstep |
| `HOME_TO_CENTRE_MM` | 280 | section 3, step 4 |

Set the stepper's DIR so that a positive position is +x (swap one coil pair if it is not): homing then drives the sled
towards −x, onto the switch.

## 5. Mounting the tray tool on the YAM

The tool is clamped once, before the trials, and stays clamped. The gripper is NOT part of the AI's action.

1. Move the arm to its start pose (SOP section 2), gripper pointing down, fingers open.
2. Hold the tray level under the hand with the grip block between the fingertips, the pockets facing the fingers, the
   tray towards −y and +x of the block, its open side towards −x.
3. Close the gripper at its full squeeze. Both fingertips must sit fully in their pockets, their ends on the lip.
4. Check: the tray is level within ±1°; the centre of its floor is at (240, −60, 100) ± 3 and its walls run along the
   axes within ±1°; the gripper opening reads 17 ± 1 mm. Push the tray's far corner up, down and sideways with about
   10 N: it must not move in the fingers. If a check fails, open the gripper, seat the block again and close.
5. The driver keeps the gripper closed for the whole trial (and through `/reset`).

## 6. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Tray tool mass, with the film | 150 ± 15 g | kitchen scale |
| Cube | 36 ± 0.3 on every edge, 35 ± 3 g with the tape | calipers; scale |
| Cube on the tray | the tray tilted slowly by hand, the cube starts to slide between 2° and 6° (the simulation: friction 0.05, 2.9°) | angle gauge on the tray |
| Lane slope | set the high end's bolt so that the cube, released by the latch, crosses the lane's last 100 mm (x 2 to 102) in 0.22 to 0.27 s, i.e. leaves the exit at 0.45 ± 0.05 m/s (the simulation's speed at the exit); about 6° (4° to 8°) | phone video at 60 fps from the side, tape marks at x = 2 and x = 102; 10 releases, all within the range |
| Release to exit | 10 releases: the cube leaves the exit edge 1.5 ± 0.2 s after the beam is broken, at y = 3 ± 8 | phone video at 60 fps: the beam receiver's LED and the exit edge in view |
| Platform start and motion | after ARM, the platform's centre at (−309.2, −160) ± 2, top 90 ± 1; after a trigger it reaches x = −109.2 ± 3 at 7.9 ± 0.2 s and comes back to x = −309.2 ± 3 at 15.7 ± 0.2 s | steel rule; phone video and a tape mark at x = −109.2 |
| Cube on the platform | the cube set down on the moving platform stays where it was put | look |
| Tray on the YAM | level ±1°, centre (240, −60, 100) ± 3, does not move under 10 N | section 5, step 4 |
| Beam | at x = 300 ± 3, z = 85 ± 2; the tray at its start (floor underside at z = 95) does not break it, the tray lowered by 15 mm does | steel rule; the controller's LED |
