# Blanket flatten (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `blanket_flatten`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The blanket-flatten scene in simulation](files/images/scene_simulation.jpg) |

A {{ blanket.colour }} fleece blanket, {{ blanket.length_mm }} × {{ blanket.width_mm }} mm with a {{ blanket.grid_mm }} mm
grid drawn on both faces, lies flat on the table right of the middle. Its front-right corner is folded back over the
top along a straight diagonal crease, legs 282 mm, so that a triangle of the blanket lies on top of the rest. The robot
must unfold it, leave it flat, unstretched and still on the table, and let go. The simulation render is the reference
photo until a real one is taken.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Blanket laid flat (dots C1 … C4: front-left, back-left, back-right, front-right corner) | −172.7 … +427.3 | 139.0 … 619.0 | ±3 mm at each corner; long sides along x |
| Crease end A, on the front edge, 282 mm from the front-right corner | +145.3 | 139.0 | ±3 mm |
| Crease end B, on the right edge, 282 mm from the front-right corner | +427.3 | 421.0 | ±3 mm |
| Tip of the folded corner (dot T), on top of the blanket | +149.1 | 417.0 | ±8 mm; the folded triangle flat, no second fold |

The crease is a straight line from A to B; the front-right corner, folded over it, lies on top with its grid face
up. The rest of the blanket stays where it was laid flat.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view. The
table top is plain and matte ({{ table.surface }}), in a colour that contrasts with the blanket; nothing else on the
table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Through the paper, mark a 2 mm pencil dot on the table at C1, C2, C3, C4, A, B and T. Remove the paper: trials run
   with no paper under the blanket.
3. On the blanket, mark the crease ends: a small dot with the fabric marker on both faces at the front edge and at
   the right edge, each 282 mm from the front-right corner (SOP section 3).

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Shake the blanket out once and lay it flat, grid lines parallel to the table edges, its four corners on C1 … C4
   (±3 mm); smooth it with the flat hand from the middle outwards, without pulling, so that no wrinkle stands up.
3. Hold the blanket down at A and B with two fingers, lift the front-right corner and lay it over, face down, so that
   its tip lands on T (±8 mm) and the crease runs straight from A to B. Stroke the folded triangle flat once, from the
   crease towards the tip; do not press the crease in.
4. Check: the three other corners still on C1, C2, C3 (±3 mm), the marked edge dots on A and B, no other fold or raised
   wrinkle, nothing else on the table; compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may
be enough: the simulation's reference solution unfolds the corner with the right arm alone; untested on the real
robot.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws; can pinch the edge of a {{ blanket.thickness_mm }} mm fleece lying on the table or on the blanket | {{ robot.gripper }} |
| Reach | the right arm reaches the whole folded triangle, the crease and the front-right corner's flat position (C4), gripper pointing down, from the table top to 200 mm above it; the blanket's far corners may lie out of reach | |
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
grippers on the way. Watch every reset: if a gripper still holds the blanket and the motion would drag it off the
table or tear it, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Blanket | 1 + 1 spare | {{ blanket.colour }}, {{ blanket.length_mm }} × {{ blanket.width_mm }} mm (±3 mm, measured laid flat and unstretched), {{ blanket.thickness_mm }} mm thick unloaded, {{ blanket.mass_g }} g (250–350 g/m²); soft and limp: with 200 mm pushed out over the table's edge, the overhang hangs down at least 150 mm; {{ blanket.material }} | cut from polar fleece yardage (anti-pill, about 300 g/m², no print), corners square (check both diagonals: 768 ± 3 mm); fleece does not fray, so leave the edges raw, no hem or binding |
| Grid | — | lines every {{ blanket.grid_mm }} mm from the edges, parallel to them (9 lines across the length, 7 across the width: 10 × 8 squares), on both faces at the same places, 2–3 mm wide, light grey or white | fabric paint marker along a straightedge, the blanket laid flat and unstretched on the printed template's outline or measured from one corner; let it dry, then check that the squares measure {{ blanket.grid_mm }} ± 1 mm |
| Crease marks | 2 | a 5 mm dot on both faces at the front edge and at the right edge, each 282 mm from the front-right corner | the same marker, a darker colour than the grid |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, {{ table.surface }} | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (6 tiles) or `_A4.pdf` (12 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |
| Height gauge | 1 | a straight bar about 1200 mm long (e.g. 20 × 20 mm aluminium extrusion) on two blocks, its underside 30 ± 1 mm above the table top | extrusion and two 30 mm blocks (printed or wooden), checked with a caliper |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo and the gauge video:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1300 mm above (0, 350), looking straight down | the whole table top |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | unfolded: at least 95 % of the blanket's area is visible from above. Counted in the grid's squares ({{ blanket.grid_mm }} × {{ blanket.grid_mm }} mm, 80 in all): the parts that are folded over or under, or hidden in wrinkles or bunches, add up to at most 4 squares (14 400 mm²); a part counted once whether one or more layers cover it |
| 2 | flat: the whole blanket lies on the table top; nothing hangs over the table's edge; no part stands more than 30 mm above the table top: the height gauge passes over the whole blanket without touching it |
| 3 | not stretched or damaged: no side of a grid square measures more than {{ blanket.grid_mm * 1.15 }} mm in the final photo; no tear |
| 4 | released and at rest: neither gripper holds the blanket and no part of the robot touches it; no visible motion for at least 3 s in the 10 s recorded after the end |

**After the end: final photo and height gauge**
1. Wait for the 10 s recorded after the end. If a gripper still holds the blanket, or the robot touches it, the trial
   has failed; skip steps 4 and 5.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged, without touching the blanket. Press the e-stop. The episode is over: this e-stop is not a fault.
4. Lay the steel ruler beside the blanket without touching it. Photograph straight down with the whole blanket and
   the ruler in the picture; save the photo in the trial folder as `final_photo.jpg`.
5. Set the height gauge's two blocks on the table, left and right of the blanket, at the table's far edge, without
   touching the blanket. Carry the bar on its blocks slowly towards the arms, over the whole blanket, to its front
   edge. Film it from the side, at table height (a phone is enough), and save the video as `gauge_pass.mp4`. A part
   that the bar touches or drags stands more than 30 mm high. A condition that cannot be seen in the photo, the
   recordings or the gauge video is not met.

**Failure**
- a gripper still holds the blanket, or the robot still touches it, at the end;
- at the end of the last attempt, part of the blanket more than 100 mm below the table top;
- the blanket torn by the robot (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A blanket that falls off the table is left where it is; it is not a reason to press "Fail": the AI may still call
`/reset`, and only the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
