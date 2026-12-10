# Horseshoe ring (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `horseshoe_ring`, very easy, on two YAM arms; `cam_top`; dashed goal line, no blue line) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The horseshoe-ring scene in simulation](files/images/scene_simulation.jpg) |

Two flat horseshoes lie one behind the other, joined eye to eye by two closed chain links; a copper ring lies around
the near horseshoe. The robot must take the ring off, lay it inside the green square, and leave the horseshoes and
links left of the blue line, still linked. The simulation render is the reference photo until a real one is taken; the
simulation draws the goal as a dashed line and shows no blue tape.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Goal square, middle of the green tape | +52.9 … +305.4 | 141.1 … 393.6 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line; its inner edge is the limit |
| Separator, middle of the blue tape | +25.9 | from the front edge to the far edge | ±1 mm; {{ tape.width_mm }} mm tape centred on the line (its left edge at +23.9) |
| Near horseshoe, seen from above | −118.9 … +18.9 | 90.2 … 254.3 | ±2 mm, ±1° about z; round end (−50.0, 90.3), eye centres (−74.0, 236.4) and (−26.0, 236.4) |
| Far horseshoe, seen from above | −118.9 … +18.9 | 280.3 … 444.5 | ±2 mm, ±1° about z; round end (−50.0, 444.3), eye centres (−74.0, 298.2) and (−26.0, 298.2) |
| Chain links | −82.2 … −56.5 and −44.1 … −18.1 | 219 … 294 | through the facing eyes (left eyes / right eyes), lying flat |
| Ring, outer edge seen from above | −125.7 … +29.5 | 107.3 … 261.6 | ±3 mm; centre (−48.1, 184.4); near side on the near horseshoe's round end (top 22 mm above the table), far side on the table under both chain links |

Both horseshoes rest on their round end and the bottoms of their eyes, tilted about 3° (the eye end higher); this
comes by itself.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other green, blue, grey, copper or metal objects on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Tape the green square along its outline and the blue separator along its line, each tape centred on the drawn line,
   the blue tape from the table's front edge to its far edge.
3. Mark the black dots (each horseshoe's round end and eye centres) and the orange dots (the ring's outer edge) on the
   table with 2 mm pencil dots through the paper. Remove the paper: trials run with no paper under the puzzle.
4. Practise taking the ring off and putting it back on (step 3 below) until the whole reset takes under 3 minutes.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Check every piece: no crack at the eyes, links closed (no gap at their joint), ring closed and round; replace a
   damaged piece.
