# Spring gate switchyard (real robot)

## Task
Two real I2RT YAM arms face each other across a table. A small yard on the table is fenced by low rails on
three sides; inside it a spring gate swings on an upright hinge, and it springs back shut whenever it is let go. The
left arm has no tool: its gripper works the gate by the handle on the gate's free end. The right arm holds a flat
paddle, and a puck lies in front of it. Working together, in this order:
1. With the left gripper, take the gate by its handle and swing it open towards the right arm; keep holding the handle
   from then on.
2. Hit the puck with the right paddle so that it runs past the gate's hinge, deep into the yard towards the far rail.
3. While the puck runs round, swing the gate over the other way, towards the left arm, so that it stands open that way
   when the puck hits the side rail on the left arm's left.
4. Intercept the returning puck with the right paddle.
5. Send it across the goal line in front of the middle of the backstop, beyond the yard's open end.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the paddle's centre as in Robot Interface.
- **Gate angle**: the gate's angle about its hinge, 0 when it is shut (its free end towards −y), positive when it is
  swung open towards the right arm (+x), negative towards the left arm.
- **Held**: both left fingertips press on the handle (not merely on the gate's leaf). The gate must be held at every
  moment named in the states below.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the gate is held, open towards the right arm by more than 29° (0.5 rad) |
| 2 | the paddle hits the puck while the gate is held open by more than 17° (0.3 rad) either way; later the puck's centre, free of the paddle, crosses the line x = −50 towards −x while the gate is held open by more than 17° |
| 3 | the puck hits the upper rail (along y = 230) while the gate is held open towards the left arm by more than 20° (0.35 rad) |
| 4 | the paddle touches the puck while the gate is held open by more than 17° |
| 5 | the puck crosses the goal line (x = 430, y 95 to 205) towards +x, not touching the paddle, while the gate is held open by more than 17° |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the puck leaves the table or flips over;
  - the arms touch each other; the left fingers touch anything but the puck and the gate's leaf and handle (not its
    hinge post or spring, the rails, the table); the paddle touches anything but the puck; any other robot part touches
    anything;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a sliding puck keeps moving while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and the left gripper opens fully. Before you call it, open the left gripper and lift the hand 50 mm or more
  above the handle (the gate then springs shut), and lift the paddle 50 mm or more above the rails.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The left hand (YAM linear gripper) has no tool; its fingers are in your action (`left_gripper`, the total opening:
0 = closed, 0.094 m = fully open). The right hand holds the paddle by its grip block, closed on it for the whole trial;
that gripper is not part of your action.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 7 action values: 6 joints, then its gripper) has
  its base at (−220, −240, 0), facing +x; the right arm (the last 6) at (620, 120, 0), facing −x. At the start the left
  TCP (between the fingertips) is at (40, −100, 160), pointing straight down, the fingers fully open and closing along
  y; the right TCP (between the fingertips, on the paddle's grip block) at (420, −80, 85), pointing straight down.
- **Paddle**: grey, flat, 100 mm long, 50 mm tall and 12 mm thick, about 110 g with its adapter (a bar
  from the grip block, 35 mm above the paddle's centre, then a post and a short bridge down to the paddle's back face).
  The paddle frame is its centre: x normal to its faces (away from the hand), y along its length, z up. It is fixed to
  the hand: paddle position = TCP position + R · (0.12, 0, 0.04) m, paddle orientation = TCP quaternion · (0, 1, 0, 0),
  where R is the rotation of the TCP quaternion. At the start its centre is at (300, −80, 45), turned 180° (its hand
  towards +x), faces normal to x; its lower edge is then 20 mm above the table.
- **Puck**: red, a square block 44 × 44 mm and 24 mm tall, about 55 g, riding on three small steel balls
  underneath, so that it slides almost freely on the table: sent off at 0.5 m/s, it slides about 0.8 m
  before it stops. At the start it lies at rest with its centre at (255, −60), its sides along the axes, 17 mm in front
  of the paddle's face.
- **Rails**: grey walls 16 mm thick and 40 mm tall: the far rail along x = −120 from y = −130 to 230; the upper rail
  along y = 230 and the lower rail along y = −150, both from x = −120 to 280. The yard is open towards +x.
- **Backstop**: a grey block 20 mm (x) × 140 mm (y) and 40 mm tall, centred at (480, 150). The goal line runs in front
  of it at x = 430, from y = 95 to 205 (a line drawn on the table). A line at x = −50, across the yard, is drawn for
  the judges.
- **Gate**: an orange leaf 130 mm long, 55 mm tall and 12 mm thick, its bottom 15 mm above the table, swinging about an
  upright hinge axis at (100, 50) (a steel post 90 mm tall in a hub of 22 mm diameter, a small spring on top of the hub,
  a thin disc 40 mm across under it). Shut, it runs from the hinge towards −y, its free end at (100, −80). On top of its
  free end sits the handle, a dark orange block 32 mm across the leaf, 24 mm along it and 24 mm tall (3 mm above the
  leaf's top), centred at (100, −80, 85) when the gate is shut, 130 mm from the hinge axis. The fingers may close on the
  handle either way (across 32 mm or across 24 mm). The spring is weak: let go, the gate swings back shut within about a
  second, without swinging through; it can turn about 85° either way.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −50 to 250, y −200 to 60,
  z 75 to 350, or the right TCP outside x 200 to 560, y −150 to 240, z 70 to 400; that row and the rest of the call are
  dropped (`meta.stopped` says why). With a level paddle its TCP is 40 mm above its centre, so z ≥ 70 keeps the
  paddle's lower edge at least 5 mm above the table; z ≥ 75 keeps the left fingertips above the rails.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d07-spring-gate-switchyard-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation,
so it does not match this scene exactly. It is pausable: time passes only inside `submit` and `hold`, which answer when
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
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 13) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 13), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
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
`joint_position` (13): `i2rt-yam-bimanual`'s joints in this order; rad for the joints, m for left_gripper (the left
fingers' total opening, 0 = closed .. 0.094 = fully open); left arm (yam-0) joints 1-6 and its gripper, then right arm
(yam-1) joints 1-6; the right gripper stays closed on the paddle's grip block; controlled at 100 Hz.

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

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 40 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–11 | rad, measured; left arm then right arm |
| `joint_vel` | 12–23 | rad/s, measured |
| `tcp_pose` | 24–37 | m + quaternion wxyz: each arm's TCP (between the fingertips, 130 mm beyond the flange) in the world frame, left then right |
| `gripper_opening` | 38–39 | m, measured: the left fingers' total opening (0 = closed .. 0.094 = fully open), then the right fingers on the paddle's grip block |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 220 mm in front of the left arm's base and 240 mm to its left; x from the left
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
