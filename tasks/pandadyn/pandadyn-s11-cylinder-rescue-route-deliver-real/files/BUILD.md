# Building the S11 objects

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, x away from the arm, y to the
arm's left, z up. `images/layout_top_view.png` shows the whole scene from above. Mark the origin and the x axis on the
table with tape and place every part from them with a steel rule and a square (±3 mm unless stated).

What you build:
- the **riser** for the YAM (its base 150 above the table);
- the **receiver tray** with its adapter and a clamp around the YAM's gripper housing;
- the **cylinder** (a capsule, 38 across, 76 long);
- the **lane** (a sloping slab with a servo gate) and the **start pad** with its LED;
- the **guide channel** on its support block;
- the **pocket** on a belt-driven **linear stage**;
- the **release box** (Arduino Nano) that, at the pad's press, drops the gate, lights the LED and starts the pocket.

## 1. Parts list

Printed (PETG, matte; PLA works for all but the tray and clamp):

| Part | Qty | Size | Colour |
|---|---|---|---|
| Cylinder, `stl/cylinder_capsule.stl` | 1 (+1 spare) | capsule, Ø 38, 76 end to end | matte orange |
| Tray | 1 (+1 spare) | outer 120 × 120 × 35: floor 120 × 120 × 5; walls 5 thick and 30 above the floor's top on the +x, +y and −y sides; no wall on −x | matte blue |
| Adapter | 1 | 12 × 12 bars (tray frame, origin at the floor's top centre): post x −6..6, y −61..−49, from the wall top up to z 41; bar x −6..6 from the post to y −126 (z 29..41); bar along −x from x 0 to −120 at y −126..−114 (z 29..41); riser x −120..−108, y −126..−114, from z 29 up between the open fingers to the clamp (the TCP is at (−120, −120, 80) in this frame) | grey |
| Gripper clamp | 1 | two halves around the gripper housing, 25 tall, 6 thick, lined with 1 mm rubber, joined by 4 M3 screws; the riser is screwed to its front half | grey |
| Lane slab | 1 | 200 × 100 × 16, a slot 6 (x) × 30 (y) at x = −135, centred on y = 50; smooth top with a 1 mm line at y = 50 | grey |
| Lane block | 1 | 80 (x) × 100 (y), top sloping from z 92.0 (x = −180) to 88.8 (x = −100); a cavity for the servo under the slot | grey |
| Gate finger | 1 | 6 thick, 28 wide, on the servo horn; up: 15 above the lane; down: 2 below it | dark grey |
| Start pad | 1 | housing 70 × 70 × 55 with a lever microswitch and a spring; lid 50 × 50 × 5, top at z 70 at rest, 10 travel, switch closes at 3; an arm to the LED at (180, −40), 40 above the table | grey |
| Guide channel | 1 (two halves, glued) | floor 200 × 156 × 10 (x −180..20); side walls 8 × 22 above the floor over x −196..20; entry wall x −196..−180, top 30 above the entry floor | grey |
| Guide block | 1 | 116 (x) × 156 (y), top sloping from z 140.3 (x = −196) to 138.0 (x = −80) | grey |
| Pocket | 1 | open box, outer 160 × 160, floor 5, walls 5 thick, 60 above the floor's top; on a base that puts the floor's top at z 90 on the stage's carriage | matte blue |

Bought:

| Part | Qty | Note |
|---|---|---|
| Riser: 10 mm aluminium plate 160 × 160 on four 2020 extrusions, or a solid block | 1 | top at 150 ± 2 above the table; bolt pattern of the YAM's base; two C-clamps to the table |
| Belt-driven linear module, ≥ 300 mm stroke, NEMA 17, GT2 belt and 20-tooth pulley (40 mm per turn) | 1 | off the shelf, or 2040 V-slot, a gantry plate, belt and pulley; mechanical end switch at the −x end |
| Arduino Nano | 1 | runs `tools/s11_release_box.ino` |
| TMC2209 (or A4988) stepper driver, 1/16 microstepping | 1 | |
| MG90S micro servo (metal gears) | 1 | the gate |
| Lever microswitches (e.g. Omron SS-5GL) | 2 | the pad, the stage's home |
| Push button | 1 | RESET, on the box |
| Red LED, 5 mm, bright; 330 Ω resistor | 1 | on the pad's arm, seen by all four cameras |
| 12 V 2 A supply, 5 V 2 A regulator for the servo | 1 each | |
| M3 screws and nuts, double-sided carpet tape, 1 mm rubber sheet, compression spring (about 0.1 N/mm, 15 long) | | |

## 2. Printing

0.4 mm nozzle, 0.2 mm layers, 4 walls, 5 top and bottom layers unless stated.
- Cylinder: upright, tree supports under the lower half; 2 walls, about 15 % gyroid infill; sand the support marks
  smooth. Weigh it: 35 ± 3 g (change the infill).
- Tray: floor on the bed; 30 % infill. Adapter: on its side, 100 % infill (12 mm square bars, stiff). Tray, adapter and
  clamp together: 200 ± 20 g with the screws.
- Lane slab and channel: top face on the bed (smooth); 25 % infill. Pocket: floor on the bed; 15 % infill.

## 3. Assembly

The YAM and its tray
1. Clamp the riser to the table, its top's centre at (−300, −50), its edges along the axes; bolt the YAM's base on it,
   facing +x. Its base frame (the mounting face's centre) is then at (−300, −50, 150) ± 2.
2. Measure the gripper housing's outer section and print the clamp to fit it. Put the clamp around the housing, rubber
   inside, and tighten the 4 screws so that it cannot turn or slide. Screw the adapter's riser to the clamp's front
   half and the adapter's post to the tray's −y wall (2 M3 screws).
3. The driver opens the gripper fully at start-up and keeps it open; the riser runs between the open fingers and must
   not touch them (about 40 mm to spare on each side).
4. Drive the robot to its start pose and check (a).

Lane and start pad
5. Fit the servo in the lane block's cavity, the finger on its horn under the slot. Tape the block on the table at
   x −180..−100, y 0..100, and the slab on the block (its −x end flush with the block's −x side, its slot over the
   finger). The slab's +x part (x −100..20) overhangs: nothing stands under it.
6. Tape the start pad on the table, the lid's centre at (100, −40), the LED's arm towards +x.

Guide channel
7. Tape the guide block at x −196..−80, y 172..328 and the channel on it, its entry wall at x −196..−180. The channel's
   exit half overhangs: nothing stands under it.

Pocket and stage
8. Fix the linear module on the table along x, its carriage's centre line at y = −240, the home switch at the −x end.
   Screw the pocket's base and the pocket on the carriage.

## 4. The release box

Wiring (Arduino Nano): pad switch D2 to GND (normally open), RESET button D3 to GND, LED D4 through 330 Ω, driver STEP
D5, DIR D6, EN D7, home switch D8 to GND (normally open), servo signal D9; the servo on the 5 V regulator, the driver
on 12 V, all grounds joined. Load `tools/s11_release_box.ino`. At power-up and at RESET the gate rises, the LED goes
out and the stage homes, then drives the pocket to its rest position. At the first press of the pad: the LED lights,
the gate drops, and the pocket's centre follows x = −40 + 80 · sin(0.5 t) (t in s since the press) until RESET.

## 5. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Tray pose.** Robot at the start pose: the tray's floor-top centre at (100, 0, 90) ± 3, level ± 1° (spirit level
    on the floor), the open side facing −x, its walls along the axes ± 1°. Push the tray by hand with about 5 N in each
    direction: it must not turn or slide on the gripper.

(b) **Masses.** Cylinder 35 ± 3 g; tray with adapter and clamp 200 ± 20 g (enter the measured value as `tool.mass_g`).

(c) **Heights.** Lane top 108 ± 1 at x = −180 and 100 ± 1 at x = 20; channel floor 150 ± 1 at x = −180 and 146 ± 1
    at x = 20; pocket floor 90 ± 1; pad lid 70 ± 1; riser top 150 ± 2.

(d) **Gate and lane.** Set `GATE_UP_DEG` so the finger stands 15 above the lane and `GATE_DOWN_DEG` so its top is 2
    below the surface. Put the cylinder against the finger and press the pad with a stick ten times (RESET between).
    Film from the side at 60 fps: the time from the LED lighting to the cylinder's centre passing x = 20 has a mean
    within 0.9–1.5 s (enter it as `lane.release_to_edge_s`; aim for 1.2) and every run within ± 0.05 s of the mean; the
    speed over the last 60 mm before x = 20 is 0.27–0.33 m/s. Too slow or too fast: change the slope by shimming the
    block's −x end (1 mm changes the speed by about 0.02 m/s) and repeat (c).

(e) **Channel.** Put the cylinder at rest in the channel, axis along y, its centre at x = −150: it must roll out of the
    exit end by itself within 2.5 s, without touching a side wall more than briefly.

(f) **Pocket.** After RESET the pocket's centre is at x = −40 ± 2 (set `HOME_TO_REST_MM`). After a press it turns at
    x = 40 ± 2 and −120 ± 2 (check `DIR_SIGN` if it starts towards −x), and five full cycles take 62.8 ± 0.3 s.

(g) **Pad.** The lid goes down with at most 2 N; the LED lights when the lid is 3 ± 1 below its rest; a second press
    before RESET does nothing.
