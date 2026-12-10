# Moving fixture unlock (real robot)

## Task
Two real I2RT YAM arms face each other across a table. A small fixture with a ball locked inside stands on
a post; the right arm carries a square peg. Working together, in this order:
1. Grip the fixture by its handle with the left gripper and lift it off its stand.
2. While the fixture is still moving, push the peg into the fixture's socket.
3. Press the latch button inside the socket down with the peg until the gate opens.
4. Pull the peg back out, the left hand still holding the fixture.
5. Let the ball run out of the outlet into the top of the chute, down the chute and into the basin at its foot.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their joints and TCPs, from which they compute the peg's tip and, while the left gripper holds it, the
fixture's position.
- **Gripped**: both left fingers hold the fixture by its handle (or its body), not by the latch.
- **Depth**: how far the peg's tip is below the socket's mouth.
- **Lined up**: at the moment the ball's centre passes the outlet, the outlet point lies over the first 60 mm of the
  chute's floor (measured down the chute from its upper end), within 8 mm of the chute's centre line and at most
  70 mm above its floor, and the fixture's channel points down the chute (within 15°, seen from above).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the fixture gripped, off its stand, its origin more than 18 mm from where it started, and moving |
| 2 | the fixture gripped and moving (faster than 3 mm/s), the peg's tip within 5 mm of the socket's axis at a depth of 10 to 35 mm, for 0.3 s |
| 3 | the peg presses the latch button down by more than 17 mm, so that the gate is open |
| 4 | the peg's tip more than 15 mm above the socket's mouth, the peg not touching the latch, the fixture still gripped |
| 5 | the ball, having left the fixture through the outlet while lined up, touches the chute after state 4, and then lies in the basin, at rest, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the fixture other than through the outlet while lined up (over a wall, over the top, or while the
    outlet is not lined up);
  - the fixture is dropped, or its origin goes below z = 40 at any time;
  - a finger touches the latch; the peg touches anything but the fixture, its latch and the ball; any other part of a
    robot touches anything (the stand, the chute, the basin and the table included); the arms touch each other;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a rolling ball keeps rolling while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and the left gripper opens to its start opening as the move begins (whatever it holds falls); if the safe area
  stops that move, the whole trial is void. Before you call it, set the fixture down (on its stand or on the table),
  let go of it, and raise the peg well above the fixture.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The left gripper (I2RT YAM linear gripper) has no tool; its value in the action is the opening between its fingertips.
The right gripper carries the peg, fixed to the gripper's housing; the peg's adapter runs between the open fingers.
That gripper stays fully open for the whole trial: the driver ignores the right gripper value of the action.
Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force. Held by its handle, the fixture's centre of mass is about 110 mm ahead of the fingers.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−400, −20, 0), facing
  +x; the right arm (`yam-1`, the last 7) stands on a 150 mm riser, its base at (360, 300, 150), facing −x. At the
  start both grippers point straight down. The left TCP (between the fingertips) is at (−172, −50, 185), its fingers
  closing along y and open 32 mm, 26 mm above the top of the fixture's handle. The right TCP is at (80, 250, 320).
- **Peg** (right tool): a square rod, 16 × 16 mm, 70 mm long, hanging straight down when the gripper points down.
  Its tip = TCP position + R · (0.12, 0, 0.09) m, where R is the rotation of the right TCP quaternion; at the start the
  tip is at (80, 130, 230) and the peg's top at (80, 130, 300). A 12 mm bar joins the peg's top to the hand, between
  the open fingers.
- **Fixture** (about 165 g with its latch): its frame has its origin at the centre of the channel
  floor's top surface, x towards the outlet, z up. A channel 56 mm wide between two walls 12 mm thick and 45 mm high
  (x −68 to 68); its floor runs from x −70 to 20 and ends at the outlet. Behind it, a stem carries the handle, a block
  16 mm along x, 34 mm along y and 39 mm tall (x −120 to −104, from the floor's level up). Across the channel's end
  stands the orange gate (x 20 to 30, 20 mm tall), which holds the ball in; it is part of the latch, which slides
  straight down and is held up by a spring: pressed down by more than 17 mm, the gate is open. Beside the channel on
  the +y side, the socket: a square hole 28 × 28 mm, its axis at (20, 65), its mouth (top) 90 mm above the floor and
  30 mm deep. Below the socket lies the latch's orange button, its top 33 mm below the mouth. The outlet point is
  (30, 0, 0), at floor level just beyond the gate. At the start the fixture stands on a grey post, its origin at
  (−60, −50, 120), its x axis along +x, its floor sloping 1° down towards the gate.
- **Ball**: 32 mm, about 21 g, blue. At the start it lies on the fixture's floor against the gate.
- **Chute**: an open channel, 66 mm wide inside, walls 22 mm high; its floor's top runs from (65, 50, 62) at the upper
  end down to (225, 50, 45). **Basin**: an open box, inside 130 (x) × 120 (y) mm, walls 28 mm above its floor, centred
  at (270, 50), floor top at z = 5; the chute's lower end hangs over it.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −220 to 20, y −100 to 120,
  z 120 to 220, or the right TCP outside x 0 to 160, y 50 to 300, z 200 to 360; that row and the rest of the call are
  dropped (`meta.stopped` says why). With the right TCP at z 200 and the peg vertical, its tip is at z 110. If the two
  TCPs come closer than 150 mm, the driver stops both arms and the episode ends as a failure.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d11-moving-fixture-unlock-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so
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

**World frame**: origin on the table top, 400 mm in front of the left arm's base and 20 mm to its left; x from the left
arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top (the right arm's base stands on a 150
mm riser); length in m, angle in rad; quaternions wxyz.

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
