# Swinging load transit and dock (real robot)

## Task
One real Franka Emika Panda (FER) arm with a Franka Hand (parallel, 80 mm stroke) stands at a table. You control it through the robot service
(`## Robot API`).

A carrier rests on two small ledges just under the gripper's open fingers: a short bar with a pendulum (a rod ending in
a ball) hanging from a hinge under the bar's centre. At the start the pendulum hangs still. In this order:
1. Lower the hand onto the bar, grip the bar at its centre with both fingers, lift it off the ledges and let the
   pendulum settle.
2. Carry the carrier, still gripped, past a block obstacle so that the bar's centre passes through waypoint A. Neither
   the carrier nor the pendulum may touch the obstacle.
3. Stop the bar's centre at waypoint B.
4. Cancel the swing that the stop causes: let the pendulum settle again.
5. Lower the carrier slowly until the ball rests on the floor of a small open box (the dock), near its centre, with
   the pendulum settled and the bar still gripped.

All five must be done within **30 s of the robot's first motion**. This is real time: the world does not wait between
your calls, and a moving pendulum keeps swinging while you think. Run the whole sequence from one program, without long
pauses between calls. A step takes at least one control period of real time, often a little more (the robot service also
records every step), so time the 30 s with a clock, not by counting steps, and keep a margin.

You get up to four attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged,
and its 30 s start at its own first motion (the arm's or the gripper's). On `/reset` the robot moves to its start pose
with all joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles, and
the gripper opens to 40 mm on the way, so anything it holds falls; if the safe area (`## Scene`) stops that move, the
whole trial is void. Before you call it, lower the carrier until the ball rests on the dock floor or on the table, open
the gripper, and lift the hand at least 100 mm.

## Scene
Positions are in mm, in the world frame of `## This robot` (x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and `state` use metres.
- **Robot**: base at (−550, 0, 0), facing +x. At the start the TCP (the point between the fingertips) is 50 mm
  straight above the bar's centre, at (−30, −140, 410), with the gripper pointing straight down; the fingertips are
  about 30 mm above the bar. The fingers close along y and start 40 mm apart: lowered 50 mm, they are around the 30 mm
  wide bar. The gripper value is the opening between the fingers; a target narrower than the bar grips it with a
  steady force.
- **Carrier**: a blue-grey bar, 120 × 30 × 18 mm, about 55 g, its long side along x; a black line on
  both side faces marks its centre. The hinge axle runs along y, 12 mm below the bar's centre. The pendulum,
  about 60 g, is a grey 12 mm square rod ending in an orange ball 44 mm across;
  the ball's centre is 150 mm below the hinge. It swings freely, only along the bar's length.
  The carrier is fixed to nothing: if the fingers let go, it falls.
- **Ledges**: two thin ledges, tops at z = 351, under the bar's two ends (x −87 to −79 and 19 to 27, y −222 to
  −132), each on a post at y = −215.
- **Obstacle**: an orange box, x 40 to 120, y −60 to 60, z 0 to 110.
- **Dock**: a blue open box, inside x 18 to 122 and y 140 to 240 (centre (70, 190)), walls 5 mm, floor top at z = 15,
  rim at z = 70. With the ball resting on its floor and the pendulum hanging straight, the bar's centre is at
  z = 199.
- **Waypoints** for the bar's centre (nothing marks them): A (−50, 40, 380) and B (0, 150, 370), each a sphere of
  radius 35 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −250 to 250, y −300 to 350,
  z 150 to 600; that row and the rest of the call are dropped (`stopped` says why).

## Success
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (`tcp_pose` in `state`). The bar's centre is taken to be the TCP, so close the gripper with the
TCP at the bar's centre, (−30, −140, 360).
- **Gripped**: both fingers hold the bar at its centre mark (±10 mm), closed with the TCP within 2 mm of the bar's
  centre height (z = 360), and the bar does not slip.
- **Settled**: the rod stays within ±2° of hanging straight down from the hinge, relative to the bar (the ball within
  ±5 mm), for 1 s.
- **Speed**: displacement over the last 50 ms, divided by 50 ms.

The judges look for these five states, in this order, with the bar gripped in all of them:

| State | Condition |
|---|---|
| 1 | the carrier is off the ledges (touching neither) and settled |
| 2 | the bar's centre has passed within 35 mm of A |
| 3 | the bar's centre is within 35 mm of B and slower than 25 mm/s, for 0.2 s |
| 4 | after state 3, settled again |
| 5 | the ball rests on the dock floor: the bar's centre within 3 mm of z = 199 and within 35 mm of the dock's centre (horizontally); settled; for 1 s |

