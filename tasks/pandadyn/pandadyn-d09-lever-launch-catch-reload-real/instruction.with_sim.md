# Lever launch, catch and reload (real robot)

## Task
Two real I2RT YAM arms face each other across a table. The left arm carries a mallet, the right arm an open
cup with a ball in it. Between them stands a launcher: a lever with a small basket at one end and a sprung strike pad on
a side arm. Beside it a box slides back and forth on a rail by itself. Working together, in this order:
1. Pour the ball from the cup into the launcher's basket, then move the cup well clear of the launcher.
2. Strike the pad (or the lever) with the mallet so that the ball flies up out of the basket.
3. Catch the ball in the cup.
4. Load it into the basket again and move the cup clear again.
5. Launch it again with the mallet.
6. Get the ball into the sliding box while the box is moving, and let it ride there.

The mallet must never touch the ball. All six must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute where the cup is.
- **Load**: the ball rests in the basket, not touching the cup, with the lever lying on its rest stop (level), for 0.5 s.
- **Clear**: the cup's floor centre (the cup point, Robot Interface) is more than 160 mm from the clear point
  (0, 0, 180), 38 mm above the centre of the basket's floor.
- **Launch**: the mallet strikes the strike pad or the lever, and the ball flies up free of everything, its centre
  rising above z = 200 (about 40 mm above where it rests in the basket).
- **Catch**: after a launch, the ball drops into the cup from above its rim, without touching the table on the way, and
  stays in the cup (it may roll inside) for 0.5 s.

The judges look for these six states, in this order:

| State | Condition |
|---|---|
| 1 | a load; after it, the cup clear |
| 2 | after state 1: a launch |
| 3 | a catch |
| 4 | a load again; after it, the cup clear |
| 5 | after state 4: a launch |
| 6 | the ball lies in the sliding box (inside its walls, on its floor, moving with the box) while the box moves faster than 20 mm/s, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the mallet touches the ball, at any time;
  - the cup touches anything but the ball, the lever and the strike pad (for example the launcher's stand, the sliding
    box or the table); the mallet touches anything but the lever and the strike pad; any other part of a robot touches
    anything; the two arms or their tools touch each other;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a flying ball keeps flying and the box keeps sliding while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- The sliding box runs all the time, from before the episode starts; where it is in its cycle when you start is not
  fixed. Watch it on the cameras: your 30 s start only at your first motion, so you may watch the box before you move.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if that move would leave the safe area it is stopped and the whole trial is void. Before you call it, bring the
  cup back level, near its start, and lift the mallet clear of the launcher, near its start.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each arm's tool is screwed to the housing of its gripper (I2RT linear two-finger gripper), and the tool's adapter runs
between the open fingers. Both grippers stay fully open for the whole trial: the driver ignores the two gripper values of your
action (send any value from 0 to 0.094).

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base at (−220, −280, 100), on a block that rises
  100 mm above the table, facing +x; the right arm (`yam-1`, the last 7) at (480, 260, 0) on the table, facing −x. Each
  TCP is between its fingertips, 130 mm beyond the flange; the fingers close along the TCP's y axis. At the start both
  TCPs point straight down (TCP x along world +x for the left arm, −x for the right) at (40, −300, 295) and
  (260, 160, 200).
- **Mallet** (left arm): a solid block, 50 × 50 × 30 mm (along the tool's x, y, z), about 200 g with its adapter. Its
  centre is fixed to the hand: mallet centre = TCP position + R · (0.12, −0.13, 0.075) m, where R is the rotation of the
  TCP quaternion; with the TCP pointing straight down the mallet hangs 120 mm ahead of the TCP, 130 mm to its +y side
  and 75 mm below it, its faces along the world axes. The adapter: from between the fingers a 12 mm square post goes
  down to 29–41 mm above the mallet's centre, a bar runs forward from there to above the mallet, a cross bar runs along
  y, and a short post comes down onto the mallet's top near its −y edge. At the start the mallet's centre is at
  (160, −170, 220).
- **Cup** (right arm): an open-top square cup, inside 140 × 140 mm, walls 55 mm high and 5 mm thick, 5 mm floor, about
  200 g. The cup point (the centre of its inside floor) = TCP position + R · (0.12, 0, 0.04) m: with the TCP pointing
  straight down the cup is level, 120 mm ahead of the TCP and 40 mm below it. The adapter enters at the middle of the
  cup's back wall (the wall nearer the right arm's base): a 12 mm wide post stands 6 mm inside the wall from the floor up
  to 35 mm, and a bar sticks 12 mm into the cup 29–41 mm above the floor. At the start the cup point is at
  (140, 160, 160), level, and the ball lies on the cup's floor near its centre.
- **Ball**: orange, 36 mm, about 35 g, not bouncy.
- **Launcher**: a lever, about 80 g, turning on a hinge whose axis runs along y through (120, 0, 130).
  At rest it lies level on its rest stop; struck, its strike side goes down and its basket side flies up, until it
  lands on a rubber stop at about 1.2 rad. The beam is 50 mm wide and 16 mm thick and runs from x = 0 to x = 180. At its
  −x end sits the basket: inside 54 × 54 mm, walls 12 mm high above its floor, its floor's top centre at (0, 0, 142)
  (a resting ball's centre is at about z = 160). A strike arm, 36 mm wide, runs from the beam at x = 142 to 178 along −y
  to y = −105; above its end, the strike pad (36 × 50 mm, 12 mm thick, red) sits on a spring, its top at z = 181,
  centred at (160, −105); pushed down it gives about 30 mm before it presses on the arm. The stand under the hinge (a
  pedestal on the table at about x 88 to 146, y −26 to 26, with a 130 × 130 mm foot plate) is not part of the lever.
- **Sliding box**: green, open-top, inside 150 × 150 mm, walls 60 mm high and 5 mm thick, floor top at z = 25,
  centred on x = 280. It runs along y on a rail by itself, all the time: its centre's y = −30 + 200 · sin(φ) mm, the
  phase φ growing at 0.2 rad/s (one cycle in 31.4 s, at most 40 mm/s, at the middle of its travel). It moves faster than
  20 mm/s while its centre is between y = −203 and y = 143 (two red marks beside the rail). Its rail lies on the table
  along x = 280 from y = −360 to 300, with the drive at the −y end.
- **Clear point**: (0, 0, 180); after each load the cup point must get more than 160 mm away from it.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −60 to 200, y −400 to −100,
  z 190 to 450, or the right TCP outside x −150 to 350, y −20 to 350, z 120 to 450; that row and the rest of the call
  are dropped (`meta.stopped` says why). If the two TCPs come closer than 250 mm, the driver stops both arms and the
  episode ends as a failure.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d09-lever-launch-catch-reload-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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

**World frame**: origin on the table top, 220 mm in front of the left arm's base and 280 mm to its left; x from the left
arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top (the left arm's base stands on a 100
mm block); length in m, angle in rad; quaternions wxyz.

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
