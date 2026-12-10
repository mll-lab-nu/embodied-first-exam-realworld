# Swinging load transit and dock (real robot)

## Task
One real I2RT YAM arm with its linear two-finger gripper (parallel, 94 mm stroke) stands on a riser at a table.
A carrier rests on two small ledges just under the gripper's open fingers: a short bar with a pendulum (a rod ending in
a ball) hanging from a hinge under the bar's centre. At the start the pendulum hangs still. In this order:
1. Lower the hand onto the bar, grip the bar at its centre with both fingers, lift it off the ledges and let the
   pendulum settle.
2. Carry the carrier, still gripped, past a block obstacle so that the bar's centre passes through waypoint A. Neither
   the carrier nor the pendulum may touch the obstacle.
3. Stop the bar's centre at waypoint B.
4. Cancel the swing that the stop causes: let the pendulum settle again.
5. Lower the carrier slowly until the ball rests on the floor of a small open box (the dock), near its centre, with
   the pendulum settled and the bar still gripped.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). The bar's centre is taken to be the TCP, so close the gripper with the
TCP at the bar's centre, (−30, −140, 360).
- **Gripped**: both fingers hold the bar at its centre mark (±10 mm), closed with the TCP within 2 mm of the bar's
  centre height (z = 360), and the bar does not slip.
- **Settled**: the rod stays within ±2° of hanging straight down from the hinge, relative to the bar (the ball within
  ±5 mm), for 1 s.
- **Speed**: displacement over the last 50 ms, divided by 50 ms.

The judges look for these five states, in this order, with the bar gripped in all of them:

| State | Condition |
|---|---|
| 1 | the carrier is off the ledges (touching neither) and settled |
| 2 | the bar's centre has passed within 35 mm of A |
| 3 | the bar's centre is within 35 mm of B and slower than 25 mm/s, for 0.2 s |
| 4 | after state 3, settled again |
| 5 | the ball rests on the dock floor: the bar's centre within 3 mm of z = 199 and within 35 mm of the dock's centre (horizontally), for 0.5 s; settled |

The cameras cannot see the ball touch the dock floor, so state 5's height is judged from the robot's record. The task
succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not judged, but
hold state 5 for at least 0.5 s before you call `/finish`, open the gripper or lift.

- **Failure**:
  - the carrier slips out of the fingers or falls; the bar's centre goes below z = 160 at any time;
  - the carrier or the pendulum touches the obstacle;
  - any part of the robot touches the pendulum, the ledges or their posts, the obstacle, the dock or the table (only
    the fingers may touch anything, and only the bar);
  - near the dock (the ball's lowest point below the rim, its centre within 79 mm in x
    and 77 mm in y of the dock's centre), the bar's centre or the ball moves faster than
    50 mm/s;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a moving pendulum keeps swinging while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion (the arm's or the gripper's). On `/reset` the robot moves to
  its start pose with all joints together, on a straight line in joint space at half the speed limits, with no regard
  for obstacles, and the gripper opens to 40 mm on the way, so anything it holds falls; if the safe area stops that
  move, the whole trial is void. Before you call it, lower the carrier until the ball rests on the dock floor or on the
  table, open the gripper, and lift the hand at least 100 mm.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arm**: its base frame is at (−300, 0, 280), facing +x, on a grey riser block 200 × 200 mm that stands on the
  table (x −400 to −200, y −100 to 100, top at z = 280). At the start the TCP (the point between the fingertips, 130 mm
  beyond the flange) is 50 mm straight above the bar's centre, at (−30, −140, 410), with the gripper pointing straight
  down; the fingertips reach about 17 mm below the TCP, so they are about 24 mm above the bar. The fingers close along y
  and start 40 mm apart: lowered 50 mm, they are around the 30 mm wide bar. The gripper value is the opening between
  the fingers (0 to 94 mm); a target narrower than the bar grips it with a steady force.
- **Carrier**: a blue-grey bar, 120 × 30 × 18 mm, about 55 g, its long side along x; a black line on
  both side faces marks its centre. The hinge axle runs along y, 12 mm below the bar's centre. The pendulum,
  about 60 g, is a grey 12 mm square rod ending in an orange ball 44 mm across;
  the ball's centre is 150 mm below the hinge. It swings freely, only along the bar's length.
  The carrier is fixed to nothing: if the fingers let go, it falls.
- **Ledges**: two thin ledges, tops at z = 351, under the bar's two ends (x −87 to −79 and 19 to 27, y −222 to
  −132), each on a post at y = −215.
- **Obstacle**: an orange box, x 40 to 120, y −60 to 60, z 0 to 110.
- **Dock**: a blue open box, inside x 18 to 122 and y 140 to 240 (centre (70, 190)), walls 5 mm, floor top at z = 15,
  rim at z = 70. With the ball resting on its floor and the pendulum hanging straight, the bar's centre is at
  z = 199.
- **Waypoints** for the bar's centre (nothing marks them): A (−50, 40, 380) and B (0, 150, 370), each a sphere of
  radius 35 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −250 to 250, y −300 to 350,
  z 150 to 600; that row and the rest of the call are dropped (`meta.stopped` says why). The safe area does not keep
  the arm off the riser.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s10-swinging-load-transit-dock-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 7) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 7), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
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
`joint_position` (7): `i2rt-yam`'s joints in this order; rad; gripper: opening between the fingertips in m, 0 = closed
.. 0.094 = open; controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `joint2` | 0 | 3.67 | 2.75 |
| 2 | `joint3` | 0 | 3.14 | 2.75 |
| 3 | `joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `joint6` | -2.09 | 2.09 | 6.25 |
| 6 | `gripper` | 0 | 0.094 | 0.1 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 20 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–6 | rad, measured; the last value is the gripper opening in m |
| `joint_vel` | 7–12 | rad/s, measured |
| `tcp_pose` | 13–19 | m + quaternion wxyz: the gripper's TCP (between the fingers, 130 mm beyond the flange; the fingertips reach 17 mm below it) in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 300 mm in front of the arm's base and 280 mm below it (the arm stands on a
riser); x forward (away from the arm), y to the arm's left, z up; z = 0 at the table top; length in m, angle in rad;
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
