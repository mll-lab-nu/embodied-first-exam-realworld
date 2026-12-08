# Building the S08 scene

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, x away from the robot, y to the
robot's left, z up. `images/layout_top_view.png` shows the whole scene from above.

What you build:
- the **part**, a 36 mm cube, and the **cart**, an open box that rides on the lane belt;
- the **part conveyor**: a small belt conveyor, 80 mm wide, its top at z = 115, that carries the part along +y at
  80 mm/s and ends at y = −5;
- the **lane belt**: a wide, low belt conveyor, 340 × 1060 mm, its top at z = 30, that carries the cart along +y at
  40 mm/s, with side guides, two entry guide walls, the switch, a divider and an end bar;
- the **switch**: a blade that turns stiffly about a vertical axis at (0, 300), with stops at ±34°;
- the **start button and belt controller**: an arcade push button that the robot presses; a small controller that
  then runs both belts for 40 s.

Nothing here is sold as one piece: the two belts are built from aluminium extrusion, a flat belt made to length and a
NEMA 17 stepper each. A lab that already has a low-profile belt conveyor of these sizes and speeds may use it instead,
if the heights, the positions and the acceptance checks of section 6 hold.

## 1. Parts list

Printed (`stl/`; PLA or PETG, 0.4 mm nozzle, 0.2 mm layers; every file is drawn the way it lies on the print bed):

| File | Qty | Colour | Settings |
|---|---|---|---|
| `stl/part_cube_36.stl` | 1 (+1 spare) | matte orange | 4 walls, about 40 % infill: 35 ± 3 g (tune the infill) |
| `stl/cart.stl` | 1 (+1 spare) | matte blue | 4 walls, 25 % infill, no supports (the underside pocket bridges are 100 wide: print it open side up and let the slicer bridge, or turn it over and print the pocket up) |
| `stl/switch_blade.stl` | 1 | matte yellow (the handle block may be painted orange) | 4 walls, 40 % infill; supports only under the handle's overhang |
| `stl/switch_hub.stl` | 1 | grey or black | 5 walls, 60 % infill; print it upside down (arm face on the bed) |
| `stl/switch_pointer.stl` | 1 | white or black (contrasting with the hub) | 100 % |
| `stl/entry_wall_bracket.stl` | 4 | any neutral colour | 5 walls, 50 % infill, on its side |

Bought:

| Part | Qty | Note |
|---|---|---|
| 2040 aluminium extrusion, slot 6, 1120 long | 2 | lane belt frame rails |
| 2020 aluminium extrusion, slot 6 | 2 × 1060, 1 × 340, 2 × 300, 2 × 100, 2 × 140 | side guides, end bar, part conveyor rails, legs, leg arms |
| 3 mm aluminium strip, 40 wide | 2 × 1060, 1 × 340, 2 × 200 | side guide and end bar faces (cut to 38 tall), entry guide walls |
| 12 × 40 aluminium flat bar | 1 × 250 | divider (cut to 38 tall) |
| 6 mm aluminium plate | 1 × (380 × 1010) | lane belt bed |
| 3 mm aluminium plate | 1 × (80 × 250) | part conveyor bed |
| Aluminium tube Ø 25 × 2, 340 long, with printed or turned end plugs for an 8 mm shaft | 2 | lane belt rollers (wrap the drive roller with 1 mm rubber tape for grip) |
| Aluminium tube Ø 20 × 1.5, 80 long, with end plugs for an 8 mm shaft | 2 | part conveyor rollers |
| 8 mm steel shaft | 2 × 400, 2 × 120 | roller shafts |
| 608ZZ bearing with a printed or KFL08 flange housing | 8 | roller bearings |
| Endless flat belt, PVC or PU, 1.5–2 mm, matte grey or black, rough (not glossy) top | 1 × 330 wide, about 2260 long (measure on your frame); 1 × 80 wide, about 585 long | made to length by a conveyor belt supplier (finger or skived splice, no overlap bump) |
| NEMA 17 stepper, 0.4 N m or more | 2 | one per belt |
| GT2 timing pulleys 20 T (5 mm bore) and 60 T (8 mm bore), GT2 belt 6 wide, closed loop to fit | 1 set | lane belt drive, 3 : 1 |
| 5 mm to 8 mm shaft coupling | 1 | part conveyor drive, 1 : 1 |
| Arduino Nano (or Uno) | 1 | belt controller |
| TMC2209 stepper driver module (StepStick) with a carrier board | 2 | quiet, smooth at low speed |
| 24 V, 2.5 A power supply; 24 V to 5 V buck converter | 1 + 1 | |
| Arcade push button, 30 mm, red, momentary, actuation force at most 3 N | 1 | the start button |
| Momentary push buttons, green (ARM) and red (STOP) | 1 + 1 | on the controller box, for the operator |
| Two-colour (red/green) LED or a WS2812 LED, with a diffuser | 1 | the lamp: amber = armed, green = running |
| M6 × 70 hex bolt, M6 nyloc nut, M6 washer, EPDM rubber washer 6 × 14 × 3 | 1 each | switch axle and friction |
| M3, M4 and M5 screws, M5 drop-in T-nuts, carpet tape, masking tape | | assembly; tape marks |
| Steel washers (M8, about 3 g each) | as needed | trim the cart to its mass (glued into the underside pocket) |

