# Moving grasp handover (real robot)

## Task
Two real I2RT YAM arms face each other across a table. An orange bar lies on a stopped conveyor belt, and a
blue box (the slot) stands on a linear stage that can slide it back and forth. In this order:
1. Press the start button with a gripper's fingertips: the belt and the slot start moving.
2. Grasp the bar with the left gripper while it rides the running belt, and lift it a few centimetres.
3. Carry it, still moving, through the presentation point.
4. Hand it to the right gripper while it keeps moving: both grippers hold it together for a moment, then the left
   gripper opens wide and lets go.
5. Lay the bar into the sliding slot and let go while the slot is moving, so that it lies in the slot as the slot moves.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs and grippers (the `tcp_pose` and `joint_pos` states). "Holds" means both fingers of that
gripper touch the bar.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the left gripper closes on the bar while the bar rides the running belt; then, still held by it, the bar's centre rises above z = 125 |
| 2 | held by the left gripper, the bar's centre passes within 70 mm of the presentation point while the bar moves faster than 15 mm/s |
| 3 | both grippers hold the bar while it moves faster than 40 mm/s, for 0.3 s |
| 4 | the left fingers let go of the bar while it moves faster than 40 mm/s; then for 0.3 s the right gripper alone holds it, the left gripper is open wider than 65 mm and the bar moves faster than 40 mm/s |
| 5 | the right fingers let go of the bar while the slot moves faster than 20 mm/s; then the bar lies in the slot, touching it and held by neither gripper, moves less than 10 mm relative to the slot, and the slot moves faster than 20 mm/s, all for 0.7 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - after state 1 and until state 4 is complete, the bar's centre goes below z = 80 (it falls, or comes back down
    onto the belt);
  - the arms touch each other; any part of a robot other than the fingers touches anything; the fingers touch anything
    but the bar and the start button;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop, or the driver's proximity stop (Robot Interface).

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Real time: the world does not wait between your calls; once started, the belt and the slot keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the motion with a
  clock, not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and both grippers go back to their start opening on the way, so a bar still held is dropped. Before you call
  it, let go of the bar and bring both hands back above z = 200, near their start positions.
- Up to 3 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each arm has its bare I2RT linear parallel gripper, no tool; each arm's gripper opening is the 7th value of its part of the
action (0 = closed .. 0.094 m = open).
Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force.

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base at (−340, −60, 0), facing +x; the right arm
  (`yam-1`, the last 7) at (480, −40, 0), facing −x. At the start each TCP (between the fingertips) points down, tilted
  30° away from its own base: left TCP at (−140, −60, 150), its z axis (0.5, 0, −0.866); right TCP at (280, −40, 200),
  its z axis (−0.5, 0, −0.866). The fingers of both grippers close along y; both grippers are open 48 mm.
- **Conveyor**: a belt about 110 mm wide, centred on x = −80, its top at z = 64, running along
  y from y = −220 or further back to its end at y = 45. It stands still until the start button is pressed, then runs
  towards +y at about 80 mm/s. Past its end the bar falls onto the table.
- **Bar**: orange, 220 (x) × 34 (y) × 36 (z) mm, about 65 g, a black line along the middle of each long
  side and tick marks every 20 mm. At the start it lies on the belt, its long sides along x, its centre at
  (−80, −131, 82).
- **Start button**: a dome push button, 60 mm across, its top at (440, −290, 90) on a small black
  box. Pressing it down about 4 mm with the fingertips (a force of about 3 N)
  starts the belt and the slot at the same moment. Later presses do nothing.
- **Slot**: a blue open box, inside 250 (x) × 130 (y) mm and 60 mm deep, its inner floor's top at z = 90 and its centre
  at x = 240, on a linear stage along y. Before the start its centre is at y = −19. From the press it moves as
  y = −19 + 200 · sin(0.175 · t) mm (t in s since the press): towards +y at 35 mm/s at first, turning back at y = 181
  after 9 s, through −19 again after 18 s, turning back at y = −219 after 27 s. It moves slower than 20 mm/s only within
  3.5 s of a turn.
- **Presentation point** for the bar's centre (nothing marks it): (70, −50, 140).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −300 to 120, y −300 to
  150, or the right TCP outside x 0 to 520, y −360 to 300, or either TCP outside z 80 to 350; that row and the rest of
  the call are dropped (`meta.stopped` says why). If the two TCPs come closer than 80 mm, the driver stops both arms
  and the episode ends as a failure.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task,
`pandadyn-d10-moving-grasp-handover-i00-realtime-sim` of Embodied First Exam. It is perturbed and it is a simulation, so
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

**World frame**: origin on the table top, 340 mm in front of the left arm's base and 60 mm to its left; x from the left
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
