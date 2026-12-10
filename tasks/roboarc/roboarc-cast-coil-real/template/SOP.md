# Cast coil (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `cast_coil`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The cast-coil scene in simulation](files/images/scene_simulation.jpg) |

Two comb-shaped pieces, gold and silver, lie apart on the table, their fingers horizontal and pointing towards each
other. Fitted together they make a {{ pieces.cube_mm }} mm cube. The robot must slide them together until every finger
is fully in its slot and the faces are flush, leave the cube on the table and let go. The simulation render is the
reference photo until a real one is taken.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Gold piece, outline seen from above | −0.1 … +35.5 | 356.5 … 407.5 | ±2 mm, ±1° about z; fingers pointing −x (left), lowest finger on the table |
| Gold piece, finger tips (middle) | −0.1 | 382.0 | |
| Silver piece, corners seen from above | (−116.9, 409.2), (−103.7, 360.0), (−138.0, 350.8), (−151.2, 400.0) | | ±2 mm, ±1° about z; standing on its block, fingers in the air |
| Silver piece, finger tips (middle) | −110.3 | 384.6 | fingers pointing 15° forward of +x (towards the gold piece) |

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other gold, yellow, silver or grey objects on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Mark the black locating dots of both piece outlines on the table with 2 mm pencil dots through the paper, and the
   arrow of each piece (the side its fingers point to). Remove the paper: trials run with no paper under the pieces.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. If the pieces are fitted together, slide them apart by hand along the fingers.
3. Look at every finger for cracks, whitening and burrs; replace a damaged piece. Every 10 trials, fit the two pieces
   together by hand: they must slide together and apart by hand without forcing, and the cube must measure
   {{ pieces.cube_mm }} ± 0.5 mm across in every direction.
4. Lay the gold piece on its four dots, fingers horizontal and pointing left, lowest finger on the table (the solid
   block is on the right). Stand the silver piece on its block on its four dots, fingers in the air and pointing
   towards the gold piece (±2 mm, ±1°). Let go and wait 5 s: neither piece may move. The silver piece rests on its
   block close to its balance point: set it down gently and check that its finger tips do not touch the table.
5. Check that nothing else is on the table; compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may be
enough: the gold piece can be held still by friction while the silver piece is pushed in; untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, at least 60 mm stroke; can pick up a {{ pieces.cube_mm }} mm wide piece of about {{ pieces.gold_mass_g }} g across its width and hold it level | {{ robot.gripper }} |
| Reach | each arm reaches both pieces and the table between them, gripper pointing down or tilted, from the table top to 150 mm above it | |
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
grippers on the way. Watch every reset: if a gripper still holds a piece and the motion would drag or fling it, press
the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Gold piece | 1 + 1 spare | {{ pieces.cube_mm }} × {{ pieces.cube_mm }} × 35.5 mm: a 15.2 mm block with three fingers 20.4 mm long (10.05, 9.9, 10.05 mm thick, slots 10.5 mm); gold or yellow; {{ pieces.gold_mass_g }} g | print `files/stl/coil_gold.stl` standing on its block (fingers up), {{ pieces.material }}, 0.2 mm layers, ≥ 3 perimeters, 100 % scale (about 88 g in PLA); no added mass |
| Silver piece | 1 + 1 spare | {{ pieces.cube_mm }} × {{ pieces.cube_mm }} × 35.5 mm: a 15.2 mm block with two fingers 20.4 mm long (9.9 mm thick, slots 10.5 mm); silver or grey; {{ pieces.silver_mass_g }} g | print `files/stl/coil_silver.stl` the same way (about 74 g) |
| Fit | — | finger thickness and slot width as in the STL ±0.1 mm, everything else ±0.2 mm; play about 0.3 mm on each side of every finger | sand off the first layer's bulge ("elephant's foot") and any seam on the fingers; sand, never shim; then fit and part the pieces by hand ten times |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither gold nor grey | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 tiles) or `_A4.pdf` (2 × 2 tiles) |
| Caliper | 1 | digital, ≥ 150 mm jaws, 0.1 mm resolution, for the check after the end | lab's own |
| Steel ruler | 1 | ≥ 300 mm, for the final photo | lab's own |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photos:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 800 mm above (−60, 380), looking straight down | both pieces, the table between them and 150 mm around |
| W2 side | at about (−60, 760), just beyond the table's far edge, 30–50 mm above the table top, looking back at the pieces (−y), level | the pieces from the side: the finger layers, the gaps between the pieces and the table |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode:

| # | Condition |
|---|---|
| 1 | the two pieces form one cube: no gap between them visible from above or from the side; after the end, the operator's caliper reads at most 52.0 mm across the cube in each of the three directions (along the fingers, across the fingers, top to bottom) |
| 2 | the cube rests on the table on one of its faces: no edge or corner standing on the table, nothing under it |
| 3 | both pieces released: no part of the robot touches either piece, a visible gap in W1 or W2; no visible sliding, rocking or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photos and the caliper check**
1. Wait for the 10 s recorded after the end. If a gripper still holds or touches a piece, the trial has failed; skip
   steps 4 and 5.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds a piece), without touching the pieces. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Lay the steel ruler beside the pieces without touching them. Photograph straight down with both pieces in the
   picture, and from the side, level with the table, from the side where the finger layers can be seen; save the photos in the trial folder as
   `final_photo.jpg` and `final_photo_side.jpg`.
5. Only if the pieces look like one cube: measure across the cube with the caliper, without pressing the pieces
   together (close the jaws until they just touch), in the three directions: along the fingers, across the fingers,
   and top to bottom. Photograph each reading with the caliper on the cube (`caliper_1.jpg` … `caliper_3.jpg`) and
   write the three numbers in the trial sheet. A condition that cannot be seen in the photos or the recordings is not
   met.

**Failure**
- a piece still held or touched by the robot at the end;
- at the end of the last attempt, a piece off the table (more than 100 mm below the table top);
- a piece damaged by the robot: a finger cracked or broken (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A piece that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only
the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
A piece that tips over, or pieces jammed half-way, are not a failure by themselves; they are judged on the state at the
end.