Tools: hex keys, steel tape and rule, calipers, spirit level, kitchen scale (1 g), a phone that films at 60 fps, a
spring scale (0–5 N).

## 2. Part conveyor

1. Rails: two 2020 extrusions, 300 long, along y, their inner faces 82 apart; join them with printed or aluminium end
   plates that carry the roller bearings. Roller axes at y = −255 (upstream, the driven one) and y = −5 (downstream),
   at z = 103.5, so that the belt's top is at z = 115 (roller top 113.5 + 1.5 mm belt).
2. Bed: the 3 mm plate between the rollers, its top at z = 113.5, so the belt runs flat over it.
3. Belt: 80 wide, centred on x = −160 (x −200 to −120). Tension it by sliding the upstream bearing plates until it
   does not slip on the driven roller; centre it by crowning the rollers (a turn of tape in the middle) if it drifts.
4. Legs: two 2020 posts at (−230, −260) and (−230, −60), each with a 2020 arm along x at z 80 to 100 that carries the
   conveyor; no part of the conveyor lower than z = 80 inside x −210 to −110, where it reaches over the lane belt's
   side guide. The legs stand on the table with carpet tape on printed feet.
5. Motor: NEMA 17 at the upstream end, outside the frame on the −x side, coupled 1 : 1 to the driven roller.
6. Mark the part's start on the conveyor's frame: a line at y = −180 on both rails.

## 3. Lane belt

1. Frame: the two 2040 rails, 1120 long, on edge on the table (z 0 to 40), along y from y = −530 to 590, inner faces at
   x = ±195, joined at both ends by printed or aluminium end plates.
2. Rollers: Ø 25, axes at y = −515 (upstream, idler, its bearings in slots for tensioning) and y = 575 (downstream,
   driven), at z = 15. Wrap the driven roller with rubber tape. The belt's top: roller top 27.5 + 2 mm belt ≈ 30.
3. Bed: the 6 mm plate (x −190 to 190, y −505 to 565), resting on printed ledges screwed to the rails' inner faces,
   its top at z = 27.5 ± 0.5, level (spirit level). The belt's return run passes under it, above the table.
4. Belt: 330 wide, centred on x = 0. Tension it so that a 300 g load on it does not let it slip on the driven roller.
5. Side guides: a 2020 extrusion along each edge, x ±173 to ±193, z 50 to 70, held on printed brackets on the 2040
   rails; on its inner face a 3 mm strip, cut to 38 tall, its face at x = ±170, its bottom edge 2 mm above the belt.
   File off every burr on the strip's lower edge: the belt runs under it.
6. End bar: a 2020 across the guides at y = 560 to 580, z 50 to 70, with a 38-tall strip on its upstream face down to
   z = 32.
7. Entry guide walls: the two 200-long strips, 38 tall, lane-side faces at x = ±75, from y = −320 to −120, bottom
   edges 2 mm above the belt, each hung on two `entry_wall_bracket.stl` (at y = −310 and −130) whose feet are screwed
   (M5 into a T-nut) on the side guide's 2020 top. The strip is held by two M3 countersunk screws from the lane side,
   heads flush.
8. Motor: NEMA 17 at the downstream end, outside the frame on the +x side, driving the roller's shaft through the GT2
   20 T → 60 T pulleys (3 : 1).
