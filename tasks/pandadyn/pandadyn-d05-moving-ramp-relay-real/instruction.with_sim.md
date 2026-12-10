# Moving ramp relay (real robot)

## Task
Two real I2RT YAM arms face each other across a table: the left one holds an open square cup with a ball in
it, the right one a straight open channel. Working together, in this order:
1. Pass the ball from the cup into the inlet half of the channel.
2. Let it run out of the channel's outlet end while the outlet is moving briskly, and catch it again in the cup after
   it has flown free.
3. Do this a second time with the channel held at a clearly different angle from the first time.
4. Put the ball into the raised basin.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the cup's centre, the channel's frame and the
outlet's speed as in Robot Interface.
- **Into the inlet half**: the ball, no longer touching the cup, touches the channel at more than 45 mm from the
  channel's middle towards its inlet end.
- **Moving exit**: the ball leaves the channel over its outlet end while that end moves at 100 mm/s or more.
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the ball goes from the cup into the channel's inlet half |
| 2 | it leaves by the outlet end with the outlet moving at 100 mm/s or more |
| 3 | the cup catches it |
| 4 | it goes into the channel's inlet half again, the channel turned by at least 17° (0.3 rad) from its orientation at state 1 |
| 5 | it leaves by the outlet end with the outlet moving at 100 mm/s or more |
| 6 | the cup catches it; then the ball lies in the basin, not touching the cup, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the outlet while the outlet moves slower than 100 mm/s, or leaves the channel any other way than
    over its outlet end;
  - the ball touches the table, the floor or any robot part other than the cup and the channel, or comes to rest
    anywhere but in the cup, the channel or the basin;
  - the arms touch each other; the cup and the channel touch each other or anything but the ball; any other robot part
    touches anything;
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
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, bring the cup and the channel back level, near their start positions, with nothing in
  them.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each hand (YAM linear gripper, closed on the tool's grip block) holds its tool by a grip block. The grippers stay closed on the tools for the whole trial
and are not part of your action.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (the first 6 action values) has its base on the table top at (−360, −80, 0), facing +x; the
  right arm (the last 6) at (500, 140, 80), on an 80 mm riser block, facing −x. At the start both grippers point
  straight down; the TCPs (between the fingertips, on the tools' grip blocks) are at (−227, −152, 110) and
  (240, 120, 190).
- **Cup** (left): blue, about 170 g, an open square box, inside 140 × 140 mm, walls 55 mm high and 5 mm
  thick, floor 5 mm thick. The cup frame (the centre of the floor's top surface, z up out of the cup) is fixed to the
  hand: cup position = TCP position + R · (0.12, 0, 0.04) m, cup orientation = TCP quaternion · (0, 1, 0, 0), where R
  is the rotation of the TCP quaternion. At the start the cup is level, its centre at (−150, −60, 70), turned 50° from
  +x towards +y (quaternion (0.90631, 0, 0, 0.42262); its adapter points away from the channel).
- **Channel** (right): grey, straight, open at both ends and on top, 280 mm long; its floor 72 mm wide and 8 mm thick
  between two walls 40 mm high and 8 mm thick; about 190 g with its adapter. The channel frame is the
  centre of the floor's top surface: x along the channel (the +x end is the outlet, the −x half the inlet side), y
  across it, z up. A side adapter holds it at the middle of one wall: channel position = TCP position + R · (0.12, 0.20,
  0.04) m, channel orientation = TCP quaternion · (0, 1, 0, 0); its outlet end (the middle of the floor's outlet edge) =
  TCP position + R · (0.26, 0.20, 0.04) m. At the start the channel is level, across the table, its frame at
  (40, 0, 150), its outlet end towards −y at (40, −140, 150) (quaternion (0.70711, 0, 0, −0.70711)).
- **Ball**: orange, 36 mm, about 35 g, not bouncy. At the start it rests on the cup's
  floor, its centre at about (−146, −67, 89).
- **Basin**: an open blue box on four posts, inside 150 × 150 mm, its floor's top 80 mm above the table and its rim
  140 mm, centre at (−160, 300).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −450 to 150, y −350 to
  350, z 80 to 450, or the right TCP outside x −50 to 450, y −250 to 350, z 120 to 450; that row and the rest of the
  call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d05-moving-ramp-relay-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so it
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

**World frame**: origin on the table top, 360 mm in front of the left arm's base and 80 mm to its left; x from the left
arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top (the right arm's base stands on an 80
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
