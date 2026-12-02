# Brush calligraphy: 永 (real robot)

## Task
A real Franka Emika Panda (FER) arm holds a Chinese writing brush (stock Franka Hand, closed on a printed brush adapter) above a writing board.
Copy the target picture `/app/task/target.png` onto the main sheet with the brush and ink: the character 永 in regular
script, **in at most 5 strokes**.

1. Dip the brush in the ink dish; you may dip again before every stroke.
2. Write each stroke as one continuous contact with the paper, pressing deeper where the stroke is wider, then lift.
3. When the character is done, call `/finish`.

The practice sheet is yours to try the brush on. Ink is permanent: nothing on the main sheet can be removed.

## Goal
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

Stroke order is not judged.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- One episode, no reset: what you knock over or drop stays where it is.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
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
  30 mm). A row that goes deeper is refused like a row outside the safe area (`meta.stopped`). The arm's flange must also
  stay at least 140 mm above the board top, so keep the brush near vertical when it is low.
- **Long strokes**: one `/submit` runs at most 10 s of motion. A stroke that takes longer needs several calls in a
  row; between them the robot holds the brush still on the paper, where the ink keeps spreading. Plan the whole
  stroke first and send its calls one right after the other.
- The 8th value of each action row (gripper) is not executed: the gripper stays closed on the brush.

The robot is real hardware, run as a service you reach through its client or its MCP tools: one live episode.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Client
`/opt/tools/rw_client.py` (protocol `eai-standard/3.0`):
```python
from rw_client import Robot
r = Robot()                                   # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                               # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["canvas_cam"])               # the frame of now: obs.last["canvas_cam"] -> uint8 (1024, 1024, 3)
obs.meta["proprio"]["now"]                    # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                   # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.05)  # A: (T, 8) joint targets; returns when the motion is done
res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames
res = r.hold(2.0)                             # 2 s pass with the robot holding its last target
r.finish()                                    # done: the state now is judged
r.fk(q); r.ik({link: pose}, seed=q)           # pose: x, y, z, qw, qx, qy, qz
```

### MCP tools
- The same service is also an MCP server, `efe-robot` (in your tool list), with one tool per endpoint: `spec`,
  `observe`, `submit`, `finish`, `kinematics`. A tool takes its endpoint's request fields (any other field in `fields`)
  and returns the service's reply `meta` unchanged; images and arrays are written as files under `/app/obs/` (`.png`,
  `.npy`) and the result lists them. Long action chunks can be passed as a file (`actions_file`).
- `observe` returns at once: the frame of now, or the frames of the last `last_s` seconds; nothing moves. `submit`
  answers when its rows have run; a `submit` with `interpolate` "hold", `seconds` and no rows lets time pass with the
  robot holding still.
- A call still running after 45 s returns `pending` with an `operation` id; `observe(operation=id)` collects its reply.
- The client and the tools drive the same robot in the same episode; use either, or both.

### Endpoints
| Endpoint | Request | Response |
|---|---|---|
| `GET /spec` | — | this robot's description as JSON |
| `GET /status` | — | the episode's counters, no images |
| `POST /observe` | `cameras`, `last_s`, `video_fps` | `meta`, `frames` |
| `POST /submit` | `type`, `actions` (T × 8), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `brush_tip`) |

- **HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has `frame_step`,
  `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).
- **`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last
  `last_s` seconds (at most 3 s, 5 per second). Nothing moves and no step is used.
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.05 s; at most 10 s per call), streamed at
  20 Hz from the target in force, `linear` (default) or `hold` between rows. It returns when the motion is done. Between
  calls the robot holds its last target while real time passes. A hold chunk lets `seconds` pass with the target held.
  - Values outside the limits are clipped and listed in `meta.clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.
- **`meta`** in every answer: `calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`,
  `proprio` (`layout`, `now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`).
- **Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 the
  episode is over, 503 the scene is not ready yet (the client waits and retries).
- **Images**: at most 600 per call (cameras × frames).

### Actions
`joint_position` (8): `franka-fer-brush`'s joints in this order; rad; gripper 0 = closed .. 1 = open, not executed: the
gripper stays closed on the brush adapter; controlled at 20 Hz.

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

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 29 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–7 | rad (gripper: measured, 0 closed .. 1 open) |
| `tcp_pose` | 8–14 | m + quaternion wxyz, the brush tip in the world frame |
| `joint_vel` | 15–21 | rad/s |
| `joint_effort` | 22–28 | N m (measured joint torque) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `canvas_cam` | 1024 × 1024 RGB | fixed; its `extrinsic_cv` is in /spec |
| `practice_cam` | 512 × 1024 RGB | fixed; its `extrinsic_cv` is in /spec |
| `scene_cam` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `side_cam` | 640 × 360 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: x to the robot's right, y forward (away from the robot), z up; origin at the centre of the main sheet's
place on the writing board, z = 0 at the board top; robot base at (0, -0.515, -0.02), facing +y; length in m, angle in
rad; quaternions wxyz.

## Limits
- Time: 3600 s of wall-clock time from the start of your session. Everything counts, including waiting for the service.
  At the end you are stopped without warning and the episode is graded as it stands. The `time_left_s` in the service's
  replies starts only at your first request, so it can show a little more time than you have. A call into a long-running
  process can block for its whole wait time. Use short waits or one-shot scripts.
- Tokens: no separate limit.
- Network: your model's API, the package registries (PyPI, Debian archives) and the robot service only. You may install
  packages and read anything in your container.
- Resources: 2 CPUs, 8 GiB memory, 10 GiB disk, no GPU; the robot runs on its own computer and does not count. Going
  over a cap can get a process killed (the CPU cap only slows you down).
- Resets: none. You get one episode.
- Steps: at most 72000 control steps in all (one step = 0.05 s of motion or holding), then the episode ends.
- Finish: if you never send `/finish`, the episode is graded when the step limit is reached or your session ends.
