# Buzz wire (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation (RoboARC `BuzzWire3D-VeryEasy-v0`, `cam_top`) |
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
- The templates in `files/print/` label their marks in the drawing's own axes (x forward, y to the robot's left): in
  this frame that is x = −(template y), y = template x. Only the positions on the paper matter.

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
   their outlines; mark with 2 mm pencil dots the two handle dots of the wand's start pose and three points on the
   wire's line at y = 200, 270 and 340 mm (for the wire check). Remove the paper: trials run with no paper on the deck.
3. Drill a 3 mm hole through each block and 8 mm into the deck. Bend the wire on `files/print/wire_bending_template_*.pdf`,
   each leg 18.5 mm longer than drawn; thread the ring onto the wire, insert both legs and glue them. Solder the
   detector lead to the wire's end below the finish block.

**Setting the scene before every trial** (also after every `/reset`; within 3 minutes)
1. Check that the robot is at its start pose and stopped.
2. Slide the wand back along the wire to the start block by hand (the ring cannot come off). Lay it on the deck at its
   start pose: ring around the start block, not touching the wire; handle over its two dots.
3. Check the wire: with a steel rule, the underside of the top bar is 156.0 ± 1 mm above the deck at the three marks;
   both legs are vertical (set square). Re-bend if not, and note it on the trial sheet.
4. Test the detector: the ring on the wire is logged; each finger and the handle on the wire are not; one minute of
   robot motion logs nothing. Check the ring's joint, the handle and the lead (hanging with slack from its hook).
5. Check that nothing else is on the deck, then compare the live `cam_top` image with the reference photo.

## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms, as in the simulation. (One arm
may be enough for this task, as in the original one-arm game, with the deck placed for it; this is untested.)

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with 6 joints and a gripper; bases as in section 1, side by side, both facing +y | {{ robot.model }} |
| Grippers | parallel jaws, about 95 mm stroke; can lift the 16 mm tall handle or hold the ring | {{ robot.gripper }} |
| Finger pads | each finger's contact face covered with one layer of polyimide (Kapton) tape, so that a finger on the wire never reads as a touch | |
| Reach | the two arms together reach every point of the wire, from the deck top to 50 mm above the top bar; each reaches the wand's start and finish poses or hands the wand over | |
| Control | joint position targets; the service's control period is the robot's (30 Hz on the reference robot) | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; an e-stop within the operator's reach | |

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB, no depth; calibrated in the frame of section 1)

| Name | Mount | Position |
|---|---|---|
| `cam_top` | fixed bracket behind the arms, {{ top_camera.model }} | ({{ top_camera.position_mm[0] }}, {{ top_camera.position_mm[1] }}, {{ top_camera.position_mm[2] }}) mm ±10, facing +y, pitched down {{ top_camera.pitch_deg }}° ±1° |
| `cam_left_wrist` / `cam_right_wrist` | on each wrist, {{ wrist_camera.model }} | {{ wrist_camera.mount }} |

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
- Circuit: the wire to a digital input with a 10 kΩ pull-up to 3.3 V and 1 kΩ in series; the ring and stem to ground
  through a thin flexible lead (silicone-insulated 30–36 AWG, about 0.6 m, under 0.5 g) soldered at the stem, run along
  the handle and up from its far end to a hook above the deck, outside `cam_top`'s view, with slack. An LED (330 Ω) and
  an active buzzer on two outputs, both outside every AI camera's view, or muted.
- Firmware: sample at 1 kHz or more (or use an interrupt), no debounce: one contact sample is a touch.
- Power from USB only (5 V or less); never connect the wire or the ring to mains-powered equipment.
- Log on the robot PC into the trial folder, `touch_log.csv`, one row per touch: `t` (Unix time in seconds, the robot
  PC's clock, the same as in `events.jsonl`) and `board_us` (the board's timestamp). Rows logged before "Reset done"
  (the detector test) are ignored by the check in section 4.

## 4. Success

The judges watch one recording, made by a camera that is never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and read the
touch log:

| Camera | Position | Shows |
|---|---|---|
| W1 side | on the right of the table (+x), level with the deck top, at y ≈ 270 mm, looking along −x at the wire's plane | the ring along the wire, contacts of the handle and the robot with the wire, the release |

The **last attempt** runs from the last press of "Reset done" to the end of the episode. The judges check, in order:

| # | Condition | Judged from |
|---|---|---|
| 1 | no touch during the last attempt | `python3 files/tools/touch_log_check.py <trial folder>` (reads `touch_log.csv` and `events.jsonl`) |
| 2 | the wand on the deck at the finish block: the ring's outer edge between the gauge's two circles (ring centre within 5 mm of the block's axis); the handle's centre line inside the gauge's sector (258.7° ± 10° in this frame); either side up | the finish photo |
| 3 | released and at rest: neither gripper holds or touches the wand; no visible motion for at least 3 s in the 10 s recorded after the end | W1 |

- Only the ring and its stem count. The handle, the fingers or any other part of the robot touching the wire is
  allowed here, an exception to the collision rule of [sop.md §5](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md#5-judging);
  note each such contact (time, part) in the trial sheet. A protective stop still fails.
- A touch is not a reason to press "Fail": the AI is not told, and it may still call `/reset`.

**The finish photo**
1. After the 10 s recorded after the end: if a gripper still holds the wand, the trial has failed and no photo is
   needed.
2. Otherwise raise both arms about 100 mm straight up and move them to their start pose with the robot's own
   controls, grippers unchanged. Press the e-stop.
3. Slide the finish gauge in from the far side (its +x arrow, "away from the robots", pointing +y), the wire in its
   slot, the centre circle over the finish block. Photograph straight down from above the block; save the photo in
   the trial folder as `finish_photo.jpg`.

**Failure**
- a touch during the last attempt;
- the wand still held at the end;
- the wire bent by more than 1 mm, or another part damaged by the robot (press "Fail");
- a protective stop caused by the AI's motion.
