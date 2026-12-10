# Plate catch, transport and release (real robot)

## Task
One real I2RT YAM arm stands on a riser at a table and holds a flat square plate with no rim. A ball hangs in
a dropper above the plate; it drops when a light beam in front of the plate is first broken. A small open basin slides
to and fro on a rail beside the plate, started by the same beam. In this order:
1. Catch the falling ball on the plate and bring it to rest near the plate's centre.
2. Carry it on the plate through waypoint A, then waypoint B, without letting it roll off.
3. Bring it to rest near the plate's centre again.
4. Tip it from the plate into the basin while the basin is moving, so that it rests there, off the plate.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state), from which they compute the plate's centre as in Robot Interface.
- **On the plate**: the ball rests on the plate's top surface, inside its edges, touching nothing else.
- **Centred**: the ball's centre is within 35 mm of the plate's centre, seen from above (inside the 70 mm circle
  drawn on the plate), and the ball moves less than 5 mm relative to the plate, for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the ball, after falling free from the dropper, first touches the plate (nothing else before it) and stays on the plate |
| 2 | the ball is on the plate and centred |
| 3 | with the ball on the plate, the plate's centre has passed within 25 mm of A, then within 25 mm of B |
| 4 | after state 3, the ball is on the plate and centred again |
| 5 | the ball lies in the basin, does not touch the plate, and moves less than 5 mm relative to the basin, for 1 s, while the basin moves at more than 20 mm/s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the ball touches anything but the plate before state 1, or leaves the plate between state 2 and the tip into the
    basin, or lands anywhere but the basin;
  - any part of the robot touches anything other than the ball (the plate may touch only the ball): the dropper, the
    beam posts, the basin, its rail, the riser, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a rolling ball keeps rolling and the basin keeps moving while
  you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one
  control period of real time, often a little more (the robot service also records every step), so time the 30 s with
  a clock, not by counting steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the ball drops and the basin
  starts, as Robot Interface says; neither can be started again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the plate back level, near its start
  position, clear of the dropper and the basin.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The hand (linear 4310 parallel gripper) holds the plate's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−250, 0, 160) on a 160 mm riser, facing +x. At the start the plate is level, its centre at
  (152, −15, 245), and the gripper points straight down; the TCP (between the fingertips) is at (32, −15, 285).
- **Plate**: a white square plate with no rim, 220 × 220 × 8 mm, about 200 g with its adapter; a 70 mm
  circle is drawn around the centre of its top surface. A dark-grey adapter at the middle of the plate's −x edge (a post
  up from the edge and a short bar back to a grip block) joins it to the hand. The plate's centre (the centre of its top
  surface) is fixed to the hand: plate centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP
  quaternion; the plate's own x axis is the TCP's x axis and its top faces against the TCP's z axis.
- **Ball**: orange, 36 mm, about 25 g, hardly bouncing. At the start it hangs in the
  dropper, its centre at (135, −8, 346); released, it falls straight down.
- **Dropper**: a grey tube, outside diameter 50 mm, from z = 328 to 388, its axis through (135, −8), on a horizontal arm
  at z = 388 to 408 from a post at (400, −8); a latch flap under the tube's lower end (z = 325 to 328) lets the ball fall
  1 s after the beam is first broken.
- **Beam**: an invisible light beam along y, from (310, −250, 255) to (310, 250, 255), between two black posts
  (20 × 20 mm, 300 mm tall) at its ends. The plate's +x edge is at x = 262 at the start.
- **Basin**: a blue open box, inside 150 × 150 mm, walls 5 mm, inner floor top at z = 45, rim at z = 105, on a sled
  that slides along y on a low rail at x = 170. Until the beam fires the basin stands still, its centre at
  (170, −229). From the moment the beam fires (t = 0) its centre is at y = −229 + 200 sin(0.2 t) mm (t in s): it
  starts towards +y at 40 mm/s, reaches y = −29 at about 7.9 s, and turns back.
- **Goal points** for the plate's centre (nothing marks them): waypoint A (70, 80, 210) and waypoint B (180, 110, 200),
  each a sphere of radius 25 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −150 to 350, y −450 to 300,
  z 140 to 500; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s02-plate-catch-transport-release-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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
`joint_position` (6): `i2rt-yam`'s joints in this order; rad, joint1..6; the gripper stays closed on the tool's grip
block for the whole trial and is not part of the action; controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `joint2` | 0 | 3.67 | 2.75 |
| 2 | `joint3` | 0 | 3.14 | 2.75 |
| 3 | `joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `joint6` | -2.09 | 2.09 | 6.25 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 20 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–5 | rad, measured |
| `joint_vel` | 6–11 | rad/s, measured |
| `tcp_pose` | 12–18 | m + quaternion wxyz: the gripper's TCP (between the fingertips, 130 mm beyond the flange) in the world frame |
| `gripper_opening` | 19–19 | m, measured: the fingers closed on the tool's grip block |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: the simulation's own: origin on the table top, 250 mm in front of the arm's base; x forward (away from
the arm), y to the arm's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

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
