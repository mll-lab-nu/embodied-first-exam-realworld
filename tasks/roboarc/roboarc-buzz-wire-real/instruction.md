# Buzz wire (real robot)

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table. You control them
through the robot service (`## Robot API`).
The grippers squeeze with only 9–14 N, and the fingers hold only with their last 14 mm or so.

A bent metal wire stands on a wooden deck. A wand with a metal ring lies on the deck, its ring around the wire's start
end. This is the classic buzz-wire game:
1. Pick up the wand.
2. Guide the ring along the whole wire, from the start end to the finish end, without the ring or its stem ever
   touching the wire.
3. Lay the wand down on the deck at the finish end, its ring around the finish block, and let go of it.

You get up to three attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged.
On `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before you call
it, let go of the wand and lift both grippers clear of the wand and the wire. If a gripper still holds the wand when
you call `/reset`, the operator stops the robot and the trial fails.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Deck**: a wooden stand on four legs, 520 mm (front to back) × 369 mm, its top 142.5 mm above the
  table, in the middle of the table in front of the arms. It is fixed.
- **Wire**: a 3 mm brass rod bent into an upside-down U, standing in a vertical plane that runs
  from front to back, a little right of the middle. Its two legs stand 350 mm apart, each in a small block (8 × 8 mm,
  12 mm tall) glued on the deck: the **start** block nearer the arms, the **finish** block farther out. Each leg rises
  straight up and turns towards the other through a 90° bend of about 41 mm radius; the straight top bar between the
  bends has its centre line 157.5 mm above the deck top. The wire is fixed.
- **Wand**: a closed ring of 2.5 mm brass wire, 30.8 mm across its centre line, on a
  short straight stem pointing away from the ring's centre, with a wooden handle 45 mm long, 16 mm tall and 9.8 mm
  thick that spans 31–76 mm from the ring's centre. It weighs about 12.9 g; a thin flexible lead runs from the
  handle's far end up out of view (part of the touch detector). At the start the wand lies on the deck with its ring
  around the start block, the handle pointing forward and to the left.
- The ring cannot come off the wire. Centred on the wire, it clears it by about 12.6 mm on every side.

## Success
A **touch** is any contact between the wand's metal (the ring and its stem) and the wire. An electrical circuit through
the wire and the ring records every touch. A touch is not reported to you and does not stop the robot.

The judges check the last attempt, from its start to the end of the episode:

| # | Condition |
|---|---|
| 1 | no touch during the attempt |
| 2 | the wand lies on the deck at the finish block: its ring around the block, the ring's centre within 5 mm of the block's centre; the handle points back towards the arms, about 11° to the left of straight back (within ±10°). The ring may lie either side up |
| 3 | the wand is released (neither gripper holds or touches it) and does not move for at least 3 s after the end |

- The wooden handle, the fingers or any other part of the robot touching the wire is not a touch. You may hold the wand
  by its handle or by its ring.
- **Failure**:
  - a touch during the last attempt;
  - the wand is still held at the end;
  - at the end, the wire is bent by more than 1 mm, or another part is damaged;
  - a gripper still holds the wand when you call `/reset`;
  - the episode ends during a reset, before the next attempt has started;
  - your motion triggers a protective stop.

The judges decide from the recordings and the touch log after the episode. During the episode there is no success
signal.

## Rules
- **Episode end**: you call `/finish`, 27000 steps are used, the time limit is reached, or your motion triggers a
  protective stop. The scene at that moment is judged.
- **Steps**: one step is one control period (0.0333333 s) of motion or watching. A single look (`seconds = 0`) is free.
- **Real time**: the robot holds its last target between your calls; the clock keeps running while you think.
- **What you get**: the cameras and the robot's own state. No object poses, no success signal.
- **Reset**: You may call `/reset` 2 time(s): a person rebuilds the scene while your clock keeps running.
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
| `POST /reset` | `{}` | robot goes home, a person rebuilds the scene, new start frames |

- **`/observe`**: `seconds = 0` returns one frame now; `seconds > 0` holds the robot and records (30 steps per second).
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.0333333 s; at most 10 s per call).
  The service interpolates from the current target at 30 Hz and returns when the motion is done.
  - Values outside the limits are clipped and listed in `clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `stopped` says why.
- **Every successful response** except `/spec` has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`.
- **Errors**: 400 malformed request (nothing ran; see `error`), 409 episode over, 503 scene not ready yet (retry).
- **Images**: at most 600 per call (cameras × frames).

Python client `/opt/tools/rw_client.py`:

```python
from rw_client import Robot
r = Robot()                              # connects to $ROBOT_URL
spec = r.spec()
obs = r.observe(["cam_top"], seconds=0)  # obs["frames"][-1]["images"]["cam_top"]: (H, W, 3) uint8
res = r.submit(A, dt=0.0333333)          # A: (T, 14) joint targets
r.finish()                               # done: the scene now is judged
r.fk(q); r.ik(link, pose, seed)          # pose: x, y, z, qw, qx, qy, qz
```

## This robot
`i2rt-yam-bimanual`, controlled at 30 Hz.

**Joints** (the action vector, in this order; rad; grippers 0 = closed .. 1 = open):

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

**State** (`state`, 28 values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad (gripper: 1 open .. 0 closed, measured) |
| `tcp_pose` | 14–27 | m + quaternion wxyz, link6 in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `cam_top` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |
| `cam_left_wrist` | 640 × 480 RGB | on `left_link6`; pose per frame in `camera_poses` |
| `cam_right_wrist` | 640 × 480 RGB | on `right_link6`; pose per frame in `camera_poses` |

**World frame**: x right (from the left arm to the right arm), y forward (away from the arms), z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: 2 CPUs, 8 GiB of memory, no GPU.

## Time limit
You have 3600 seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
