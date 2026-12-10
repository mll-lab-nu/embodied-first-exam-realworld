# D11: building the task's objects

All sizes in mm. World frame: origin on the table top, x from the left arm towards the right arm, y to the left arm's
left, z up; z = 0 is the table top. Fixture frame: origin = centre of the channel floor's top surface, x towards the
outlet (the gate), z up. The layout is in `images/layout_top_view.png`.

## 1. Parts

### Printed (files in `stl/`, all in mm; each file is a set of closed shells that the slicer merges)

| File | Qty | Colour (matte) | Size | Model frame |
|---|---|---|---|---|
| `fixture_body.stl` | 1 | grey | 188 × 135 × 120 | fixture frame |
| `fixture_latch.stl` | 1 | orange | 24 × 106 × 57 | fixture frame, latch up (closed) |
| `fixture_stand.stl` | 1 | grey | 120 × 90 × 110.5 | origin under the fixture's origin, on the table; its top slopes 1° down towards +x |
| `chute.stl` | 1 | light grey | 161 × 82 × 27 | origin = top of the floor at the upper end, x down the chute |
| `chute_legs.stl` | 1 (two blocks) | grey | 20 × 82 × 56 and 20 × 82 × 45 | chute frame, on the table |
| `basin.stl` | 1 | grey | 140 × 130 × 33 | origin = centre of its bottom face |
| `peg.stl` | 1 | grey | 160 × 16 × 111 | peg frame: origin = centre of the peg's top, z up, the peg hanging down to z −70, x towards the peg's side away from the hand. The TCP is at (−120, 0, 20) |
| `ball_32mm.stl` | 1 (+1 spare) | blue | Ø 32 | centre at the origin |

What the parts make:

- **Fixture body** (as in the simulation, with what a real latch needs): the channel floor (x −70 to 20, 56 wide,
  10 thick); two walls 12 thick and 45 high above the floor (x −68 to 68, inner faces at y ±28, from z −5); a stem
  (16 wide) behind the floor carrying the handle (x −119 to −105, 34 wide, 39 tall; with a 1 mm rubber pad on each of
  its two 34 × 39 faces it is 16 thick, as in the simulation); the socket on the +y side (walls 16 thick, 28 × 28
  opening centred at (20, 65), from z 60 to its mouth at z 90), joined to the +y wall by two webs. For the latch: a
  2-deep groove in each wall's inner face at x 19–31; a notch through the +y wall below z 11 at x 16–34 for the latch's
  bar; guide fingers at x 16–19 and 31–34 on both sides from the walls down to z −30, and a tie between the +y fingers
  at z −30 to −27 (the latch's down-stop: the gate's top can go down to 6 below the floor); two small ledges inside the
  walls' tops (x 21–29) that anchor the springs.
