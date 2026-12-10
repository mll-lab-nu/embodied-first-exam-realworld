# Sliding receive, align and deliver (real robot)

## Task
One real I2RT YAM arm stands on a table and holds a shallow square tray, open on one side. A small cube waits at
the top of a slightly sloping, slippery lane; when a light beam under the tray is first broken, a latch lets the cube
go and it slides down the lane and off its end. Beside the lane a flat platform slides slowly to and fro on a rail,
started by the same beam. In this order:
1. Receive the cube on the tray as it slides off the lane.
2. With the tray kept level, move the tray so that the cube slides across it by itself to the staging mark, and comes to
   rest there.
3. Carry the cube on the tray through waypoint A, then waypoint B.
4. Bring the tray to the match point beside the moving platform and move along with the platform.
5. Put the cube onto the platform, so that it rests there, clear of the tray.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). Tray positions are those of the tray frame's origin (Robot Interface).
- **Rests on the tray**: the cube lies on the tray and moves less than 5 mm relative to the tray.
- **Level**: the tray's z axis is within 2.1° of vertical.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube, having slid off the lane's end, rests on the tray, not touching the lane, its centre at x > 120, for 0.3 s |
| 2 | after the tray has accelerated horizontally at more than 0.54 m/s² (the TCP), and the cube has slid more than 25 mm on the tray from where it rested in state 1, the cube rests on the tray with its centre within 14 mm of the staging mark, for 0.5 s; the tray stays level from the end of state 1 to the end of state 2 |
| 3 | with the cube on the tray, the tray comes within 22 mm of waypoint A (130, −50, 130), and later within 22 mm of waypoint B (220, −120, 130) |
| 4 | with the cube on the tray, the tray is within 12 mm of the match point (the platform's centre + (340, 0, 8), on its top surface: z = 98) while its velocity differs from the platform's by less than 50 mm/s |
| 5 | the cube lies on the platform, not touching the tray, its centre within 70 mm of the platform's centre in x and in y, and moves less than 5 mm relative to the platform, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - from the end of state 1 to the end of state 4, the cube leaves the tray (its centre more than 15 mm below the tray
    floor or more than 110 mm from the tray's centre in x or in y);
  - the cube falls to the table, or out of the scene, at any time;
  - any part of the robot touches anything other than the cube (the tray may touch only the cube): the lane, the latch,
    the platform, its rail, the beam posts, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a sliding cube keeps sliding and the platform keeps moving
  while you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least
  one control period of real time, often a little more (the robot service also records every step), so time the 30 s
  with a clock, not by counting steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the latch opens and the platform
  starts, as Robot Interface says; neither can be started again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the tray back level, near its start
  position, clear of the lane and the platform.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The hand (linear 4310 parallel gripper) holds the tray's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).

Positions are in mm, in the world frame (`### Observations`: x to the robot's left, along the lane towards its exit; y
towards the robot; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−50, 280, 0) on the table top, facing −y. At the start the tray is level, its frame's origin at
  (240, −60, 100), and the gripper points straight down; the TCP (between the fingertips) is at (120, 60, 140).
- **Tray**: blue, floor 190 × 190 mm and 5 mm thick, inside 180 × 180 mm, walls 30 mm high and 5 mm thick on its +x, +y
  and −y sides, open (no wall) on its −x side; its floor is covered with a slippery film; about 150 g with
  its adapter. Its frame's origin is the centre of the floor's top surface (z up, x and y along the walls). The staging
  mark is a circle drawn on the floor around the point (30, 0) of the tray frame. A dark-grey adapter joins the tray to
  the hand: a post on the middle of the +y wall (rising 6 mm above it, 6 mm into the tray), a bar from there to tray
  frame (0, 120, 35), and a bar along −x to a grip block that the fingers hold. The tray's frame is fixed to the hand:
  origin = TCP position + R · (0.12, 0.12, 0.04) m, where R is the rotation of the TCP quaternion; the tray's x axis is
  the TCP's x axis and its z axis is opposite to the TCP's.
- **Cube**: orange, 36 mm, about 35 g, slippery faces. At the start it rests on the
  lane, its centre at (−230, 3), held by the latch flap on its +x side.
- **Lane**: orange, 110 mm wide (y −55 to 55), from x = −258 (its high end, with an end wall) to x = 102 (its exit
  edge, top surface at z = 75), sloping down towards +x by about 6°; slippery top; two 8 mm guide strips keep the cube
  on the line y = 3 until x = 60. Released, the cube slides down by itself and leaves the exit edge at about 0.45 m/s,
  about 1.5 s after the beam fires.
- **Beam**: an invisible light beam along y, from (300, −300, 85) to (300, 100, 85), between two black posts (20 × 20 mm,
  110 mm tall) at its ends; it runs 10 mm under the tray's floor at the start.
- **Platform**: blue, 280 (x) × 160 mm, top surface at z = 90, on a carriage that slides along x on a rail at y = −160
  (rail and carriage below z = 70). Its centre is the centre of its top surface. Until the beam fires it stands still,
  its centre at (−309.2, −160). From the moment the beam fires (t = 0) its centre is at x = −309.2 + 200 sin(0.2 t) mm
  (t in s): it starts towards +x at 40 mm/s, reaches x = −109.2 at about 7.9 s, and turns back. The match point is
  thus at x = 30.8 + 200 sin(0.2 t), y = −160, z = 98.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −650 to 450, y −250 to 350,
  z 70 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s05-sliding-receive-align-deliver-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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

**World frame**: the simulation's own: origin on the table top, 280 mm in front of the arm's base and 50 mm to its left;
x to the arm's left (along the feed lane, towards its exit), y towards the arm, z up; z = 0 at the table top; length in
m, angle in rad; quaternions wxyz.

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
