# Shared tray transport and discharge (real robot)

## Task
Two real I2RT YAM arms face each other across a table, each holding a support fork; the two forks
hold one tray between them, with a ball in it. Working together, in this order:
1. Hold the tray steadily, both forks supporting it.
2. Carry it through waypoint A, then waypoint B, both forks supporting it.
3. After B, bring the ball to rest near the tray's centre and hold it there.
4. Move the tray to the exit point beside a basin, both forks still supporting it.
5. Tip the ball out of the tray so that it comes to rest in the basin.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the tray's centre as in Robot Interface.
- **Shared support**: each tab rests in its fork's cradle (it may slide inside it); neither tab has left its cradle.
- **Ball centred**: seen from above, the ball's centre is within 45 mm of the tray's centre (inside the drawn circle).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | shared support, the ball in the tray, for 1 s |
| 2 | with shared support, the tray's centre has passed within 25 mm of A, then within 25 mm of B |
| 3 | after state 2, with shared support: the ball is centred and does not roll (moves less than 5 mm relative to the tray) for 1 s |
| 4 | with shared support, the tray's centre is within 40 mm of the exit point (horizontally) |
| 5 | the ball lies in the basin, does not touch the tray, and does not move for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the tray before state 4, or lands anywhere but the basin;
  - the tray falls out of a fork, or the tray's centre goes below z = 45 at any time;
  - the arms or forks touch each other; any part of a robot other than the forks touches the tray or the ball; a part
    of a robot or a fork touches the basin or the table;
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
  other; if the tray is still on the forks it may fall, and if the safe area stops that move, the whole trial is void.
  Before you call it, bring both forks back level, near their start positions.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each hand (YAM linear gripper, closed on the fork's grip block) holds a support fork, a small open cradle.
The grippers stay closed on the forks for the whole trial and are not part of your action.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (−450, −150, 0),
  facing +x; the right arm (the last 6) at (590, 150, 0), facing −x. At the start both grippers point straight down;
  the TCPs (between the fingertips, on the forks' grip blocks) are at (−195, −20, 136) and (335, −20, 134).
- **Forks**: each a square cradle, inside 70 × 70 mm, with a 5 mm floor and 18 mm walls on three sides, open towards
  the other arm. The fork point (the centre of the cradle floor's top surface) is fixed to the hand: fork point = TCP
  position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP quaternion. At the start the fork points are at
  (−75, −20, 96) and (215, −20, 94), the cradle floors level: the right one is 2 mm lower, so that the tray slopes
  slightly towards +x.
- **Tray**: blue, about 250 g, inside 200 (x) × 240 (y) mm, walls 5 mm, rim 9 mm above its floor; a 90 mm
  circle is drawn on the floor around its centre. A tab, 60 mm wide and 8 mm thick, sticks out 44 mm from the middle
  of each 240 mm side, its bottom 4 mm below the tray floor's top. Each tab lies loose in one cradle. The tray's centre
  (the centre of its floor's top surface) is the midpoint of the two fork points, 4 mm higher; at the start it is at
  (70, −20, 99).
- **Ball**: orange, 36 mm, about 30 g. At the start it lies on the tray floor against the
  middle of the +x wall (the right arm's side), leaning on the rim's top edge, its centre at about
  (154.4, −20, 117).
- **Basin**: a blue open box standing on the table on the tray's −y side, inside x −30 to 170 and y −350 to −150
  (centre (70, −250)), walls 5 mm, inner floor top at z = 5, rim at z = 50. Seen from above, its +y wall lies under the
  tray's −y wall at the start.
- **Goal points** for the tray's centre (nothing marks them): waypoint A (120, −60, 130) and waypoint B (20, 80, 130),
  each a sphere of radius 25 mm; the exit point (70, 0), within 40 mm horizontally, at any height.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −350 to 0 or the right TCP
  outside x 140 to 520, or either TCP outside y −200 to 200 or z 70 to 400; that row and the rest of the call are
  dropped (`meta.stopped` says why). The safe area does not keep the forks off the basin or the table. If the two TCPs
  come closer than 400 mm, the driver stops both arms and the episode ends as a failure.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d04-shared-tray-transport-discharge-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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

**World frame**: origin on the table top, 450 mm in front of the left arm's base and 150 mm to its left; x from the left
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
