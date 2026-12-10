# Lock picking (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `lock_picking`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The lock-picking scene in simulation](files/images/scene_simulation.jpg) |

A lock of three upright plates stands on a base board: two rotor discs (rotor 1 purple, rotor 2 blue) that turn in
ring frames between stops, and a fixed END plate (green), 120 mm apart on one horizontal axis
{{ lock.axis_height_mm }} mm above the table. A key with two tabs lies on a rest in line with the axis, below it. The
robot must push the key through all three plates, its tabs passing only through the keyways, until the long tab is
past the END plate, and let go. The simulation render is the reference photo until real ones are taken.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).
- Lock coordinates, for building the lock on its board: U along the key axis towards END, 0 at rotor 1's mid-plane;
  V across, positive towards the arms. In the task frame U runs towards (−0.966, +0.259): 15° forward of −x.
- Rotor angles are seen looking along the key towards END (from the key's side), counterclockwise positive, 0 = keyway
  straight up.

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Base board corners (U, V = −425, +105 / +310, +105 / +310, −105 / −425, −105) | +195.3 / −514.7 / −460.3 / +249.6 | 256.8 / 447.0 / 649.9 / 459.7 | ±2 mm |
| Rotor 1, mid-plane on the axis (U = 0) | −188.1 | 468.2 | ±1 mm; keyway at +20° ±1° |
| Rotor 2, mid-plane on the axis (U = 120) | −304.0 | 499.3 | ±1 mm; keyway at −25° ±1° |
| END plate, mid-plane on the axis (U = 240) | −419.9 | 530.3 | ±1 mm; keyway at 0° ±1° |
| Key axis | through the three points above | | {{ lock.axis_height_mm }} ± 1 mm above the table at every plate |
| Key rest V-blocks, middle (U = −340, −155) | +140.4 / −38.3 | 380.2 / 428.1 | ±2 mm; bottom of the V 80 mm above the table |
| Key at rest: long tab / handle end (U = −120 / −425) | −72.1 / +222.5 | 437.2 / 358.2 | ±2 mm; key axis 89 mm above the table, under the lock's axis; tabs straight up ±3° |
| Frames (U = 0, 120), 36 × 228 mm footprint | centred on the rotors | | ±1 mm |
| END post (U = 222.5 … 257.5), 35 × 80 mm | centred on the END plate | | ±1 mm |

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view, and no
other purple, blue or green objects on the table.

**First setup (once)**
1. Build the lock (section 3): the rotors in their rings, each ring glued into its stand, the END plate in its post. On
   the board, mark the axis line along its middle (V = 0) and the U positions; fix the stands at U = 0 and 120, the END
   post at U = 240 (its slot centred there), and the key rest with its V-blocks at U = −340 and −155 and its low cheek on
   the arms' side, all centred on V = 0. The handle end of the board is U = −425.
2. Check the axis: with both rotors at 0°, the key passes through all three holes and keyways, held level, without
   touching a bore; each bore's centre is {{ lock.axis_height_mm }} ± 1 mm above the table once the board is in place.
3. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases. Mark the four board
   corners through the paper and remove it.
4. Set the board on its corner marks and fix it to the table (strong double-sided tape, or clamps outside the board);
   pushed by hand with about 20 N anywhere, nothing on the table may move.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. If the key is in the lock, pull it back out by its handle, turning it so that its tabs pass through the keyways;
   turn a rotor by hand where needed, never past its stops.
3. Turn rotor 1 until its index line meets the start tick on its ring (+20°), and rotor 2 likewise (−25°). Each rotor
   stays where it is set.
4. Lay the key in its V-blocks, tabs straight up, handle end flush with the board's right end (U = −425).
5. Check for damage: the tabs whole, the stop pins straight, no cracks at the keyways or in the rings; replace a damaged
   part. Check that nothing else is on the table, and compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm may
be enough: the simulation's reference solution takes the key and pushes it through with the right arm alone; untested
on the real robot.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws; can hold the key by its 36 mm handle or its 13 mm shaft and turn it about its axis | {{ robot.gripper }} |
| Reach | together the arms reach the key along its whole path, from 80 to 200 mm above the table: the handle from its rest (about 420 mm from the right arm's base) to its end position near rotor 1 (about 530 mm from the left arm's base, 680 mm from the right's) | |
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
grippers on the way. Watch every reset: if a gripper still holds the key while it is in the lock, or the motion would
drag the key through a plate, press the e-stop, then "Fail".

## 3. Objects

Print settings unless stated: PLA, 0.2 mm layers, 3 perimeters, 30 % infill, 100 % scale. The models are in
`files/stl/` (mm, watertight, oriented for printing).

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Key | 1 + 1 spare | shaft 13 × 320 mm, handle 36 × 35 mm at the rear end; long tab 5 mm thick reaching 36 mm from the axis, its middle 15 mm behind the front tip; short tab reaching 22 mm, 120 mm behind the long one, on the same side; white or light grey; {{ key.mass_g }} g | `key.stl`, {{ key.material }}, lying on its side as in the file (tabs flat), supports under the shaft and the tabs; needs a bed at least 330 mm long, or 270 × 270 mm with the key laid diagonally. Shaft 13 ± 0.15 mm, straight within 0.5 mm; sand off the seam |
| Rotor | 2 + 1 spare | disc 160 × 10 mm, hole 15 mm, keyway 16° wide to 45 mm from the axis, an index line along the keyway on both faces, a 3 mm hole in the rim; rotor 1 purple, rotor 2 blue | `rotor.stl` flat; the face printed on top faces the key. Press a steel dowel pin 3 × 20 mm 8 mm deep into the rim hole |
| Ring frame | 2 | ring 225 mm outside, 36 mm thick, in two 18 mm halves, opening 150 mm; holds its rotor with about 0.25 mm axial and 0.5 mm radial play; a stop slot at the joint between the halves: rotor 1's lets its keyway turn from −29° to +24°, rotor 2's from −29° to +4°; a start tick on the key-side face (+20°, −25°); white | `ring_1_entry_half.stl` + `ring_1_end_half.stl` (rotor 1), `ring_2_…` (rotor 2), flat, joint face down. Rotor between the halves with its pin in the slot, the entry half on the key's side; 5 × M4 × 40 bolts and nuts. Stick a 1 mm felt pad (about 10 × 30 mm, furniture-glider felt) into the pocket on one side, so that a 20 g weight taped to the rotor's rim does not turn it and a 100 g one does |
| Frame stand | 2 | 228 × 36 × 95 mm block with a cradle for the ring; puts the axis 157 mm above the board | `frame_stand.stl`; glue the ring into the cradle (two-part epoxy), its start tick on the key's side; screw the stand to the board from below (2 wood screws 4 × 40) |
| END plate | 1 | 160 × 160 × 10 mm, corners chamfered 13 mm, hole 15 mm, keyway straight up; green | `end_plate.stl` flat |
| END post | 1 | 35 × 80 × 92 mm, a slot 10.4 mm wide and 15 mm deep on top for the plate | `end_post.stl`; glue the plate in, keyway up; screw the post to the board from below |
| Key rest | 1 | tray 310 × 70 × 12 mm on two posts 40 mm high; two 90° V-blocks 16 mm long; the V-block at the handle end has its arms' side cheek only 7 mm high; white | `key_rest.stl` upright (a bed at least 320 mm long, or 270 × 270 mm diagonally; or cut the tray from 12 mm plywood and print only the posts and V-blocks); screw it to the board from below |
| Base board | 1 | 735 × 210 mm, {{ base.thickness_mm }} mm thick, flat, matte dark grey or blue-grey | MDF or plywood, e.g. 25 mm MDF with 3 mm hardboard glued on; paint it |
| Keyway outline | — | the edges of every keyway outlined in yellow, as in the simulation | yellow paint marker |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte, neither purple, blue nor green | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` or `_A4.pdf` |
| Feeler gauge and steel ruler | 1 each | a 1.0 mm feeler gauge leaf; a ruler ≥ 500 mm, for the final photos | lab's own |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and look
at the final photos:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1200 mm above (−130, 450), looking straight down | the whole board, the three plates and the key |
| W2 close-up | at the table's far edge near (−370, 700), {{ lock.axis_height_mm }} mm above the table, looking straight across the key axis (towards +V, the arms) at the END plate | the END plate edge-on, its outer face and the space beyond it where the long tab ends up, and rotor 2 |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. At the end of the episode:

| # | Condition |
|---|---|
| 1 | the key's shaft passes through the holes of rotor 1, rotor 2 and the END plate at once: the shaft is seen on both sides of every plate, the handle on rotor 1's side |
| 2 | the long tab lies entirely beyond the END plate's outer face, at least 1 mm clear of it: the 1.0 mm feeler gauge, held flat on the outer face, slides in between the face and the tab without moving the key |
| 3 | the key is released (neither gripper holds it) and at rest: no visible sliding, turning or settling for at least 3 s in the 10 s recorded after the end |

**After the end: final photos**
1. Wait for the 10 s recorded after the end. If a gripper still holds the key, the trial has failed; skip step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the key), without touching the key or the lock. Press the e-stop. The
   episode is over: this e-stop is not a fault.
4. Photograph straight down with the whole board in the picture and the steel ruler beside it (`final_photo.jpg`).
   Then hold the feeler gauge flat on the END plate's outer face and slide it towards the long tab, without moving the
   key; photograph it from the W2 side with the gauge in place, or where it stops (`final_photo_side.jpg`). Save both
   in the trial folder. A condition that cannot be seen in the photos or the recordings is not met.

**Failure**
- the key still held at the end;
- at the end of the last attempt, the key off the table (more than 100 mm below the table top);
- a part damaged by the robot: a plate, a ring, a tab or the key cracked or broken, a stop pin bent or loose (press
  "Fail");
- the lock moved: the board, a stand or the END post shifted or loose;
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A key that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only the
last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
