# Building the S12 objects

All sizes in mm. x, y, z are the task's frame (SOP section 1): origin on the table top, x to the arm's right, y forward
(away from the arm), z up. Everything stands on the layout sheet `print/layout_sheet_A1_1to1.pdf`;
`images/layout_top_view.png` shows the whole scene from above.

What you build:
- the **paddle**: a plate on a holder, clamped to the YAM's gripper housing;
- the **puck** and two **lanes** with low-friction (PTFE) surfaces;
- three **devices** run by one **scene controller** (an Arduino): the **kicker** (a micro servo with an arm), the
  **bridge** (a platform on a geared stepper) and the **gate** (a leaf on a micro servo);
- the **backstop** and the **start lamp**.

## 1. Parts list

Printed (PLA or PETG; 0.4 mm nozzle, 0.2 mm layers, 4 walls, 5 top / 5 bottom layers unless stated):

| Part | Qty | Size and shape | Colour | Infill |
|---|---|---|---|---|
| Paddle plate | 1 | 100 (wide) × 50 (tall) × 12 (thick), edges rounded r 1 | matte black | 30 % |
| Paddle holder | 1 | a bar 12 × 12 from the middle of the plate's back face, then up and back to the clamp, so that the plate's centre lies 120 along the TCP's x axis and 40 along its z axis (beyond the fingertips) from the TCP; it passes between the open fingers without touching them (5 mm clearance each side) | grey | 100 % |
| Housing clamp | 1 | a two-part collar that closes around the YAM gripper housing behind the fingers, two M3 screws per side; the holder is bolted to it | grey | 100 % |
| Puck | 1 (+2 spares) | block 44 × 44 × 24, 1 mm chamfer on the four bottom edges | matte orange | 20 % (tune for the mass) |
| Source lane | 1 (in 2 segments) | 280 × 85 × (34 − film), joined with two 6 mm dowels | white or light grey | 15 % |
| Exit lane | 1 (in 2 or 3 segments) | 440 × 110 × (30 − film), a notch 26 × 2 in its +y edge at x 357 to 383 for the gate servo | white or light grey | 15 % |
| Bridge platform | 1 | 200 × 100 × 10, a hub under its centre with a D-bore for the 28BYJ-48 shaft (5 mm, 3 mm flat); a black mark across each short side | matte blue | 25 % |
| Bridge motor mount | 1 | a plate with a cup holding the 28BYJ-48 body upright under the bridge's centre, shaft up, so that the platform's top is at 32 | grey | 30 % |
| Kicker arm | 1 | 120 × 16 × 18 bar with a hub for the servo horn at one end | grey | 100 % |
| Kicker stand | 1 | holds the micro servo upright, shaft up at (70, −150), so that the arm spans z 38 to 56 | grey | 30 % |
| Gate leaf | 1 | 120 × 55 × 12, a hub for the servo horn at one end; a 24 × 24 × 24 block on top of the free end | leaf yellow, block red | 15 % |
| Gate servo holder | 1 | holds the micro servo, shaft up at (370, 180), in the exit lane's notch, so that the leaf's lower edge is 1.5 above the lane | grey | 30 % |
| Backstop | 1 | 20 × 140 × 80 | dark grey | 15 % |
| Lamp post | 1 | a 60 mm post with a cap for a 10 mm LED, on a 60 × 60 foot | grey (cap: clear or white) | 20 % |

Bought:

| Part | Qty | Note |
|---|---|---|
| Arduino Uno or Nano (or a clone), USB cable to the robot PC | 1 | the scene controller |
| 28BYJ-48 5 V geared stepper with ULN2003 driver board | 1 | turns the bridge |
| MG90S metal-gear micro servo (0.2 N m, 0.1 s/60° or faster) | 2 | kicker and gate. A faster digital micro servo (about 0.06 s/60°) follows the gate's 0.3 s opening more closely |
| 5 V 3 A power supply | 1 | for the servos and the stepper; common ground with the Arduino |
| Push button (normally open) | 1 | ARM |
| LED: one 10 mm green (start lamp), one 5 mm amber (armed), with 220 Ω resistors | 1 each | |
| PTFE adhesive film or tape, 0.13 mm thick, 50 mm and 100 mm wide | about 1.5 m | lane tops and the puck's sole |
| M3 screws and nuts, 6 mm dowels, double-sided carpet tape | | |

