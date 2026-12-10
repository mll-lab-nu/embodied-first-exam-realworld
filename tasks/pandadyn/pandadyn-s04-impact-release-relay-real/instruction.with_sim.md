# Impact release, interception and passage relay (real robot)

## Task
One real I2RT YAM arm stands on a table and holds an upright paddle. On a raised deck beside it a small cue
ball waits at the top of a short launch ramp; it is let go when a light beam across the deck is first broken, and rolls
along the deck past the paddle. Next to the deck a ball rests in a sloping chute behind a gate; the gate's long tail
reaches across the deck. In this order:
1. Strike the rolling cue ball with the paddle.
2. Send it into the gate's tail so that the gate swings open and the ball rolls down the chute.
3. Once the ball has left the chute, hit it with the paddle through the passage between two walls.
4. Touch it again beyond the passage and stop it in the target circle.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). They look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle touches the cue ball after its launch |
| 2 | the cue ball hits the latch; the gate then opens beyond 26° (its tip's centre past x = −131); and within 1 s of that hit the ball has rolled past the gate's tip, clear of the gate, and rolls on down the chute at 0.4 m/s or more |
| 3 | after the ball has rolled down the chute, the paddle touches it while its centre is at x > 100 |
| 4 | the ball, not touching the paddle, is more than 105 mm into the passage and within 45 mm of its centre line (between the walls, past the line marked across the passage) |
| 5 | after the paddle has touched the ball again, the ball's centre is within 50 mm of the target (367, −437), it touches the table and moves slower than 35 mm/s, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the paddle touches the latch (its gate, tail, tip or post) at any time;
  - 1 s passes after the cue ball's first hit on the latch without state 2;
  - the cue ball or the ball leaves the table;
  - any part of the robot touches anything other than the cue ball and the ball (only the paddle may touch those two):
    the deck and its curbs, the launch ramp, the latch, the chute, the passage walls, the beam posts, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a rolling ball keeps rolling while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the cue ball is launched, as
  Robot Interface says; it cannot be launched again within the episode. Nothing in the scene moves before that.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the paddle back upright, near its start
  position, above the deck and clear of the beam posts and the launch ramp.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The hand (linear 4310 parallel gripper) holds the paddle's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).

Positions are in mm, in the world frame (`### Observations`: x to the robot's right; y forward, away from the robot;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (50, −150, 0) on the table top, facing +y. At the start the paddle is upright, its centre at
  (200, 150, 160), turned 11.5° about z (its striking faces normal to (0.980, 0.199, 0)); the gripper points straight
  down and the TCP (between the fingertips) is at (200, 150, 210).
- **Paddle**: blue, 12 mm thick (tool x) × 100 mm wide (tool y) × 50 mm tall (tool z), centred at the tool frame's
  origin; its striking faces are normal to the tool x axis. It hangs from a 14 × 14 mm dark-grey post on the tool z axis
  that rises from its top edge to a grip block held by the fingers; about 80 g in all. The tool frame
  is fixed to the hand: origin = TCP position + R · (0, 0, 0.05) m, where R is the rotation of the TCP quaternion; the
  tool's x axis is the TCP's x axis and its z axis is opposite to the TCP's. The fingers close along the paddle's width.
- **Deck**: blue, level, top at z = 97, from x = −330 to 450 and y = 20 to 210, on legs; 14 mm high curbs along its
  −x end (x = −330 to −318) and its +y edge (y = 204 to 210). Its −y edge and +x end are open.
- **Cue ball**: orange, 30 mm, about 45 g, hard (it has a steel core). At the start
  it rests at the top of the launch ramp, its centre at (430, 152, 121), against a latch finger.
  0.5 s after the beam is first broken the finger lifts and the cue ball rolls down the
  ramp and along the deck towards −x: it passes x = 328 at about 0.35 m/s, about 1.0 s after the beam fired, and,
  untouched, keeps rolling straight along y = 152.
- **Launch ramp**: grey, on the deck at its +x end, x = 360 to 450, y = 122 to 182, rising from the deck towards +x to
  11.5 mm, with two low guide ridges; the finger's servo sits in a dark-grey housing on its −y side (x = 418 to 448,
  y = 92 to 121, 40 mm high).
- **Ball**: orange, 36 mm, about 30 g, hard. At the start it rests in the chute
  against the gate, its centre at (−233, −60, 118).
- **Chute**: grey, straight, along x at y = −60: floor 60 mm wide inside, side walls 8 mm thick and 12 mm high; its
  floor's top falls from z = 120 at x = −300 to z = 12 at x = 50 (17°), where it ends just above the table.
- **Latch**: an orange gate on a vertical pivot at (−185, 0, 102), on a grey post. Its plate (12 mm thick, z = 102 to
  147) reaches 125 mm towards −y across the chute and ends in a tip block; a light tail (6 mm thick, z = 103 to 127)
  reaches 130 mm towards +y, over the deck. A small magnet holds the gate shut; a push towards −x on the tail swings the
  gate open (its tip towards +x), and the gate stays where the push leaves it.
- **Beam**: an invisible light beam along y at x = 200 and z = 125, from y = −10 to 240, between two black posts
  (20 × 20 mm, 140 mm tall) at its ends: 10 mm below the paddle's lower edge at the start.
- **Passage**: two orange walls, 20 mm thick, 130 mm long and 60 mm high, 90 mm apart inside. Their centre line starts
  at the entry (298, −233) and runs along (0.343, −0.939) (towards −y, 20° towards +x); the wall centres are at
  (372, −275) and (269, −313). A line across the passage, 105 mm from the entry, is marked on the table.
- **Target**: a circle of radius 50 mm around (367, −437), marked on the table.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −100 to 550, y −550 to 280,
  z 80 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s04-impact-release-relay-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so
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

**World frame**: the simulation's own: origin on the table top, 150 mm in front of the arm's base and 50 mm to its left;
x to the arm's right, y forward (away from the arm), z up; z = 0 at the table top; length in m, angle in rad;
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
