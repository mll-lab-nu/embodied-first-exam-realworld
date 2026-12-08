# D10: building the task's objects and devices

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. The layout is in `images/layout_top_view.png` and on the A1 sheet
`print/layout_sheet_A1_1to1.pdf`.

## 1. Parts

### Printed (files in `stl/`, all in mm, one closed solid each)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `bar.stl` | 1 (+1 spare) | orange | 220 × 34 × 36 | origin = centre of its bottom face, long side along x |
| `slot_box.stl` | 1 | blue | 260 × 140 × 65 (inside 250 × 130, 60 deep, floor 5) | origin = centre of its outer bottom face; needs a bed of at least 270 × 150 |
| `slot_box_half.stl` | 2 | blue | 130 × 140 × 65 | one half of `slot_box.stl`, cut at x = 0 (open there), for 256 × 256 beds: print it twice and glue the halves (section 3) |

### Bought

| Item | Qty | Use |
|---|---|---|
| Belt-driven linear module, 500 mm stroke, NEMA 17 stepper (GT2 belt, 20-tooth pulley), carriage plate, aluminium profile about 40–60 wide (e.g. FUYU FSL40 or a generic "linear guide slide module 500 mm") | 1 | the slot's stage |
| Microswitch with lever (e.g. Omron SS-5GL) | 1 | home switch at the stage's −y end |
| Stepper driver TMC2209 (or A4988) on a carrier board | 1 | stage |
| 12 V DC gear motor, 37 mm, about 60 rpm, 6 mm D-shaft (e.g. JGB37-520 60 rpm) | 1 | belt drive |
| Motor driver for the gear motor, PWM input (e.g. DRV8871 board, or a MOSFET module such as IRF520 with a flyback diode) | 1 | belt drive |
| Arduino Uno or Nano | 1 | controller (`firmware/d10_devices.ino`) |
| Dome push button, 60 mm, momentary, green (an arcade "big dome" button with microswitch, about 3 N) | 1 | START, pressed by the robot |
| Black ABS project box, about 100 × 100 × 60 | 1 | holds START; its height sets the dome's top at z = 90 |
| Small momentary push button, panel LED (green) with 330 Ω resistor | 1 + 1 | RESET and the ARMED lamp, on the controller box |
| 12 V 5 A power supply (stage and belt; with a 12 V-capable stepper driver) | 1 | power |
| For the DIY conveyor: 2020 aluminium extrusion 2 × 360 + 2 × 160, corner brackets and T-nuts; 2 rollers Ø 25 × 120 (aluminium tube, or printed PETG) on 8 mm shafts; 4 bearings 608ZZ in printed or bought pillow blocks; endless belt 110 wide, 1.5–2 thick, matte dark grey PVC or rubber, about 720 long (to measure); a 3 mm aluminium or MDF slider bed 110 × 300 under the top run; a 6-to-8 mm shaft coupling | 1 set | the conveyor |
| Double-sided tape (strong, thin), masking tape, cable ties, wires | | fixing and wiring |
| Black permanent marker, fine; steel rule; set square | 1 | lines and ticks on the bar |

Tools: kitchen scale (1 g), steel rule, calipers, stopwatch or a phone's slow-motion video, digital angle gauge or
spirit level, small force gauge or a 300 g weight (for the button force).

Instead of the DIY conveyor a bought mini belt conveyor may be used if it meets all of: belt 100–140 wide; belt top
64 ± 2 above the table; a flat top run from y = −220 or further back to its end at y = 45; nothing of the frame or of
guards above the belt top within 60 of the belt's edges (the bar overhangs both edges); speed adjustable to 80 mm/s
and switched by the controller's PWM output (or through a relay, if its own speed setting holds 80 mm/s).

## 2. Printing

