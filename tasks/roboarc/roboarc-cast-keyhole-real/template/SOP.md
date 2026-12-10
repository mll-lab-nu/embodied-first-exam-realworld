# Cast keyhole (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `cast_keyhole`, very easy, on two YAM arms; `cam_top`; no blue line) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The cast-keyhole scene in simulation](files/images/scene_simulation.jpg) |

Two 9 mm plates, gold and silver, lie interlocked through each other's slots. The robot must take the silver plate out
and lay it inside the green square, and leave the whole gold plate left of the blue line; the gold plate starts about
16 mm across the line, so it must be moved too. A second view:
[files/images/scene_oblique.jpg](files/images/scene_oblique.jpg) (from the robot's front right). These simulation
renders are the reference photos until real ones are taken; the simulation shows no blue tape.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Goal square, middle of the green tape: left / front / right / back corner | +115.5 / +363.3 / +429.7 / +181.9 | 95.4 / 29.0 / 276.8 / 343.2 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line; a 256.5 mm square turned 15° |
| Separator, middle of the blue tape: a straight line from the front edge to the far edge | +58.9 → +247.0 | 0 → 702 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line; parallel to the square's left side, 30 mm from it |
| Gold plate at start (seen from above) | +58.7 … +180.0 | 199.1 … 410.6 | ±2 mm, ±1° about z; top 28.7 mm above the table, tilted about 15° (±3°) |
| Silver plate at start (seen from above) | +3.3 … +135.6 | 73.0 … 283.1 | ±2 mm, ±1° about z; top 34.2 mm above the table, tilted about 19° (±3°) |

The square and the separator are turned 15° from the table's edges, and the plates' long sides with them, as in the
simulation. The tilts come by themselves when the interlocked pair is laid on its locating dots; they are not measured.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other green, blue, gold or silver objects on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Tape the green square along its outline and the blue separator along its line, each tape centred on the drawn line,
   the blue tape from the table's front edge to its far edge.
3. Mark the black locating dots of both plate outlines on the table with 2 mm pencil dots through the paper. Remove the
   paper: trials run with no paper under the plates.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Take the silver plate out and interlock it with the gold one by hand along the reverse route: slide it in along the
   channel, turn it back a quarter turn, lay the pair down.
3. Look for dents, bent edges and burrs; replace a damaged plate. Every 10 trials measure the slot widths
   (±0.1 mm of the STL).
4. Lay the pair on its locating dots, gold farther from the arms (±2 mm, ±1°). Let go and wait 5 s: the pair must
   rest without moving.
5. Check that both tapes are unbroken and on their lines, and that nothing else is on the table; compare the live
   `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. One arm is not
enough: one hand holds the gold plate still while the other takes the silver plate out.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can hold a 9 mm plate by its edge and stand it up | {{ robot.gripper }} |
| Reach | each arm reaches both plates and the whole green square on its side and up to the middle, gripper pointing down, from the table top to 150 mm above it | |
| Control | joint position targets; the service's control period is the robot's (30 Hz on the reference robot) | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; an e-stop within the operator's reach | |

**Payload and grip sources.** The YAM's product page (https://i2rt.com/products/yam-6-dof-arm) states "Nominal
Payload: 2 kg", "Gripper Throw: 95 mm" and "Max. workspace range: 750 mm". i2rt publishes no rated gripping force. Its
SDK documentation (https://doc.i2rt.com/products/yam) says: "The SDK includes automatic gripper force limiting when the
gripper is clogged (stalled against an object). This is enabled by default with `limit_gripper_force=50.0` N." It
describes the linear_4310 gripper as having "Slightly more gripping force than the 3507".

**Grip on the plates.** In the simulated twin each finger drive is limited to 30 N, and in the reference solution the
hand that holds the gold plate squeezes with about 18 N (the twin's grasp is assisted: once both fingers touch, the part
follows the gripper). On the real plates two jaws at 18 N with friction about 0.3 hold about 11 N, at the SDK's 50 N
about 30 N, against the gold plate's weight of 6.3 N: a firm pinch holds it.

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, no depth; calibrated in the frame of section 1)

| Name | Mount | Position |
|---|---|---|
| `cam_top` | fixed bracket behind the arms, {{ top_camera.model }} | ({{ top_camera.position_mm[0] }}, {{ top_camera.position_mm[1] }}, {{ top_camera.position_mm[2] }}) mm ±10, facing +y, pitched down {{ top_camera.pitch_deg }}° ±1° |
| `cam_left_wrist` / `cam_right_wrist` | on each wrist, {{ wrist_camera.model }} | {{ wrist_camera.mount }} |

**Resets.** On `/reset` the robot service moves the arms straight to the start pose, joint by joint, opening the
grippers on the way. Watch every reset: if a gripper still holds a plate and the motion would drag or fling it, press
the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Gold plate | 1 + 1 spare | 207.0 × 78.0 × 9.0 mm, zinc alloy Zamak 3, gold or yellow; {{ plates.gold_mass_g }} g, accepted at 640 ± 30 g | waterjet- or laser-cut from 9 mm Zamak 3 plate, or cast in Zamak 3, from `files/stl/keyhole_gold.stl` at 100 % scale; deburr every edge; colour with paint or tape only, no added mass |
| Silver plate | 1 + 1 spare | 207.0 × 78.0 × 9.0 mm, zinc alloy Zamak 3, silver or grey; {{ plates.silver_mass_g }} g, accepted at 426 ± 20 g | from `files/stl/keyhole_silver.stl`, made the same way |
| Slots and channel | — | slot widths as in the STL ±0.1 mm, everything else ±0.2 mm; the route's narrowest gaps: 1.125 mm at the channel entry, 4.36 mm at the key turn | file or sand to size, never shim; then take the silver plate out by hand along the route once |
| Green tape | about 1.1 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Blue tape | one table depth | {{ tape.width_mm }} mm wide, blue, matte | the same kind of tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither green nor blue | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 × 2 tiles) or `_A4.pdf` (3 × 2 tiles) |
| Steel ruler | 1 | ≥ 500 mm, for the final photo | lab's own |
| Scale | 1 | 0–2 kg, readable to 1 g | lab's own |

The plates are metal because the simulation's pieces are: Zamak 3 has the simulated pieces' density, 6.6 g/cm³, so
their masses (about 640 and 426 g) and centres of mass match. A plate printed in plastic from the same STL (about 120 or
80 g) may be used to check the fit of the slots and the route, but never in a recorded trial.

**Acceptance (once, and for every new or spare plate)**
1. Weigh each plate: gold 640 ± 30 g, silver 426 ± 20 g. A plate outside its range is not used. Enter the measured
   masses in the site file (`plates.gold_mass_g`, `plates.silver_mass_g`).
2. Measure the slot widths (±0.1 mm of the STL) and the outline (±0.2 mm); no burrs, no sharp edges.
3. Take the silver plate out of the gold one by hand along the route and put it back once.

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1200 mm above (+200, 300), looking straight down | the whole green square, the whole blue line and both plates |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the silver plate lies entirely inside the green square: it covers no part of the green tape; touching the tape's inner edge is allowed |
| 2 | the gold plate lies entirely left of the blue line: it neither touches nor covers the blue tape, overhanging parts included |
| 3 | both plates are released (neither gripper holds them) and at rest: no visible sliding, rocking or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds a plate, the trial has failed; skip the photo
   of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds a plate), without touching the plates. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Lay the steel ruler on the right of the blue tape (+x side, towards the square), against its outer edge, not
   covering it. Photograph straight down so that the whole green square, the whole blue line and both plates are in
   the picture; save the photo in the trial folder as `final_photo.jpg`. A condition that cannot be seen in the photo
   or the recording is not met.

**Failure**
- a plate still held at the end;
- at the end of the last attempt, a plate off the table (more than 100 mm below the table top);
- a plate damaged by the robot: cracked or broken (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A plate that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only
the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
