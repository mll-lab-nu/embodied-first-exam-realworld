# Orbits (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `orbits`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The orbits scene in simulation](files/images/scene_simulation.jpg) |

A dark board is fixed to the table; on it stands an 8 mm post with a 40 mm wooden ball on top. A {{ cord.colour }} cord
loop, both ends glued into a small wooden handle, lies flat around the post; the handle lies on the table left of the
board. The robot must take the loop off the post, over the ball, put the cord and the handle entirely inside the green
square, leave the board, post and ball as they are, and let go. The simulation render is the reference photo until a
real one is taken; in the simulation the cord near the handle arches up to about 36 mm, here it lies flat.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Base board (seen from above) | −208.0 … +98.0 | 119.6 … 315.1 | ±2 mm, ±1° about z; flat on the table, fixed |
| Post centre | −55.0 | 217.3 | ±1 mm; vertical within 1°; top 130 ± 1 mm above the table |
| Ball | on the post | on the post | top 150 ± 1.5 mm above the table |
| Handle (seen from above) | −403.1 … −347.0 | 201.6 … 233.0 | ±3 mm, ±2° about z; lying flat, the cord's end face towards +x |
| END A / END B (where the cord leaves the handle) | −347.0 | 223.3 / 211.4 | ±2 mm |
| The cord | −347.0 … −21.0 | 105.5 … 329.1 | centre line within ±5 mm of the template's band everywhere; END A's strand passes the post on its far side (+y), END B's on its near side, the loop's far end lies right of the post |
| Goal square, middle of the green tape | +133.0 … +533.0 | 17.3 … 417.3 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line |

The cord's centre line, 100 points from END A round the post to END B: `files/cord_centerline_mm.csv`. The cord runs
over the board's front and back edges and lies on the table elsewhere.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view. The
table top is plain and matte ({{ table.surface }}), in a colour that contrasts with the {{ cord.colour }} cord and the
dark board; no other green or {{ cord.colour }} objects on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Tape the green square along its outline, the tape centred on the drawn line.
3. Through the paper, mark with 2 mm pencil dots: the four corners of the board, the two corners of the handle, and the
   cord's 50 mm stations that lie off the board. Remove the paper.
4. Fix the board on its corner dots with double-sided tape over its whole underside (a hole in the tape for the post's
   screw head). Lay the template on again, aligned with its crosses, and prick the cord's stations that lie on the
   board onto it with a white pencil. Remove the paper: trials run with no paper on the table.
5. Push the post sideways at its top with a finger (about 10 N): it must not lean visibly, and the board must not lift.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Check the puzzle: the board flat on its dots, the post upright and tight, the ball firm on the post; the cord ends
   firm in the handle (a light pull) and the cord unfrayed. Replace or repair a damaged part.
3. Drop the cord loop over the ball so that it lies around the post, then lay the handle flat on its two dots, END A's
   strand (black band) on the far side.
4. Lay the cord along the dots, its 50 mm marks on the dots (centre line within ±5 mm), END A's strand round the far
   side of the post, END B's round the near side; the loop's far end just right of the post.
5. Check that the cord lies still and flat and nothing else is on the table; compare the live `cam_top` image with the
   reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may
be enough; untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws; can pick up a {{ cord.diameter_mm }} mm cord lying on the table or the board, and the 12 mm thick handle | {{ robot.gripper }} |
| Reach | the left arm reaches the handle and the whole loop; the right arm reaches the whole green square; each lifts the loop to 180 mm above the table near the post (gripper pointing down or sideways) | |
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
grippers on the way. Watch every reset: if a gripper still holds the cord or the handle, or the cord is caught on a
finger, and the motion would drag it against the post or off the table, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Base board | 1 | 306 × 195.5 × 2 mm, dark brown, matte; an M4 countersunk hole at the post's place: 97.8 mm from the front and back edges, 153 mm from the left and right edges | 2 mm aluminium sheet cut to size, painted or covered with matte dark-brown (walnut) vinyl; or 2 mm dark-brown acrylic, laser cut |
| Post | 1 | round rod 8 mm (8.2 in the simulation), 128 mm long, black or dark grey; M4 thread 8 mm deep in its bottom end; top 130 mm above the table | 8 mm steel or aluminium rod cut square, blackened or painted; fixed from below with an M4 × 8 countersunk screw (DIN 7991) through the board, head flush or under 0.5 mm proud |
| Ball | 1 | 40 mm wood ball (40.8 in the simulation), natural light wood; half-drilled 8 mm hole, 20 mm deep | wooden craft ball, 40 mm, half-drilled 8 mm; epoxy onto the post top |
| Cord | 1 + 1 spare | {{ cord.colour }}, {{ cord.diameter_mm }} mm thick (3.5–4.2 mm), soft and flexible; cut 860 mm: {{ cord.length_mm }} mm free loop + 2 × 20 mm inside the handle; {{ cord.mass_g }} g | {{ cord.material }} (accessory or macramé cord); seal both ends by heat or thin CA glue without thickening them; a 10 mm black band (marker or tape) at END A next to the handle, a fine dot every 50 mm from END A |
| Handle | 1 + 1 spare | 56 × 31.5 × 12 mm, {{ handle.material }}, edges sanded to about 1 mm round; {{ handle.mass_g }} g without the cord; in one 31.5 × 12 mm end face two 4.5 mm holes, 20 mm deep, their centres 12 mm apart and 6 mm above the bottom face, centred on the face | cut from a 12 mm beech strip; glue the cord ends in with epoxy, the loop not twisted; the ends must take a 20 N pull without moving |
| Double-sided tape | about 0.06 m² | carpet tape or acrylic foam tape (≤ 1 mm thick) | lab's own |
| Green tape | about 1.7 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, {{ table.surface }} | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (3 × 2 tiles) or `_A4.pdf` (4 × 3 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1300 mm above (60, 220), looking straight down | the whole green square, the board with the post and ball, and the table from the handle to the square |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the whole cord and the handle lie inside the green square: no part of them covers the green tape; touching the tape's inner edge is allowed |
| 2 | the board is still on its corner dots (within 2 mm) and flat, the post upright and the ball on it; none of them is damaged |
| 3 | the cord and the handle are released (neither gripper holds them) and at rest: no visible motion for at least 3 s in the 10 s recorded after the end |

Condition 1 means the loop is off the post: the post stands outside the square.

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds the cord or the handle, the trial has failed;
   skip the photo of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the cord or the handle), without touching the cord, the handle or the
   post. Press the e-stop. The episode is over: this e-stop is not a fault.
4. Lay the steel ruler outside the green square, along its left side, not covering the tape. Photograph straight down
   so that the whole green square and the board with the post are in the picture; save the photo in the trial folder
   as `final_photo.jpg`. A condition that cannot be seen in the photo or the recording is not met.

**Failure**
- the cord or the handle still held at the end;
- at the end of the last attempt, the cord or the handle off the table (any part more than 100 mm below the table top);
- the cord torn or pulled out of the handle, or the board moved or torn loose, the post bent or loosened, or the ball
  off, by the robot (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A cord that falls off the table is left where it is; it is not a reason to press "Fail": the AI may still call
`/reset`, and only the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
The robot may touch the board, the post and the ball, as long as none of them moves or breaks.
