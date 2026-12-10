# Slotted post ring (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `slotted_post_ring`, very easy, on two YAM arms; `cam_top`; no blue line) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The slotted-post-ring scene in simulation](files/images/scene_simulation.jpg) |

A wooden post with a slot stands on a base board fixed to the table. A dark brown ring lies around its foot; a cord
runs through the slot and under the ring, with a wooden bead on each end part and a dark brown disc tied to each end.
The robot must take the ring off the post and lay it inside the green square, leave the cord, beads and discs left of
the blue line, and let go of the ring. The simulation render is the reference photo until a real one is taken; the
simulation shows no blue tape.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Base board (fixed) | −53.0 … +137.0 | 203.0 … 463.0 | ±2 mm, ±0.5° about z; edges parallel to the axes |
| Post: uprights (seen from above) | +28.0 … +56.0 | 297.0 … 319.0 and 347.0 … 369.0 | ±1 mm; vertical within 0.5°; the slot (y 319 … 347) opens along x |
| Goal square, middle of the green tape | +172.0 … +412.3 | 328.6 … 568.8 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line |
| Separator, middle of the blue tape | +142.0 | from the front edge to the far edge | ±1 mm; {{ tape.width_mm }} mm tape centred on the line |
| Ring centre | +47.2 | 344.2 | ±5 mm; around the post, tilted about 5°: its far side on the base board, its near side on the cord, top 42–54 mm above the table |
| Bead on the far end part / near end part | −191.3 / −183.5 | 410.7 / 242.1 | ±10 mm, on the cord |
| Disc farther from / nearer to the arms (centre) | −281.6 / −281.2 | 424.9 / 227.1 | ±5 mm; flat; its tie hole on the +x side, at x −238.6 / −238.2 |
| The whole cord (centre line) | −238.6 … +119.1 | 229.5 … 424.8 | within ±5 mm of the template's line on the table and the board; through the slot just above the lower block |

The cord's centre line, 89 points from the tie of the disc farther from the arms to the tie of the other disc:
`files/cord_centerline_mm.csv` (x, y, z and the length along the cord, mm).

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other green, blue or dark brown objects on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Tape the green square along its outline and the blue separator along its line, each tape centred on the drawn line,
   the blue tape from the table's front edge to its far edge.
3. Through the paper, mark with 2 mm pencil dots the four corners of the base board, the centres of the discs and the
   beads, the ring's centre and the cord's dots (every 50 mm along it from the far disc's tie). Remove the paper.
4. Fix the base board on its corner dots, the uprights running front to back as in the layout, with double-sided
   carpet tape over its whole underside (or screws, where the table allows). It must not move when pushed sideways
   with 30 N at the post's top.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Lay the cord: from the far disc (on its dots, flat, tie hole towards the post) along its dots to the post, through
   the slot from left to right just above the lower block, down on the right of the post, around the post's right
   side and back left in front of it along its dots to the near disc (flat, on its dots). Slide each bead onto its dot.
3. Lower the ring over the post from above and lay it around the foot of the post on top of the cord, its centre on
   its dot: the cord passes under the ring where it leaves the post on the right, and the ring's far side rests on the
   base board.
4. Check the puzzle: the board does not move, the uprights are straight and not cracked, both ties hold, the cord is
   not frayed and still {{ cord.length_mm }} ± 10 mm between the ties.
5. Check that both tapes are unbroken and on their lines, and that nothing else is on the table; compare the live
   `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm
may be enough: in the simulation's reference one arm does all the work; untested here.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can hold the ring's 20 mm round section and lift the ring | {{ robot.gripper }} |
| Reach | the right arm reaches the whole ring at the foot of the post, the post's top with the ring held above it (about 380 mm above the table) and the green square; each arm reaches the cord on its side; gripper pointing down or tilted | |
| Payload | about 100 g held at full reach (the ring) | |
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
grippers on the way. Watch every reset: if a gripper still holds the ring or the cord, or an arm would sweep through the
post, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Base board | 1 | 190 × 260 × 22 mm (x × y × z), light natural wood | 22 mm birch plywood or MDF, cut square; clear matte finish |
| Uprights | 2 | 28 × 22 × 290 mm (x × y × z), light natural wood; 28 mm apart (the slot), on the board's centre line | planed hardwood strip (beech or maple), glued and screwed from under the board (two 4 × 40 mm wood screws each) |
| Lower and upper blocks | 1 + 1 | 28 × 28 mm (x × y), 50 mm high (from the board to 72 mm above the table) and 36 mm high (276 to 312 mm above the table), between the uprights | the same strip, glued in; the post's top flush at 312 ± 1 mm |
| Ring | 1 + 1 spare | torus: 148.0 mm outside, 108.0 mm inside diameter, 20.0 mm round section (±0.3 mm); dark brown, matte; {{ ring.mass_g }} g | print `files/stl/ring_half.stl` twice, flat face down, in {{ ring.material }} (3 perimeters, about 30 % infill; adjust the infill to reach 70–85 g), glue the halves face to face, sand the seam smooth |
| Cord | 1 + 1 spare | {{ cord.colour }}, {{ cord.diameter_mm }} mm thick (±0.5 mm), {{ cord.length_mm }} mm between the ties (±10 mm), soft: with 100 mm pushed out over the table's edge its end hangs at least 40 mm below the table top | {{ cord.material }}, about 1.1 m per cord; seal the ends with glue, no thicker than the cord; mark a dot every 50 mm from the far disc's tie with a fine marker |
| Beads | 2 + 2 spare | wooden, natural colour, 39–40 mm round, {{ bead.hole_mm }} mm hole; {{ bead.mass_g }} g each | unfinished wooden macramé beads, 40 mm, 8–10 mm hole (craft shops) |
| End discs | 2 + 1 spare | 110 mm diameter, 11 mm thick, dark brown, matte; an 8 mm hole 43 mm from the centre; {{ disc.mass_g }} g each | laser-cut 10–12 mm plywood (or print at 100 % infill), stained dark brown; thread the cord end through the hole from below and tie a stopper knot under it, flush with the disc's underside |
| Green tape | about 1.0 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Blue tape | one table depth | {{ tape.width_mm }} mm wide, blue, matte | the same kind of tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither green, blue nor dark brown | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 × 3 tiles) or `_A4.pdf` (3 × 4 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1300 mm above (40, 380), looking straight down | the whole green square, the whole blue line, the post and the whole cord with both beads and both discs |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the ring lies entirely inside the green square: it covers no part of the green tape; touching the tape's inner edge is allowed |
| 2 | the cord, both beads and both discs lie entirely left of the blue line: none of them touches or covers the blue tape, overhanging parts included |
| 3 | the ring is released (neither gripper holds it) and at rest: no visible sliding, rocking or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds the ring, the trial has failed; skip the photo
   of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the ring or the cord), without touching the ring or the cord. Press the
   e-stop. The episode is over: this e-stop is not a fault.
4. Lay the steel ruler on the right of the blue tape (+x side), against its outer edge, not covering it and not
   touching the ring. Photograph straight down so that the whole green square, the whole blue line, the post and the
   whole cord with its beads and discs are in the picture; save the photo in the trial folder as `final_photo.jpg`. A
   condition that cannot be seen in the photo or the recording is not met.

**Failure**
- the ring still held at the end;
- at the end of the last attempt, the ring off the table (more than 100 mm below the table top);
- the puzzle damaged by the robot: the base board moved or loosened, an upright cracked or broken, the cord torn from
  a disc (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

The ring may lie anywhere inside the square, flat or not, as long as it is at rest on its own. A ring that falls off the
table is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only the last
attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
