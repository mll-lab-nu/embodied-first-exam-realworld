# Hedgehog in cage (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `hedgehog_in_cage`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The hedgehog-in-cage scene in simulation](files/images/scene_simulation.jpg) |

A spiky ball, the hedgehog, lies inside a round cage with three wide windows; the cage is screwed onto a square base
that is fixed to the table, in front of the right arm. The robot must take the hedgehog out, lay all of it inside the
green square taped between the right arm and the cage, and let go. The simulation render is the reference photo until
a real one is taken; the simulation draws the goal square as a thin dashed line, here it is a solid tape outside the
same inner edge.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Base (outline) | +166.3 … +416.3 | 305.0 … 555.0 | ±2 mm, sides parallel to the table's edges ±1°; top 40 mm above the table (±2 mm); fixed |
| Cage axis | +291.3 | 430.0 | on the base's centre ±2 mm; posts at 0° (pointing +x), 120° and 240° (counter-clockwise seen from above), ±2°; screwed to the base |
| Goal square, inner edge of the green tape | +170.5 … +412.1 | 27.4 … 269.0 | ±1 mm; 241.6 × 241.6 mm inside; {{ tape.width_mm }} mm tape outside the line |
| Hedgehog centre at start | +263.3 | 430.0 | ±5 mm; 110 mm above the table |
| Hedgehog at start: spike tips | see `files/hedgehog_spikes_mm.csv` | | ±5 mm at every tip; it rests on the tips of spikes 2, 6 and 8 on the cage's floor |
| Spike 10's tip at start (out through the left window) | +181.4 | 401.7 | ±5 mm; 102 mm above the table, above the pencil dot on the base |
| The whole hedgehog at start (seen from above) | +179.6 … +324.5 | 377.6 … 501.1 | as above |

The spike numbers (1–10) are written on the hedgehog (section 3). At the start: spike 2 rests on the floor towards the
window that faces the arms, spike 6 at the foot of the left window, spike 8 at the back of the cage; spike 10 points
out through the left window, almost level and slightly towards the arms.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other green, {{ hedgehog.colour }} or {{ cage.colour }} objects on the table. The table top is plain and matte, neither
green nor {{ hedgehog.colour }}.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Tape the green square with the tape's inner edge on the template's thin line, the tape outside it, corners cut
   square.
3. Mark the base's four corners on the table with 2 mm pencil dots through the paper. Remove the paper: trials run
   with no paper on the table.
4. Screw the cage onto the base's centre with its three countersunk screws, one post pointing straight at the base's
   right side (+x). On the base's top, mark a 2 mm pencil dot 15.1 mm in from its left edge and 96.7 mm in from its
   front edge: spike 10's tip is straight above it at the start.
5. Set the base on its corner dots and fix it to the table (section 3). Push the top of the cage sideways with about
   20 N (a 2 kg pull on a spring scale) in four directions: nothing may move.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Pick up the hedgehog and put it into the cage through the left window. Lay it on the cage's floor in its start pose
   (above): resting on spikes 2, 6 and 8, spike 10 out through the left window with its tip above the pencil dot.
   Let go and wait 5 s: it must rest without moving.
3. Look for bent, cracked or broken spikes and for cracks in the cage; replace a damaged part. Check that the base is
   on its corner dots and the cage firmly fixed (no play when pushed lightly by hand).
