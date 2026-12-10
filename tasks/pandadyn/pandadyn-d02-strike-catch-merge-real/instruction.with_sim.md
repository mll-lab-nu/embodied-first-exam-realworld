# Strike, catch and merge (real robot)

## Task
Two real I2RT YAM arms work on a table with two sloping ball lanes: the left arm holds a flat paddle, the
right arm an open square cup. A ball waits at the top of each lane behind a closed gate. Working together, in this
order:
1. Press the start button with the right cup: the first gate opens 0.25 s later and the second about 3.8 s later.
2. Touch each ball with the paddle once it has flown off the end of its lane.
3. Catch the first ball in the cup and carry it well away from where it was caught; then catch the second ball in the
   same cup while still holding the first.
4. Put both balls into the basin.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the cup's centre as in Robot Interface.
- **Struck in the air**: the paddle touches the ball after it has left the end of its lane and before it touches
  anything else; where it goes after that does not matter.
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle strikes the first ball in the air |
| 2 | the cup catches the first ball |
| 3 | with the first ball in it, the cup's centre is more than 60 mm from where it was at that catch |
| 4 | the paddle strikes the second ball in the air |
| 5 | the cup catches the second ball, the first ball still in it |
| 6 | both balls lie in the basin, not touching the cup, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the first ball leaves the cup between its catch and the catch of the second ball;
  - a ball comes to rest anywhere but in the cup or the basin before state 6;
  - the arms or tools touch each other; the paddle or the cup touches anything but the balls and (the cup's underside)
    the start button; any other robot part touches anything;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a rolling or flying ball keeps moving while you think.
  Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- The start button: once pressed, it opens the first gate 0.25 s later and the second gate 3.83 s
  later, whatever has happened meanwhile; pressing it again does nothing until the operator re-arms the gates. Only the
  cup may press it.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, bring the cup and the paddle back near their start positions, the cup level and empty.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each hand (YAM linear gripper, closed on the tool's grip block) holds its tool by a grip block. The grippers stay closed on the tools for the whole trial
and are not part of your action.

Positions are in mm, in the world frame (`### Observations`: x along the table's front edge towards the right arm; y
away from the front edge; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (50, −420, 0),
  at the table's front edge, facing 60° from +x towards +y (towards (0.5, 0.87)); the right arm (the last 6) at
  (460, 80, 0), facing −x. At the start the right gripper points straight down; the TCPs (between the fingertips, on
  the tools' grip blocks) are at (21, −208, 341) and (390, −120, 90).
- **Paddle** (left): grey, flat, 140 mm long, 50 mm tall and 12 mm thick, about 130 g with its adapter.
  The paddle frame is its centre: x normal to its faces, y along its length, z along its height. It is fixed to the
  hand: paddle position = TCP position + R · (0.12, 0.14, 0.04) m, paddle orientation = TCP quaternion · (0, 1, 0, 0),
  where R is the rotation of the TCP quaternion. A side adapter runs from the grip block to the paddle's upper end. At
  the start the paddle's centre is at (140, −170, 200), its faces' normal horizontal along (0.83, 0.56, 0), its length
  rising along (−0.28, 0.41, 0.87) (quaternion (0.8282, 0.4782, 0.1462, 0.2532)).
- **Cup** (right): blue, about 170 g, an open square box, inside 140 × 140 mm, walls 55 mm high and 5 mm
  thick, floor 5 mm thick. The cup frame (the centre of the floor's top surface, z up out of the cup) is fixed to the
  hand: cup position = TCP position + R · (0.12, 0, 0.04) m, cup orientation = TCP quaternion · (0, 1, 0, 0). At the
  start the cup is level, its centre at (270, −120, 50), turned 180° (its adapter towards +x, its own base).
- **Lanes**: two straight sloping channels along x, at y = −90 (the first ball's) and y = 90 (the second's), each with a
  floor 70 mm wide between two walls 22 mm high. Each floor's centre line runs from (−220, y, 310) down to its open end
  at (60, y, 220). A gate, a grey shutter that lifts straight up, closes each lane at x = −160.
- **Balls**: 32 mm, about 12 g each, the first orange, the second green. At the
  start each rests on its lane's floor against its closed gate, its centre at about (−190, ±90, 317). Released, a ball
  rolls down and leaves the lane's end at about 1 m/s.
- **Start button**: a red push button, 30 mm across, on a low grey box; its top at (270, −120, 40), 5 mm below the cup's
  underside at the start. It needs about 4 mm of travel and a few newtons.
- **Basin**: an open blue box standing on the table, inside 160 × 160 mm, walls 75 mm high above its 5 mm floor, centre
  at (300, 240).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −150 to 350, y −400 to
  200, z 180 to 500, or the right TCP outside x 100 to 500, y −300 to 400, z 75 to 450; that row and the rest of the
  call are dropped (`meta.stopped` says why). The right TCP's floor lets the cup's underside go 10 mm below the button's
  top.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d02-strike-catch-merge-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so it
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

**World frame**: x along the table's front edge towards the right arm (which faces -x), y away from the front edge, z
up; z = 0 at the table top; the origin on the table top, 420 mm towards +y and 50 mm towards -x from the left arm's
base, which stands at the front edge facing 60 deg from +x towards +y; length in m, angle in rad; quaternions wxyz.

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
