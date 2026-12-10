# Moving bank relay (real robot)

## Task
Two real I2RT YAM arms face each other across a table, each holding a flat paddle. Between them stands a wall
of posts with two gaps, a side rail and a backstop; on the left arm's side a motor slides a yellow bank board back and
forth. A puck lies in front of the right paddle. Working together, in this order:
1. Strike the puck with the right paddle briskly back towards the left arm, so that it goes through the gap in front
   of it, bounces off the moving bank board and then hits the left paddle.
2. Strike it back again with the right paddle (after the left paddle has returned it) so that it comes through the
   other gap, next to the side rail, and hits the left paddle, now held at a clearly different place and angle.
3. Send it with the left paddle back out through that gap and across the goal line in front of the middle of the
   backstop.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each paddle's centre as in Robot Interface.
- **Brisk strike**: the right paddle sends the puck towards −x (the left arm) at 200 mm/s or more as it leaves the
  paddle, while the puck is still right of the post wall (x > 180).
- **Hits the left paddle**: the puck reaches the left paddle at 80 mm/s or more.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the right paddle strikes the puck briskly |
| 2 | the puck passes through the first gap (between the posts at y = −85 and y = 65) towards −x, then, touching nothing else, hits the bank board while the board moves (not within 10 mm of either end of its stroke), then hits the left paddle |
| 3 | the right paddle strikes the puck briskly again |
| 4 | the puck passes through the second gap, next to the side rail (between the posts at y = 85 and y = 235), towards −x and hits the left paddle; the left paddle's centre is then at least 35 mm from where it was at state 2 and turned by at least 14° (0.24 rad) |
| 5 | the left paddle hits the puck, which passes through the second gap towards +x and crosses the goal line (x = 420, y 105 to 215) towards +x; the right paddle does not touch it after it has passed the gap |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the puck leaves the table or flips over;
  - the paddles or arms touch each other; a paddle touches anything but the puck (a post, the rail, the backstop, the
    bank board, the table); any other robot part touches anything, the bank board's drive included;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a sliding puck and the bank board keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, lift both paddles 50 mm or more above the posts' tops near their start positions.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each hand (YAM linear gripper, closed on the paddle's grip block) holds a paddle by its grip block. The grippers stay closed on the paddles for the whole
trial and are not part of your action.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (−450, 0, 0),
  facing +x; the right arm (the last 6) at (680, 0, 0), facing −x. At the start both grippers point straight down; the
  TCPs (between the fingertips, on the paddles' grip blocks) are at (−220, 170, 85) and (370, −10, 80).
- **Paddles**: grey, flat, each 100 mm long, 50 mm tall and 12 mm thick, about 110 g with its adapter
  (a bar from the grip block, 35 mm above the paddle's centre, then a post and a short bridge down to the paddle's back
  face). The paddle frame is its centre: x normal to its faces (away from the hand), y along its length, z up. It is
  fixed to the hand: paddle position = TCP position + R · (0.12, 0, 0.04) m, paddle orientation = TCP quaternion ·
  (0, 1, 0, 0), where R is the rotation of the TCP quaternion. At the start the left paddle's centre is at
  (−100, 170, 45), its faces normal to x (length along y); the right paddle's at (250, −10, 40), turned 180° (its hand
  towards +x), square across the puck's way to the first gap. Their lower edges are then 20 mm and 15 mm above the
  table.
- **Puck**: red, a square block 44 × 44 mm and 24 mm tall, about 55 g, riding on three small steel
  balls underneath, so that it slides almost freely on the table: sent off at 0.5 m/s, it slides about
  0.8 m before it stops. At the start it lies at rest with its centre at (210, −5), its sides along the
  axes, 12 mm in front of the right paddle's face.
- **Post wall**: grey posts along x = 160, each 24 mm (x) × 50 mm (y) and 60 mm tall, centred at y = −85, 65, 85 and
  235 (the middle two touch). The first gap runs from y = −60 to 40, the second gap, next to the side rail, from
  y = 110 to 210.
- **Side rail**: a grey wall 16 mm thick and 70 mm tall along y = 290, from x = −90 to x = 390.
- **Backstop**: a grey block 20 mm (x) × 140 mm (y) and 70 mm tall, centred at (480, 160). The goal line runs in front
  of it at x = 420, from y = 105 to y = 215 (a line drawn on the table).
- **Bank board**: yellow, 80 mm long, 12 mm thick and 32 mm tall (its bottom 3 mm above the table), its faces normal to
  (0.71, 0.71), i.e. facing the first gap and the left paddle at 45°. A motor slides it along its own length, on the
  line through (−40, −32) along (−0.71, 0.71): its centre moves up to 90 mm either way from (−40, −32), i.e. between
  (24, −96) and (−104, 32), about once every 9.4 s, at most 60 mm/s at the middle and slowing to a stop at each end
  (offset = 90 mm · sin(2π t / 9.42 s)). Where it is in that cycle when you start is not fixed: watch it. It is pushed
  by a rod that runs on from its +x end along the same line (at most to (240, −310)), from a belt drive that lies
  on the table beside the rod, on its −y side, from (24, −152) to (264, −392); the rod and the drive are at most 40 mm
  tall.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −350 to 120, y −150 to
  280, or the right TCP outside x 200 to 620, y −150 to 280, or either TCP outside z 70 to 400; that row and the rest
  of the call are dropped (`meta.stopped` says why). With a level paddle the TCP is 40 mm above its centre, so z ≥ 70
  keeps a level paddle's lower edge at least 5 mm above the table.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d06-moving-bank-relay-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so it
does not match this scene exactly. It is pausable: time passes only inside `submit` and `hold`, which answer when their
rows have run, and `reset` starts a new practice episode as often as you like. It never shows whether you succeeded and
is never graded. Reach it with the same client at `$PRACTICE_URL`: `Robot(os.environ["PRACTICE_URL"])`; its `/spec` is
its own. It closes when the live episode's clock starts (your first request to `$ROBOT_URL`). Practising counts against
your time limit; your practice time and your live time are recorded apart.

### Client
`/opt/tools/rw_client.py` (protocol `eai-standard/3.0`):
```python
from rw_client import Robot
r = Robot()                                   # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                               # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["overview"])                 # the frame of now: obs.last["overview"] -> uint8 (480, 640, 3)
obs.meta["proprio"]["now"]                    # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                   # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 12) joint targets; returns when the motion is done
res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames
res = r.hold(2.0)                             # 2 s pass with the robot holding its last target
r.finish()                                    # done: the state now is judged
r.fk(q); r.ik({link: pose}, seed=q)           # pose: x, y, z, qw, qx, qy, qz
r.reset()                                     # a new episode from the start state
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
| `POST /submit` | `type`, `actions` (T × 12), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `left_yam_tcp`, `right_yam_tcp`) |
| `POST /reset` | `cameras` | the robot goes home, a person rebuilds the scene; the new start frame |

- **HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has `frame_step`,
  `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).
