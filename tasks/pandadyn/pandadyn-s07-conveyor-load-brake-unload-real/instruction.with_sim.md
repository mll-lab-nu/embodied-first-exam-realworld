# Conveyor load, brake and unload (real robot)

## Task
One real I2RT YAM arm with its linear two-finger gripper (parallel, 94 mm stroke) stands at a table.
A small part lies on a belt conveyor, and a carriage stands on a straight rail beside it; both start moving by
themselves when the robot first breaks a light beam over the belt. In this order:
1. Grip the part with both fingers while it is still riding the running belt, and lift it.
2. Set the part on the running carriage's tray and let go of it while the carriage is still running.
3. Grip the carriage's upright handle with both fingers, so that the carriage stops, the part still on its tray.
4. Grip the part again and lift it off the carriage.
5. Set the part down in a small open box (the dock), near its centre, and leave it there at rest.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP and gripper (the `tcp_pose` and `joint_pos` states).
- **Gripped**: both fingers touch the object and hold it.
- **Lifted**: the part gripped and the TCP at z = 155 or higher.
- **At rest**: moving less than 5 mm in 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the part gripped while it rides the running belt (it moves with the belt until the fingers close on it), then lifted |
| 2 | the part rests on the carriage's tray and no finger touches it, while the carriage is still running |
| 3 | both fingers grip the handle, and touch nothing else of the carriage; the carriage has stopped; the part is on the tray within 70 mm of the tray's centre in x and in y; for 1 s |
| 4 | the part gripped again and lifted, touching nothing but the fingers |
| 5 | the part rests on the dock's floor, its centre within 40 mm of the dock's centre (inside the circle drawn there), no finger touching it, at rest for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the carriage reaches the end of its rail (its light turns red) before state 4;
  - the part falls off the carriage, out of the fingers or onto the table at any time after state 1;
  - after the carriage has stopped, the hand pushes or pulls it along its rail;
  - any part of the robot touches the belt, the conveyor, the start beam's post or arch, the rail, the dock or the
    table (only the fingers may touch anything, and only the part and the carriage's tray and handle);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; once started, the belt and the carriage keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion (the arm's or the gripper's). On `/reset` the robot moves to
  its start pose with all joints together, on a straight line in joint space at half the speed limits, with no regard
  for obstacles, and the gripper opens to 48 mm on the way, so anything it holds falls; if the safe area stops that
  move, the whole trial is void. Before you call it, set the part down, open the gripper and lift the TCP to z = 200 or
  higher.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−480, 0, 0), facing +x. At the start the TCP (the point between the fingers, 130 mm beyond the
  flange) is at (−260, −200, 150), with the gripper pointing straight down; the fingertips reach 17 mm below the TCP.
  The fingers close along y and start 48 mm apart. The gripper value is the opening between the fingers (0 to 0.094 m);
  a target narrower than the object grips it with a steady force of 8–15 N.
- **Conveyor**: a dark belt, 100 mm wide, running along y with its top at z = 74; it carries from y = −330 to y = −70,
  its centre line at x = −260. Its frame spans x −340 to −180. Past y = −70 the part falls off the belt's end.
- **Part**: an orange cube, 36 mm, about 35 g. At the start it lies still on the belt, its
  centre at (−260, −260, 92), its faces along the axes.
- **Start beam**: an invisible light beam along the belt's centre line (x = −260) at z = 122, between a post at the
  belt's upstream end (y = −355) and an arch just past its downstream end (y = −25, legs at x = −340 and −180, top
  bar 130 mm high). The belt and the carriage stand still until something first breaks the beam; from that moment on
  they run by themselves, whatever the robot does: the belt carries the part towards +y at 80 mm/s
  (for 8 s, then it stops), and the carriage runs towards +y at 35 mm/s. Lowering the fingertips
  below z = 122 anywhere over the belt breaks the beam; at the start they are 11 mm above it. The part passes under the
  beam.
- **Carriage**: on a straight rail along y at x = −40. A blue open tray, inside 170 (x) × 110 (y) mm, its floor top at
  z = 64, walls 9 mm high (rim at z = 73) and 5 mm thick. An upright grey handle stands at the tray's −x end, 6 mm
  from its wall: x −164 to −136 (28 mm), 36 mm wide along y, centred on the carriage, from z = 61 to 137. At the start
  the carriage's centre is at y = −157. When both fingers press the handle's two side faces (its ±y faces), the handle
  senses the grip and the carriage's drive stops it within 0.1 s and keeps it there for the rest of the episode; the
  hand must come to rest with it. Otherwise the drive stops it at the end of the rail, with its centre at y = 290, and
  its light turns red.
- **Dock**: a blue open box, inside x −365 to −235 and y 160 to 280 (centre (−300, 220)), walls 5 mm, floor top at
  z = 15, rim at z = 55. A circle of radius 40 mm around its centre is drawn on its floor.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −380 to 100, y −380 to 340,
  z 25 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s07-conveyor-load-brake-unload-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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
| `tcp_pose` | 13–19 | m + quaternion wxyz: the gripper's TCP (between the fingers, 130 mm beyond the flange; the fingertips reach 17 mm below it) in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `closeup` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |

**World frame**: origin on the table top, 480 mm in front of the arm's base; x forward (away from the arm), y to the
arm's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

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