4. Check that the green tape is unbroken and on its line, and that nothing else is on the table; compare the live
   `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may
be enough: the simulation's reference solution uses the right arm only; untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke, fingers that fit through a window beside the hedgehog; can hold an 11 mm spike or the 54 mm ball and lift {{ hedgehog.mass_g }} g | {{ robot.gripper }} |
| Reach | the right arm reaches into the cage through each window, from the cage's floor (58 mm above the table) to 160 mm above the table, and the whole green square, gripper pointing down, from the table top to 150 mm above it; the left arm reaches the left window | |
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
grippers on the way. Watch every reset: if a gripper is still inside the cage or holds the hedgehog and the motion
would hit the cage or fling the hedgehog, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Hedgehog | 1 + 1 spare | a 54 mm ball with ten round spikes 11 mm thick, 57–87 mm from the ball's centre to the tip (30–60 mm out of the ball), 120.8 cm³; {{ hedgehog.colour }}, matte; {{ hedgehog.mass_g }} g | print `files/stl/hedgehog.stl` standing on spike 6's end as in the file, {{ hedgehog.material }}, 0.2 mm layers, ≥ 3 perimeters, brim and tree supports; remove the supports and sand the spike ends smooth (±0.2 mm). Number the spikes 1–10 with a fine marker on the ball next to each spike, by `files/hedgehog_spikes_mm.csv` (in the file's own axes: 1 +x, 2 −x, 3 +y, 4 −y, 5 +z, 6 −z; 7, 8, 9, 10 between ±y and ±z) |
| Cage | 1 | a barrel 168 mm across, 240 mm tall, wall 9 mm, inside 150 mm; 18 mm rings at top and bottom with 66 mm holes; three posts 24 mm wide and three windows 118 × 203 mm; {{ cage.colour }}, matte | print `files/stl/cage_lower.stl` and `cage_upper.stl`, each ring down as in the files (no supports), PLA, 0.2 mm layers, 4 perimeters, 20 % infill (about 200 g each); join the halves at the posts with three 3 × 15 mm steel dowel pins (or 3 mm filament) and glue (epoxy or CA); check 240 ± 1 mm tall and the posts straight |
| Base | 1 | 250 × 250 × 40 mm (±2 mm), flat and rigid, {{ base.colour }}, matte | two 20 mm plywood or MDF boards glued, painted or covered with matte film |
| Screws | 3 | countersunk M4 or 4 mm wood screws, 30–35 mm, heads flush with the cage's floor | through the floor's three countersunk holes into the base |
| Base fixing | 1 set | holds the base so that a 20 N push at the cage's top moves nothing | four wood screws through the base's corners into the table, or four 25 × 25 mm pads of double-sided mounting tape (3M VHB or alike) |
| Green tape | about 1 m | {{ tape.width_mm }} mm wide, green, matte | vinyl pinstripe or floor-marking tape |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither green nor {{ hedgehog.colour }} | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (2 tiles) or `_A4.pdf` (6 tiles) |
| Steel ruler | 1 | ≥ 300 mm, for the final photo | lab's own |

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look at
the final photo:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1200 mm above (+290, 280), looking straight down | the whole green square, the cage and its base |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode, seen from
straight above:

| # | Condition |
|---|---|
| 1 | the whole hedgehog lies inside the green square: no part of it, spike tips included, covers the green tape; touching the tape's inner edge is allowed |
| 2 | the hedgehog is released (neither gripper holds or touches it) and at rest: no visible sliding, rolling or rocking for at least 3 s in the 10 s recorded after the end |
| 3 | the cage and its base are where they were set: the base on its corner dots, the cage firmly fixed and undamaged |

**After the end: final photo**
1. Wait for the 10 s recorded after the end. If a gripper still holds the hedgehog, the trial has failed; skip the
   photos of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the hedgehog), without touching the hedgehog or the cage. Press the
   e-stop. The episode is over: this e-stop is not a fault.
4. Lay the steel ruler beside the green square, outside it, not covering the tape. Photograph straight down so that
   the whole green square and the hedgehog are in the picture; save the photo in the trial folder as
   `final_photo.jpg`. If a spike's tip is within 10 mm of the tape, also photograph it straight down from about
   300 mm above that tip (`final_photo_detail.jpg`): the spikes stand up to about 140 mm above the table, so a
   photo from farther away can show them shifted. A condition that cannot be seen in the photos or the recording is
   not met.

**Failure**
- the hedgehog still held at the end;
- at the end of the last attempt, the hedgehog off the table (more than 100 mm below the table top);
- the cage or its base moved or loosened, or a part damaged by the robot: a spike bent, cracked or broken, the cage
  cracked (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A hedgehog that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and
only the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
The robot may touch the cage; only moving, loosening or damaging it fails (an exception to the collision rule of
[sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