- **`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last
  `last_s` seconds (at most 3 s, 30 per second). Nothing moves and no step is used.
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.01 s; at most 10 s per call), streamed at
  100 Hz from the target in force, `linear` (default) or `hold` between rows. It returns when the motion is done.
  Between calls the robot holds its last target while real time passes. A hold chunk lets `seconds` pass with the target
  held.
  - Values outside the limits are clipped and listed in `meta.clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.
- **`meta`** in every answer: `calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`,
  `proprio` (`layout`, `now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`), `episode`,
  `resets_left`.
- **Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 the
  episode is over, 503 the scene is not ready yet (the client waits and retries).
- **Images**: at most 600 per call (cameras × frames).

### Actions
`joint_position` (12): `i2rt-yam-bimanual`'s joints in this order; rad; left arm (yam-0) joints 1-6, then right arm
(yam-1) joints 1-6; the grippers stay closed on the tools' grip blocks; controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `left_joint2` | 0 | 3.67 | 2.75 |
| 2 | `left_joint3` | 0 | 3.14 | 2.75 |
| 3 | `left_joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `left_joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `left_joint6` | -2.09 | 2.09 | 6.25 |
| 6 | `right_joint1` | -2.62 | 3.14 | 2.75 |
| 7 | `right_joint2` | 0 | 3.67 | 2.75 |
| 8 | `right_joint3` | 0 | 3.14 | 2.75 |
| 9 | `right_joint4` | -1.69 | 1.57 | 6.25 |
| 10 | `right_joint5` | -1.57 | 1.57 | 6.25 |
| 11 | `right_joint6` | -2.09 | 2.09 | 6.25 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 40 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–11 | rad, measured; left arm then right arm |
| `joint_vel` | 12–23 | rad/s, measured |
| `tcp_pose` | 24–37 | m + quaternion wxyz: each arm's TCP (between the fingertips, 130 mm beyond the flange) in the world frame, left then right |
| `gripper_opening` | 38–39 | m, measured: the fingers on the tools' grip blocks, left then right |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 450 mm in front of the left arm's base; x from the left arm towards the right
arm, y to the left arm's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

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
- Resets: up to 3 (`POST /reset`, client `r.reset()`). Only the last episode is judged.
- Steps: at most 15000 control steps in all, resets included (one step = 0.01 s of motion or holding), then the whole
  trial ends, with no reset after it.
- Finish: if you never send `/finish`, the last episode is graded when the step limit or the time limit is reached or
  your session ends; that ends the whole trial, and no reset is possible after it.
