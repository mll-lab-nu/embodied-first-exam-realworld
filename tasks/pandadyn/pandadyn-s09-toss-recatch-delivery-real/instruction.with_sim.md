# Toss, recatch and delivery (real robot)

## Task
One real I2RT YAM arm stands on a riser at a table. A shallow cup, open on one side, is clamped to its
gripper on a long side bar, and a small ball lies in the cup. A box slides back and forth on a rail by itself. In this
order:
1. Hold the ball steadily in the cup.
2. Bring the cup to the launch point, the ball still in it.
3. Toss the ball straight up out of the cup with a real throw, the cup about level, so that it flies free.
4. Move the cup sideways and catch the ball again as it comes down.
5. Drop the ball into the sliding box, so that it lies there, clear of the cup, while the box moves.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state), from which they compute the cup's frame as in Robot Interface.
- **In the cup**: the ball lies on the cup floor, inside the walls, and moves less than 5 mm relative to the cup.
- **Caught**: after flying free (touching nothing), the ball comes down into the cup from above, between its walls, and
  then stays in the cup for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the ball in the cup, for 1 s |
| 2 | with the ball in the cup, the cup's frame has passed within 25 mm of the launch point |
| 3 | the ball leaves the cup floor while it rises, with the cup's floor within 20° of level; it then flies free for at least 0.06 s, its centre rises at least 60 mm above the cup frame's height at state 2, and its bottom clears the cup's rim |
| 4 | the ball is caught, with the cup's frame more than 30 mm (horizontally) from where it was when the ball left it in state 3 |
| 5 | the ball lies in the box (on its floor, inside its walls), does not touch the cup, and the box is moving faster than 20 mm/s, all for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the ball falls on the table, the floor, the rail or anywhere but the cup or the box;
  - any part of the robot or the cup touches anything but the ball (the box, its rail, the riser or the table);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and the box keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the arm moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the cup back above its start position,
  level and well clear of the box and its rail.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The cup is clamped to the gripper's housing, and the gripper's fingers stay fully open for the whole trial: the
gripper is not part of your action.

Positions are in mm, in the world frame (`### Observations`: x forward, away from the arm; y to the arm's left; z up;
z = 0 at the table top). `/spec` and the state use metres.
- **Arm**: its base frame is at (−400, 0, 190), facing +x, on a grey riser block 200 × 200 mm that stands on the table
  (x −500 to −300, y −100 to 100, top at z = 190). At the start the TCP (the point between the open fingertips) is at
  (−336, 268, 250), with the gripper pointing straight down.
- **Cup**: blue, about 200 g with its bar; a square tray, inside 120 × 120 mm, its floor 5 mm thick and
  its walls 5 mm thick and 15 mm high above the floor, with no wall on one side (the open lip). The cup's frame has its
  origin at the centre of the floor's top surface, z up out of the cup and x towards the open lip. A grey bar rises
  from the middle of the side wall on the cup's +y side (at right angles to the lip) and runs 400 mm sideways to the
  gripper, so the cup hangs 400 mm to the side of the TCP and 40 mm below it. The cup's frame is fixed to the hand: cup
  point = TCP position + R · (0.06, 0.40, 0.04) m, its z axis −R · (0, 0, 1) and its x axis R · (1, 0, 0), where R is
  the rotation of the TCP quaternion. At the start the cup is level, its centre at (40, 120, 210), its
  open lip facing the direction (0.5, 0.87, 0) (turned 60° from +x), its bar pointing back towards the arm.
- **Ball**: orange, 24 mm, about 9 g, not bouncy. At the start it lies on the cup
  floor against the middle of the wall opposite the open lip, its centre at about
  (16, 78.4, 222).
- **Box**: blue, open at the top, inside 150 × 150 mm, walls 5 mm thick, its floor's top at z = 65 and its rim at
  z = 125, centred at x = 220. It slides along y on a grey rail by itself, back and forth along a sine: its centre's
  y = −250 + 200 · sin(2π t / 31.4 s), from y = −450 to y = −50, at most 40 mm/s, slowest at the two ends. It was
  started before the episode, so where it is in that cycle when you start is not fixed: watch it. It moves faster than
  20 mm/s while its centre is between y = −423 and y = −77.
- **Launch point** for the cup's frame (nothing marks it): (210, 211, 176), within 25 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −450 to 250, y −400 to 500,
  z 170 to 550; that row and the rest of the call are dropped (`meta.stopped` says why). The safe area does not keep
  the arm or the cup off the riser, the box or its rail.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s09-toss-recatch-delivery-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so
it does not match this scene exactly. It is pausable: time passes only inside `submit` and `hold`, which answer when
their rows have run, and `reset` starts a new practice episode as often as you like. It never shows whether you
succeeded and is never graded. Reach it with the same client at `$PRACTICE_URL`: `Robot(os.environ["PRACTICE_URL"])`;
its `/spec` is its own. It closes when the live episode's clock starts (your first request to `$ROBOT_URL`). Practising
counts against your time limit; your practice time and your live time are recorded apart.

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
`joint_position` (6): `i2rt-yam`'s joints in this order; rad; the gripper stays open (the toss cup is clamped to the
gripper housing) and is not part of the action; controlled at 100 Hz.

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
| `tcp_pose` | 12–18 | m + quaternion wxyz: the gripper's TCP (between the open fingertips, 130 mm beyond the flange) in the world frame; the cup's frame is fixed to it (instruction) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 400 mm in front of the arm's base frame (the base stands on a 190 mm riser); x
forward (away from the arm), y to the arm's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions
wxyz.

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
