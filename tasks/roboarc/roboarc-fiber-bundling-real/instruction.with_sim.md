# Fiber bundling (real robot)

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A thick black cable comes out of a fixed box, hangs in a loop and lies in a cradle. Two fine red fibers stick out of
its front end, which points at a fixed copper ring standing on a post.
1. Feed both fibers, tip first, and then the front end of the cable through the ring.
2. Touch only the thick black cable with the grippers, never a fiber.
3. Leave the cable's rear end anchored in its box.

## Goal
The judges check the last episode, from its start to its end. During the episode:

| # | Condition |
|---|---|
| 1 | no part of a gripper (fingers, gripper body, wrist camera) ever touches a fiber, however lightly; the arms' other links may |
| 2 | each fiber goes through the ring's opening tip first, never around the outside of the ring |

At the end:

| # | Condition |
|---|---|
| 3 | both fibers lie entirely beyond the ring, on its far side, each through the opening, none folded back or kinked |
| 4 | the cable's front end is through the ring too: the white band around the cable, 12 mm behind its front face, has come out past the ring's far side |
| 5 | the cable's rear end is still anchored: it has not been pulled out of the box's gland, and the box, the cradle and the ring have not moved |
| 6 | nothing moves for at least 3 s after the end; a gripper may still hold the cable |

- You need not let go of the cable at the end.
- **Failure**:
  - a gripper touches a fiber during the last episode;
  - a fiber passes around the outside of the ring;
  - the cable or a fiber is damaged, or the ring, its post, the cradle or the box is knocked off its place;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the cable and lift both grippers clear of the cable, the ring and the cradle.
- Up to 2 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force. Nominal payload 2 kg per arm.

Directions: left/right = world −x/+x; front = +y, away from the arms. Heights are above the table top.
- **The line**: the cradle, the cable's front end and the ring lie on one horizontal line 240 mm above
  the table, which runs to the left and a little forward (15° forward of straight left), on the left half of the table.
- **Cable**: a smooth, flexible black tube, 24 mm thick, about 1050 mm long
  from the box to its front end, about 330 g. Its front end is a flat face with a white band around the
  cable 12 mm behind it. Its rear end is anchored inside a fixed dark green box on the right of the table, in front of
  the right arm (210 × 180 mm, 256 mm tall, a handle on top). The cable leaves the box through a round gland on the
  box's left side, 240 mm above the table, then hangs in a loop out in front (the bottom of the loop about
  135 mm above the table) and comes back from the right into the cradle.
- **Cradle**: a fixed U-shaped channel on a post, in front of the arms, left of the middle of the table: 130 mm long,
  32 mm wide inside, its floor 228 mm above the table, along the line. The cable lies loose in it and can slide along
  it; the cable's front face sticks out about 155 mm beyond the cradle's left end.
- **Fibers**: two red nylon fibers, 2.4 mm thick, stick 80 mm out of the
  cable's front face, 16 mm apart, side by side in a horizontal plane. They are springy and bend easily. Each runs
  straight ahead for about 40 mm and then curves outward: the tips are about 62 mm apart, each about 31 mm to the side
  of the line, about 37 mm short of the ring.
- **Ring**: a fixed copper ring, 27 mm across its opening, its rim 8 mm thick,
  upright on a post on the line, its centre 240 mm above the table, facing along the line. The cable's
  front face is 110 mm from the ring. The opening is only 3 mm wider
  than the cable.
- Nothing else is on the table.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task, `roboarc-fiber-bundling-01-i01-realtime-sim`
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
r = Robot()                                        # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                                    # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["cam_top"])                       # the frame of now: obs.last["cam_top"] -> uint8 (480, 640, 3)
obs.meta["proprio"]["now"]                         # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                        # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.0333333)  # A: (T, 14) joint targets; returns when the motion is done
res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames
res = r.hold(2.0)                                  # 2 s pass with the robot holding its last target
r.finish()                                         # done: the state now is judged
r.fk(q); r.ik({link: pose}, seed=q)                # pose: x, y, z, qw, qx, qy, qz
r.reset()                                          # a new episode from the start state
```

### MCP tools
- The same service is also an MCP server, `efe-robot` (in your tool list), with one tool per endpoint: `spec`,
  `observe`, `submit`, `finish`, `kinematics`, `reset`. A tool takes its endpoint's request fields (any other field in
  `fields`) and returns the service's reply `meta` unchanged; images and arrays are written as files under `/app/obs/`
  (`.png`, `.npy`) and the result lists them. Long action chunks can be passed as a file (`actions_file`).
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
| `POST /reset` | `cameras` | the robot goes home, a person rebuilds the scene; the new start frame |

- **HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has `frame_step`,
  `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).
- **`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last
  `last_s` seconds (at most 3 s, 5 per second). Nothing moves and no step is used.
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.0333333 s; at most 10 s per call),
  streamed at 30 Hz from the target in force, `linear` (default) or `hold` between rows. It returns when the motion is
  done. Between calls the robot holds its last target while real time passes. A hold chunk lets `seconds` pass with the
  target held.
  - Values outside the limits are clipped and listed in `meta.clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.
- **`meta`** in every answer: `calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`,
  `proprio` (`layout`, `now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`), `episode`,
  `resets_left`.
- **Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 the
  episode is over, 503 the scene is not ready yet (the client waits and retries).
- **Images**: at most 600 per call (cameras × frames).

### Actions
`joint_position` (14): `i2rt-yam-bimanual`'s joints in this order; rad; grippers 0 = closed .. 1 = open; controlled at
30 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.62 | 3.05 | 2 |
| 1 | `left_joint2` | 0 | 3.67 | 2 |
| 2 | `left_joint3` | 0 | 3.14 | 2 |
| 3 | `left_joint4` | -1.57 | 1.57 | 3 |
| 4 | `left_joint5` | -1.57 | 1.57 | 3 |
| 5 | `left_joint6` | -2.09 | 2.09 | 3 |
| 6 | `left_gripper` | 0 | 1 | 2 |
| 7 | `right_joint1` | -2.62 | 3.05 | 2 |
| 8 | `right_joint2` | 0 | 3.67 | 2 |
| 9 | `right_joint3` | 0 | 3.14 | 2 |
| 10 | `right_joint4` | -1.57 | 1.57 | 3 |
| 11 | `right_joint5` | -1.57 | 1.57 | 3 |
| 12 | `right_joint6` | -2.09 | 2.09 | 3 |
| 13 | `right_gripper` | 0 | 1 | 2 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 28 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad (gripper: 1 open .. 0 closed, measured) |
| `tcp_pose` | 14–27 | m + quaternion wxyz, link6 in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `cam_top` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `cam_left_wrist` | 640 × 480 RGB | on `left_link6`; its pose comes with every frame (`extrinsic_cv`) |
| `cam_right_wrist` | 640 × 480 RGB | on `right_link6`; its pose comes with every frame (`extrinsic_cv`) |

**World frame**: x right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table
top; length in m, angle in rad; quaternions wxyz.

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
- Resets: up to 2 (`POST /reset`, client `r.reset()`). Only the last episode is judged.
- Steps: at most 16200 control steps in all, resets included (one step = 0.0333 s of motion or holding), then the whole
  trial ends, with no reset after it.
- Finish: if you never send `/finish`, the last episode is graded when the step limit or the time limit is reached or
  your session ends; that ends the whole trial, and no reset is possible after it.
