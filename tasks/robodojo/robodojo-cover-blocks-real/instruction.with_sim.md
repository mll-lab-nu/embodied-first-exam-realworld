# Cover blocks (real robot)

## Task
Two real I2RT YAM arms, each with a linear_4310 parallel two-finger gripper, stand side by side at a table.

1. Cover the three blocks with the three cups, one at a time: left block first, then middle, then right.
2. Remember which colour is under which cup. Once covered, the colours are hidden.
3. Uncover the blocks one at a time, in the order red, green, blue.
4. Return both arms to their start pose.

## Goal
A block is **covered** when a cup sits over it: seen from above, the cup's rim encloses the whole block, and the rim is
less than 3 cm above the table. **Uncovered** means no cup covers it.

The judges look for these six states, in this order:

| State | Condition |
|---|---|
| 1 | left covered; middle, right uncovered |
| 2 | left, middle covered; right uncovered |
| 3 | all three covered |
| 4 | red uncovered; green, blue covered |
| 5 | red, green uncovered; blue covered |
| 6 | all three uncovered, and both arms back |

- **Arms back**: each arm's end-effector within 0.15 m of its start position on each of x, y, z, and within 20° of its
  start orientation. The grippers may be open or closed.
- Each state must be seen on its own, so move one cup at a time.
- **Failure**:
  - any block is ever more than 5 cm from where it started (lower the cups onto the blocks; do not push them);
  - a cup is tilted more than 10° from mouth-down in any state, or is left tipped over;
  - the episode ends before state 6.

The judges decide from the recordings after the episode.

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
The grippers open from 0 to about 95 mm and squeeze with only about 12 N. At the start pose all 12 arm joints are at 0 rad: each arm is folded near its base, its gripper pointing forward about 0.19 m above the table and open.

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Blocks**: three 25 mm cubes, one red, one green, one blue, in a left-to-right row on the near half of
  the table, 20 cm apart. The colour order changes between trials. *Left*, *middle* and *right* mean the places at the start.
- **Cups**: three identical yellow cups, 72 mm across the rim and 72 mm tall, standing mouth
  down, one 10 cm behind each block (towards −y, nearer to the arms). Any cup may cover any block.

The robot is real hardware, run as a service you reach through its client or its MCP tools: one live episode.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task, `robodojo-yam-cover-blocks-i00-realtime-sim`
of Embodied First Exam. It is perturbed and it is a simulation, so it does not match this scene exactly. It is pausable:
time passes only inside `submit` and `hold`, which answer when their rows have run, and `reset` starts a new practice
episode as often as you like. It never shows whether you succeeded and is never graded. Reach it with the same client at
`$PRACTICE_URL`: `Robot(os.environ["PRACTICE_URL"])`; its `/spec` is its own. It closes when the live episode's clock
starts (your first request to `$ROBOT_URL`). Practising counts against your time limit; your practice time and your live
time are recorded apart.

### Client
`/opt/tools/rw_client.py` (protocol `eai-standard/3.0`):
```python
from rw_client import Robot
r = Robot()                                   # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                               # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["cam_head"])                 # the frame of now: obs.last["cam_head"] -> uint8 (480, 640, 3)
obs.meta["proprio"]["now"]                    # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                   # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.04)  # A: (T, 14) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 14), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `left_link6`, `right_link6`) |

- **HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has `frame_step`,
  `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).
- **`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last
  `last_s` seconds (at most 3 s, 5 per second). Nothing moves and no step is used.
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.04 s; at most 10 s per call), streamed at
  25 Hz from the target in force, `linear` (default) or `hold` between rows. It returns when the motion is done. Between
  calls the robot holds its last target while real time passes. A hold chunk lets `seconds` pass with the target held.
  - Values outside the limits are clipped and listed in `meta.clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.
- **`meta`** in every answer: `calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`,
  `proprio` (`layout`, `now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`).
- **Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 the
  episode is over, 503 the scene is not ready yet (the client waits and retries).
- **Images**: at most 600 per call (cameras × frames).

### Actions
`joint_position` (14): `i2rt-yam-bimanual`'s joints in this order; rad; grippers 0 = closed .. 1 = open; controlled at
25 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.62 | 3.05 | 2 |
| 1 | `left_joint2` | 0 | 3.67 | 2 |
| 2 | `left_joint3` | 0 | 3.67 | 2 |
| 3 | `left_joint4` | -1.57 | 1.57 | 3 |
| 4 | `left_joint5` | -1.57 | 1.57 | 3 |
| 5 | `left_joint6` | -2.09 | 2.09 | 3 |
| 6 | `left_gripper` | 0 | 1 | 2 |
| 7 | `right_joint1` | -2.62 | 3.05 | 2 |
| 8 | `right_joint2` | 0 | 3.67 | 2 |
| 9 | `right_joint3` | 0 | 3.67 | 2 |
| 10 | `right_joint4` | -1.57 | 1.57 | 3 |
| 11 | `right_joint5` | -1.57 | 1.57 | 3 |
| 12 | `right_joint6` | -2.09 | 2.09 | 3 |
| 13 | `right_gripper` | 0 | 1 | 2 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 58 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad (gripper: 1 open .. 0 closed, measured) |
| `tcp_pose` | 14–27 | m + quaternion wxyz, link6 in the world frame |
| `gripper_cmd` | 28–29 | normalised |
| `joint_vel` | 30–43 | rad/s |
| `gripper_opening` | 44–45 | m |
| `joint_effort` | 46–57 | N m (actuator force) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `cam_head` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `cam_left_wrist` | 640 × 480 RGB | on `left_link6`; its pose comes with every frame (`extrinsic_cv`) |
| `cam_right_wrist` | 640 × 480 RGB | on `right_link6`; its pose comes with every frame (`extrinsic_cv`) |

**World frame**: x right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table
top; arm bases on the table top at (-0.3, -0.45, 0) and (0.3, -0.45, 0), both facing +y; length in m, angle in rad;
quaternions wxyz.

## Limits
- Time: 3600 s of wall-clock time from the start of your session. Everything counts, including the practice simulator
  and waiting for the service. At the end you are stopped without warning and the episode is graded as it stands. The
  `time_left_s` in the service's replies starts only at your first request to it, so it does not count your practice
  time. A call into a long-running process can block for its whole wait time. Use short waits or one-shot scripts.
- Tokens: no separate limit.
- Network: your model's API, the package registries (PyPI, Debian archives), the robot service and the practice
  simulator only. You may install packages and read anything in your container.
- Resources: 2 CPUs, 8 GiB memory, 10 GiB disk, no GPU; the robot runs on its own computer and does not count. Going
  over a cap can get a process killed (the CPU cap only slows you down).
- Resets: none. You get one episode.
- Steps: at most 800 control steps in all (one step = 0.04 s of motion or holding), then the episode ends.
- Finish: if you never send `/finish`, the episode is graded when the step limit is reached or your session ends.
