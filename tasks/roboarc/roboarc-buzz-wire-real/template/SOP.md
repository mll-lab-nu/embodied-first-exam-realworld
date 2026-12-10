# Buzz wire (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `buzz_wire_3d`, very easy, on two YAM arms; `cam_top`) |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The buzz-wire scene in simulation](files/images/scene_simulation.jpg) |

A brass wire bent into an upside-down U stands on a wooden deck between two end blocks. The wand's brass ring starts
around the start block; the robot must carry it along the whole wire to the finish block without the ring touching the
wire, lay the wand down there and let go. A second view: [files/images/scene_oblique.jpg](files/images/scene_oblique.jpg)
(from the robot's front right). These simulation renders are the reference photos until real ones are taken.

**Coordinate frame**
- Origin: on the table top at its front (robot-side) edge, midway between the two arm bases.
- x to the right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top.
  Angles in the x-y plane are counted from +x towards +y.
- Calibrate the cameras in this frame, e.g. with a target laid at known positions on the table template.
- The table and deck-top templates and the finish gauge in `files/print/` are drawn and labelled in this frame (their
  crosses carry x and y in mm); the wire-bending template shows the wire flat, in its own plane.

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base centre | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | {{ -robot.base_setback_mm }} | ±2 mm; mounting plane 8–10 mm above the table top |
| Deck (outline of the top) | −184.5 … +184.5 | 10.5 … 530.6 | ±2 mm; top {{ deck.height_mm }} mm above the table, clamped |
| Start block (centre) | +35.0 | 95.6 | ±2 mm; 8 × 8 mm, 12 mm tall, on the deck |
| Finish block (centre) | +35.0 | 445.6 | ±2 mm |
| Wire | in the vertical plane x = +35.0, from block to block | | ±1 mm from the bending template: ends 10.5 mm, top-bar centre line 157.5 mm (underside 156.0 mm) above the deck top |
| Wand at start | ring centre on the start block's axis, 3.5 mm above the deck | | handle at 150° (forward and to the left), ±1°, on its two locating dots; ring not touching the wire |
| Wand at the finish (goal) | ring centre on the finish block's axis | | handle at 258.7° (back towards the arms, 11.3° to the left of straight back); judged ±5 mm, ±10° |

The wire's centre line, 219 points: `files/wire_centerline_mm.csv`.

**Initial conditions (IC)**: one; the start state above is the same in every trial and after every `/reset`.

**Lighting and background**: diffuse light, 500–900 lux at the table, 5000–6500 K. No people or screens in view. The
detector's LED and buzzer stay outside every AI camera's view (or are muted).

**First setup (once)**
1. Tape the table template (`files/print/table_template_A3.pdf` or `_A4.pdf`, 100 % scale, check the 100 mm scale bars)
   with its front-edge line on the table edge and its midline halfway between the arm bases. Mark the four leg squares,
   remove the paper, set the deck on the marks and clamp it.
2. Lay the deck-top template (`files/print/deck_top_template_*.pdf`) on the deck along its edges; glue both blocks on
   their outlines; mark with 2 mm pencil dots the two handle dots of the wand's start pose and the three wire-check
   dots under the wire's line (y = 200, 270 and 340 mm). Remove the paper: trials run with no paper on the deck.
3. Drill a 3 mm hole through each block and 8 mm into the deck. Bend the wire on `files/print/wire_bending_template_*.pdf`,
   each leg 18.5 mm longer than drawn; thread the ring onto the wire, insert both legs and glue them. Solder the
   detector lead to the wire's end below the finish block.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Slide the wand back along the wire to the start block by hand (the ring cannot come off). Lay it on the deck at its
   start pose: ring around the start block, not touching the wire; handle over its two dots.
3. Check the wire: with a steel rule, the underside of the top bar is 156.0 ± 1 mm above the deck at the three marks;
   both legs are vertical (set square). Re-bend if not, and note it on the trial sheet. A bend made in an earlier
   attempt is fixed here and does not fail the trial (only the last attempt is judged).
4. Test the detector, with the logger running: touch the ring on the wire once (it must be logged; the check in
   section 4 needs this row); each finger, a bare metal part of each gripper and an arm link on the wire are not
   logged; one minute of robot motion logs nothing. Check the ring's joint, the handle and the lead (hanging with
   slack from its hook).