Layer height 0.2 mm, 0.4 mm nozzle, PLA or PETG. Orientation: as the file is drawn (bottom face on the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Bar | 2 | 4 / 4 | 10 % gyroid | none | weigh it: 65 ± 3 g; adjust the infill if not (PLA: about 10 %) |
| Slot box (or 2 halves) | 3 | 4 / 4 | 15 % | none | about 200 g |

The bar's marks, drawn with the fine black marker against a steel rule:
- a line, 2 wide, along the middle of each 220 × 36 face (18 above the bottom), end to end;
- ticks every 20 across the top face and down both 220 × 36 faces, measured from the bar's middle (at 0, ±20, ... ±100),
  each 8 long on the faces; the centre tick (at 0) 20 long on the faces and across the whole top.

## 3. Assembly

**Slot.** If printed in two halves: glue them at the open cut faces with epoxy, pressed flat on a table and squared
with a set square (outer size 260 × 140 ± 1). Fix the box with double-sided tape (or two M4 screws through the floor)
on a riser on the stage's carriage, so that the box's inner floor top is at z = 90 ± 1 (riser height = 85 minus the
carriage top's height above the table). The riser is a printed or plywood block at least 120 × 80; centre the box on
the carriage, long sides along x.

**Stage.** Clamp or screw the linear module to the table with its axis along y at x = 240 (±1, parallel to y within
0.5°, checked against the line on the layout sheet), the middle of its stroke near y = −20. Mount the home switch at
the −y end so that the carriage closes it about 10 before the end of travel.

**Conveyor (DIY).** Build a frame of two 360 long 2020 rails along y, from y = −310 to 50, their inner faces at x = −140 and −20, their
tops at z = 60, on four 40 tall feet (2020 offcuts or printed blocks), joined by two 160 cross members below the
rollers. Put the head (driving) roller's axis at y = 45 − 13 = 32 and z = 50, the tail roller's at y = −300 + 13
= −287 and z = 50, in 608ZZ bearings on the rails; the slider bed between the rollers, its top at z = 62.5, under the
belt. Fit the belt, tension it by moving the tail roller's bearings outwards until the belt does not slip at 80 mm/s
with the bar on it, and track it so that it runs centred. Couple the gear motor to the head roller's shaft on the
+x side (outside x = 0; keep the motor below z = 60). The belt top is then at z = 64 ± 2; the belt's end, where the
top run turns down, is at y = 45. Mark the two places for the bar's long faces on the tops of both rails: thin lines at
y = −148 and y = −114.

**Start button.** Fit the dome button in the lid of the project box (cut a 24 hole), the box on the table on its
footprint on the sheet, centred at (440, −290), with double-sided tape. Shim under the box until the dome's top is at
z = 90 ± 2. Lead its two wires to the controller.

**Controller.** Wire as listed at the top of `firmware/d10_devices.ino`: stepper driver STEP/DIR/EN to D9/D8/D7, the
belt motor driver's PWM input to D6, START to D2, RESET to D3, the home switch to D5 (all to GND, internal pull-ups),
the ARMED LED to D4. Load the sketch with the Arduino IDE (library: AccelStepper). Keep the controller box outside
every camera's view, within the operator's reach.

## 4. Calibration and acceptance (before the first trial, and weekly)

1. **Stage.** Set `STEPS_PER_MM` for your module (GT2 belt, 20 teeth, 1/16 microstepping: 80). Press RESET; measure
   where the slot's centre stops on the sheet's line and set `Y_HOME_MM` so that it stops at y = −19 ± 1. Repeat
   RESET 5 times: within ±1.
2. **Slot law.** Press START and film the slot from above (phone, 60 fps) with the layout sheet in view: the centre
   turns back at y = 181 ± 5 after 9.0 ± 0.2 s, crosses y = −19 after 18.0 ± 0.2 s, and turns back at y = −219 ± 5
   after 26.9 ± 0.3 s. It is moving after 0.2 s at most.
3. **Belt.** With the bar on the belt at its start, press START and time the bar's centre tick from y = −131 to
   y = −31 (100 mm): 1.25 ± 0.06 s (80 mm/s ± 5 %). Set `PWM_BELT` until it is. The bar keeps its place on the belt
   (it does not slip or turn by more than 2°) and falls off the end at y = 45.
4. **Button.** The dome switches at about 3 N (a 300 g weight on it switches it) and within 2–8 mm of travel; START
   does nothing until RESET; a second press does nothing.
5. **Heights.** Belt top 64 ± 2 along its whole top run, level ±0.5°; slot floor top 90 ± 1 over the whole travel;
   button top 90 ± 2.
6. **Bar.** 220 × 34 × 36 ± 0.5, 65 ± 3 g, lines and ticks readable on W1 and W2.
