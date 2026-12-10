# Cylinder rescue, guide route and oriented delivery (real robot)

## Task
One real I2RT YAM arm stands on a riser at a table; a receiver tray, open on one side, is clamped to its
gripper. A cylinder lies on a short sloping lane, held by a gate. In this order:
1. Press the start pad with the tray's underside: the gate drops and the cylinder rolls off the lane's end. Catch it
   in the tray.
2. Bring it to rest in the tray, lying left to right.
3. Put it into the guide channel near its entry and let it roll out past the channel's far end by itself.
4. Catch it again in the tray and bring it to rest there, lying left to right.
5. Lay it, still left to right, into the sliding pocket while the pocket moves, and leave it at rest there.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see).
- **In the tray**: the cylinder lies on the tray's floor inside its walls (seen from above, its centre within 55 mm of
  the tray's centre along both of the tray's axes) and touches the tray.
- **Left to right**: seen from above, its long axis is within 11° (0.2 rad) of the y axis.
- **At rest in** the tray or the pocket: it moves less than 5 mm relative to it, for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cylinder is in the tray and touches the lane no more |
| 2 | in the tray, left to right, at rest in the tray |
| 3 | it has touched the channel with its centre less than 100 mm from the entry end (x < −80); later its centre passes the exit end (x = 20) while the tray does not touch it |
| 4 | in the tray again, left to right, not touching the channel, at rest in the tray |
| 5 | in the pocket: lying on its floor, touching only the pocket, left to right and at rest in the pocket, while the pocket slides faster than 20 mm/s; all of this for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - after state 1, the cylinder touches the table, the floor or the start pad;
  - any part of the robot other than the tray touches anything; the tray touches anything but the cylinder (it may
    press the start pad's lid);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a rolling cylinder or the sliding pocket keeps moving
  while you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least
  one control period of real time, often a little more (the robot service also records every step), so time the 30 s
  with a clock, not by counting steps, and keep a margin.
- The start pad works once per episode: the gate and the pocket start at the first press, and a later press does
  nothing.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the tray back level, near its start
  position and at least 50 mm above it.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The gripper (linear_4310, parallel, 94 mm stroke) stays open, with the tray clamped on its housing; it is not part of your action,
which is the 6 arm joints.

Positions are in mm, in the world frame (`### Observations`: x forward, away from the arm; y to the arm's left; z up;
z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−300, −50, 150), on a 160 × 160 mm riser (x −380 to −220, y −130 to 30, top at z = 150), facing
  +x. At the start the TCP (the point between the fingertips) is at (−20, −120, 170) with the gripper pointing
  straight down (wxyz (0, 1, 0, 0)).
- **Tray**: blue, about 200 g with its adapter; inside 110 × 110 mm, floor 5 mm thick, walls 30 mm high and
  5 mm thick on three sides; the −x side (in the tray's frame) has no wall. The tray's frame has its origin at the centre
  of the floor's top surface and z up out of the tray. It is fixed to the hand: tray centre = TCP position
  + R · (0.12, −0.12, 0.08) m, where R is the rotation of the TCP quaternion, and the tray's axes are the TCP's turned
  half a turn about the TCP's x axis (tray x = TCP x, tray y = −TCP y, tray z = −TCP z). At the start the tray is level,
  its open side facing −x, its centre at (100, 0, 90). A grey adapter of 12 mm square bars joins it to the gripper
  (tray frame): a post on the −y wall at x = 0 up to 41 mm above the floor, a bar from there along −y to y = −120, a bar
  along −x to x = −120, and a riser there up to the gripper.
- **Cylinder**: orange, with rounded ends, 38 mm across and 76 mm long
  end to end, about 35 g. At the start it lies on the lane behind the gate, its axis along y, its
  centre at (−160, 50, 126).
- **Lane**: a grey slab 100 mm wide (y 0 to 100) and 16 mm thick, its top from x = −180 at z = 108 sloping down to its
  end at x = 20, z = 100. It rests on a block under x −180 to −100; under the rest there is free space.
- **Start pad**: a grey lid, 50 × 50 mm, centre (100, −40), top at z = 70: 15 mm under the tray's floor at the start.
  Pressing it down 3 mm lights a red LED at (180, −40), drops the gate and starts the pocket. Released, the cylinder leaves
  the lane's end about 1.2 s after the press, rolling at about 0.3 m/s along +x.
- **Guide channel**: grey, inside 140 mm wide (y 180 to 320) and 200 mm long (x −180 to 20); its floor's top slopes
  from z = 150 at the entry end (x = −180) to z = 146 at the exit end (x = 20); side walls 8 mm thick and 22 mm high; at
  the entry end a wall from x = −196 to −180, top at z = 180; the exit end is open. It is held up under x −196 to −80;
  under the rest there is free space.
- **Pocket**: a blue open box, inside 150 × 150 mm, walls 5 mm thick and 60 mm high, floor top at z = 90, its centre at
  y = −240 on a linear stage along x. Before the press it stands still with its centre at x = −40; from the press on
  its centre is at x = −40 + 80 · sin(0.5 · t) mm, t in seconds since the press: it starts towards +x at 40 mm/s, slows
  down and turns at x = 40 and x = −120, and repeats every 12.6 s.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −420 to 220, y −460 to 340,
  z 90 to 450; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s11-cylinder-rescue-route-deliver-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
simulation, so it does not match this scene exactly. It is pausable: time passes only inside `submit` and `hold`, which
answer when their rows have run, and `reset` starts a new practice episode as often as you like. It never shows whether
you succeeded and is never graded. Reach it with the same client at `$PRACTICE_URL`:
`Robot(os.environ["PRACTICE_URL"])`; its `/spec` is its own. It closes when the live episode's clock starts (your first
request to `$ROBOT_URL`). Practising counts against your time limit; your practice time and your live time are recorded
apart.

### Client
`/opt/tools/rw_client.py` (protocol `eai-standard/3.0`):
```python
from rw_client import Robot
r = Robot()                                   # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                               # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["overview"])                 # the frame of now: obs.last["overview"] -> uint8 (480, 640, 3)
obs.meta["proprio"]["now"]                    # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                   # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 6) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 6), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `yam_tcp`) |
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
`joint_position` (6): `i2rt-yam`'s joints in this order; rad; the 6 arm joints (the gripper stays open, with the
receiver tray clamped on its housing, and is not part of the action); controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `joint2` | 0 | 3.67 | 2.75 |
| 2 | `joint3` | 0 | 3.14 | 2.75 |
| 3 | `joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `joint6` | -2.09 | 2.09 | 6.25 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 19 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–5 | rad, measured |
| `joint_vel` | 6–11 | rad/s, measured |
| `tcp_pose` | 12–18 | m + quaternion wxyz: the gripper's TCP (between the fingertips, 130 mm beyond the flange) in the world frame; the tray's centre is fixed to it (instruction) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 300 mm in front of the arm's base and 50 mm to its left; x forward (away from
the arm), y to the arm's left, z up; z = 0 at the table top (the arm's base stands on a 150 mm riser); length in m,
angle in rad; quaternions wxyz.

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
