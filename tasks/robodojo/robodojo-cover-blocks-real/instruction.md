# Cover blocks (real robot)

## Task
Two real ARX X5 arms, each with a parallel two-finger gripper, stand at a table. You control them through the robot
service (`## Robot API`).

1. Cover the three blocks with the three cups, one at a time: left block first, then middle, then right.
2. Remember which colour is under which cup. Once covered, the colours are hidden.
3. Uncover the blocks one at a time, in the order red, green, blue.
4. Return both arms to their start pose.

You get one episode.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Blocks**: three 25 mm cubes, one red, one green, one blue, in a left-to-right row on the near half of
  the table, 20 cm apart. The colour order changes between trials. *Left*, *middle* and *right* mean the places at the start.
- **Cups**: three identical yellow cups, 72 mm across the rim and 72 mm tall, standing mouth
  down, one 10 cm behind each block (towards −y, nearer to the arms). Any cup may cover any block.

## Success
A block is **covered** when a cup sits over it: seen from above, the cup's rim encloses the whole block, and the rim is
less than 3 cm above the table. **Uncovered** means no cup covers it.

The judges look for these six states, in this order:

| State | Condition |
|---|---|
| 1 | left covered; middle, right uncovered |
| 2 | left, middle covered; right uncovered |
| 3 | all three covered |
| 4 | red uncovered; green, blue covered |
| 5 | red, green uncovered; blue covered |
| 6 | all three uncovered, and both arms back |

- **Arms back**: each arm's end-effector within 0.15 m of its start position on each of x, y, z, and within 20° of its
  start orientation. The grippers may be open or closed.
- Each state must be seen on its own, so move one cup at a time.
- **Failure**:
  - any block is ever more than 5 cm from where it started (lower the cups onto the blocks; do not push them);
  - a cup is tilted more than 10° from mouth-down in any state, or is left tipped over;
  - the episode ends before state 6.

The judges decide from the recordings after the episode. During the episode there is no success signal.

## Rules
- **Episode end**: you call `/finish`, 800 steps are used, the time limit is reached, or your motion triggers a
  protective stop. The scene at that moment is judged.
- **Steps**: one step is one control period (0.04 s) of motion or watching. A single look (`seconds = 0`) is free.
- **Real time**: the robot holds its last target between your calls; the clock keeps running while you think.
- **What you get**: the cameras and the robot's own state. No object poses, no success signal.
- **Reset**: none; a dropped or knocked-over object stays where it is.
- **Safety**: targets are clipped to the joint limits; a row faster than a joint's speed limit or outside the safe area is
  refused. A collision that triggers the protective stop ends the episode as a failure.
- **Output**: save your final program as `/app/output/gen.py`. Nothing else is handed in.

## Robot API
The robot service is at `$ROBOT_URL`: HTTP, JSON in and out, images as base64 JPEG.

| Endpoint | Request | Response |
|---|---|---|
| `GET /spec` | — | this robot's description (`## This robot`) as JSON |
| `POST /observe` | `cameras`, `seconds`, `fps` | `frames` [{`t`, `step`, `state`, `images`, `camera_poses`}], `state` |
| `POST /submit` | `actions` (T × 14), `dt`, `cameras`, `fps` | `executed_rows`, `clipped`, `stopped`, `frames`, `state` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"fk": q}` or `{"ik": {"link", "pose", "seed"}}` | link poses, or `ok`, `q` (links: `left_link6`, `right_link6`) |

- **`/observe`**: `seconds = 0` returns one frame now; `seconds > 0` holds the robot and records (25 steps per second).
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.04 s; at most 10 s per call).
  The service interpolates from the current target at 25 Hz and returns when the motion is done.
  - Values outside the limits are clipped and listed in `clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `stopped` says why.
- **Every successful response** except `/spec` has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`.
- **Errors**: 400 malformed request (nothing ran; see `error`), 409 episode over, 503 scene not ready yet (retry).
- **Images**: at most 600 per call (cameras × frames).

Python client `/opt/tools/rw_client.py`:

```python
from rw_client import Robot
r = Robot()                               # connects to $ROBOT_URL
spec = r.spec()
obs = r.observe(["cam_head"], seconds=0)  # obs["frames"][-1]["images"]["cam_head"]: (H, W, 3) uint8
res = r.submit(A, dt=0.04)                # A: (T, 14) joint targets
r.finish()                                # done: the scene now is judged
r.fk(q); r.ik(link, pose, seed)           # pose: x, y, z, qw, qx, qy, qz
```

## This robot
`arx-x5-bimanual`, controlled at 25 Hz.

**Joints** (the action vector, in this order; rad; grippers 0 = closed .. 1 = open):

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.6 | 2.6 | 2 |
| 1 | `left_joint2` | -0.6 | 2.9 | 2 |
| 2 | `left_joint3` | -1.2 | 2.9 | 2 |
| 3 | `left_joint4` | -1.9 | 1.9 | 3 |
| 4 | `left_joint5` | -1.6 | 1.6 | 3 |
| 5 | `left_joint6` | -3.1 | 3.1 | 3 |
| 6 | `left_gripper` | 0 | 1 | 2 |
| 7 | `right_joint1` | -2.6 | 2.6 | 2 |
| 8 | `right_joint2` | -0.6 | 2.9 | 2 |
| 9 | `right_joint3` | -1.2 | 2.9 | 2 |
| 10 | `right_joint4` | -1.9 | 1.9 | 3 |
| 11 | `right_joint5` | -1.6 | 1.6 | 3 |
| 12 | `right_joint6` | -3.1 | 3.1 | 3 |
| 13 | `right_gripper` | 0 | 1 | 2 |

**State** (`state`, 58 values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad (gripper: 1 open .. 0 closed, measured) |
| `tcp_pose` | 14–27 | m + quaternion wxyz, link6 in the world frame |
| `gripper_cmd` | 28–29 | normalised |
| `joint_vel` | 30–43 | rad/s |
| `gripper_opening` | 44–45 | m |
| `joint_effort` | 46–57 | N m (actuator force) |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `cam_head` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |
| `cam_left_wrist` | 640 × 480 RGB | on `left_link6`; pose per frame in `camera_poses` |
| `cam_right_wrist` | 640 × 480 RGB | on `right_link6`; pose per frame in `camera_poses` |

**World frame**: x right (from the left arm to the right arm), y forward (away from the arms), z up; table top at z = 0.765; arm bases at (-0.3, -0.45, 0.765) and (0.3, -0.45, 0.765), both facing +y; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: 2 CPUs, 8 GiB of memory, no GPU.

## Time limit
You have 3600 seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
