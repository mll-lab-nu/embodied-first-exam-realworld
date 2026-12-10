# IKEA 365+ serving stand (real robot)

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
On the table lie the parts of an IKEA 365+ serving stand (two wooden members that cross, joined by one screw), a bowl
and a cross-head screwdriver. Rebuild the stand, in this order:
1. Take the screw out of member A by turning it, and set it down on the table by itself, away from both members.
2. Lay member B across member A, down in its notch.
3. Put the screw back and turn it in through member B into member A until its head seats.
4. Lift the stand about a hand's width off the table, turn it upside down in the air and set it down.
5. Put the bowl on the stand.
6. Let go of everything and move both arms clear of the parts.

## Goal
The judges check the last episode, from its start to its end. These steps, in this order:

| # | Step |
|---|---|
| 1 | the screw comes out of member A by being turned |
| 2 | the screw lies on the table by itself: released, touching neither member, at least 30 mm from its hole |
| 3 | member B lies across member A, down in the notch: the two cross at right angles, member B's hole over member A's |
| 4 | the screw goes back through member B's hole and is turned in until its head sits down on member B |
| 5 | the stand is lifted until its lowest point is at least 100 mm above the table, turned upside down in the air (its four ends pointing up) and set down so; member B and the screw stay in place |
| 6 | the bowl is set on the stand, rim up |

And at the end of the episode:

| # | Condition |
|---|---|
| 7 | the stand stands upside down on the table on its own, member B screwed to member A with the screw's head down on member B; the bowl rests on the stand, rim up, touching nothing but the stand |
| 8 | no part of the robot holds or touches the stand, the screw or the bowl, and nothing moves for at least 3 s after the end |

- A step counts only after all the steps above it; one done before its turn must be done again after them.
- You may turn the screw with the screwdriver or with the fingers; no other tool. The screwdriver may end anywhere on
  the table, released.
- **Failure**:
  - a part is still held or touched by the robot at the end;
  - at the end of the last episode, a part or the screwdriver is off the table (one that falls in an earlier episode
    is put back by the reset);
  - a part is damaged: a member cracked or split, the screw's thread or member A's insert stripped, the screw head's
    cross worn so far that it no longer turns, the bowl broken;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on the state at that
point.

Rules:
- **No cheating.** Do not search for, download or use any existing solution (published or reference solutions, the
  benchmark's demonstrations, trained policies); trials are reviewed.
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of every part and the screwdriver and lift both grippers clear of them.
- Up to 2 resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while your clock
  keeps running. Only the last episode is judged.
- You get only the cameras and the robot's own sensor readings: no object poses, no success signal.
- Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the safe area
  is not run, nor any row after it. A collision that triggers the robot's protective stop ends the episode as a failure.

## Robot Interface
Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force. Nominal payload 2 kg per arm.

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Stand**: solid acacia wood. Each member is a bar 160 mm long and about
  12 mm wide, with a block standing down at each end: 40 mm tall in all,
  about 40 g. At their middles the members have matching notches, member A's on its top face and
  member B's on its underside, so that crossed they lie flush. Member A has a threaded metal insert at its centre;
  member B has a hole through its centre with a seat for the screw's head.
- **Start**: member A stands on its two end blocks midway between the arms, about 150 mm from the table's front edge,
  its long side running left to right; the screw is turned into its centre, head up, down to the notch's floor.
  Member B stands on its end blocks, notch down, on the left arm's side, about 250 mm left of member A, its long side
  running front to back. The bowl stands rim up on the right arm's side, about 250 mm right of member A. The
  screwdriver lies farther out, about 220 mm beyond member A and 100 mm right of the middle, its tip on the left and
  its handle on the right.
- **Screw**: steel, cross-head, head 8 mm across, 19 mm long, about
  2 g; a right-hand thread (clockwise seen from the head drives it in). It goes in and out only by
  being turned, several turns.
- **Screwdriver**: a manual cross-head screwdriver whose tip fits the screw, 122 mm long, its
  red handle 22 mm across its flats, about 40 g.
- **Bowl**: a blue plastic or melamine bowl, 100 mm across the rim, 35 mm high,
  about 150 g.
- Nothing else is on the table.

The robot is real hardware, run as a service you reach through its client or its MCP tools.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that moment is judged.

### Practice simulator
Before the live episode you may practise on a simulated copy of this task, `roboarc-ikea-ikea365-i00-realtime-sim` of
Embodied First Exam. It is perturbed and it is a simulation, so it does not match this scene exactly. It is pausable:
time passes only inside `submit` and `hold`, which answer when their rows have run, and `reset` starts a new practice
episode as often as you like. It never shows whether you succeeded and is never graded. Reach it with the same client at
`$PRACTICE_URL`: `Robot(os.environ["PRACTICE_URL"])`; its `/spec` is its own. It closes when the live episode's clock
starts (your first request to `$ROBOT_URL`). Practising counts against your time limit; your practice time and your live
time are recorded apart.

### Client
`/opt/tools/rw_client.py` (protocol `eai-standard/3.0`):
```python
from rw_client import Robot
r = Robot()                                        # connects to $ROBOT_URL; waits until the service answers
spec = r.spec()                                    # action types and limits, cameras, proprio layout, budgets
obs = r.get_obs(["cam_top"])                       # the frame of now: obs.last["cam_top"] -> uint8 (480, 640, 3)
obs.meta["proprio"]["now"]                         # the robot's state now (columns: spec["proprio_layout"])
obs = r.get_obs(last_s=1.0)                        # the frames recorded over the last 1 s (reading moves nothing)
res = r.submit("joint_position", A, dt=0.0333333)  # A: (T, 14) joint targets; returns when the motion is done
res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames
res = r.hold(2.0)                                  # 2 s pass with the robot holding its last target
r.finish()                                         # done: the state now is judged
r.fk(q); r.ik({link: pose}, seed=q)                # pose: x, y, z, qw, qx, qy, qz
r.reset()                                          # a new episode from the start state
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
| `POST /kinematics` | `{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}` | link poses, or `ok`, `q`, `error` (links: `left_link6`, `right_link6`) |
| `POST /reset` | `cameras` | the robot goes home, a person rebuilds the scene; the new start frame |

- **HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has `frame_step`,
  `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).