- **Latch** (one part): the gate (x 20.3–29.7, 59 wide, 20 tall from the floor's level), which slides in the grooves
  and closes the channel's end; a bar (16 wide, 10 tall) from the gate's middle through the notch to the outside of the
  +y wall; a stem up from the bar's end and the button (22 × 22, 16 thick, top at z 57) under the socket's opening. A
  thin white index line goes round the stem at z 30, and a black mark on the socket's outer web face marks where that
  line is when the latch is 17 down.
- **Stand**: a post 60 × 48 with a sloping top (110 at its centre, 1° down towards +x) on a 120 × 90 × 5 foot.
- **Chute**: floor 161 long, 66 wide inside, 5 thick; walls 8 thick, 22 above the floor. Its legs: two blocks, 56 and
  45 tall, centred 10 and 110 down the chute from its upper end. A thin black line along the floor's centre line, for
  the top camera.
- **Basin**: inside 130 × 120, floor 5, walls 5 thick and 28 above the floor.
- **Peg** (as in the simulation): a 16 × 16 rod, 70 long, hanging from its top; a 12 × 12 bridge from its back
  (x −64 to −8, z −12 to 0), a post at x −70 (z −12 to 35) and a bar from x −152 to −58 at z 29–41, which passes
  between the open fingers, 9 to 21 above the TCP (the TCP is at z 20 in this frame).

### Clamp bracket for the peg (drawn by the lab to its gripper)

The simulation fixes the peg rigidly to the gripper's housing, its bar between the open fingers. The real peg needs a
bracket that does the same; we give its requirements, not a print file, because it must fit the lab's gripper housing:
- it holds the bar's rear end (x −152 to −125 in the peg frame) in a 12.2 × 12.2 slot with two M3 screws across it, and
  rises from there, behind the fingers' travel, to a two-part collar that clamps around the gripper's housing above the
  fingers with 2–4 M3 screws (or uses the housing's own threaded holes, if it has any);
- with the bracket closed, the peg's top is at (0.12, 0, 0.02) m in the TCP frame and the peg is parallel to the TCP's
  z axis (vertical when the gripper points straight down), ±1 mm and ±0.5°; its tip at (0.12, 0, 0.09) m;
- the open fingers (about 94 apart) do not touch the bar or the bracket anywhere in their travel down to about 20 apart;
- PETG, 5 walls, 50 % infill; at most 50 g.

### Bought

| Item | Qty | Use |
|---|---|---|
| Extension spring, about 4 mm outside diameter, 0.3–0.4 mm wire, free length about 13 mm (inside the hooks), rate about 25 N/m (from a small-spring assortment) | 2 (+2 spare) | pull the latch up: together about 0.5 N with the latch up, 1.3 N at 17 down |
| M2 × 8 screws and nuts | 4 | spring anchors (ledges and gate) |
| Self-adhesive rubber sheet, 1 mm, matte black | 1 small piece | the handle's two grip faces (34 × 39 each) |
| Self-adhesive felt, 2 mm | 1 piece 130 × 120 | the basin's floor (stops the ball bouncing) |
| White and black paint markers, fine | 1 each | the latch's index line and mark; the chute's centre line |
| Double-sided tape, masking tape | 1 roll each | stand, chute legs and basin to the table; marks |
| Optional: solid ball, Ø 32 ± 0.5, 18–27 g, matte blue, not bouncy | 1 | instead of the printed ball |

Tools: kitchen scale (1 g), spring scale (0–5 N), steel rule, calipers, square, angle gauge, 1.6 and 2.0 mm drills.

## 2. Printing

Layer height 0.2 mm (ball 0.15 mm), 0.4 mm nozzle, PETG (PLA for the ball). Orientation: as the file is drawn,
except the latch (on its side, the gate flat on the bed) and the peg (on its side, the rod along the bed).

| Part | Walls | Top / bottom layers | Infill | Supports | Notes |
|---|---|---|---|---|---|
| Fixture body | 2 | 3 / 3 | gyroid, the same everywhere (no denser modifier), about 25 %: set it so that the slicer's estimate is 142 g | under the socket and the webs | target 142 g, so that the assembled fixture weighs 165 g as in the simulation, its mass spread as evenly as the simulation's; the grooves and the notch must stay clean: test-fit the latch |
| Latch | 3 | 4 / 4 | 30 % | none (on its side) | about 18 g; before the springs are hooked in, it must drop by its own weight from its top stop to its down-stop |
| Stand, chute legs | 3 | 3 / 3 | 15 % | none | |
| Chute, basin | 3 | 4 / 4 | 20 % | none | the chute's floor smooth (top surface up) |
| Peg | 5 | 5 / 5 | 60 % | under the bar and the bridge | at most 40 g |
| Ball | 4 | — | 100 % | tree supports under the lower half | sand off the marks; about 21 g |

## 3. Assembly

1. Test-fit the latch: slide the gate into the two grooves from below and the bar into the notch; the latch must
   slide freely between its stops (bar against the notch's top; bar on the tie, 26 lower). Sand or trim where it
   sticks.
2. Drill a 2.0 mm hole down through each ledge at (25, ±26) and a 1.6 mm hole across the gate's top corners at
   (25, ±24, 16). Hook a spring between each ledge (an M2 screw and nut as the anchor) and the gate's hole (a short
   M2 screw through it, or the spring's hook straight in). The springs hang along the walls' inner faces, 6 or more
   clear of a ball rolling down the channel's middle.
3. Check with the spring scale on the button: the latch rises by itself from any depth to its top stop; holding it
   17 down takes the force given in the SOP's objects table (± 0.3 N). With the latch 17 down, the gate's top is at
   most 3 above the floor.
4. Stick a 1 mm rubber pad on each of the handle's two 34 × 39 faces. The simulation gives the fingers a rubber-like
   friction (coefficient 1.2 static, 1.0 sliding, against 0.3 for the printed parts; PhysX averages the two, so about
   0.75 on the handle); the pads give the real fingers a similar grip on the printed handle. Draw the latch's white
   index line and the black mark (section 1); draw the chute's centre line.
5. Weigh the fixture with latch, springs, screws and pads: 165 ± 5 g (the SOP's objects table), as the simulation's
   fixture (140 g body, 25 g latch). Then find its balance point: laid across a rod (or a ruler's edge) running along y
   under the channel floor, latch up and without the ball, it balances with the rod at x = −3 ± 5, about 109 ahead of
   the handle's centre, as in the simulation. If the balance point is too far back, glue M4 nuts (about 1.3 g each)
   under the floor near the gate until it is right; if the mass then exceeds 170 g, reprint the body with less infill.
6. Tape the stand, the chute's legs (chute glued or taped on them, its floor's top at 62 and 45 at its two ends, its
   centre line on y = 50) and the basin (felt liner in) on their marks.
7. Mount the peg (section 4), move the arms to the start pose, put the fixture on the stand and the ball against the
   gate.

## 4. Mounting the peg on its gripper

The peg is mounted once, before the trials, and stays mounted. The right gripper is NOT part of the AI's action: the
driver keeps it fully open.

1. Move the right arm to its start pose (SOP), gripper pointing down, fingers fully open.
2. Slide the peg's bar between the open fingers from behind; the peg hangs on the side of the TCP that points towards
   −y in the world at the start pose.
3. Close the bracket's collar around the housing and the slot around the bar; tighten the screws.
4. Check: the tip at (80, 130, 230) ± 3 and the peg vertical ±1° (square against a level). Pushed gently by hand, the
   peg does not move on its gripper.
5. Command the right gripper closed to 20 mm and open again (once, before the trials): the fingers must not touch the
   bar or the bracket.

## 5. Acceptance checks (operator, before the first trial and after any part is replaced)

| Check | Target | How |
|---|---|---|
| Fixture | mass as in the SOP (± 5 g) and balance point at x = −3 ± 5 (section 3, step 5); latch free, rising by itself, force as in the SOP (± 0.3 N); open gate at most 3 above the floor | scale, spring scale, calipers |
| Ball | Ø 32 ± 0.5, mass as in the SOP (± 2 g); placed on the channel floor of the fixture on its stand, it rolls against the gate and stays | calipers, scale, look |
| Grip | with the ball in it, the fixture gripped by the YAM's left gripper by its handle (fingers fully closed on the 16 mm handle, fingertips about 14 deep), lifted 50 and moved 100 sideways at about 0.2 m/s and stopped: it tilts less than 3° in the fingers and does not slip. If it fails, check the pads, the fixture's mass and its balance point, and repeat; the trials start only after it passes | the robot, by a short test program, before the trials |
| Delivery | fixture held by hand with the outlet over the chute's upper end, latch pressed: the ball runs down the chute into the basin and comes to rest there within 2 s | by hand, 5 times |
| Peg at the start pose | as section 4, step 4 | steel rule, angle gauge |
| Clearance | the right gripper's fingers do not touch the peg | look |
