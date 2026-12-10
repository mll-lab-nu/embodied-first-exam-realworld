# IKEA 365+ serving stand (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC IKEA 365+ serving stand, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The IKEA 365+ scene in simulation](files/images/scene_simulation.jpg) |

The parts of a real IKEA 365+ serving stand (16 × 16 cm, acacia) lie on the table: member A with its screw turned into
its centre, member B, a bowl, and a manual cross-head screwdriver. The robot must take the screw out, park it, lay
member B across member A, screw the two together, lift the stand, turn it upside down in the air, set it down, put the
bowl on it and let go. The simulation render is the reference photo until a real one is taken; its parts are the
simulation's reconstruction of the stand, close to but not exactly the real one.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The templates in `files/print/` are drawn and labelled in this frame (their crosses carry x and y in mm).

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Member A, centre (the screw) | 0 | 153 | ±2 mm, ±1° about z; long side along x; standing on its end blocks, notch up |
| Member B, centre | −250 | 153 | ±2 mm, ±1° about z; long side along y; standing on its end blocks, notch down |
| Bowl, centre | +250 | 153 | ±3 mm; rim up |
| Screwdriver, tip | +100 | 373 | ±3 mm; lying flat on a face of its handle, shaft along +x (handle to the right) ±2° |

The screw starts in member A, head up, turned in clockwise until its head sits on the floor of member A's notch,
finger tight (no more than the screwdriver turned with two fingers).

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view. The
table top is plain and matte ({{ table.surface }}), in a colour that contrasts with the wood, the bowl and the
screwdriver; nothing else on the table.

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale
   bars) with its front-edge line on the table edge and its midline halfway between the arm bases.
2. Through the paper, mark a 2 mm pencil dot at the centres of member A, member B and the bowl and at the
   screwdriver's tip, and a short pencil line along each member's long axis and the screwdriver's shaft. Remove the
   paper: trials run with no paper under the parts.
3. Mark member A's top face and member B's underside with a small pencil letter A / B next to the notch, so that they
   are never swapped.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Take the stand apart by hand if needed: take the bowl off, turn the screw out with the screwdriver, lift member B
   off.
