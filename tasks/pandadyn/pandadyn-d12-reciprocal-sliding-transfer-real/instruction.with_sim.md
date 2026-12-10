# Reciprocal sliding transfer (real robot)

## Task
Two real I2RT YAM arms face each other across a table, each holding a flat scoop open towards the other; a
cube lies on the left scoop. Without tilting the scoops, in this order:
1. Let the cube slide along the left scoop towards its open edge.
2. Slide it onto the right scoop, which must be moving along with the left one when the cube arrives, then stop the
   right scoop with the cube resting on it.
3. Carry the cube on the right scoop to a new place.
4. Slide it back the same way onto the left scoop, which must be moving along with the right one when the cube
   arrives, then stop the left scoop with the cube resting on it.
5. Set the cube down on the output platform and leave it there at rest, clear of both scoops.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each scoop's centre, velocity and tilt as in
Robot Interface.
- **On a scoop**: the cube rests on that scoop's floor, touching it.
- **Arrival**: the moment the cube first touches the receiving scoop in a hand-over. At that moment the receiving
  scoop moves horizontally at 0.2 m/s or faster, and the two scoops' horizontal velocities differ by at most 0.05 m/s.
- **Braked**: within 1.5 s of the arrival, the receiving scoop comes to rest (slower than 0.02 m/s) and stays at rest.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube on the left scoop has slid more than 28 mm towards its open edge from where it started |
| 2 | an arrival on the right scoop; then, braked, the cube on the right scoop only, within 65 mm of its centre (along both scoop axes), at rest on it, for 0.5 s |
| 3 | the cube on the right scoop, and the right scoop's centre more than 60 mm from where it was at the end of state 2 |
| 4 | an arrival on the left scoop; then, braked, the cube on the left scoop only, within 65 mm of its centre, at rest on it, for 0.5 s |
| 5 | the cube on the output platform, touching neither scoop, its centre within 65 mm of (180, −220) horizontally, at rest, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure** (the first two only before state 4 is complete):
  - a scoop tilted more than 2.1° from level;
  - the cube touching neither scoop for more than 0.1 s (in a hand-over it may lose contact only for a moment);
  - the cube falling off the scoops, or landing anywhere but on the output platform;
  - the arms or scoops touching each other; any part of a robot other than the scoops touching the cube; a part of a
    robot or a scoop touching the platform or the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls, and a sliding cube keeps sliding while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if the safe area stops that move, the whole trial is void. Before you call it, bring both scoops back level,
  near their start positions, with a gap between them.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each gripper (I2RT YAM linear gripper) carries a scoop, fixed to the gripper's housing; the scoop's adapter runs between
the open fingers. The grippers stay fully open for the whole trial: the driver ignores the two gripper values of the
action.
Each scoop with its bracket weighs about 0.25 kg; the arms are light, so keep the motions smooth.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−340, −100, 0), facing
  +x; the right arm (`yam-1`, the last 7) at (530, 20, 0), facing −x. At the start both grippers point straight down,
  fingers closing along y; the TCPs (between the fingertips) are at (−135, −40, 160) and (295, −40, 157).
- **Scoops**: two blue square scoops, each a 5 mm floor 170 × 170 mm with walls 25 mm high and 5 mm thick on three
  sides, inside 160 × 160 mm, open (no wall) on the side away from its own arm; the floors are covered with a thin
  low-friction film. A scoop's centre (the centre of its floor's top surface, 80 mm from each wall's inside face) is
  fixed to its hand: scoop centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP
  quaternion; the scoop's x axis points towards its open side, its z axis is the floor's normal; a scoop is level when
  that normal is vertical. The adapter enters at the middle of the back wall: a 12 mm wide post stands 6 mm inside the
  wall from the floor up to 35 mm, and a bar reaches 12 mm inside the wall 29 to 41 mm above the floor. At the start
  both scoops are level, sides along x and y: the left centre at (−15, −40, 120), open side +x; the right centre at
  (175, −40, 117), open side −x. The open edges face each other across a gap of 20 mm, the right floor 3 mm lower.
- **Cube**: yellow, 36 mm, about 35 g, covered with the same low-friction film: it slides
  easily on the scoops' floors. At the start it lies on the left scoop, sides along x and y, its centre at
  (25, −40, 138), 40 mm towards the open edge from the scoop's centre.
- **Output platform**: a wooden-brown block standing on the table, 200 (x) × 150 (y) mm, top at z = 65, centre of its
  top (180, −220, 65); x 80 to 280, y −295 to −145. The cube's goal: its centre within 65 mm of (180, −220).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −310 to 20, y −260 to 40,
  z 120 to 220, or the right TCP outside x 130 to 460, y −90 to 60, z 120 to 220; that row and the rest of the call are
  dropped (`meta.stopped` says why). If the two TCPs come closer than 400 mm, the driver stops both arms and the
  episode ends as a failure: at the start they are 430 mm apart, the scoops' open edges 20 mm apart.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d12-reciprocal-sliding-transfer-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a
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

**World frame**: origin on the table top, 340 mm in front of the left arm's base and 100 mm to its left; x from the left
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
