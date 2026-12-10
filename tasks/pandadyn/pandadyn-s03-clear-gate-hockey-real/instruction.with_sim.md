# Clear the blocker, recover and bank into the goal (real robot)

## Task
One real I2RT YAM arm stands at the edge of an air table (a puck floats on it, nearly without friction) and
holds an upright paddle. A puck waits in a cradle at the far end of the table; it is knocked towards the arm when a light
beam across the table is first broken. A blue blocker bar, free to slide sideways on a rail, stands in front of the
goal. In this order:
1. Touch the incoming puck with the paddle.
2. Strike it into the blocker bar hard enough to push the bar aside.
3. Let the puck slide back towards you by itself.
4. Strike it again so that it banks off the green rail, without touching the grey one, and crosses the goal line in
   front of the middle of the backstop while the bar is still pushed aside.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **Free**: the time since the paddle last touched the puck.
- **Blocker position**: how far the bar has slid along its rail (+y) from where it starts; **pushed aside** means more
  than 65 mm.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle touches the puck |
| 2 | the puck hits the blocker while free for at least 0.15 s, moving at 150 mm/s or faster just before the hit; after that the blocker is pushed aside |
| 3 | the puck's centre crosses the recovery line x = 160 moving towards −x, not touching the paddle and free for at least 0.15 s |
| 4 | the paddle touches the puck |
| 5 | since the paddle's last touch, the puck has hit the green rail while free for at least 0.1 s and has not touched the grey rail; it then crosses the goal line x = 460 moving towards +x, its centre between y = 5 and 115, not touching the paddle, with the blocker still pushed aside |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the paddle touches the blocker, at any time;
  - the puck touches the blocker while free for less than 0.15 s (pushed rather than struck) during state 2;
  - in state 5, the puck crosses the goal line after touching the grey rail, without the bank, while touching the
    paddle, or with the blocker back in the way;
  - the puck leaves the air table (over its edge);
  - any part of the robot touches anything other than the puck (the paddle may touch only the puck): the air table, a
    rail, the backstop, the blocker or its rods, the striker, the cradle, a beam post, the riser;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a sliding puck keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting steps,
  and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the puck is launched, as Robot
  Interface says; it cannot be launched again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the paddle back upright, near its start
  position, clear of the rails and the blocker.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The hand (linear 4310 parallel gripper) holds the paddle's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the air table's top surface). `/spec` and the state use metres.
- **Robot**: base at (−300, −80, 0) on a riser beside the air table's −x edge, its mounting face level with the air
  table's surface, facing +x. At the start the paddle is upright, its axes along the world axes, its centre at
  (30, −200, 45) (lower edge 20 mm above the surface), and the gripper points straight down; the TCP (between the
  fingertips) is at (−90, −200, 85).
- **Paddle**: blue, 12 mm thick (its x) × 100 mm wide (y) × 50 mm tall (z), centred at its frame's origin; its striking
  faces are normal to its x axis. About 80 g with its adapter. A dark-grey adapter behind it (on its −x
  side) joins it to the hand: a short bridge from its back face to a post, and a horizontal bar 35 mm above its centre
  back to a grip block that the fingers hold. The paddle's frame is fixed to the hand: origin = TCP position +
  R · (0.12, 0, 0.04) m, where R is the rotation of the TCP quaternion; the paddle's x axis is the TCP's x axis and its
  z axis is opposite to the TCP's.
- **Puck**: orange, square, 44 × 44 mm, 24 mm tall, about 35 g; it floats on the air table. At the start
  it rests in a cradle, its centre at (485, −115). 0.1 s after the beam is first broken, a
  striker (a short pendulum behind the cradle) knocks it towards −x at about 350 mm/s along
  y = −115; it passes x = 230 about 1 s after the beam fired. Left alone it slides past the paddle's start and on
  towards the robot's base.
- **Cradle and striker**: the cradle is two low side walls (8 mm high, x 460 to 510, at y = −143 to −139 and −91 to
  −87); the striker's head (30 × 40 mm, 20 mm tall) hangs behind the puck from a pivot at (522, −115, 176), held by a
  post at (565, −155). After the shot the striker hangs still, its head at x = 507 to 537.
- **Blocker**: a blue bar 30 mm thick, 140 mm long, 64 mm tall (from 2 mm above the surface), turned −34.4° about z
  (its far end leans towards +x), its centre at (290, 60, 33). It hangs from a carriage on two steel rods along y; from
  its start, where a collar keeps it from moving towards −y, it slides on them towards +y with very little friction, up
  to 170 mm, where a foam pad stops it. The rods run at
  x = 270 and 310, z = 148, from y = −10 to 330, held from above by an aluminium beam (x 280 to 300, z 163 to 183) on a
  post at (290, 420).
- **Rails** (70 mm tall): the **green** return rail along y, x = −148 to −132, y = −65 to 135 (in front of the robot);
  the **grey** bank rail along x, x = 130 to 470, y = −238 to −222; the orange backstop along y, x = 510 to 530,
  y = −40 to 160. The goal line x = 460 (between y = 5 and 115) and the recovery line x = 160 are drawn on the surface.
- **Beam**: an invisible light beam along y, from (80, −400, 45) to (80, 380, 45), between two sensors on short black
  posts beyond the air table's edges. At the start every part of the robot is at x < 40.
- **Air table**: its top surface spans x −200 to 620 and y −360 to 340; it has no walls beyond the rails.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −250 to 300, y −400 to 250,
  z 68 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s03-clear-gate-hockey-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so it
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

**World frame**: the simulation's own: origin on the air table's top surface, 300 mm in front of the arm's base and 80
mm to its left; x forward (away from the arm), y to the arm's left, z up; z = 0 at the air table's top surface; length
in m, angle in rad; quaternions wxyz.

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
