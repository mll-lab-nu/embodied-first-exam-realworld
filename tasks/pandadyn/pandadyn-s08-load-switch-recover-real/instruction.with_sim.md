# Load, switch and recover (real robot)

## Task
One real I2RT YAM arm with an I2RT linear gripper (parallel, 94 mm stroke) stands at a table with two belts.
A short conveyor carries a small cube (the part) under the gripper; a wide, slow lane belt carries an open cart
towards a switch, a pivoting blade that sends the cart into one of two lanes. First press the start button with a
fingertip: it starts both belts. Then, in this order:
1. Grip the part with both fingers while it still rides the conveyor, and lift it about a hand's width.
2. Drop it into the moving cart and let go, without stopping the cart.
3. Before the cart reaches the switch, push the switch over with a finger so that it sends the cart into the lane
   nearer to you; it must stay there.
4. Let the switch turn the cart into that lane.
5. Grip the part again, lift it out of the cart and hold it up, clear of the cart, before the cart runs far down the
   lane.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and three more that you never see) and from the
robot's own record of its TCP and gripper (the `tcp_pose` and `joint_pos` states).
- **Gripped**: both fingers hold the part.
- **The cart's centre** is the middle of its floor's top surface; the judges read its y against marks on the near
  lane's outer guide.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the part is gripped while it still rides the conveyor (its centre not yet past the conveyor's end); then, still gripped, its centre is above z = 200 |
| 2 | the part is let go (no finger touches it) and lies in the cart, while the cart moves with the belt |
| 3 | after state 2, a finger touches the blade or its handle; then the blade stands turned by at least 29° (0.5 rad) with its tip towards +x, and stays still there, while the cart's centre is still before y = 105 |
| 4 | the cart has touched the blade and passed it on its −x side, into the near lane; its centre is past y = 230 |
| 5 | after state 4, for 1 s: the part gripped, its centre at least 100 mm above the cart's floor (z ≥ 145), not touching the cart; the cart's centre still before y = 430 |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged, but hold state 5 for at least 1 s before you call `/finish` or let go.

- **Failure**:
  - the cart touches the blade, or its centre passes y = 105, before state 3;
  - before state 4, the cart stops moving with the belt (held, pushed back or blocked) for more than 0.1 s;
  - after state 2, the part falls out of the cart onto the belt or the table before state 5;
  - the cart's centre passes y = 430 before state 5 is complete;
  - any part of the robot touches anything but the start button's cap, the part, the cart, and the blade with its
    handle (only the fingers may touch those);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and the belts keep running while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- The belts start when the start button is pressed, and stop 40 s later; nothing else starts them. The 30 s count
  from the robot's first motion (the arm's or the gripper's), not from the press.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles, and the
  gripper opens fully on the way, so anything it holds falls; if the safe area stops that move, the whole trial is
  void. Before you call it, put the part down, open the gripper and lift the hand to z = 200 or higher.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−290, 60, 0) on the table top, facing +x. At the start the TCP (between the fingertips, 130 mm
  beyond the flange) is at (−130, −130, 200), the gripper pointing straight down, the fingers closing along y and
  fully open (94 mm). The gripper value is the opening between the fingers in m; a target narrower than the part grips
  it with the gripper's own force (up to about 50 N, the default force limit of I2RT's SDK; I2RT publishes no rated
  gripping force).
- **Part**: an orange cube, 36 mm, about 35 g. At the start it rests on the conveyor,
  its centre at (−160, −180, 133).
- **Conveyor**: a grey belt 80 mm wide along y, its centre line at x = −160, its top at z = 115, from y = −255 to its
  end at y = −5. From the press of the start button it carries the part towards +y at about
  80 mm/s: the part's centre reaches the end about 2.2 s later,
  and the part falls off. The conveyor's frame fills x −210 to −110, y −270 to 10, from z = 80 up to the belt; it
  stands on two legs at (−230, −260) and (−230, −60).
- **Lane belt**: a wide flat belt, its top at z = 30, from x −170 to 170 and y −500 to 560, between two side guides
  (inner faces at x = ±170, tops at z = 70). From the press it runs towards +y at about 40 mm/s
  and carries the cart.
- **Cart**: a blue open box, outside 140 (x) × 120 (y) mm, walls 5 mm, its floor's top at z = 45 and its walls' tops
  at z = 57, about 160 g, loose on the belt. Its centre starts at (0, −410, 45). Two guide walls (inner
  faces at x = ±75, y −320 to −120, tops at z = 70) keep it in the middle of the belt; from y = −120 on it runs free.
- **Switch**: a yellow blade, 140 mm long and 12 mm thick, from z = 32 to 58, which turns about a vertical axis at
  (0, 300) at its downstream end. At the start it is straight along y, its tip at (0, 160). An orange handle block,
  32 (x) × 24 (y) mm, its top at z = 82, sits on the tip. The blade turns stiffly (it stays where it is pushed), at
  most 34° (0.6 rad) either way, against stops at its axis. With its tip turned towards +x it sends the cart into the
  near lane (−x); straight, it stops the cart at its tip.
- **Lanes**: beyond the axis a divider (x −6 to 6, y 312 to 560, top at z = 70) splits the belt into the near lane
  (x −170 to −6) and the far lane (x 6 to 170); a bar across the belt at y = 560 stops the cart. The marks on the near
  lane's outer guide are at y = 105, 230 and 430.
- **Start button**: a black 20 mm square post at (−235, −160) with a red round cap, 30 mm across, on top, its top at
  z = 140. Pressing the cap down about 3 mm (with less than 3 N) starts the belts.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −260 to 120, y −450 to 450,
  z 50 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s08-load-switch-recover-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so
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
res = r.submit("joint_position", A, dt=0.01)  # A: (T, 7) joint targets; returns when the motion is done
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
| `POST /submit` | `type`, `actions` (T × 7), `dt`, `interpolate`, `cameras`, `video_fps`; a hold chunk: `type`, `interpolate: "hold"`, `seconds` | `meta`, `frames` |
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
`joint_position` (7): `i2rt-yam`'s joints in this order; rad; gripper: opening between the fingertips in m, 0 = closed
.. 0.094 = open; controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `joint2` | 0 | 3.67 | 2.75 |
| 2 | `joint3` | 0 | 3.14 | 2.75 |
| 3 | `joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `joint6` | -2.09 | 2.09 | 6.25 |
| 6 | `gripper` | 0 | 0.094 | 0.1 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 20 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–6 | rad, measured; the last value is the gripper opening in m |
| `joint_vel` | 7–12 | rad/s, measured |
| `tcp_pose` | 13–19 | m + quaternion wxyz: the gripper's TCP (between the fingertips, 130 mm beyond the flange) in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 290 mm in front of the arm's base and 60 mm to its right; x forward (away from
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
