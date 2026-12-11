# One-stroke ensō (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes | The same scene in simulation, from `scene_cam` (across the board, towards the robot), during the reference solution; the simulation holds the ink on a plate, here a dish on a riser |
|---|---|
| ![Layout seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The scene in simulation](files/images/scene_simulation.png) |

**Coordinate frame**
- Origin: on the writing board, at the centre of the main sheet's place.
- x to the robot's right, y forward (away from the robot), z up; z = 0 at the board top.
- Print `files/print/origin_sheet_A3.pdf` (A3, 100 % scale), cut it along its crop marks and lay it in the main
  sheet's place (corner jig, "FAR EDGE" away from the robot): the centre of its AprilTag (tag36h11, id 0) is the
  origin. Calibrate the cameras and the robot base against it, then remove it; it is never written on.

**Positions**

| Object | Position (mm) | Tolerance |
|---|---|---|
| Table | flat and rigid; the board and the riser stand on it, the board top 20 mm above the table top | |
| Robot riser, 160 × 160 × 100 mm | centre (0, −300) on the table, beside the board's near edge (y = −200) | ±1 mm |
| Robot base (centre) | (0, −300), base plate on the riser at z = 80 (table + 100), facing +y | ±1 mm |
| Writing board, 600 (x) × 400 (y) × 20 mm | centred on the origin | ±2 mm |
| Main sheet, 227.18 mm square | centred on the origin, edges parallel to x and y; the large corner mark at the far-left corner (−x, +y) | ±1 mm, ±0.3° |
| Practice sheet, 99.4 (x) × 227.2 (y) mm | centre (185.6, 0): 22 mm to the right of the main sheet | ±2 mm |
| Ink dish | centre (−150, 0); floor {{ dish.floor_mm }} mm, ink line {{ dish.ink_mm }} mm, rim ≤ {{ dish.rim_mm }} mm above the paper | ±2 mm, ±0.5 mm in height |
| Ring in the target picture | 165 mm square, x and y from −82.5 to +82.5 (at least 18 mm from the corner marks) | (in the picture) |
| Brush tip at the start pose | about (0, 99, 73) | from the arm's forward kinematics |

The main sheet's surface is at z = {{ paper.surface_z_mm }} mm (board + paper; measure it at 5 points on a mounted
sheet, ±0.1 mm). 0.5 mm of height error changes the mark width by about 0.6 mm.

**Initial condition**: one. The same target picture, scene and start pose in every episode; the brush is a calibrated
one, inked as below.

**Lighting and background**: diffuse LED, 500–900 lux on the board, 5000–6500 K, no glare on the paper in
`canvas_cam`. No people or screens in view, no other dark marks on the board.

**Inking the brush** (before every episode; the simulation starts every episode with the brush loaded)
1. With the arm at its start pose, cover the main sheet's place with a sheet of scrap paper.
2. Hold the inking cup (section 3) under the brush and raise it until the tuft is in the ink up to about 15 mm (half
   its length); hold 3 s.
3. Lower the cup and touch the tuft's tip twice to the cup's rim to drop the excess: no drop hangs from the tip. Take
   the cup and the scrap paper away.

