# Knot untying (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `knot_untying`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The knot-untying scene in simulation](files/images/scene_simulation.jpg) |

A rope {{ rope.diameter_mm }} mm thick lies flat on the table in a ribbon shape: both ends on the far side, a loop
near the arms, and one crossing where the rope lies over itself. The robot must untangle it so that, seen from above,
it neither crosses nor overlaps itself, leave it flat and still, and let go. A second view, straight from above:
[files/images/scene_topdown.jpg](files/images/scene_topdown.jpg). These simulation renders are the reference photos
until real ones are taken.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| END A (coloured band) | −136.1 | 383.4 | ±5 mm |
| END B | +156.6 | 380.0 | ±5 mm |
| The crossing | +12.2 | 227.1 | the strand 216 mm from END A lies on top of the strand 778 mm from END A |
| The whole rope | −136.1 … +156.6 | 20.9 … 383.4 | centre line within ±5 mm of the template's band everywhere |

The rope's centre line, 100 points from END A to END B: `files/rope_centerline_mm.csv`.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view. The
table top is plain and matte ({{ table.surface }}), in a colour that contrasts with the rope; nothing else on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases. It draws the rope as
   a band of its true width with a dot every 50 mm from END A; at the crossing the strand drawn on top is on top.
2. Through the paper, mark a 2 mm pencil dot on the table at every 100 mm station of the rope, and mark the crossing.
   Remove the paper: trials run with no paper under the rope.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Lay the rope from END A to END B with its station marks on the dots (centre line within ±5 mm). At the crossing,
   put the strand from END A's side (the 216 mm mark) on top.
3. Check the rope: ends intact, marks visible, length still {{ rope.length_mm }} ± 10 mm (braided rope stretches);
   replace it if not.
4. Check that the rope lies still and nothing else is on the table; compare the live `cam_top` image with the
   reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm
may be enough: the simulation's reference solution does most of the work with one arm; untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws; can pick up a rope {{ rope.diameter_mm }} mm thick lying on the table | {{ robot.gripper }} |
| Reach | each arm reaches the whole rope on its side and up to 180 mm past the middle, gripper pointing down, from the table top to 150 mm above it; the far end of the loop may lie just out of reach | |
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
grippers on the way. Watch every reset: if a gripper still holds the rope and the motion would drag it off the table
or snag it, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Rope | 1 + 1 spare | {{ rope.colour }}, {{ rope.diameter_mm }} mm thick (8 ± 0.5 mm, measured unloaded at 5 places), {{ rope.length_mm }} mm long (989 ± 10 mm), {{ rope.mass_g }} g (30–40 g/m); very limp: with 100 mm pushed out over the table's edge, its end hangs at least 70 mm below the table top | {{ rope.material }}; relax it first (hang it with a small weight for an hour, or wash and dry it); seal both ends without thickening them |
| Marks | — | a 10 mm coloured tape band at END A; a small dot every 50 mm from END A | a fine marker close to the rope's colour |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, {{ table.surface }} | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 tiles) or `_A4.pdf` (4 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1000 mm above (0, 260), looking straight down | the whole rope and the table around it |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | no crossing: following the rope from END A to END B, it never passes over or under itself |
| 2 | no overlap: apart from neighbouring parts within one bend, no part of the rope covers another; both edges of every part of the rope are visible in the photo; parts lying side by side and touching pass, one covering the other's edge fails |
| 3 | flat: nothing lies on top of the rope, no loop stands up, nothing hangs over the table's edge |
| 4 | released and at rest: neither gripper holds or presses the rope; no visible motion for at least 3 s in the 10 s recorded after the end |

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds or presses the rope, the trial has failed; skip
   the photo of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the rope), without touching the rope. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Lay the steel ruler beside the rope without touching it. Photograph straight down with the whole rope in the
   picture; save the photo in the trial folder as `final_photo.jpg`. A condition that cannot be seen in the photo or
   the recording is not met.

**Failure**
- a gripper still holds or presses the rope at the end;
- at the end of the last attempt, the rope off the table;
- the rope damaged by the robot (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A rope that falls off the table is left where it is; it is not a reason to press "Fail": the AI may still call
`/reset`, and only the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