Tools: kitchen scale (1 g), steel rule, small spirit level, fine black permanent marker, a phone or camera that films
at 60 fps or more, a stopwatch.

## 2. Assembly

Paddle
1. Bolt the holder to the plate's back face (two M3 countersunk screws from the front, flush) and to the clamp.
2. Close the clamp around the gripper housing behind the fingers, the plate hanging below and in front of the
   fingertips. Open the fingers fully (94 mm). Check: the holder touches neither finger over the fingers' full stroke
   down to 30 mm (the driver keeps them open; the margin is for safety). With the robot at its start pose the plate is
   upright, its lower edge 75 ± 2 above the table, its faces square to the x axis (parallel to the source lane's end).
3. Weigh the paddle with its holder and clamp before mounting: about 180 g (120 to 250 g is allowed; write the
   measured value in the trial notes if it differs by more than 20 g).

Puck
4. Cover the puck's sole with one piece of PTFE tape, no wrinkles, trimmed flush with the chamfers. Weigh: 35 ± 2 g
   with the tape (change the infill or add a steel washer inside a pause-at-height print).

Lanes
5. Join the lane segments with the dowels; cover each lane's top with PTFE film in one piece along its length (no
   joint across the puck's path), pressed flat with a cloth. Heights with the film: source lane 34.0 ± 0.5, exit lane
   30.0 ± 0.5.
6. Draw on the source lane's top, along its +y edge (in the 11 mm strip between the puck's path and the edge): a tick
   every 10 mm from x = −220 to 60, every 50 mm a longer one; and the puck's start outline, a 44 × 44 square centred
   at (35, −78), in thin lines.
7. Draw on the exit lane's top: the doorway line x = 370 (dashed), the goal line x = 480 with ticks at y = 75 and 165,
   and from the hinge (370, 180) the two gate angle lines, 80 mm long, at 57.3° (1.0 rad) and 11.5° (0.2 rad) from the
   closed leaf's line, turned towards +x: they end at (437, 137) and (386, 102).

Bridge
8. Put the 28BYJ-48 in its mount, shaft up, and the platform's hub on the shaft. Check: platform top at 32.0 ± 0.5
   all over (it must not wobble more than 0.5 mm at its ends while turning). Draw the start marks on the layout sheet
   at the platform's two short sides (x = 80 and 280, y = −50).

Kicker and gate
9. Fix each servo in its holder. Mount the kicker arm on its horn pointing +y, and the gate leaf on its horn lying
   along x = 370 (closed), both with the controller powered and in its start state (step 12), so that the horn sits at
   the start angle.

On the table
10. Tape the layout sheet as the SOP says. Put carpet tape under the lanes, the bridge's motor mount, the kicker stand,
    the gate servo holder, the backstop and the lamp foot, and press each onto its outline. The lanes' outer edges
    and the bridge's swept circle (radius 112 about (180, −50)) must not meet: at least 2 mm between them.

Scene controller
11. Wiring: ULN2003 IN1–IN4 to Arduino D4–D7; kicker servo signal to D9, gate servo signal to D10; ARM button between
    D2 and GND; green lamp LED (with 220 Ω) on D11, amber LED (with 220 Ω) on D12. The servos and the ULN2003 take
    their power from the 5 V 3 A supply, not from the Arduino; connect the supply's ground to the Arduino's GND.
12. Load `firmware/s12_scene_controller/s12_scene_controller.ino` (Arduino IDE, board Uno or Nano). Open the serial
    monitor at 115200 baud: it prints "ready". Press ARM: "ARMING", then "ARMED" and the amber LED. Send `g`: "START",
    the green lamp, and the three devices run for 60 s.
