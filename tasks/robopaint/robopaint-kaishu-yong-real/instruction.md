# Brush calligraphy: 永 (real robot)

## Task
A real Franka Emika Panda (FER) arm holds a Chinese writing brush (stock Franka Hand, closed on a printed brush adapter) above a writing board. You control
it through the robot service (`## Robot API`).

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
  surface is at z = 0.3 mm. A printed square mark sits in each corner (for the scanner); keep
  clear of them.
- **Target picture** `/app/task/target.png`: 1024 × 1024 px covering the whole main sheet (0.2219 mm per px); image
  top = the far edge, image left = the robot's left. Pixel (u, v) has its centre at x = (u + 0.5) × 0.22186 − 113.59,
  y = 113.59 − (v + 0.5) × 0.22186. The character fills a 96 mm square in the middle of the sheet; its strokes are
  3 to 9 mm wide. Its licence: `/app/task/NOTICE-exemplar.md`.
- **Practice sheet** (not scored): 99.4 mm (x) × 227.2 mm (y), 22 mm to the right of the main sheet.
- **Ink dish**: round, 40 mm across inside, centred at (−150, 0). The ink surface is
  8 mm above the paper; the rim is at most 12 mm above it. The brush loads ink when
  its tip is inside the dish and below the ink surface.
- **Brush**: free tuft 30 mm long, clean at the start (dry, or damp with water). `tcp_pose` in the
  state and the `/kinematics` link `brush_tip` are the tip of the unbent tuft, brush pointing down.
- **Brush model** (the simulation's, which this brush is calibrated to): with the tip pressed p mm below the paper
  surface, the mark is about 1.187 × p − 0.3 mm wide (4 mm → 4.4 mm, 8 mm → 9.2 mm, 10 mm → 11.6 mm), and no wider
  beyond p = 15 mm (about 17.5 mm). A real brush differs a little; the practice sheet is there to check it.
- **Press limit**: the tip may not go more than 16 mm below the paper surface (the handle reaches the paper at about
  30 mm). A row that goes deeper is refused like a row outside the safe area (`stopped`). The arm's flange must also
  stay at least 140 mm above the board top, so keep the brush near vertical when it is low.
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

## Rules
- **Episode end**: you call `/finish`, 72000 steps are used, the time limit is reached, or your motion triggers a
  protective stop. The scene at that moment is judged.
- **Steps**: one step is one control period (0.05 s) of motion or watching. A single look (`seconds = 0`) is free.
- **Real time**: the robot holds its last target between your calls; the clock keeps running while you think.
- **What you get**: the cameras and the robot's own state. No object poses, no success signal.
- **Reset**: none; a dropped or knocked-over object stays where it is.
- **Safety**: targets are clipped to the joint limits; a row faster than a joint's speed limit or outside the safe area is
  refused. A collision that triggers the protective stop ends the episode as a failure.
- **Output**: save your final program as `/app/output/gen.py`. Nothing else is handed in.

## Robot API
The robot service is at `$ROBOT_URL`: HTTP, JSON in and out, images as base64 JPEG.

| Endpoint | Request | Response |
|---|---|---|
| `GET /spec` | — | this robot's description (`## This robot`) as JSON |
| `POST /observe` | `cameras`, `seconds`, `fps` | `frames` [{`t`, `step`, `state`, `images`, `camera_poses`}], `state` |
| `POST /submit` | `actions` (T × 8), `dt`, `cameras`, `fps` | `executed_rows`, `clipped`, `stopped`, `frames`, `state` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"fk": q}` or `{"ik": {"link", "pose", "seed"}}` | link poses, or `ok`, `q` (links: `brush_tip`) |

- **`/observe`**: `seconds = 0` returns one frame now; `seconds > 0` holds the robot and records (20 steps per second).
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.05 s; at most 10 s per call).
  The service interpolates from the current target at 20 Hz and returns when the motion is done.
  - Values outside the limits are clipped and listed in `clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `stopped` says why.
- **Every successful response** except `/spec` has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`.
- **Errors**: 400 malformed request (nothing ran; see `error`), 409 episode over, 503 scene not ready yet (retry).
- **Images**: at most 600 per call (cameras × frames).

Python client `/opt/tools/rw_client.py`:

```python
from rw_client import Robot
r = Robot()                                 # connects to $ROBOT_URL
spec = r.spec()
obs = r.observe(["canvas_cam"], seconds=0)  # obs["frames"][-1]["images"]["canvas_cam"]: (H, W, 3) uint8
res = r.submit(A, dt=0.05)                  # A: (T, 8) joint targets
r.finish()                                  # done: the scene now is judged
r.fk(q); r.ik(link, pose, seed)             # pose: x, y, z, qw, qx, qy, qz
```

## This robot
`franka-fer-brush`, controlled at 20 Hz.

**Joints** (the action vector, in this order; rad; gripper 0 = closed .. 1 = open, not executed: the gripper stays closed on the brush adapter):

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `panda_joint1` | -2.9 | 2.9 | 2.17 |
| 1 | `panda_joint2` | -1.76 | 1.76 | 2.17 |
| 2 | `panda_joint3` | -2.9 | 2.9 | 2.17 |
| 3 | `panda_joint4` | -3.07 | -0.0698 | 2.17 |
| 4 | `panda_joint5` | -2.9 | 2.9 | 2.61 |
| 5 | `panda_joint6` | -0.0175 | 3.75 | 2.61 |
| 6 | `panda_joint7` | -2.9 | 2.9 | 2.61 |
| 7 | `gripper` | 0 | 1 | 1 |

**State** (`state`, 29 values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–7 | rad (gripper: measured, 0 closed .. 1 open) |
| `tcp_pose` | 8–14 | m + quaternion wxyz, the brush tip in the world frame |
| `joint_vel` | 15–21 | rad/s |
| `joint_effort` | 22–28 | N m (measured joint torque) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `canvas_cam` | 1024 × 1024 RGB | fixed; pose `world_to_camera` in /spec |
| `practice_cam` | 512 × 1024 RGB | fixed; pose `world_to_camera` in /spec |
| `scene_cam` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |
| `side_cam` | 640 × 360 RGB | fixed; pose `world_to_camera` in /spec |

**World frame**: x to the robot's right, y forward (away from the robot), z up; origin at the centre of the main sheet's place on the writing board, z = 0 at the board top; robot base at (0, -0.515, -0.02), facing +y; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: 2 CPUs, 8 GiB of memory, no GPU.

## Time limit
You have 3600 seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