9. Marks: on the top of the −x side guide, red lines across it at y = −410 (the cart's start), 105, 230 and 430; the
   same at y = −410 on the +x guide.

## 4. Switch and divider

1. Divider: the 12 × 40 flat bar cut to 38 tall and 248 long, on edge along x = 0 from y = 312 to 560, its bottom edge
   2 mm above the belt (z 32 to 70). Bolt its downstream end to the end bar with an aluminium angle; drill and tap two
   M4 holes in its top at y = 326 and 348 for the hub.
2. Blade: glue the head of the M6 × 70 bolt into the counterbore under the blade's root (epoxy; the bolt must turn
   with the blade and its head must not stick out below the blade's bottom).
3. Hub: screw `switch_hub.stl` onto the divider's top (two M4 × 25), its bore over the axis at (0, 300), the stop
   pins upstream.
4. Put the EPDM washer on the bolt, push the bolt up through the hub's bore from below, then a steel washer and the
   nyloc nut on top. The blade hangs on the nut: its bottom 2 mm above the belt (z = 32). Tighten the nut until
   turning the blade by its handle takes 0.3–1.0 N (spring scale, pulling at right angles at the handle) and the blade
   stays where it is left.
5. Set the blade straight (along y, its tip at (0, 160)) and glue the pointer onto the nut, its arrow along the blade.
   The arrow hits the stop pins with the blade at ±34°; fill the engraved lines (0, ±29°, ±34°) with a black marker.
6. Line the blade's two long faces with PTFE tape: the cart slides along the blade's −x face when it is turned aside.

## 5. Start button and belt controller

Wiring: both TMC2209 drivers on the 24 V supply (STEP, DIR, EN to the Nano; 16 microsteps), the Nano on 5 V from the
buck converter, the three buttons to inputs with pull-ups, the lamp to two outputs. The start button sits on a 2020
post at (−235, −160), its cap's top at z = 140 ± 1, in a printed holder; its cable runs down the post and along the
table, away from the robot.

Logic (a short Arduino sketch; any equivalent is fine):
- IDLE (lamp off): ARM → ARMED.
- ARMED (lamp amber): the start button (debounced, 10 ms) → RUN. STOP → IDLE.
- RUN (lamp green): both steppers ramp to speed within 0.1 s and run at a constant step rate; after 40 s, or on STOP,
  they ramp down and stop → IDLE. The start button does nothing outside ARMED.
- Step rates (16 microsteps, 3200 steps per motor turn): lane belt f = v × 3200 × 3 / (π × D), D = the driven
  roller's diameter over the belt (about 27 mm): about 4530 Hz for 40 mm/s. Part conveyor (1 : 1, D about 21.5 mm):
  about 3790 Hz for 80 mm/s. Set the final rates with check (b).

## 6. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Heights.** Belt tops: lane belt 30 ± 1 at five points along its length, part conveyor 115 ± 1. Guide strips,
    divider, end bar and blade: bottoms 2 ± 0.5 above the belt. Start button cap top 140 ± 1.

(b) **Speeds.** Draw a chalk line across each belt and film it (60 fps) against two marks: the lane belt must take
    10.0 ± 0.5 s for 400 mm (38–42 mm/s), the part conveyor 2.50 ± 0.12 s for 200 mm (76–84 mm/s). Write the measured
    speeds in the trial sheet's notes; change the step rates until they fit.

(c) **Start.** Pressing the start button while armed starts both belts within 0.1 s (film the lamp and a belt mark);
    pressing it while not armed does nothing; the belts stop by themselves 40 s later; STOP stops them at once.

(d) **Part on the conveyor.** Ten runs from its start mark: the cube rides without slipping, turning or drifting more
    than 3 mm sideways; its centre passes the conveyor's end 2.2 ± 0.1 s after the press, and then it falls off.

(e) **Cart.** Masses: part 35 ± 3 g, cart 160 ± 10 g (glue steel washers into the underside pocket to reach it).
    Ten runs of the cart alone from its start mark, then ten with the cube lying in it:
    - blade straight: the cart runs into the blade's tip and stops there, the belt slipping under it;
    - blade at its +x stop (+34°): the cart slides along the blade into the near lane every time, without stopping or
      tipping; its centre passes the y = 230 mark 16–18 s and the y = 430 mark 21–23 s after the press.
    If it hesitates on the blade, renew the PTFE tape and check that the belt's top is not glossy.

(f) **Switch.** Turning force 0.3–1.0 N at the handle; it stays where it is left; it stops at 34 ± 1° on both sides;
    the cart pressing on the turned blade does not move it off its stop.