13. Set `BRIDGE_DIR` so that the bridge turns clockwise seen from above, `GATE_CLOSED_US` so that the closed leaf lies
    on the doorway line, `GATE_US_PER_DEG` so that the open leaf (83°) lies on its mark, and `KICK_START_US`,
    `KICK_END_US` so that the kicker arm points +y at the start and −x at the end. Load again after each change.

## 3. The driver's start signal

The devices start at the robot's first control step. The lab's driver (`robot_service/my_robot.py`) opens the
controller's serial port once, when it starts (opening it resets an Arduino Uno: do it before the first trial, not per
command), and writes one byte `g` in every `command()`, without waiting:

```python
import serial                                   # pip install pyserial
self.scene = serial.Serial("/dev/ttyACM0", 115200, timeout=0, write_timeout=0)   # in __init__
...
def command(self, q_target):
    ...                                         # send the joint targets to the arm
    try:
        self.scene.write(b"g")                  # the scene controller starts at the first one after ARM
    except serial.SerialException:
        pass                                    # never let the scene controller stop the arm
```

The controller ignores `g` unless it is armed, so the moves of the reset (home) do not start anything: the operator
arms it only after the robot has stopped at home.

## 4. Acceptance checks (before the first trial, and after anything is rebuilt)

(a) **Heights and clearances.** Source lane top 34.0 ± 0.5, bridge top 32.0 ± 0.5, exit lane top 30.0 ± 0.5, all level
    (spirit level). Turn the bridge a full turn (send `g` after ARM): it touches neither lane, and the gap between its
    ends and the lanes' edges is at least 2 mm.

(b) **Bridge speed.** From "START", the bridge makes a full turn in 17.95 ± 0.2 s (time 3 turns with a stopwatch:
    53.9 ± 0.5 s); it turns clockwise seen from above.

(c) **Gate cycle.** Film the gate from above at 60 fps or more for 10 cycles: closed to fully open (83 ± 3°, the leaf on
    its mark) in 0.3 s; open for 0.6 s; closed again 0.6 s later; one cycle every 2.6 s (10 cycles in 26.0 ± 0.1 s). The
    leaf passes the 57° line no later than 0.25 s after it starts to open and does not touch the lane.

(d) **Kick.** Put the puck on its start outline, ARM, send `g`, film from above at 60 fps or more, 10 times. The puck's
    speed just after the kick, from its centre's travel between x = 0 and x = −50: 550 ± 30 mm/s in every kick, the
    10 within ± 20 mm/s of their mean (change `KICK_MS`: a longer sweep, a slower puck). Its sliding distance (from its
    start, centre x = 35, to where it stops): 207 ± 30 mm, the 10 within ± 15 mm of their mean, and its centre stays
    within 10 mm of y = −78. If it slides too short, clean the film and the sole or replace the sole's tape; too long,
    roughen the sole lightly with fine sandpaper. Record the means in the trial notes; `kicker.speed_mm_s` and `puck.slide_mm` in
    `sites/reference.md` are the values the AI is told.

(e) **Bridge transfer.** Put the puck by hand on the bridge's end near the source lane (its centre at (105, −50)) just
    after "START": after the quarter turn it slides or is carried onto the exit lane in at least 8 of 10 tries. (This
    checks the step heights and the bridge's surface; the robot does not depend on it.)

(f) **Start signal.** With the robot service and the robot at the start pose, ARM the controller, press "Reset done"
    in a test trial, and send one short motion. In the recording of W1, the green lamp lights within one frame (33 ms)
    of the record check's start frame (`files/tools/s12_record_check.py`).

(g) **Paddle.** With the robot at its start pose: paddle centre at (−130, −78, 100) ± 2, lower edge 75 ± 2, upright
    ±1°. Push the paddle's edge with 10 N (a 1 kg weight on a string over a pulley, or a luggage scale): it moves less
    than 1 mm in its clamp.