- **`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last
  `last_s` seconds (at most 3 s, 5 per second). Nothing moves and no step is used.
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.0333333 s; at most 10 s per call),
  streamed at 30 Hz from the target in force, `linear` (default) or `hold` between rows. It returns when the motion is
  done. Between calls the robot holds its last target while real time passes. A hold chunk lets `seconds` pass with the
  target held.
  - Values outside the limits are clipped and listed in `meta.clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.
- **`meta`** in every answer: `calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`,
  `proprio` (`layout`, `now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`), `episode`,
  `resets_left`.
- **Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 the
  episode is over, 503 the scene is not ready yet (the client waits and retries).
- **Images**: at most 600 per call (cameras × frames).

### Actions
`joint_position` (14): `i2rt-yam-bimanual`'s joints in this order; rad; grippers 0 = closed .. 1 = open; controlled at
30 Hz.

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.62 | 3.05 | 2 |
| 1 | `left_joint2` | 0 | 3.67 | 2 |
| 2 | `left_joint3` | 0 | 3.14 | 2 |
| 3 | `left_joint4` | -1.57 | 1.57 | 3 |
| 4 | `left_joint5` | -1.57 | 1.57 | 3 |
| 5 | `left_joint6` | -2.09 | 2.09 | 3 |
| 6 | `left_gripper` | 0 | 1 | 2 |
| 7 | `right_joint1` | -2.62 | 3.05 | 2 |
| 8 | `right_joint2` | 0 | 3.67 | 2 |
| 9 | `right_joint3` | 0 | 3.14 | 2 |
| 10 | `right_joint4` | -1.57 | 1.57 | 3 |
| 11 | `right_joint5` | -1.57 | 1.57 | 3 |
| 12 | `right_joint6` | -2.09 | 2.09 | 3 |
| 13 | `right_gripper` | 0 | 1 | 2 |

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, 28 values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad (gripper: 1 open .. 0 closed, measured) |
| `tcp_pose` | 14–27 | m + quaternion wxyz, link6 in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `cam_top` | 640 × 480 RGB | fixed; its `extrinsic_cv` is in /spec |
| `cam_left_wrist` | 640 × 480 RGB | on `left_link6`; its pose comes with every frame (`extrinsic_cv`) |
| `cam_right_wrist` | 640 × 480 RGB | on `right_link6`; its pose comes with every frame (`extrinsic_cv`) |

**World frame**: x right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table
top; length in m, angle in rad; quaternions wxyz.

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
- Resets: up to 2 (`POST /reset`, client `r.reset()`). Only the last episode is judged.
- Steps: at most 27000 control steps in all, resets included (one step = 0.0333 s of motion or holding), then the whole
  trial ends, with no reset after it.
- Finish: if you never send `/finish`, the last episode is graded when the step limit or the time limit is reached or
  your session ends; that ends the whole trial, and no reset is possible after it.