3. If the ring is off the puzzle, put it back on (the robot's way off, in reverse): lay the ring flat on the table;
   fold the far horseshoe over onto the near one, face down, so that their outlines match and the links fold between
   the eyes; hold the pair upright on its round ends and lower it, round ends first, through the ring to the table;
   lay the pair down flat with the ring around it; fold the top horseshoe back over to its place. The ring now lies
   around the near horseshoe and under both links.
4. Lay the near horseshoe on its three dots, eyes up and legs pointing away from the arms, and the far horseshoe on
   its three dots, legs pointing towards the arms (±2 mm). Lay both links flat between the facing eyes.
5. Lay the ring on its four orange dots (±3 mm), its near side on the near horseshoe's round end and its far side on
   the table under both links. Let go and wait 5 s: nothing may move.
6. Check that both tapes are unbroken and on their lines, the horseshoes do not touch the blue tape, and nothing else
   is on the table; compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. One arm is not
enough in practice: the simulation's way off folds one horseshoe onto the other and tips the pair up, with a hand on
each.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, at least 30 mm stroke; can hold a horseshoe by its 8 mm band or its eye, and the ring by its {{ ring.wire_mm }} mm wire, and turn them over | {{ robot.gripper }} |
| Reach | each arm reaches the whole puzzle; the right arm also the whole green square; gripper pointing down or tilted, from the table top to 250 mm above it | |
| Control | joint position targets; the service's control period is the robot's (30 Hz on the reference robot) | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; an e-stop within the operator's reach | |

**Payload and grip sources.** The YAM's product page (https://i2rt.com/products/yam-6-dof-arm) states "Nominal
Payload: 2 kg", "Gripper Throw: 95 mm" and "Max. workspace range: 750 mm". i2rt publishes no rated gripping force. Its
SDK documentation (https://doc.i2rt.com/products/yam) says: "The SDK includes automatic gripper force limiting when the
gripper is clogged (stalled against an object). This is enabled by default with `limit_gripper_force=50.0` N." It
describes the linear_4310 gripper as having "Slightly more gripping force than the 3507".

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, no depth; calibrated in the frame of section 1)

| Name | Mount | Position |
|---|---|---|
| `cam_top` | fixed bracket behind the arms, {{ top_camera.model }} | ({{ top_camera.position_mm[0] }}, {{ top_camera.position_mm[1] }}, {{ top_camera.position_mm[2] }}) mm ±10, facing +y, pitched down {{ top_camera.pitch_deg }}° ±1° |
| `cam_left_wrist` / `cam_right_wrist` | on each wrist, {{ wrist_camera.model }} | {{ wrist_camera.mount }} |

**Resets.** On `/reset` the robot service moves the arms straight to the start pose, joint by joint, opening the
grippers on the way. Watch every reset: if a gripper still holds a piece and the motion would drag or fling the
puzzle, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Horseshoe | 2 + 1 spare | 164.3 × 137.8 × 24.8 mm (band 16 × 8 mm, eyes of 5.6 mm bar standing 12.4 mm above and below the band's mid-plane), grey; {{ horseshoes.mass_g }} g | print `files/stl/horseshoe.stl` flat, {{ horseshoes.material }}, 0.2 mm layers, ≥ 4 perimeters, supports under the eyes only, 100 % scale (about 58 g in PLA); remove every support scar inside the eyes |
| Chain link | 2 + 1 spare | closed oval, 74.8 × 22.8 mm outside, {{ chains.wire_mm }} mm round wire, about {{ chains.mass_g }} g; `files/stl/chain_link.stl` gives the shape | bend {{ chains.wire_mm }} mm steel or stainless rod around a 69 × 17 mm former, thread it through one eye of each horseshoe, then close it: silver-solder or braze the joint, or glue it into a 5 mm brass sleeve with epoxy; the joint must not open with 50 N |
| Ring | 1 + 1 spare | closed, rigid, round; inside {{ ring.inner_mm }} ± 1 mm, wire {{ ring.wire_mm }} mm (5–6 mm), copper colour; {{ ring.mass_g }} g | a welded steel craft (macramé) ring of that size, copper-plated or painted; or bent from 6 mm steel rod and brazed; `files/stl/ring.stl` gives the shape. Check that it passes over one horseshoe and over two horseshoes stacked |
| Green tape | about 1.1 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Blue tape | one table depth | {{ tape.width_mm }} mm wide, blue, matte | the same kind of tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither green nor blue | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 × 2 tiles) or `_A4.pdf` (3 × 2 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photos:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1200 mm above (+90, 300), looking straight down | the whole green square, the blue line, the puzzle and 100 mm around it |
| W2 side | at about (−50, 760), just beyond the table's far edge, 150 mm above the table top, looking back at the puzzle (−y) and down about 15° | the eyes and the chain links, and whether anything lies on the ring |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the whole ring lies inside the green square: it covers no part of the green tape; touching the tape's inner edge is allowed |
| 2 | the horseshoes and the chain links lie entirely left of the blue line: no part of them touches or covers the blue tape, overhanging parts included |
| 3 | every chain link still passes through the two eyes it started in, and no horseshoe, eye or link is cracked, broken or bent open |
| 4 | everything released (no part of the robot touches the ring, a horseshoe or a link) and at rest: no visible sliding, rocking or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photos**
1. Wait for the 10 s recorded after the end. If a gripper still holds or touches a piece, the trial has failed; skip
   the photos of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds a piece), without touching the pieces. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Lay the steel ruler on the left of the blue tape (−x side), against its outer edge, not covering it, and not
   touching a piece. Photograph straight down so that the whole green square, the whole blue line and every piece are
   in the picture (`final_photo.jpg`), and close up from above each pair of eyes with its link
   (`final_photo_links.jpg`). A condition that cannot be seen in the photos or the recordings is not met.

**Failure**
- a piece still held or touched by the robot at the end;
- at the end of the last attempt, a piece off the table (more than 100 mm below the table top);
- a piece damaged by the robot: a horseshoe, an eye or a link cracked, broken or bent open (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A piece that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only
the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
