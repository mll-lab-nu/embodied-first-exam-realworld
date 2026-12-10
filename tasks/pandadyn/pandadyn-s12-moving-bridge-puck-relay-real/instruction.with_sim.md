# Moving bridge puck relay (real robot)

## Task
One real I2RT YAM arm stands at a table, with a paddle fixed to its gripper. When the robot starts, a kicker
sends a puck sliding along a short lane towards the paddle; beside the lane a bridge keeps turning, and a gate across a
second lane, the exit lane, keeps opening and closing. In this order:
1. Strike the incoming puck with the paddle while it still slides fast, back towards the turning bridge.
2. Let the puck slide onto the bridge and from the bridge onto the exit lane.
3. Touch the puck with the paddle on the exit lane.
4. Let the paddle come away from the puck, then strike it again.
5. Send the puck through the gate's doorway while the gate is wide open, without touching the gate, and on across the
   goal line in front of the backstop, not touching the paddle and with the gate still open.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **The start**: the scene starts moving at your first control step (the first row of your first `/submit`, even a row
  that holds still): the kicker kicks the puck, the bridge starts turning and the gate starts its cycle, and a green
  lamp lights. This is the robot's first motion; the 30 s count from it.
- **Touch**: the paddle touching the puck. Only the paddle may touch anything, and only the puck.
- **Gate angle**: 0° closed (the leaf across the exit lane), 83° fully open. Two lines drawn on the exit lane from the
  hinge mark 57° (1.0 rad) and 11° (0.2 rad).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle's first touch on the puck, while the puck slides at 0.25 m/s or faster (over the 0.1 s before the touch) |
| 2 | after touching the bridge, the puck is on the exit lane and no longer touches the bridge |
| 3 | the paddle touches the puck |
| 4 | after a gap between the paddle and the puck (at least one video frame in which they do not touch), the paddle touches the puck again |
| 5 | the puck's centre crosses the doorway line x = 370 heading +x, within 55 mm of y = 120, with the gate open at least 57°; after that its centre crosses the goal line x = 480 heading +x, within 45 mm of y = 120, not touching the paddle, with the gate open more than 11° |

The task succeeds when state 5 is complete within 30 s of the start. What the robot does after that is not judged.

- **Failure**:
  - the paddle's first touch on the puck comes when the puck slides slower than 0.25 m/s (or has stopped);
  - the puck touches the gate; its centre crosses the doorway line (within 55 mm of y = 120) while the gate is open
    less than 57°; it crosses the goal line touching the paddle or with the gate open 11° or less;
  - the puck falls off the table;
  - any part of the robot other than the paddle touches anything, or the paddle touches anything but the puck (the
    lanes, the bridge, the kicker, the gate, the backstop, the table);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the start;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; the puck, the bridge and the gate keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode starts at its own first control step, and its 30 s count from then. On `/reset` the robot moves
  to its start pose with all joints together, on a straight line in joint space at half the speed limits, with no
  regard for obstacles; if the safe area stops that move, the whole trial is void. Before you call it, lift the paddle
  clear of the lanes, the gate and the backstop (TCP at z = 200 or higher).
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Positions are in mm, in the world frame (`### Observations`: x to the arm's right, y forward (away from the arm), z
up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (100, −300, 0), facing +y. The TCP (`tcp_pose`: the point between the fingertips, 130 mm beyond
  the flange) starts at (−10, −78, 140), the gripper pointing straight down. The gripper stays open and is not part of
  the action.
- **Paddle**: a printed paddle clamped to the gripper housing, about 180 g with its holder: a flat matte black plate 100 mm wide,
  50 mm tall and 12 mm thick. Its centre is at TCP + R · (120, 0, 40), where R is the rotation of the TCP quaternion;
  its faces are normal to the TCP's x axis and its width runs along the TCP's y axis. A grey holder runs from the back
  of the paddle, between the open fingers, to the gripper. At the start the paddle is upright, its faces normal to x,
  its centre at (−130, −78, 100), its lower edge at z = 75, above the puck's path; the holder trails on its +x side.
- **Source lane**: a white low-friction lane, x −220 to 60, y −130 to −45, top at z = 34.
- **Puck**: an orange square block, 44 × 44 mm and 24 mm tall, about 35 g, starting at rest on the
  source lane with its centre at (35, −78), its +x face 3 mm from the lane's end. A grey kicker arm stands just
  behind it (+x side), on a pivot at (70, −150). At the start the kicker swings a quarter turn and kicks the puck
  along −x at about 550 mm/s; it then lies beside the source lane (along y = −150, from x −50 to 70), out of the
  puck's way. Left alone, the puck slows down and stops after about 207 mm; it slides at
  0.25 m/s or faster only for its first 164 mm (about
  0.4 s).
- **Bridge**: a blue platform 200 × 100 mm, top at z = 32, turning about a vertical axis at (180, −50), clockwise
  seen from above, at 0.35 rad/s (a quarter turn in 4.5 s) from the start. At the start its long side lies along x
  (x 80 to 280, y −100 to 0), in line with the source lane; after a quarter turn its end near the source lane has
  swung round to the exit lane.
- **Exit lane**: a white low-friction lane, x 90 to 530, y 65 to 175, top at z = 30; its centre line is y = 120. The
  surfaces step down 2 mm at each hand-off: source lane 34, bridge 32, exit lane 30.
- **Gate**: a yellow leaf, 120 mm long, 55 mm tall and 12 mm thick, with a small red block on top of its free end, on a
  vertical hinge at (370, 180) on the exit lane's +y edge; its lower edge clears the lane by 1.5 mm. Closed, it lies
  across the lane on the doorway line x = 370; it opens by turning its free end towards +x. From the start it repeats
  a 2.6 s cycle: it opens to 83° (1.45 rad) in 0.3 s, stays open 0.6 s, closes in 0.6 s and stays closed 1.1 s.
- **Goal line**: x = 480, drawn across the exit lane. A dark grey backstop, x 530 to 550, y 50 to 190, 80 mm tall,
  closes the lane's end.
- **Lamp**: the green start lamp stands on the table at (−200, 150).
- **Safe area**: the robot service does not run a row that would put the TCP outside x −330 to 580, y −230 to 260,
  z 90 to 400; that row and the rest of the call are dropped (`meta.stopped` says why). With the paddle upright its
  lower edge is 65 mm below the TCP.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s12-moving-bridge-puck-relay-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation,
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
`joint_position` (6): `i2rt-yam`'s joints in this order; rad; the gripper is not part of the action (it stays open; the
paddle is fixed to the gripper); controlled at 100 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `joint1` | -2.62 | 3.14 | 2.75 |
| 1 | `joint2` | 0 | 3.67 | 2.75 |
| 2 | `joint3` | 0 | 3.14 | 2.75 |
| 3 | `joint4` | -1.69 | 1.57 | 6.25 |
| 4 | `joint5` | -1.57 | 1.57 | 6.25 |
| 5 | `joint6` | -2.09 | 2.09 | 6.25 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 19 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–5 | rad, measured |
| `joint_vel` | 6–11 | rad/s, measured |
| `tcp_pose` | 12–18 | m + quaternion wxyz: the gripper's TCP (between the fingertips, 130 mm beyond the flange) in the world frame; the paddle's centre is at TCP + R (0.12, 0, 0.04) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 300 mm in front of the arm's base and 100 mm to its left; x to the arm's
right, y forward (away from the arm), z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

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