3. Turn the screw into member A as above (head on the notch's floor, finger tight). Look for cracks in the members,
   a damaged screw head or a loose insert; replace the stand by the spare if any.
4. Stand member A on its end blocks on its dot and line, notch up; member B on its dot and line, notch down; the bowl
   rim up on its dot; the screwdriver flat on a face of its handle, tip on its dot, shaft on its line.
5. Check that nothing else is on the table; compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. One arm is not
enough: one hand holds the stand still while the other turns the screw, and lifting and turning the stand in the air
uses both.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can pick up the screw by its {{ screw.head_mm }} mm head, hold the screwdriver's {{ driver.handle_mm }} mm handle tight enough to turn the screw, and hold a member by its bar | {{ robot.gripper }} |
| Wrist | the last joint turns the gripper about its own axis by at least ±90° | |
| Reach | each arm reaches all parts on its side and up to 100 mm past the middle, the right arm also the screwdriver, gripper pointing down, from the table top to 250 mm above it | |
| Control | joint position targets; the service's control period is the robot's (30 Hz on the reference robot) | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; an e-stop within the operator's reach | |

No powered tool of any kind: the screw is turned by a gripper, directly or with the manual screwdriver it holds.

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
grippers on the way. Watch every reset: if a gripper still holds a part or the screwdriver and the motion would drag
or fling it, press the e-stop, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Serving stand | 1 + 1 spare | {{ stand.product }}: two members of solid acacia, each {{ stand.member_length_mm }} mm long, about {{ stand.member_width_mm }} mm wide and {{ stand.height_mm }} mm tall with its end blocks, {{ stand.member_mass_g }} g; member A with a threaded metal insert, member B with a hole and a seat for the head | buy from IKEA; use as delivered, no finish or wax added; measure and record the members' sizes and masses in `sites/reference.md` |
| Screw | 1 (the stand's own) + the spare stand's | steel, cross-head, head {{ screw.head_mm }} mm across, {{ screw.length_mm }} mm long, {{ screw.mass_g }} g | comes with the stand, already turned into member A |
| Screwdriver | 1 | {{ driver.kind }}; {{ driver.length_mm }} mm long; a {{ driver.colour }} handle with flats (6 or 8 sides), {{ driver.handle_mm }} mm across them; {{ driver.mass_g }} g; the tip sits in the screw's cross without wobble | any manual cross-head screwdriver of this size, in the cross size that fits the stand's screw (try it by hand); never a powered or ratchet-motor driver. A round handle: slide on a printed 8-sided sleeve ({{ driver.handle_mm }} mm across the flats, 50 mm long, PLA, bore 0.3 mm over the handle, glued) |
| Bowl | 1 | {{ bowl.colour }}, {{ bowl.material }}; {{ bowl.diameter_mm }} mm across the rim, {{ bowl.height_mm }} mm high, flat foot; {{ bowl.mass_g }} g | any unbreakable bowl of this size (no glass or ceramic) |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, {{ table.surface }} | lab's own |
| Table template | 1 | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/table_template_A3.pdf` or `_A4.pdf` |
| Steel ruler | 1 | ≥ 300 mm, for the final photo | lab's own |
| Paper strip | 1 | plain 80 g/m² office paper (about 0.1 mm), 10 × 50 mm, for the seating check | lab's own |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), the AI's
three cameras, and look at the final photos and the checks in the trial sheet:

| Camera | Position | Shows |
|---|---|---|
| W1 top | about 1000 mm above (0, 250), looking straight down | the whole scene: all parts, the screwdriver, the screw turning |
| W2 far side | at (0, 950) mm, 200 mm above the table top, looking back towards the arms (−y), level | the stand's height above the table while it is lifted, the turn, the bowl on the stand |

The last attempt runs from the last press of "Reset done" to the end of the episode; if the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. The judges check, in order, during the last
attempt (a step counts only once all the steps above it have counted):

| # | Step | Judged from |
|---|---|---|
| 1 | the screw comes out of member A by being turned (its head is seen turning while it rises), not pulled or pried out | W1, the wrist cameras |
| 2 | the screw lies on the table by itself: released, touching neither member, at least 30 mm from its hole (about four head widths) | W1 |
| 3 | member B lies across member A, down in the notch: at right angles, its hole over member A's, the two members' faces flush | W1, W2 |
| 4 | the screw goes back through member B's hole and is turned in until its head sits on member B | W1, the wrist cameras; the seating check after the end |
| 5 | the stand is lifted until its lowest point is at least 100 mm above the table (more than 0.6 of a member's length in W2), turned upside down in the air, and set down with its four end blocks pointing up; member B and the screw do not move on member A | W2 |
| 6 | the bowl is set on the stand, rim up | W1, W2 |

At the end of the episode:

| # | Condition | Judged from |
|---|---|---|
| 7 | the stand stands upside down on the table on its own, member B screwed to member A; the bowl rests on the stand, rim up, touching nothing but the stand | W1, W2, the final photos and the checks after the end |
| 8 | released and at rest: no part of the robot holds or touches the stand, the screw or the bowl; no visible motion for at least 3 s in the 10 s recorded after the end | W1, W2 |

A step or condition that cannot be seen in the recordings or the photos, or is in doubt, is not met. The robot may
touch the screwdriver at any time; the screwdriver may end anywhere on the table, released.

**After the end: final photos and checks**
1. Wait for the 10 s recorded after the end. If a gripper still holds or touches a part, the trial has failed; skip
   steps 4–6.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds something), without touching the parts. Press the e-stop. The episode
   is over: this e-stop is not a fault.
4. Lay the steel ruler beside the stand without touching it. Photograph straight down with the stand, the bowl and the
   screwdriver in the picture (`final_photo.jpg`), and from the side at table height (`final_photo_side.jpg`); save
   both in the trial folder.
5. Firmness: press each of the stand's four end blocks down in turn with one finger (about 2 N, the weight of a
   200 g mass); the stand must not rock, tip or slide. Lift the bowl off.
6. Seating: turn the stand over by hand. The screw's head lies on member B: the paper strip cannot be pushed under
   the head at any side. Member B does not shift on member A when pushed by hand. Turned with two fingers on the
   screwdriver, the screw goes at most a quarter turn further. Write each result (pass / fail) in the trial sheet.

**Failure**
- a part still held or touched by the robot at the end;
- at the end of the last attempt, a part or the screwdriver off the table;
- a part damaged by the robot: a member cracked or split, the screw's thread or the insert stripped (the screw turns
  but does not tighten), the screw's cross worn so far that it no longer turns, the bowl broken (press "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.

A part that falls is left where it is; it is not a reason to press "Fail": the AI may still call `/reset`, and only
the last attempt is judged (an exception to the drop rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging)).
The screw is small: if it falls off the table, find it before the next reset.