5. Check that nothing else is on the deck, then compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm
may be enough for this task, as in the original one-arm game, with the deck placed for it; this is untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can lift the 16 mm tall handle or hold the ring | {{ robot.gripper }} |
| Finger pads | each finger's contact face covered with one layer of polyimide (Kapton) tape, so that fingers holding the ring never connect it to the wire; the detector's isolation (section 3) keeps the rest of the robot from reading as a touch | |
| Reach | the two arms together reach every point of the wire, from the deck top to 50 mm above the top bar; each reaches the wand's start and finish poses or hands the wand over | |
| Control | joint position targets; the service's control period is the robot's (30 Hz on the reference robot) | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; the boxes do not cover the deck or the wire, so keep the arms' collision detection on; an e-stop within the operator's reach | |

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
grippers on the way. The wand cannot leave the wire, so a gripper that still holds it would drag it along the wire.
Watch every reset: if a gripper holds the wand when the arms start to move, press the e-stop at once, then "Fail".

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Deck | 1 | top 520.1 × 368.9 mm, {{ deck.height_mm }} mm above the table (±1 mm), four 45 × 45 mm legs; clamped to the table | plywood or MDF: 6 mm top, 11.5 mm raised plate 498.2 × 346.8 mm glued centred on it, legs 45 × 45 × 125 mm; or print `files/stl/deck.stl` |
| End blocks | 2 | 8 × 8 mm, 12 mm tall, a 3 mm hole through the centre; dark | print `files/stl/stop_0.stl`, `stop_1.stl` (100 % infill), or hardwood |
| Wire | 1 | {{ wire.diameter_mm }} mm brass rod, 609.6 mm along the centre line plus 18.5 mm per leg; within ±1 mm of the bending template, flat | brass rod stock ≥ 700 mm, bent on the template; deburr the ends |
| Wand | 1 | a closed ring of {{ wand.loop_wire_mm }} mm brass wire, centre-line radius {{ wand.loop_radius_mm }} mm (±0.5), soldered shut; a straight stem out to 31.4 mm from the ring's centre; handle 45 × 16 × 9.8 mm (±0.2) spanning 31.4–76.4 mm. With the detector lead hanging as in use: {{ wand.mass_g }} g (12.9 ± 1 g), balance point 20 ± 2 mm from the ring's centre | handle: print `files/stl/wand_handle.stl` (choose the infill for the mass) or hardwood plus about 4 g of lead tape near the stem |
| Touch detector | 1 | below | {{ detector.board }} |
| Table | 1 | top {{ table.depth_mm }} × {{ table.width_mm }} mm (front to back × left to right), flat, matte | lab's own |
| Templates | 1 set | printed at 100 %; the scale bars must measure 100 ± 0.5 mm | `files/print/`: table, deck-top and wire-bending templates (A3 or A4 tiles), finish gauge |
| Finish gauge | 1 | the gauge printed on transparent film, glued on clear acrylic, outline and 5 mm slot cut, four 30 mm legs at its dashed circles | print `files/print/finish_gauge_A4.pdf` |

**Touch detector** (the official judge of a touch)
- Circuit: the wire to a digital input with a 10 kΩ pull-up to the board's own supply (5 V on an Arduino Nano) and
  1 kΩ in series; the ring and stem to the board's ground through a thin flexible lead (silicone-insulated 30–36 AWG,
  about 0.6 m, under 0.5 g) soldered at the stem, run along the handle and up from its far end to a hook above the
  deck, outside `cam_top`'s view, with slack. An LED (330 Ω) and an active buzzer on two outputs, both outside every AI
  camera's view, or muted.