The cameras cannot see the ball touch the dock floor, so state 5's height is judged from the robot's record. The task
succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not judged, but
hold state 5 for at least 1 s before you call `/finish`, open the gripper or lift.

- **Failure**:
  - the carrier slips out of the fingers or falls; the bar's centre goes below z = 160 at any time;
  - the carrier or the pendulum touches the obstacle;
  - any part of the robot touches the pendulum, the ledges or their posts, the obstacle, the dock or the table (only
    the fingers may touch anything, and only the bar);
  - near the dock (the ball's lowest point below the rim, its centre within 79 mm in x
    and 77 mm in y of the dock's centre), the bar's centre or the ball moves faster than
    50 mm/s;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

The judges decide from the recordings after the episode. During the episode there is no success signal.

## Rules
- **Episode end**: you call `/finish`, 15000 steps are used, the time limit is reached, or your motion triggers a
  protective stop. The scene at that moment is judged.
- **Steps**: one step is one control period (0.01 s) of motion or watching. A single look (`seconds = 0`) is free.
- **Real time**: the robot holds its last target between your calls; the clock keeps running while you think.
- **What you get**: the cameras and the robot's own state. No object poses, no success signal.
- **Reset**: You may call `/reset` 3 time(s): a person rebuilds the scene while your clock keeps running.
- **Safety**: targets are clipped to the joint limits; a row faster than a joint's speed limit or outside the safe area is
  refused. A collision that triggers the protective stop ends the episode as a failure.
- **Output**: save your final program as `/app/output/gen.py`. Nothing else is handed in.

## Robot API
The robot service is at `$ROBOT_URL`: HTTP, JSON in and out, images as base64 JPEG.

| Endpoint | Request | Response |
|---|---|---|
| `GET /spec` | — | this robot's description (`## This robot`) as JSON |
| `POST /observe` | `cameras`, `seconds`, `fps` | `frames` [{`t`, `step`, `state`, `images`, `camera_poses`}], `state` |
| `POST /submit` | `actions` (T × 8), `dt`, `cameras`, `fps` | `executed_rows`, `clipped`, `stopped`, `frames`, `state` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"fk": q}` or `{"ik": {"link", "pose", "seed"}}` | link poses, or `ok`, `q` (links: `panda_hand_tcp`) |
| `POST /reset` | `{}` | robot goes home, a person rebuilds the scene, new start frames |

- **`/observe`**: `seconds = 0` returns one frame now; `seconds > 0` holds the robot and records (100 steps per second).
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of 0.01 s; at most 10 s per call).
  The service interpolates from the current target at 100 Hz and returns when the motion is done.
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
obs = r.observe(["overview"], seconds=0)  # obs["frames"][-1]["images"]["overview"]: (H, W, 3) uint8
res = r.submit(A, dt=0.01)                # A: (T, 8) joint targets
r.finish()                                # done: the scene now is judged
r.fk(q); r.ik(link, pose, seed)           # pose: x, y, z, qw, qx, qy, qz
```

## This robot
`franka-panda`, controlled at 100 Hz.

**Joints** (the action vector, in this order; rad; gripper: opening between the fingers in m, 0 = closed .. 0.08 = open):

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `panda_joint1` | -2.9 | 2.9 | 1 |
| 1 | `panda_joint2` | -1.76 | 1.76 | 1 |
| 2 | `panda_joint3` | -2.9 | 2.9 | 1 |
| 3 | `panda_joint4` | -3.07 | -0.0698 | 1 |
| 4 | `panda_joint5` | -2.9 | 2.9 | 1.3 |
| 5 | `panda_joint6` | -0.0175 | 3.75 | 1.3 |
| 6 | `panda_joint7` | -2.9 | 2.9 | 1.3 |
| 7 | `gripper` | 0 | 0.08 | 0.05 |

**State** (`state`, 22 values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–7 | rad, measured; the last value is the gripper opening in m |
| `joint_vel` | 8–14 | rad/s, measured |
| `tcp_pose` | 15–21 | m + quaternion wxyz: the hand's TCP (between the fingertips) in the world frame |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |
| `closeup` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |

**World frame**: origin on the table top, 550 mm in front of the robot's base; x forward (away from the robot), y to the robot's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: 2 CPUs, 8 GiB of memory, no GPU.

## Time limit
You have 3600 seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
