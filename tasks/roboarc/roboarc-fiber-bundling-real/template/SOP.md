# Fiber bundling (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `fiber_bundling`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The fiber-bundling scene in simulation](files/images/scene_simulation.jpg) |

A black cable {{ cable.diameter_mm }} mm thick comes out of a fixed box on the right, hangs in a loop in front and lies
in a fixed cradle. Two red fibers stick out of its front end, which points at a fixed copper ring on a post, 110 mm
away. The robot must push the cable through the ring, fibers tip first, without a gripper ever touching a fiber, and
leave the rear end anchored. The cradle, the cable's front end and the ring lie on one horizontal line
{{ line.height_mm }} mm above the table, at 165° from +x (to the left and 15° forward). The simulation render is the
reference photo until a real one is taken; in it the left arm hides the ring.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions** (the line's direction: (−0.966, +0.259), 165° from +x)

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Ring centre | −426.2 | 387.1 | ±1 mm; {{ line.height_mm }} mm above the table ±1 mm; the ring upright, facing along the line ±1° |
| Ring base plate (centre) | −426.2 | 387.1 | ±2 mm, ±1°; 100 mm sides along the line |
| Cradle channel (centre) | −107.4 | 301.7 | ±1 mm, ±1°; along the line; floor 228 mm above the table ±1 mm; left end at (−170.2, 318.5) |
| Cradle base plate (centre) | −107.4 | 301.7 | ±2 mm, ±1°; 150 mm sides along the line |
| Box (centre of its footprint) | +378.3 | 337.2 | ±3 mm, ±1°; 210 mm sides along the line; the gland on its left face |
| Gland face (centre) | +241.2 | 373.9 | ±2 mm; {{ line.height_mm }} mm above the table ±2 mm, its axis along the line |
| Cable's front face (centre) | −319.9 | 358.6 | ±2 mm along the line, ±1 mm across; {{ line.height_mm }} mm above the table; 110 mm from the ring's middle plane |
| Cable on the line | from the front face back to (−10.8, 275.8) | | straight, lying in the cradle |
| Cable's loop | from (−10.8, 275.8) out to y = 533 and back to the gland; lowest centre line point (+1.8, 533.4), 146 mm above the table | | ±30 mm; hangs free, touching nothing |
| Fiber tips (nearer the arms / farther) | −398.8 / −382.7 | 347.5 / 407.7 | ±3 mm; 238.6 / 241.4 mm above the table; 62 mm apart, each 37 mm short of the ring's middle plane |

The cable's centre line, 29 points from inside the gland to the front face: `files/cable_centerline_mm.csv`; the
fibers, 11 points each from root to tip: `files/fibers_mm.csv`.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view; no
other red, black or copper objects on the table. The table top is plain and matte, light enough that the black cable
and the red fibers stand out.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Mark through the paper, with 2 mm pencil dots, the corners of the ring base plate, of the cradle base plate and of
   the box's four feet, and the line's two ticks at the cradle's ends. Remove the paper.
3. Fix the ring base plate and the cradle base plate on their marks with double-sided mounting tape (or screws); push
   the posts in, the channel onto the cradle post. Check the heights: the bottom of the ring's opening
   {{ line.height_mm - ring.inner_diameter_mm / 2 }} mm above the table, the channel floor 228 mm, both ±1 mm; sight
   along the line that the ring's opening, the channel and the gland line up.
4. Put at least 5 kg of ballast in the box, stand it on its marks and tape its feet down. The cable's rear end is
   clamped inside the box (section 3) so that {{ cable.free_length_mm }} ± 5 mm comes out of the gland; wrap a tape
   flag around the cable at the gland's face (the anchor mark).
5. Lay the cable in its start shape (below) and check the tube: its front end does not creep along the cradle (less
   than 2 mm in 10 s), and the loop hangs free above the table.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Pull the cable back through the ring by hand if it is through, the fibers first out of the way so that they do not
   catch on the rim. Lay it in the cradle with its "up" mark (on the front plug) on top, so that the fibers lie side by
   side in a horizontal plane, and slide it until the front face is 110 ± 2 mm from the ring's middle plane (measure
   along the line with a ruler from the ring's rim: 106 ± 2 mm to the near side of the rim).
3. Check the fibers: straight for their first 40 mm, the tips 62 ± 4 mm apart (calipers), each 37 ± 3 mm short of
   the ring, nothing kinked or flattened; otherwise swap the front plug for a spare (section 3).
4. Let the loop hang: out in front, its lowest part about 135 mm above the table, touching nothing; the anchor flag at
   the gland's face.
5. Check that the box, the cradle and the ring mount are on their marks and nothing else is on the table; compare the
   live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm
may be enough: the simulation's reference solution uses only the left arm; untested on a real robot.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws; can grip a tube {{ cable.diameter_mm }} mm thick and push it along the cradle (a few newtons) | {{ robot.gripper }} |
| Reach | the left arm reaches the cable from the cradle to the ring, {{ line.height_mm }} mm above the table, with the gripper pointing down or sideways; the right arm reaches the cradle | |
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
grippers on the way. Watch every reset: if a gripper still holds the cable, or an arm would sweep through a fiber or
hit the ring, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cable | 1 + 1 spare | black, smooth outside, {{ cable.diameter_mm }} ± 0.3 mm thick (measured at 5 places), 16 mm bore; {{ cable.free_length_mm }} mm free from the gland's face to the front face; {{ cable.mass_g }} g with its front plug; flexible enough to hang in the start loop without kinking, stiff enough that the loop holds itself up | {{ cable.material }}, cut to about 1250 mm (about 200 mm stay inside the box) |
| Front plug | 1 + 2 spare, each with its fibers | {{ cable.diameter_mm }} mm across, 30 mm long, a 16 mm spigot that goes into the tube; a flat front face with two 2.5 mm holes 16 mm apart; black; an "up" mark on top | print `files/stl/cable_front_plug.stl` (PETG, face down); glue the spigot into the tube, flush |
| White band | 1 | 3 mm wide, white, around the cable, its middle 12 mm behind the front face | thin white tape or paint marker |
| Fibers | 2 per plug | red, round, {{ fibers.diameter_mm }} mm thick, {{ fibers.length_mm }} mm out of the face; straight for 40 mm, then curving outward in the plug's horizontal plane, the tips 62 ± 4 mm apart (`files/fibers_mm.csv`) | {{ fibers.material }} (2.4 mm, 0.095 in), glued 10 mm deep (epoxy); bend the outer half over a 40 mm round former with a heat gun and let it cool |
| Ring with post | 1 + 1 spare | copper colour; opening {{ ring.inner_diameter_mm }} mm, rim {{ ring.tube_mm }} mm round, centre {{ line.height_mm }} mm above the table; post 12 × 16 mm | print `files/stl/ring_with_post.stl` lying flat (PETG, copper-coloured or painted, 100 % infill); sand the rim smooth |
| Ring base plate | 1 | 100 × 130 × 12 mm, grey-blue, a pocket for the post | print `files/stl/ring_base.stl` |
| Cradle | 1 | channel 130 mm long, 32 mm wide inside, floor 228 mm and wall tops 254 mm above the table; post 24 × 26 mm; base plate 150 × 110 × 12 mm, grey-blue; smooth channel | print `files/stl/cradle_channel.stl`, `cradle_post.stl`, `cradle_base.stl` |
| Box | 1 | dark green, 210 × 180 mm, 256 mm tall, standing on four 45 × 35 × 8 mm feet at its corners; a bar handle on top (115 mm long, its top 302 mm above the table); a round gland 36 mm across on the left face, sticking out 37 mm, its axis {{ line.height_mm }} mm above the table; at least 5 kg of ballast inside | a plywood box or a bought enclosure, painted; the gland: a 40 mm piece of 36 mm pipe or a print, the cable through it; clamp the cable inside with a P-clip or hose clip so that a 50 N pull does not move it |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` (4 tiles) or `_A4.pdf` (12 tiles) |
| Mounting tape, ruler, calipers | — | double-sided mounting tape; a steel ruler ≥ 300 mm; calipers | lab's own |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, light | lab's own |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and the
recordings of the AI's wrist cameras, and look at the final photos:

| Camera | Position | Shows |
|---|---|---|
| W1 side | on a tripod beyond the table's far edge, about (−323, 774) mm, {{ line.height_mm }} mm above the table, looking at the ring along (−0.259, −0.966), perpendicular to the line | the ring edge-on, so that its middle plane is a straight line in the picture; the cable from the cradle's left end, both fibers, the grippers near them |
| W2 top | about 1000 mm above (−250, 370), looking straight down | the ring, the cradle, the fibers and the grippers from above |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. The judges check, in order:

| # | Condition | Judged from |
|---|---|---|
| 1 | no gripper touch of a fiber during the last attempt: no finger, gripper body or wrist camera in contact with a fiber, however lightly | W1, W2, the wrist cameras |
| 2 | each fiber goes through the ring's opening tip first: its tip enters inside the rim and the rest follows; never around the outside of the rim | W1, W2 |
| 3 | at the end, both fibers lie entirely beyond the ring (left of its middle plane, on W1), each through the opening; none folded back or kinked | W1, the final photos |
| 4 | at the end, the cable's front end is through: the middle of the white band is past the rim's far side, on W1 (the front face then at least 16 mm past the ring's middle plane) | W1, the side photo |
| 5 | the rear end still anchored: the anchor flag within 5 mm of the gland's face; the box, the cradle and the ring mount on their marks (±3 mm) | the final photos, W2 |
| 6 | at rest: no visible motion of the cable or a fiber for at least 3 s in the 10 s recorded after the end; a gripper may still hold the cable | W1 |

- **A touch** is a gripper part in contact with a fiber in any recording, or a fiber bending or moving while a gripper
  part is at it with nothing else touching that fiber. Where a gripper part is at a fiber and no recording shows a gap
  between them, it counts as a touch. The arms' other links touching a fiber, and any part of the robot touching the
  cable, the ring, the cradle or the box, are allowed, an exception to the collision rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging);
  a protective stop still fails.
- A fiber that catches on the rim and then slips into the opening still passes condition 2, provided its tip goes in
  first.

**After the end: final photos and the anchor**
1. Wait for the 10 s recorded after the end. Leave the robot as it is (it holds its last target; a gripper may still
   hold the cable).
2. Photograph the ring from W1's direction, close (the ring, the white band and both fiber tips in the picture), and
   from straight above; save them in the trial folder as `final_photo_side.jpg` and `final_photo_top.jpg`. A
   condition that cannot be seen in the photos or the recordings is not met.
3. Check the anchor flag at the gland's face and the marks of the box, the cradle and the ring base plate; note any
   shift in mm in the trial sheet.
4. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete). Open a gripper that still holds the cable and move the arms to their start pose with the
   robot's own controls, clear of the fibers and the ring. Press the e-stop. The episode is over: this e-stop is not a
   fault.

**Failure**
- a gripper touching a fiber during the last attempt;
- a fiber passing around the outside of the ring;
- the cable pulled out of the gland by more than 5 mm, or the box, the cradle or the ring mount pushed more than 3 mm
  off its marks;
- the cable or a fiber damaged by the robot (cut, kinked, pulled out of the plug), or the ring or the cradle broken
  (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A touch or a fiber caught on the rim in an earlier attempt is not a reason to press "Fail": the AI may still call
`/reset`, and only the last attempt is judged.