- Isolation: the wire and the ring are the circuit's only connections to the scene. The robot's frame is usually
  connected to the robot PC's ground, so power the board through a USB isolator (or from a battery, with an isolated
  link to the robot PC). Otherwise a bare robot part touching the wire would read as a touch.
- Firmware: sample at 1 kHz or more (or use an interrupt), no debounce: one contact sample is a touch.
- Power: 5 V or less (USB through the isolator, or a battery); never connect the wire or the ring to mains-powered
  equipment.
- Log on the robot PC into the trial folder, `touch_log.csv`, one row per touch: `t` (Unix time in seconds, the robot
  PC's clock, the same as in `events.jsonl`) and `board_us` (the board's timestamp). The robot service creates the
  trial folder and refuses a folder that exists, so start the logger after the service, and keep it running until the
  test touch after the final photo (section 4).
- The check in section 4 needs the detector's test touches: at least one row while the scene is set before the last
  attempt (step 4 of "Setting the scene"), and at least one after the end. Without them the log does not prove that
  the detector worked, and the trial is void.

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and read the
touch log, the final photo and the wire measurement in the trial sheet:

| Camera | Position | Shows |
|---|---|---|
| W1 side | on the right of the table (+x), level with the deck top, at y ≈ 270 mm, looking along −x at the wire's plane | the ring along the wire, contacts of the handle and the robot with the wire, the release |

The **last attempt** runs from the last press of "Reset done" to the end of the episode. If the episode ends during a
reset, before "Reset done", there is no last attempt and the trial fails. The judges check, in order:

| # | Condition | Judged from |
|---|---|---|
| 1 | no touch during the last attempt | `python3 files/tools/touch_log_check.py <trial folder>` (reads `touch_log.csv` and `events.jsonl`) |
| 2 | the wand on the deck at the finish block: the ring's outer edge between the gauge's two circles (ring centre within 5 mm of the block's axis); the handle's centre line inside the gauge's sector (258.7° ± 10° in this frame); either side up | the final photo |
| 3 | released and at rest: neither gripper holds or touches the wand; no visible motion for at least 3 s in the 10 s recorded after the end | W1 |

- Only the ring and its stem count. The handle, the fingers or any other part of the robot touching the wire is
  allowed here, an exception to the collision rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging);
  note each such contact (time, part) in the trial sheet. A protective stop still fails.
- A touch is not a reason to press "Fail": the AI is not told, and it may still call `/reset`.
- `touch_log_check.py` also checks the detector's test touches (section 3): it reports the trial as void when there is
  no test row before the last attempt or none after the end.

**After the end: final photo, wire check, detector test**
1. Wait for the 10 s recorded after the end. If a gripper still holds the wand, the trial has failed; skip the photo
   of step 4.
2. If a failure is already clear, press "Fail" in the console with the reason. Then stop the robot service (its
   recordings are complete), so that it no longer holds the arms.
3. Raise both arms about 100 mm straight up and move them to their start pose with the robot's own controls, grippers
   unchanged (open one only if it still holds the wand), without touching the wand. Press the e-stop. The episode is
   over: this e-stop is not a fault.
4. Slide the finish gauge in from the far side (its +y arrow pointing away from the robots), the wire in its slot, the
   centre circle over the finish block. Photograph straight down from above the block; save the photo in the trial
   folder as `final_photo.jpg`. Remove the gauge.
5. Measure the wire as in section 1 (underside of the top bar at the three marks, legs vertical) and write the three
   heights in the trial sheet.
6. With the logger still running, touch the ring on the wire once by hand (the test touch after the end); then stop
   the logger.

**Failure**
- a touch during the last attempt;
- the wand still held at the end;
- at the end, the wire bent by more than 1 mm (from the measurement of step 5), or another part damaged by the robot;
- a gripper still holding the wand when the AI calls `/reset` (press the e-stop, then "Fail");
- the episode ending during a reset;
- a protective stop caused by the AI's motion.
