# Supported cube flip relay (real robot)

## Task
Two real I2RT YAM arms face each other across a table. The left arm holds a shallow tray with a cube on it;
the right arm holds a small pusher plate. Working together, in this order:
1. Bring the tray, with the cube on it, to the presentation point.
2. While the tray keeps moving, tip the cube over with a short push of the pusher, so that its red face (the face
   towards the right arm at the start) ends up on top.
3. Move the cube on the tray to a new place.
4. While the tray keeps moving, tip it once more the same way, so that its blue face (its bottom face at the start)
   ends up on top.
5. Bring the tray to the output point and hold it there, the cube resting on it, blue face up.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the tray's centre as in Robot Interface.
- **On the tray**: the cube rests on the tray floor or tips on it, touching the tray.
- **A tip**: the pusher pushes the cube and lets go of it before the cube has turned half-way over (45°), while the
  cube still turns; the cube then tips past half-way on its own, with no further pusher contact, and settles on the
  tray floor with the named face on top (within about 10°). From the pusher's first contact of that push until the
  cube passes half-way, the tray moves at 0.08 m/s or faster the whole time.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube on the tray, and the tray's centre within 25 mm of the presentation point |
| 2 | a tip that puts the red face on top; then the cube on the tray, red face up, at rest, for 0.5 s |
| 3 | the cube on the tray, more than 25 mm from where it lay at the end of state 2, not touching the pusher |
| 4 | a second tip that puts the blue face on top; then the cube on the tray, blue face up, at rest, for 0.5 s |
| 5 | the cube on the tray, blue face up, still relative to the tray, and the tray's centre within 25 mm of the output point, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the cube leaves the tray or climbs onto a tray wall (its centre 115 mm or more from the tray's centre along the
    tray's x or y axis);
  - the pusher touches the cube again after letting go and before the cube has passed half-way;
  - the tray moves slower than 0.08 m/s at any moment of a tip (as defined above);
  - the arms or tools touch each other; any part of a robot other than the tray and the pusher touches the cube; a
    part of a robot or a tool touches the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a tipping cube keeps tipping while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if the safe area stops that move, the whole trial is void. Before you call it, bring the tray back level near
  its start position and the pusher back up to its start height, near its start position.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each gripper (I2RT YAM linear gripper) carries its tool, fixed to the gripper's housing; the tool's adapter runs
between the open fingers. The grippers stay fully open for the whole trial: the driver ignores the two gripper values
of the action.
The tray with its bracket weighs about 0.27 kg, the pusher with its bracket about 0.1 kg; the arms are light, so keep the motions smooth.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−330, −120, 0), facing
  +x; the right arm (`yam-1`, the last 7) at (500, 140, 0), facing −x. At the start both grippers point straight down,
  fingers closing along y; the TCPs (between the fingertips) are at (−80, −35, 120) and (320, 20, 180).
- **Tray** (left tool): a light grey square tray, inside 240 × 240 mm, 5 mm floor, walls 12 mm high and 5 mm thick on
  all four sides; its floor is lined with a thin black rubber sheet. The tray's centre (the centre of the floor's top
  surface) is fixed to the left hand: tray centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of
  the TCP quaternion; the tray's x axis points away from the left arm's base. The adapter enters at the middle of the
  tray's −x wall: a 12 mm wide post stands 6 mm inside the wall from the floor up to 35 mm, and a bar reaches 12 mm
  inside the wall 29 to 41 mm above the floor. At the start the tray is level, its centre at (40, −35, 80), its sides
  along x and y.
- **Pusher** (right tool): a flat plate 8 mm thick, 50 mm wide and 12 mm tall, its face normal pointing away from the
  right arm's base (−x at the start). Its centre = TCP position + R · (0.12, 0, 0.04) m. A bar runs from the hand
  35 mm above the plate's centre, then a post and a 12 mm square bridge join it to the back of the plate at the
  plate's height. At the start its centre is at (200, 20, 140), its face towards −x.
- **Cube**: 44 mm, about 50 g, white, with one red face and one blue face. At the start it
  stands on the tray floor with its sides along x and y, its centre at (60, −35, 102), the red face
  towards +x (towards the right arm) and the blue face down.
- **Goal points** for the tray's centre (nothing marks them): the presentation point (80, 15, 80) and the output point
  (−40, 160, 100), each within 25 mm.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −200 to 0, y −130 to 210,
  z 100 to 200, or the right TCP outside x 90 to 360, y −130 to 210, z 150 to 260; that row and the rest of the call are
  dropped (`meta.stopped` says why). With the TCP pointing down, the right TCP at z 150 puts the pusher's lower edge
  at z 104, above the tray's walls at its start height. If the two TCPs come closer than 150 mm, the driver stops both
  arms and the episode ends as a failure.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d13-supported-cube-flip-relay-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 14) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 14), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `left_tcp`, `right_tcp`) |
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
`joint_position` (14): `i2rt-yam-bimanual`'s joints in this order; rad; left arm (yam-0) joints 1-6 and gripper, then
right arm (yam-1) joints 1-6 and gripper; gripper: opening between the fingertips in m, 0 = closed .. 0.094 = open;
controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `left_joint2` | 0 | 3.67 | 2.75 |
| 2 | `left_joint3` | 0 | 3.14 | 2.75 |
| 3 | `left_joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `left_joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `left_joint6` | -2.09 | 2.09 | 6.25 |
| 6 | `left_gripper` | 0 | 0.094 | 0.1 |
| 7 | `right_joint1` | -2.62 | 3.14 | 2.75 |
| 8 | `right_joint2` | 0 | 3.67 | 2.75 |
| 9 | `right_joint3` | 0 | 3.14 | 2.75 |
| 10 | `right_joint4` | -1.69 | 1.57 | 6.25 |
| 11 | `right_joint5` | -1.57 | 1.57 | 6.25 |
| 12 | `right_joint6` | -2.09 | 2.09 | 6.25 |
| 13 | `right_gripper` | 0 | 0.094 | 0.1 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 40 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad, measured, left arm then right arm; each arm's last value is its gripper opening in m |
| `joint_vel` | 14–25 | rad/s, measured, the 12 arm joints |
| `tcp_pose` | 26–39 | m + quaternion wxyz: each gripper's TCP (between the fingertips, 130 mm beyond the flange) in the world frame, left then right |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 330 mm in front of the left arm's base and 120 mm to its left; x from the left
arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top; length in m, angle in rad;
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
- Resets: up to 3 (`POST /reset`, client `r.reset()`). Only the last episode is judged.
- Steps: at most 15000 control steps in all, resets included (one step = 0.01 s of motion or holding), then the whole
  trial ends, with no reset after it.
- Finish: if you never send `/finish`, the last episode is graded when the step limit or the time limit is reached or
  your session ends; that ends the whole trial, and no reset is possible after it.
