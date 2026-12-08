# Building the S07 objects and devices

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, 480 mm in front of the YAM's
base frame, x away from the robot, y to the robot's left, z up. Everything is placed on the layout sheet
`print/layout_sheet_A1_1to1.pdf`; `images/layout_top_view.png` shows the whole scene from above.

What you build:
- the **part**: a 36 mm orange cube;
- the **belt conveyor**: a short stepper-driven belt along y, its top at z = 74, with a catch tray at its end;
- the **start beam**: an infrared break-beam pair across the length of the belt, 48 mm above it;
- the **carriage**: a tray and a grip-sensing handle on a belt-driven linear stage along y at x = −40;
- the **device controller**: one microcontroller board that runs both steppers, reads the beam and the handle, and
  drives the status lights;
- the **dock**: an open blue box.

The simulation's belt and carriage move by themselves from the first instant, and its carriage coasts freely on a
frictionless rail until the robot brakes it by the handle. A real free carriage does not coast at a steady speed (rail
friction stops it within centimetres), and a real scene cannot wait for the AI's program. So here both are driven by
steppers at the simulation's speeds, and the controller starts them when the robot first breaks the beam and stops the
carriage when the robot grips its handle.

## 1. Parts list

Printed (PLA or PETG, 0.4 mm nozzle, 0.2 mm layers):

| Part | Qty | Colour | Size and notes |
|---|---|---|---|
| Part (cube) | 1 (+1 spare) | matte orange | 36 × 36 × 36, edges rounded 1 mm; 4 walls, 5 top/bottom layers, about 50 % gyroid infill: 35 ± 3 g |
| Carriage tray | 1 | matte blue | outer 180 × 120 × 14 (x × y × z): floor 5 thick, four walls 9 high (above the floor) and 5 thick, inside 170 × 110; under its floor a flat 60 × 40 pad with 4 M3 holes matching the stage's carriage block |
| Handle body | 1 | grey | 28 (x) × 26 (y) × 76 (z) core, joined to the tray by a bridge 10 mm high under the tray's −x wall (the 6 mm gap to the wall stays open above it); a 4 × 8 slot through the core along y, 20 mm below its top, for the microswitch wires; two pockets for the microswitches, one on each ±y face |
| Handle plates | 2 | grey | 28 × 70 × 4, each on two 2 mm guide pins in the core so that it can move 1 mm along y; the handle measures 36 across its plates at rest |
| Beam post | 1 | dark grey | 20 × 20 footprint, holds the IR emitter with its lens centre at z = 122, pointing along +y |
| Beam arch | 1 | dark grey | two legs 10 × 10 at x = −340 and −180 (y = −25), a top bar at z = 125 to 135; holds the IR receiver under the bar's middle (x = −260) with its lens centre at z = 122, pointing along −y |
| Dock | 1 | matte blue | outer 140 × 130 × 55, inside 130 × 120, walls 5, a solid floor 15 thick (floor top 15 above the table); a 80 mm circle (radius 40) drawn on the floor around its centre with a fine black marker |
| Catch tray | 1 | any | open tray about 80 × 50 × 30 under the belt's downstream end, to catch a part that runs off |

Bought:

| Part | Qty | Note |
|---|---|---|
| 2020 aluminium extrusion | 2 × 300 (conveyor side rails), 1 × 800 (rail base), short pieces for the conveyor legs | slot 6 |
| Belt-conveyor parts | 1 set | two crowned rollers Ø 25 × 110 (aluminium or printed, each on two 608 bearings), an endless flat belt 100 wide, rough top (PVC or rubber), about 560 long; or a bought mini belt conveyor with a flat top 260 long and 100 wide whose top can be set to z = 74 |
| MGN12 linear guide | 1 | rail 700 long, one MGN12H block |
| GT2 timing belt, 6 mm, and two 20-tooth pulleys / one idler | 1 set | for the stage |
| NEMA 17 stepper motor | 2 | one for the belt (through a GT2 pulley pair onto a roller), one for the stage |
| Stepper driver, TMC2209 (or similar, quiet, 1/16 microstep or finer) | 2 | |
| Microcontroller board, Arduino Uno / Nano class | 1 | |
| IR break-beam sensor pair, 5 mm LEDs (e.g. Adafruit 2168) | 1 | range at least 35 cm |
| Microswitch, low force (operating force at most 1 N, e.g. Omron D2F-01) | 2 + 1 | two in the handle, one as the stage's home switch at its −y end |
| Push buttons | 3 | ARM, HOME, STOP, on a small box outside the scene |
| RGB LED module (or three LEDs) | 2 | one on the rail's +y end (the carriage's status light), one on the controller box (amber = armed) |
| 24 V power supply, at least 3 A | 1 | |
| Thin flexible 3-wire cable, 1 m | 1 | from the handle to the controller, along the stage's +x side (away from the robot) |
| M3 and M5 screws, T-nuts, double-sided carpet tape | | |

## 2. Assembly

