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
| Robot base (centre) | (0, −515), base plate at z = −20, facing +y | ±1 mm |
| Writing board, 1200 (x) × 800 (y) × 20 mm | centred on the origin | ±2 mm |
| Main sheet, 227.18 mm square | centred on the origin, edges parallel to x and y; the large corner mark at the far-left corner (−x, +y) | ±1 mm, ±0.3° |
| Practice sheet, 99.4 (x) × 227.2 (y) mm | centre (185.6, 0): 22 mm to the right of the main sheet | ±2 mm |
| Ink dish | centre (−150, 0); floor {{ dish.floor_mm }} mm, ink line {{ dish.ink_mm }} mm, rim ≤ {{ dish.rim_mm }} mm above the paper | ±2 mm, ±0.5 mm in height |
| Ring in the target picture | 165 mm square, x and y from −82.5 to +82.5 (at least 18 mm from the corner marks) | (in the picture) |
| Brush tip at the start pose | about (0, 100, 73) | from the arm's forward kinematics |

The main sheet's surface is at z = {{ paper.surface_z_mm }} mm (board + paper; measure it at 5 points on a mounted
sheet, ±0.1 mm). 0.5 mm of height error changes the mark width by about 0.6 mm.

**Initial condition**: one. The same target picture, scene and start pose in every trial; the brush is a calibrated,
clean one (dry, or rinsed and blotted damp).

**Lighting and background**: diffuse LED, 500–900 lux on the board, 5000–6500 K, no glare on the paper in
`canvas_cam`. No people or screens in view, no other dark marks on the board.

