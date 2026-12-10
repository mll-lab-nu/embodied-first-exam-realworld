# Interlocked claws (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `interlocked_claws`, very easy, on two YAM arms; `cam_top`; the claws held in the hands, no red line) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The interlocked-claws scene in simulation](files/images/scene_simulation.jpg) |

Two identical printed claws, brown and blue, lie on the table hooked into each other: each claw's post stands behind
the other's. The robot must take the brown claw off the blue one and lay it inside the green square, and leave the
blue claw left of the red line. In the simulation the two claws start in the robot's hands, about 285 mm above the
table; here they lie on the table at the same place seen from above, and the robot starts with open grippers. The
simulation render is the reference photo for the arms and the square until a real one is taken; the claws' heights
differ, and it shows no red tape.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table.

**Positions** (seen from above)

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Goal square, middle of the green tape | +131.0 … +340.4 | 214.0 … 423.4 | ±1 mm; {{ tape.width_mm }} mm tape centred on the line; inside the tape 205.4 × 205.4 mm |
| Separator, middle of the red tape | +104.0 (left edge +102.0) | from the front edge to the far edge | ±1 mm; {{ tape.width_mm }} mm tape centred on the line |
| Brown claw: the whole claw | +47.0 … +75.0 | 304.7 … 473.7 | ±2 mm, ±1° about z |
| Brown claw: bar / post / grip block | bar +55.0 … +67.0; post the same | bar 304.7 … 473.7; post 304.7 … 316.7 (standing up); block 433.7 … 463.7 (x +47.0 … +75.0) | as above |
| Blue claw: the whole claw | +49.0 … +97.0 | 163.7 … 332.7 | ±2 mm, ±1° about z |
| Blue claw: bar / post / grip block | bar +77.0 … +89.0; post +49.0 … +89.0 (pointing left); block +69.0 … +97.0 | bar 163.7 … 332.7; post 320.7 … 332.7; block 173.7 … 203.7 | as above |

Heights come by themselves when the claws are laid as below: the brown claw rests on its block and the post end of its
bar (its post top about 40 mm above the table); the blue claw rests on its block and with its post on the brown bar,
just beyond the brown post (the post about 12 mm above the table). The blue post stays hooked behind the brown post by
about 15 mm of height.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other green, red, brown or blue objects on the table.

**First setup (once)**
1. With a steel ruler and a try square, measured from the table's front edge (y) and the midline halfway between the
   arm bases (x), mark the lines and points of the table above with a fine pencil.
2. Tape the green square along its outline and the red separator along its line, each tape centred on the drawn line,
   the red tape from the table's front edge to its far edge.
3. Mark 2 mm pencil dots at the four corners of each grip block, at the end of the brown bar on its post side
   (x +61.0, y 304.7) and at the tip of the blue post (x +49.0, y 326.7).

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Lay the brown claw with its post standing up, its block on its four dots and its post end on its dot.
3. Lay the blue claw with its post pointing left, over the brown bar and just beyond the brown post (on the far side of
   it), its block on its four dots and its post tip over its dot. Let go and wait 5 s: the pair must rest without
   moving, the blue post resting on the brown bar.
4. Look for cracks and whitening at the posts and blocks; replace a damaged claw.
5. Check that both tapes are unbroken and on their lines, and that nothing else is on the table; compare the live
   `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may
be enough: the blue claw is free and need not be held, as long as it stays left of the red line; untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can hold a claw by its 28 mm grip block or its 12 mm bar and lift it | {{ robot.gripper }} |
| Reach | the left arm reaches both claws, the right arm both claws and the whole green square, gripper pointing down, from the table top to 150 mm above it | |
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
grippers on the way. Watch every reset: if a gripper still holds a claw and the motion would drag or fling it, press
the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Brown claw | 1 + 1 spare | bar 169 × 12 × 12 mm; grip block 30 × 28 × 24 mm, centred on the bar, 10 mm from one end; post 12 × 12 mm, 40 mm long, flush with the other end and with the bar's bottom face, standing 28 mm out of the bar's top face (the block stands out 6 mm above and below the bar and 8 mm on each side); brown or orange-brown, matte; {{ claws.brown_mass_g }} g | print `files/stl/claw.stl` (as oriented in the file, post up, supports under the bar), {{ claws.material }}, 0.2 mm layers, 100 % scale (about 30 g in PLA); no added mass |
| Blue claw | 1 + 1 spare | the same model; light blue, matte; {{ claws.blue_mass_g }} g | print the same file the same way |
| Fit | — | every outer size ±0.3 mm; edges deburred | remove supports and sand their marks flat; the posts must stand square to the bar (±1°) |
| Green tape | about 0.9 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Red tape | one table depth | {{ tape.width_mm }} mm wide, red, matte | the same kind of tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither green nor red | lab's own |
| Steel ruler, try square | 1 each | ruler ≥ 500 mm; for marking the table and for the final photo | lab's own |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1000 mm above (+190, 320), looking straight down | the whole green square, the red line from y 100 to 500 and both claws |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the brown claw lies entirely inside the green square: it covers no part of the green tape, overhanging parts included; touching the tape's inner edge is allowed |
| 2 | the blue claw lies entirely left of the red line: it neither touches nor covers the red tape, overhanging parts included |
| 3 | both claws are released (neither gripper holds them) and at rest: no visible sliding, rocking or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds a claw, the trial has failed; skip the photo of
   step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds a claw), without touching the claws. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Lay the steel ruler on the table beyond the green square (+y side), not covering any tape. Photograph straight down
   so that the whole green square, the red line beside both claws and both claws are in the picture; save the photo in
   the trial folder as `final_photo.jpg`. A condition that cannot be seen in the photo or the recording is not met.

**Failure**
- a claw still held at the end;
- at the end of the last attempt, a claw off the table (more than 100 mm below the table top);
- a claw damaged by the robot: cracked or broken (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A claw that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only the
last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
