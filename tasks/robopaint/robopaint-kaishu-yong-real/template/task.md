# Brush calligraphy: 永 (real robot)

## Task
A real {{ robot.model }} arm holds a Chinese writing brush ({{ robot.gripper }}) above a writing board. You control
it through the robot service (`## Robot API`).
{{ robot.notes }}

Copy the target picture `/app/task/target.png` onto the main sheet with the brush and ink: the character 永 in regular
script, **in at most 5 strokes**.

1. Dip the brush in the ink dish; you may dip again before every stroke.
2. Write each stroke as one continuous contact with the paper, pressing deeper where the stroke is wider, then lift.
3. When the character is done, call `/finish`.

The practice sheet is yours to try the brush on. Ink is permanent: nothing on the main sheet can be removed.

You get one episode.

## Scene
Directions: right = world +x (the robot's right); far = +y, away from the robot; z = 0 at the board top. Lengths in mm.
- **Main sheet** (scored): white paper, 227.2 mm square, centred on the origin, edges parallel to x and y. Its
  surface is at z = {{ paper.surface_z_mm }} mm. A printed square mark sits in each corner (for the scanner); keep
  clear of them.
- **Target picture** `/app/task/target.png`: 1024 × 1024 px covering the whole main sheet (0.2219 mm per px); image
  top = the far edge, image left = the robot's left. Pixel (u, v) has its centre at x = (u + 0.5) × 0.22186 − 113.59,
  y = 113.59 − (v + 0.5) × 0.22186. The character fills a 96 mm square in the middle of the sheet; its strokes are
  3 to 9 mm wide. Its licence: `/app/task/NOTICE-exemplar.md`.
- **Practice sheet** (not scored): 99.4 mm (x) × 227.2 mm (y), 22 mm to the right of the main sheet.
- **Ink dish**: round, {{ dish.inner_diameter_mm }} mm across inside, centred at (−150, 0). The ink surface is
  {{ dish.ink_mm }} mm above the paper; the rim is at most {{ dish.rim_mm }} mm above it. The brush loads ink when
  its tip is inside the dish and below the ink surface.
- **Brush**: free tuft {{ brush.tuft_mm }} mm long, clean at the start (dry, or damp with water). `tcp_pose` in the
  state and the `/kinematics` link `brush_tip` are the tip of the unbent tuft, brush pointing down.
- **Brush model** (the simulation's, which this brush is calibrated to): with the tip pressed p mm below the paper
  surface, the mark is about 1.187 × p − 0.3 mm wide (4 mm → 4.4 mm, 8 mm → 9.2 mm, 10 mm → 11.6 mm), and no wider
  beyond p = 15 mm (about 17.5 mm). A real brush differs a little; the practice sheet is there to check it.
- **Press limit**: the tip may not go more than 16 mm below the paper surface (the handle reaches the paper at about
  30 mm). A row that goes deeper is refused like a row outside the safe area (`stopped`). The arm's flange must also
  stay at least {{ brush.tip_below_flange_mm - 40 }} mm above the board top, so keep the brush near vertical when it is low.
- **Long strokes**: one `/submit` runs at most 10 s of motion. A stroke that takes longer needs several calls in a
  row; between them the robot holds the brush still on the paper, where the ink keeps spreading. Plan the whole
  stroke first and send its calls one right after the other.
- The 8th value of each action row (gripper) is not executed: the gripper stays closed on the brush.

## Success
After the episode the main sheet is dried and scanned, and the scan is compared with the target picture. The ink may
be shifted as a whole by up to 5 mm in x and y to fit best (no rotation). Then all of these must hold:

| Check | Condition |
|---|---|
| Overlap | intersection over union of the ink and the target's ink ≥ 0.80 |
| Edges | ink edges within 1 mm of the target's edges, precision and recall combined (F-score) ≥ 0.75 |
| Every stroke | each of the target's 5 strokes is at least 80 % covered by ink |
| Stray ink | ink more than 1 mm from the target's ink is at most 4 % of the target's ink area (about 50 mm²); drips and drags count |
| Strokes | at most 5 strokes on the main sheet. A stroke = the tip comes down onto the main sheet (at least 0.5 mm below its surface, by the robot's record of `tcp_pose`) and leaves it again; marks on the practice sheet do not count |
| Writing | each stroke written along its length, with the press setting the width; going over a stroke again is allowed |

- **Failure**:
  - more than 5 strokes; one stroke longer than 570 mm of tip path counts as one stroke per started 570 mm;
  - colouring in: more than 990 mm of tip path on the main sheet with marks thinner than 1.15 mm on average;
  - scrubbing: strokes whose tip path is longer than 12 × the diagonal of their own bounding box hold more than 10 %
    of the total path; zigzag or outline-following fills;
  - the handle touches the paper, a protective stop, or the ink dish knocked over.

Stroke order is not judged. The judges decide from the scan, the recordings and the robot's record after the episode.
During the episode there is no success signal.