**Setting the scene before every trial** (about 5 minutes; not counted in the AI's time)
1. Check that the robot is at its start pose and stopped.
2. Lift the previous trial's last main sheet by its tape onto the drying rack and write its trial id and episode
   number on its back at the far-left corner (e.g. `T016 e2`). Replace the practice sheet. Wipe any ink off the board.
3. Top up the ink in the dish to the ink line.
4. Fit a calibrated brush: open the gripper with the arm's own tools, seat the adapter at its mark and close the
   gripper with its force limit at 12 N (on a YAM, `limit_gripper_force=12.0`; "Grip force setting" in section 2).
   Start the robot service with this brush's number (section 2) and write it on the trial sheet. Rinse the used brush
   in clean water, blot it and hang it tip down.
5. Ink the brush (above).
6. Tape a new printed main sheet into the corner jig, the large corner mark at the far-left corner seen from the
   robot. Tape only the outer 3 mm of the edges, never over a corner mark; the sheet lies flat, without bubbles. Keep
   clear of the brush tip.
7. Check: nothing else on the board, the ink dish fixed, the cameras see the sheets. Take the start photo, press
   "Reset done".

**At a reset** (the AI's `/reset`, at most 3 per trial; the console says so)
1. Wait for the robot to reach its start pose and stop.
2. Lift the main sheet by its tape onto the drying rack and write the trial id and the episode number on its back
   (e.g. `T017 e1`). Replace the practice sheet. Wipe any ink off the board.
3. Ink the brush (above); top up the dish if its ink is below the ink line.
4. Tape a new main sheet into the corner jig as in step 6 above, check the scene and press "Reset done".

## 2. Robot

Any 6-joint arm with a parallel gripper that meets the requirements below. Reference: one I2RT YAM with its linear
4310 gripper, as in the simulation, where the same gripper holds the same brush in the same adapter.

| | Requirement | This site |
|---|---|---|
| Arm | one arm with 6 joints; base on the riser as in section 1 | {{ robot.model }} |
| Brush holder | the gripper closes on the brush adapter (section 3; 20 mm between its finger faces) with a steady force (8–12 N, as the simulation's squeeze of 12 N; set and checked as in "Grip force setting" below; the friction then holds about 13–19 N against a few N of hair force); the brush vertical, pointing down, coaxial within 0.5°; the brush tip {{ brush.tip_below_flange_mm }} mm below the gripper's mounting face; it must not turn or slide when pressed | {{ robot.gripper }} |
| Load | the brush in its adapter, about 21 g (brush 15 g, printed adapter about 6 g): about 1 % of the YAM's nominal payload of 2 kg (see Payload and grip sources below) | |
| Reach | the brush tip reaches the main sheet, the practice sheet and the ink dish with the brush vertical, from 16 mm below the paper to 160 mm above it | |
| Control | joint position targets at 20 Hz (control period 50 ms, as in the simulation); the action is the 6 joint targets, the gripper is not part of it. The driver smooths the targets for the motors (e.g. a jerk-limited filter), so that a sudden change cannot trip a fault | |
| State | the group `tcp_pose` (7 values: the brush tip's pose in the frame of section 1), plus `joint_pos`, `joint_vel`, `joint_effort`; the robot service refuses to start without `tcp_pose` | |
| Kinematics | `fk()` and `ik()` for the link `brush_tip`, with the fitted brush's calibrated TCP; they serve `/kinematics` and the safe-area check; `fk()` also gives the gripper's mounting face (link `gripper`) of the safe area | |
| Brush number | the driver takes the brush number as an argument (e.g. `--driver-args '{"brush": "B03"}'`) and loads that brush's TCP from its calibration | |
| Start pose | the same before every episode | {{ robot.home_pose }} |
| Safety | the maker's joint limits; speed limits (`vmax` in `/spec`) at most 2.75 rad/s for joints 1–3 and 6.25 rad/s for joints 4–6 (half the motors' maxima); safe area (`workspace` in the driver's `info()`) for `brush_tip`: x −300 to 300, y −200 to 200, z ≥ {{ paper.surface_z_mm - 16 }} mm (16 mm below the paper: marks stop widening at a 15 mm press, the handle reaches the paper at about 30 mm), so deeper rows are refused; and for the gripper's mounting face (link `gripper`): z ≥ {{ brush.tip_below_flange_mm - 40 }} mm, which keeps the brush within about 23° of vertical near the paper (the reference solution's stays above 280 mm); motor current limits on; an e-stop within the operator's reach | |

**Payload and grip sources.** The YAM's product page (https://i2rt.com/products/yam-6-dof-arm) states "Nominal
Payload: 2 kg", "Gripper Throw: 95 mm" and "Max. workspace range: 750 mm". i2rt publishes no rated gripping force. Its
SDK documentation (https://doc.i2rt.com/products/yam) says: "The SDK includes automatic gripper force limiting when the
gripper is clogged (stalled against an object). This is enabled by default with `limit_gripper_force=50.0` N." It
describes the linear_4310 gripper as having "Slightly more gripping force than the 3507".

**Grip force setting.** The simulation squeezes the adapter between the two fingers with 12 N (`grip.force_n` in the
RoboPaint image's `rcb_brush.py`), a modelled value, not a measured one. On a YAM driven through I2RT's SDK, set its
gripper force limit to 12 N: `limit_gripper_force=12.0` instead of the 50.0 that `get_yam_robot` passes
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/get_robot.py#L610). The SDK turns this force F into a motor torque of F × 0.096 m / 6.57 rad + 0.3 N m
(https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L807-L818, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L924-L930, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/config/linear_4310.yml#L55-L61):
0.096 m is the jaws' whole stroke (both fingers together) over 6.57 rad of motor travel, so F is the squeeze between
the jaws, the force with which each finger presses on the adapter, the same quantity as the simulation's 12 N.
The SDK applies the limit only once the gripper has stalled on an object, and it computes the torque from this model
(the 0.3 N m is its allowance for friction) without measuring the force. So check it: close the gripper on a force
gauge (a target narrower than the gauge); once steady it must read 8–12 N; if it does not, change
`limit_gripper_force` until it does. On another gripper, set its force so that the same check passes.

The reference solution presses up to 15.03 mm; the 16 mm bound leaves it about 1 mm to spare.

**During the trial** the operator stands outside the robot's reach, next to the e-stop, and does not reach into the
scene except to reset it. Press the e-stop at once if the brush turns or slides in the adapter, the handle touches
the paper or the arm moves towards anything outside the scene; then press "Fail" (the AI's motion caused it) or
"Void" (it did not).

**Brush calibration** (once per brush; write the results under the brush's number)
1. Tool point (TCP): wet the brush with clean water and point it on the dish rim. Lower it slowly until the tip just
   touches the paper (watch `side_cam`, or feel it on a sheet of tissue paper). That height fixes the TCP along the
   brush axis.
2. Width curve: ink the brush, then on spare paper draw seven straight 60 mm lines at 15 mm/s, pressed 2, 4, … 14 mm below the
   paper surface; measure each line's width. The simulated brush gives width = 1.187 × press − 0.3 mm (4 mm → 4.4 mm,
   10 mm → 11.6 mm) and no wider beyond 15 mm (about 17.5 mm). Fit an offset d in width = 1.187 × (press + d) − 0.3;
   if |d| > 0.3 mm, move the TCP along the brush axis by d and draw once more.
3. Ink: after one dip, the brush writes a 480 mm line 10–14 mm wide (the ring needs about 480 mm of tip path at an
   average width of 10 mm). If it cannot, choose a larger brush and report it to the evaluator (the simulated brush
   never runs dry).

**Cameras** (part of the robot; the AI sees only these; fixed; calibrated in the frame of section 1;
{{ cameras.model }})

| Name | Image | Position (mm) | Shows |
|---|---|---|---|
| `canvas_cam` | 1024 × 1024 RGB, ≤ 0.3 mm/px | (0, 0, {{ cameras.canvas_height_mm }}) above the paper, looking straight down; image top = far edge (+y), image left = −x | the main sheet |
| `practice_cam` | 512 × 1024 RGB | (185.6, 0, 450), looking straight down, same orientation | the practice sheet |
| `scene_cam` | 640 × 480 RGB, vertical field of view 1.2 rad | (0, 400, 780), looking at (0, 100, 80) | the whole scene, across the board towards the robot |
| `side_cam` | 640 × 360 RGB, vertical field of view 0.9 rad | (420, 0, 50), looking at the origin | low on the robot's right, grazing the paper: the brush height |

The mounts stay clear of the arm and of the reference solution's tip range (x −252 to 62, y −60 to 99, z 0 to 160).
`/observe` and `/submit` return `canvas_cam` unless the AI names other cameras.

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Robot riser | 1 | 160 × 160 mm, 100 mm high, rigid; the YAM bolted on top, the riser clamped or bolted to the table | aluminium block or plate stack, or a short aluminium-profile frame with a 10 mm top plate |
| Writing board | 1 | 600 × 400 × 20 mm, flat and rigid, matte light grey | MDF painted light grey, or a grey laminated board |
| Main sheets | 1 per episode + spares | 227.18 mm square with the four corner marks the scorer needs; {{ paper.kind }} | print `files/print/corner_marks_A3.pdf` on A3 at 100 % (manual feed; the bar measures 100 mm), cut along the crop marks |
| Practice sheets | 1 per episode + spares | 99.4 × 227.2 mm, plain, the same paper | cut from the same paper |
| Origin sheet | 1 | for calibration only | print `files/print/origin_sheet_A3.pdf` on A3 at 100 %, cut along the crop marks |
| Corner jig | 1 | puts every main sheet back at the same place (±1 mm, ±0.3°) | two fence strips or a printed corner fixed on the board |
| Ink dish | 1 | round, {{ dish.inner_diameter_mm }} mm inside, at most 60 mm outside, flat floor; on a riser so that its floor is {{ dish.floor_mm }} mm and the ink line {{ dish.ink_mm }} mm above the paper; rim at most {{ dish.rim_mm }} mm above the paper (the reference's tip passes the rim no lower than 19 mm above the paper) | a small ceramic dish on a riser, fixed with double-sided tape; draw the ink line inside |
| Inking cup | 1 | a small cup, at least 40 mm across inside, with the same ink at least 20 mm deep | a small ceramic or glass cup |
| Ink | 1 bottle | bottled liquid calligraphy ink (墨汁), undiluted | art shop |
| Brushes | 6 or more, numbered | {{ brush.source }}; free tuft {{ brush.tuft_mm }} mm; used whole, 220 mm from tip to handle end | [Palette Exchange](https://www.palette-exchange.com/artsupplies); soak new brushes in warm water to wash out the size |
| Brush adapters | 1 per brush | 20 × 24 × 30 mm block with an 8.2 mm through-bore along the 30 mm axis; the gripper's fingers close on the two 24 × 30 faces; the brush glued in (two-part epoxy), its handle end 40 mm above the top face, so that its tip is {{ brush.tip_below_flange_mm }} mm below the gripper's mounting face when the block is seated at the fingertips (130 mm below it) | PLA, bore vertical (0.4 mm nozzle, 0.2 mm layers): 3 walls, 4 top and bottom layers, 5 % gyroid infill; weigh it: 5–7 g (the simulation models 6 g). The 12 N clamp acts on the two 24 × 30 faces, which the 3 walls make solid, so the sparse infill carries no clamping load: `files/stl/brush_adapter_yam_bore8.2mm.stl`, drawing `files/print/brush_adapter_sketch.pdf`; other handle diameters: `files/tools/make_adapter.py` |
| Tape | 1 roll | low-tack drafting tape | stationery |
| Drying rack, A3 flatbed scanner | 1 each | the scanner: 600 dpi, colour, auto-enhancement off | lab's own |

Ink is permanent: cover the robot base and nearby equipment, wear gloves, keep cables off the board.

## 4. Success

The judges' material is in this task's folder of the repository,
[`files/judges/`](https://github.com/mll-lab-nu/embodied-first-exam-realworld/tree/main/tasks/robopaint/robopaint-enso-taido-real/files/judges):
the scan scorer, the stroke and path-rule tool, the graders' instance with the 14 ring-section outlines and the reference solution.
**It never goes into the AI container**: the task folder a trial runs (`make_task.py --out`) leaves it out, so the
judges take it from the repository (`pip install -r files/judges/requirements.txt`).

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps), and read
the robot's record of the trial (`proprio.csv`, `events.jsonl`, `spec.json` in the trial folder):

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 front, low | (0, 450, 25), on a stand beyond the board's far edge, horizontal, facing −y | the brush tip against the paper: every touch-down on the main sheet and every lift |
| W2 oblique | (350, 450, 550), looking at the origin | the brush moving around the ring and the mark it leaves |

Every episode is scored the same way, with its own main sheet; the last episode is the trial's verdict (section
"Episodes" below). For episode e:
1. **Strokes and path rules**: `python3 files/judges/path_rules.py --trial <data>/<trial id> --instance files/judges/instance.json --surface-z {{ paper.surface_z_mm }} --episode e`.
   It reads the brush tip's pose in `proprio.csv` and the episodes' starts in `events.jsonl`. A contact = the tip
   over the main sheet and pressed at least 0.5 mm below its surface (a smaller press is within the TCP calibration's
   error); two contacts are one stroke when the tip stays below the paper surface between them and moves less than
   5 mm. It writes `path_rules_e<e>.json`: the strokes counted, with their times, the tip path, the average mark width
   (from the brush model), colouring in and scrubbing.
2. **Check the strokes on W1**: each judge counts the touch-downs on the main sheet in W1 and compares them with
   `path_rules_e<e>.json`. A difference is settled from the recordings: a touch that left a visible mark counts.
3. **Scan**: after the ink has dried (at least 30 minutes), scan the episode's main sheet on an A3 flatbed scanner at
   600 dpi, colour, auto-enhancement off, all four corner marks in the image. File name: the trial id and the episode
   (`T017_e1.png`).
4. **Score**: `python3 files/judges/score_scan.py --scan <trial id>_e<e>.png --instance files/judges/instance.json --strokes 1`
   (1 = the strokes counted in steps 1 and 2). It finds the corner marks, rectifies the sheet onto the target's
   1024 × 1024 raster, evens out the light, measures paper and ink on the sheet itself and scores with the
   simulation's own scorer functions. It writes `result.json` and `overlay.png` (black = both, green = missing, red =
   extra).
5. **Writing**: two judges watch W1 and W2.

| Check | How | Success needs (reference solution) |
|---|---|---|
| Strokes | `path_rules.py`, checked on W1: one contact with the main sheet = 1 stroke; a stroke over 2410 mm of path counts once per started 2410 mm; the practice sheet does not count | exactly 1 (1); lifting in the middle and putting down again makes 2 |
| Overlap (IoU) | scorer | ≥ 0.92 (0.958) |
| Edges (boundary F, 1 mm) | scorer | ≥ 0.75 (0.957) |
| Every section | scorer: the ring in 14 sections, the worst-covered one | ≥ 0.85 (0.917) |
| Stray ink | scorer: ink more than 1 mm from the target, as a share of the target's ink (4626 mm²); drips and drags count | ≤ 0.04, about 185 mm² (0.003) |
| Writing | W1, W2: the ring written along its length in one go, the press setting the width; no filling, zigzag or back-and-forth | judged from the recordings |
| Path rules | `path_rules.py`: the tip path on the main sheet while in contact | colouring in: more than 1450 mm of path with marks under 2.9 mm wide on average; scrubbing: strokes longer than 12 × their bounding-box diagonal hold more than 10 % of the path (reference: 481 mm and 11.6 mm by this tool; the simulation measured 485 mm and 9.6 mm from the ink) |

The target picture, the simulation's reference solution and their overlay (black = both, green = missing, red = extra):

![Target, reference solution in simulation, overlay](files/images/reference_vs_target.png)

The scorer shifts the ink as a whole by at most 5 mm to fit, without rotation. Checked on simulated
print-and-scans of the reference (600 dpi PNG and 300 dpi JPEG, both rotated): every verdict equalled the
simulation's, IoU within 0.001, the worst section within 0.003.

**Episodes**: the AI may reset up to 3 times; each reset starts a new episode on a new main sheet. The trial's
verdict is the last episode's (success within the budget). Write in the trial sheet's `notes`, next to the practice
times when there are any: `first <success|failure>; resets <n>` (the first episode's verdict and the resets used). A
first episode the AI ended with `/reset` is scored like any other.

**Failure**
- more than 1 stroke, or any check above not met;
- colouring in or scrubbing;
- the handle touches the paper, a protective stop, or the ink dish knocked over (press "Fail").
