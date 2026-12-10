# Cube flip, chute run, downstream intercept and pocket delivery (real robot)

## Task
One real I2RT YAM arm stands on a table beside a short route and holds a small pusher blade. An orange cube
stands on a raised launch surface; past the surface's edge a chute runs down to a pocket on the table. In this order:
1. With a short push of the blade, tip the cube over so that its −x face (the one turned away from the chute, marked
   with a black dot) ends up on top: the blade leaves the cube before it has tipped 45°, and the cube finishes the tip
   on its own.
2. Push the cube onto the chute with that face still on top.
3. Let it slide down by itself, then meet it with the blade near the chute's lower end, from the downhill side, while
   it is still sliding.
4. Bring it to rest in the pocket with the same face on top.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **Flip**: the blade touches the cube, then lets go (no contact for more than 20 ms) while the cube is tilted more
  than 2° and less than 44° and still turning (faster than 0.4 rad/s); after that, with no blade contact, the cube's
  tilt passes 45°. The flip is complete when the −x face is on top (within 10°), the cube touches the launch surface
  and it is still: moving slower than 50 mm/s and turning slower than 0.3 rad/s.
- **Still in the pocket**: the cube touches the pocket, its centre within 40 mm of (410, 0) horizontally, the −x face
  on top (within 10°), moving slower than 40 mm/s and turning slower than 0.2 rad/s.

The judges look for these four states, in this order:

| State | Condition |
|---|---|
| 1 | a flip to the −x face, complete and held for 0.5 s |
| 2 | the cube touches the chute with its centre at x > 180 and the −x face on top, parallel to the chute's floor within 20° |
| 3 | the blade touches the cube while the cube's centre is at x > 320, the cube touches the chute, the blade's centre is farther down the chute than the cube's centre, the cube has slid at least 120 mm down the chute since state 2 (or since the blade last touched it), and it slides down the chute at 0.33 m/s or faster just before the touch |
| 4 | the cube still in the pocket for 0.5 s |

The task succeeds when state 4 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - after a let-go that counts (the flip's tilt and turning conditions above), the blade touches the cube again before
    its tilt passes 45°;
  - the cube falls off the launch surface anywhere but onto the chute, falls out of the chute or the pocket, or lands on
    the table;
  - any part of the robot touches anything other than the cube (the blade may touch only the cube): the launch
    surface, the chute, the pocket, the table;
  - a state is missing or out of order, or state 4 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.
  In state 3, a blade touch that does not meet all its conditions is not a failure; it restarts the 120 mm count.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; a sliding cube keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the blade back level, near its start
  position, above the launch surface and clear of the cube.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
The hand (linear 4310 parallel gripper) holds the pusher's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).

Positions are in mm, in the world frame (`### Observations`: x to the robot's left, down the chute; y towards the
robot; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−80, 330, 0) on the table top, facing −y (towards the route). At the start the blade is level,
  its centre at (−30, 0, 160), its pushing faces normal to x, and the gripper points straight down; the TCP (between the
  fingertips) is at (−150, 130, 200).
- **Pusher**: a blue blade, 8 mm thick (along the blade frame's x) × 50 mm wide (y) × 12 mm tall (z), centred at the
  blade frame's origin; its pushing faces are normal to the blade frame's x axis. A dark-grey side adapter joins it to
  the hand: a 12 mm square bar at blade-frame z = 35 from the grip block (x = −120, y = 130) along x to x = 0, then
  along y to y = 19, and a 12 mm square post at (0, 19) down to the blade's mid-height; the post meets the blade's +y
  end and stands 2 mm proud of each pushing face. About 50 g. The blade's frame is fixed to the hand:
  origin = TCP position + R · (0.12, 0.13, 0.04) m, where R is the rotation of the TCP quaternion; the blade's x axis is
  the TCP's x axis, its y and z axes are opposite to the TCP's.
- **Cube**: orange, 44 mm, about 50 g, rigid, with a black dot in the middle of its −x
  face. At the start it stands on the launch surface, its centre at (35, −2, 137), its faces square to the world axes.
- **Launch surface**: orange, x −120 to 160, y −90 to 90, top at z = 115, with a grippy rubber top (the cube tips on
  it rather than sliding).
- **Chute**: grey, inside 100 mm wide, walls 8 mm thick and 22 mm high above its floor, open at both ends; its floor's
  centre line runs straight down from (160, 0, 113), 2 mm below the launch surface's +x edge, to (360, 0, 10): 27.25°.
  Its surface holds a cube set down on it at rest (or nearly), but a sliding cube keeps sliding and speeds up, to about
  0.4 m/s at the low end. Ticks on the walls mark every 20 mm along the slope.
- **Pocket**: a blue tray at the chute's low end, inside 120 × 120 mm around (410, 0), floor top at z = 10 (flush with
  the chute's end), walls 5 mm thick and 12 mm high, open on its −x side towards the chute.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −350 to 450, y −200 to 450,
  z 40 to 450; that row and the rest of the call are dropped (`meta.stopped` says why).

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-s06-cube-flip-route-recover-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation,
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

**World frame**: the simulation's own: origin on the table top, 330 mm in front of the arm's base and 80 mm to its left;
x to the arm's left (down the chute), y towards the arm, z up; z = 0 at the table top; length in m, angle in rad;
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