Conveyor
1. Build the frame from the two 300 mm side rails (along y, 120 apart inside) on legs, so that the belt's flat top is at
   z = 74 ± 1 over its whole length, from y = −330 to −70, its centre line at x = −260. The frame stays inside x −340 to
   −180 and y −345 to −55, and nothing of it rises above the belt by more than 6 mm.
2. Mount the drive stepper under the upstream end (y −330), out of the robot's reach, and couple it to that roller.
   Tension the belt until it runs straight without slipping when a part sits on it.
3. Mark the start line on both side rails at y = −278 (the part's upstream face at the start).
4. Put the catch tray under the downstream end.

Start beam
5. Fix the post at (−260, −355) and the arch with its legs at (−340, −25) and (−180, −25), all with carpet tape on their
   marks. Align the emitter and the receiver so that the beam runs straight along x = −260 at z = 122 ± 2 (check at both
   ends of the belt with a card: the receiver's LED or the controller's light shows when the beam is cut).

Carriage
6. Screw the MGN12 rail onto the 800 mm extrusion, centred. Put the extrusion on the table along y with the rail's
   centre line at x = −40 (marks on the sheet), from y = −400 to 400, and tape it down. Fit the GT2 belt loop along the
   extrusion's +x side with the stage stepper at the −y end and the idler at the +y end, both clamped to the extrusion;
   clamp the belt to the block. Fit the home switch at the −y end.
7. Press the two microswitches into the handle's pockets, put the plates on their pins, and run the three wires (common
   and the two switches) through the slot and down the bridge, then along the +x side of the rail to the controller.
   Each plate must close its switch when pressed with 1–2 N and spring back by itself.
8. Screw the tray onto the block, with spacers if needed, so that its floor top is at z = 64 ± 1 and its long side is
   along x. The handle is then at x −164 to −136.
9. Put the status light on the rail's +y end, where the W1 camera sees it.

Controller
10. Wire both drivers, the beam receiver, the two handle switches, the home switch, the buttons and the lights to the
    board, and program it to behave as follows (any firmware that does this is fine):

| State | Light | Enters on | Does |
|---|---|---|---|
| idle | off | power on, HOME, STOP | both motors stopped (HOME first drives the carriage at 20 mm/s to the home switch, then to y = −157, and stops) |
| armed | amber (box) | ARM, with the beam unbroken | waits; ignores the handle |
| running | green (rail) | the beam broken while armed, within 20 ms | the belt at 80 mm/s for 8 s, then stopped; the carriage at 35 mm/s towards +y (each reaching its speed within 0.05 s) |
| stopped by the grip | blue (rail) | both handle switches closed together for 20 ms while running | the carriage decelerates to a stop within 0.1 s and is held there (motor current on) until HOME |
| end of rail | red (rail) | the carriage reaches y = 290 while running | the carriage stops there and is held until HOME |

    The carriage's position is counted in steps from its home switch. The controller never starts the carriage again
    after it has stopped (blue or red). STOP stops both motors at once.

Dock
11. Draw the circle on the dock's floor, put carpet tape under the dock and press it onto its outline on the sheet
    (centre (−300, 220)).

## 3. Placing it on the table

Tape the layout sheet as the SOP says. The conveyor, the beam post and arch, the rail and the dock go on their
outlines. Clamp the YAM to the table with its base frame at (−480, 0, 0), facing +x.

## 4. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Heights.** Belt top 74 ± 1 at both ends; tray floor top 64 ± 1 anywhere along the travel; handle top 137 ± 1; beam
    122 ± 2 at both ends of the belt (cut it with a card held flat at 124 and at 120: only the lower one cuts it); dock
    floor top 15 ± 1, rim 55 ± 1.

(b) **Part.** 36 ± 0.3 across each pair of faces; 35 ± 3 g on a kitchen scale.

(c) **Belt speed.** Put the part at the start line, ARM, cut the beam with a card from above at y = −150, and time the
    part from y = −260 to y = −100 (marks on the side rail) on a video: 2.0 ± 0.1 s, i.e. 80 ± 3 mm/s. The part rides
    straight, within ±5 mm of the centre line. Do it 5 times. Enter the mean as `conveyor.speed_mm_s` in
    `sites/reference.md` if it is not 80.

(d) **Carriage speed and start.** HOME, ARM, cut the beam: the carriage starts within 0.05 s of the cut (film the light
    and the carriage at 60 fps or more) and runs 35 ± 1 mm/s (from y = −100 to 200 in 8.6 ± 0.25 s). Without a grip it
    stops at y = 290 ± 2 and the light turns red. Enter the mean as `carriage.speed_mm_s` if it is not 35.

(e) **Stop on the grip.** While the carriage runs, squeeze the handle's two plates between two fingers: it stops
    within 0.1 s (within 4 mm), the light turns blue, and it stays there when you let go and when you push it lightly
    along the rail (with about 5 N). Pressing only one plate does nothing. Then with the robot: with the gripper open
    around the handle of the stopped carriage, a gripper target of 0.02 m must close both switches.

(f) **Part on the tray.** The part set on the running tray (by hand, from 5 mm above) stays on it, without sliding off,
    until the carriage stops.