**Setting the scene before every trial** (about 5 minutes; not counted in the AI's time)
1. Check that the robot is at its start pose and stopped.
2. Lift the previous main sheet by its tape onto the drying rack; write the trial id on its back at the far-left
   corner. Replace the practice sheet when it is full. Wipe any ink off the board.
3. Tape a new printed main sheet into the corner jig, the large corner mark at the far-left corner seen from the
   robot. Tape only the outer 3 mm of the edges, never over a corner mark; the sheet lies flat, without bubbles.
4. Top up the ink to the ink line.
5. Fit a calibrated, clean brush: open the gripper with the arm's own tools, seat the adapter at its mark, close the
   gripper. Start the robot service with this brush's number (section 2) and write it on the trial sheet. Rinse the
   used brush in clean water, blot it and hang it tip down.
6. Check: nothing else on the board, the ink dish fixed, the cameras see the sheets. Take the start photo, press
   "Reset done".

## 2. Robot

Any single 7-joint arm that meets the requirements below. Reference: a Franka Emika Panda (FER) with its stock
Franka Hand, as in the simulation (where a rigid stick holds the brush).

| | Requirement | This site |
|---|---|---|
| Arm | one arm with 7 joints; base fixed as in section 1 | {{ robot.model }} |
| Brush holder | the brush held vertical, pointing down, coaxial within 0.5°; the brush tip {{ brush.tip_below_flange_mm }} mm below the flange; it must not turn or slide when pressed (a Franka Hand closes on the adapter at 40–70 N) | {{ robot.gripper }} |
| Reach | the brush tip reaches the main sheet, the practice sheet and the ink dish with the brush vertical, from 16 mm below the paper to 160 mm above it | |
| Control | rows of 8 values: 7 joint targets + the gripper, which the driver does not execute (the gripper stays closed); control period 50 ms (20 Hz). The driver passes the targets to the controller smoothly (on a Franka, interpolated at 1 kHz) within the arm's velocity, acceleration and jerk limits | |
| State | the group `tcp_pose` (7 values: the brush tip's pose in the frame of section 1), plus `joint_pos`, `joint_vel`, `joint_effort`; the robot service refuses to start without `tcp_pose` | |
| Kinematics | `fk()` and `ik()` for the link `brush_tip`, with the fitted brush's calibrated TCP; they serve `/kinematics` and the safe-area check; `fk()` also gives the flange link of the safe area | |
| Brush number | the driver takes the brush number as an argument (e.g. `--driver-args '{"brush": "B03"}'`) and loads that brush's TCP from its calibration | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's ranges; safe area (`workspace` in the driver's `info()`) for `brush_tip`: x −600 to 600, y −400 to 400, z ≥ {{ paper.surface_z_mm - 16 }} mm (16 mm below the paper: marks stop widening at a 15 mm press, the handle reaches the paper at about 30 mm), so deeper rows are refused; and for the flange (`panda_link8` on a Franka): z ≥ {{ brush.tip_below_flange_mm - 40 }} mm, which keeps the brush within about 30° of vertical near the paper and the adapter more than 20 mm above it (the reference solution's flange stays above 160 mm); collision thresholds at the maker's defaults; an e-stop within the operator's reach | |

The reference solution presses up to 15.02 mm; the 16 mm bound leaves it about 1 mm to spare.

**Brush calibration** (once per brush; write the results under the brush's number)
1. Tool point (TCP): wet the brush with clean water and point it on the dish rim. Lower it slowly until the tip just
   touches the paper (watch `side_cam`, or feel it on a sheet of tissue paper). That height fixes the TCP along the
   brush axis.
2. Width curve: dip, then on spare paper draw seven straight 60 mm lines at 15 mm/s, pressed 2, 4, … 14 mm below the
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

The mounts stay clear of the arm and of the reference solution's tip range (x −253 to 62, y −60 to 99, z 0 to 160).
`/observe` and `/submit` return `canvas_cam` unless the AI names other cameras.

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Writing board | 1 | 1200 × 800 × 20 mm, flat and rigid, matte light grey | MDF painted light grey, or a grey laminated board |
| Main sheets | 1 per trial + spares | 227.18 mm square with the four corner marks the scorer needs; {{ paper.kind }} | print `files/print/corner_marks_A3.pdf` on A3 at 100 % (manual feed; the bar measures 100 mm), cut along the crop marks |
| Practice sheets | 1 + spares | 99.4 × 227.2 mm, plain, the same paper | cut from the same paper |
| Origin sheet | 1 | for calibration only | print `files/print/origin_sheet_A3.pdf` on A3 at 100 %, cut along the crop marks |
| Corner jig | 1 | puts every main sheet back at the same place (±1 mm, ±0.3°) | two fence strips or a printed corner fixed on the board |
| Ink dish | 1 | round, {{ dish.inner_diameter_mm }} mm inside, at most 60 mm outside, flat floor; on a riser so that its floor is {{ dish.floor_mm }} mm and the ink line {{ dish.ink_mm }} mm above the paper; rim at most {{ dish.rim_mm }} mm above the paper (the reference's tip passes the rim no lower than 17 mm above the paper) | a small ceramic dish on a riser, fixed with double-sided tape; draw the ink line inside |
| Ink | 1 bottle | bottled liquid calligraphy ink (墨汁), undiluted | art shop |
| Brushes | 6 or more, numbered | {{ brush.source }}; free tuft {{ brush.tuft_mm }} mm; handle 8 mm across where it enters the adapter, cut so that the brush measures {{ brush.tip_below_flange_mm - 83.4 }} mm from tip to cut end | art shop; soak new brushes in warm water to wash out the size |
| Brush adapters | 1 per brush | 30 × 20 × 40 mm block with an 8.2 mm through-bore; the brush glued in (two-part epoxy), its cut end flush with the top face; the Hand's fingers close on the 20 × 40 faces | PLA, 100 % infill: `files/stl/brush_adapter_franka_hand_bore8.2mm.stl`, drawing `files/print/brush_adapter_sketch.pdf`; other handle diameters: `files/tools/make_adapter.py` |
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
the robot's record of the trial (`proprio.csv`, `spec.json` in the trial folder):

| Camera | Position (mm) | Shows |
|---|---|---|
| W1 front, low | (0, 450, 25), on a stand beyond the board's far edge, horizontal, facing −y | the brush tip against the paper: every touch-down on the main sheet and every lift |
| W2 oblique | (350, 450, 550), looking at the origin | the brush moving around the ring and the mark it leaves |

1. **Strokes and path rules**: `python3 files/judges/path_rules.py --trial <data>/<trial id> --instance files/judges/instance.json --surface-z {{ paper.surface_z_mm }}`.
   It reads the brush tip's pose in `proprio.csv`. A contact = the tip over the main sheet and pressed at least
   0.5 mm below its surface (a smaller press is within the TCP calibration's error); two contacts are one stroke when
   the tip stays below the paper surface between them and moves less than 5 mm. It writes `path_rules.json`: the
   strokes counted, with their times, the tip path, the average mark width (from the brush model), colouring in and
   scrubbing.
2. **Check the strokes on W1**: each judge counts the touch-downs on the main sheet in W1 and compares them with
   `path_rules.json`. A difference is settled from the recordings: a touch that left a visible mark counts.
3. **Scan**: after the ink has dried (at least 30 minutes), scan the main sheet on an A3 flatbed scanner at 600 dpi,
   colour, auto-enhancement off, all four corner marks in the image. File name: the trial id.
4. **Score**: `python3 files/judges/score_scan.py --scan <trial id>.png --instance files/judges/instance.json --strokes N`
   (N = the strokes counted in steps 1 and 2). It finds the corner marks, rectifies the sheet onto the target's
   1024 × 1024 raster, evens out the light, measures paper and ink on the sheet itself and scores with the
   simulation's own scorer functions. It writes `result.json` and `overlay.png` (black = both, green = missing, red =
   extra).
5. **Writing**: two judges watch W1 and W2.

| Check | How | Success needs (reference solution) |
|---|---|---|
| Strokes | `path_rules.py`, checked on W1: one contact with the main sheet = 1 stroke; a stroke over 2410 mm of path counts once per started 2410 mm; the practice sheet does not count | exactly 1 (1); lifting in the middle and putting down again makes 2 |
| Overlap (IoU) | scorer | ≥ 0.92 (0.959) |
| Edges (boundary F, 1 mm) | scorer | ≥ 0.75 (0.960) |
| Every section | scorer: the ring in 14 sections, the worst-covered one | ≥ 0.85 (0.904) |
| Stray ink | scorer: ink more than 1 mm from the target, as a share of the target's ink (4626 mm²); drips and drags count | ≤ 0.04, about 185 mm² (0.003) |
| Writing | W1, W2: the ring written along its length in one go, the press setting the width; no filling, zigzag or back-and-forth | judged from the recordings |
| Path rules | `path_rules.py`: the tip path on the main sheet while in contact | colouring in: more than 1450 mm of path with marks under 2.9 mm wide on average; scrubbing: strokes longer than 12 × their bounding-box diagonal hold more than 10 % of the path (reference: 478 mm and 11.6 mm by this tool; the simulation measured 482 mm and 9.7 mm from the ink) |

The target picture, the simulation's reference solution and their overlay (black = both, green = missing, red = extra):

![Target, reference solution in simulation, overlay](files/images/reference_vs_target.png)

The scorer shifts the ink as a whole by at most 5 mm to fit, without rotation. Checked on simulated print-and-scan
images of the reference (600 and 300 dpi, rotated, JPEG, a tilted photo with uneven light): every verdict equalled
the simulation's, IoU within 0.001, worst section within 0.004.

**Failure**
- more than 1 stroke, or any check above not met;
- colouring in or scrubbing;
- the handle touches the paper, a protective stop, or the ink dish knocked over (press "Fail").
