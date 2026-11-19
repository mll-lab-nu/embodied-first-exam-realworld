# Shared tray transport and discharge (real robot)

## Task
Two real Franka Emika Panda (FER) arms face each other across a table. You control both through the robot service
(`## Robot API`). Each hand (Franka Hand, closed on the fork's grip block) holds a support fork, a small open cradle. The grippers stay closed
on the forks for the whole trial and are not part of your action.

The two forks hold one tray between them by the tabs on its two sides. A ball lies in the tray against one wall.
Working together, in this order:
1. Hold the tray steadily, both forks supporting it.
2. Carry it through waypoint A, then waypoint B, both forks supporting it.
3. After B, bring the ball to rest near the tray's centre and hold it there.
4. Move the tray to the exit point beside a basin, both forks still supporting it.
5. Tip the ball out of the tray so that it comes to rest in the basin.

All five must be done within **25 s of the robots' first motion**. This is real time: the world does not wait between
your calls, and a rolling ball keeps rolling while you think. Run the whole sequence from one program, without long
pauses between calls. A step takes at least one control period of real time, often a little more (the robot service also
records every step), so time the 25 s with a clock, not by counting steps, and keep a margin. The ball must not leave
the tray before step 5, and the tray's centre must never go below z = 170.

You get up to four attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged,
and its 25 s start at its own first motion. On `/reset` both arms move to their start poses with all joints together, on
straight lines in joint space at half the speed limits, with no regard for obstacles or for each other; if the tray is
still on the forks it may fall, and if the safe area (`## Scene`) stops that move, the whole trial is void. Before you
call it, bring both forks back level, near their start positions.

## Scene
Positions are in mm, in the world frame of `## This robot` (x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and `state` use metres.
- **Arms**: the left arm (`panda-0`, the first 7 action values) has its base at (−550, −220, 0), facing +x; the right
  arm (`panda-1`, the last 7) at (740, 220, 0), facing −x. At the start both grippers point straight down; the TCPs
  (between the fingertips, on the forks' grip blocks) are at (−195, 0, 260) and (335, 0, 258).
- **Forks**: each a square cradle, inside 70 × 70 mm, with a 5 mm floor and 18 mm walls on three sides, open towards
  the other arm. The fork point (the centre of the cradle floor's top surface) is fixed to the hand: fork point = TCP
  position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP quaternion. At the start the fork points are at
  (−75, 0, 220) and (215, 0, 218), the cradle floors level: the right one is 2 mm lower, so that the tray slopes
  slightly towards +x.
- **Tray**: blue, about 250 g, inside 200 (x) × 240 (y) mm, walls 5 mm, rim 9 mm above its floor; a 90 mm
  circle is drawn on the floor around its centre. A tab, 60 mm wide and 8 mm thick, sticks out 44 mm from the middle
  of each 240 mm side, its bottom 4 mm below the tray floor's top. Each tab lies loose in one cradle. The tray's centre
  (the centre of its floor's top surface) is the midpoint of the two fork points, 4 mm higher; at the start it is at
  (70, 0, 223).
- **Ball**: orange, 36 mm, about 30 g. At the start it lies on the tray floor against the
  middle of the +x wall (the right arm's side), leaning on the rim's top edge, its centre at about
  (154.4, 0, 241).
- **Basin**: a blue open box on a riser, inside x 195 to 405 and y 80 to 280 (centre (300, 180)), inner floor top at
  z = 80, rim at z = 160.
- **Goal points** for the tray's centre (nothing marks them): waypoint A (120, −40, 270) and waypoint B (20, 80, 270),
  each a sphere of radius 25 mm; the exit point (120, 180), within 40 mm horizontally, at any height.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −400 to −20 or the right
  TCP outside x 200 to 500, or either TCP outside y −150 to 300 or z 180 to 500; that row and the rest of the call are
  dropped (`stopped` says why). The TCPs are 120 mm behind and 40 mm above their fork points, so tipping the tray
  lowers the TCP on the low side: with both forks tilted 30° with the tray, the right TCP is about 100 mm below the
  tray's centre. If the two TCPs come closer than 400 mm, the driver stops both arms and the episode ends as a failure.

## Success
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (`tcp_pose` in `state`), from which they compute the tray's centre as above.
- **Shared support**: each tab rests in its fork's cradle (it may slide inside it); neither tab has left its cradle.
- **Ball centred**: seen from above, the ball's centre is within 45 mm of the tray's centre (inside the drawn circle).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | shared support, the ball in the tray, for 1 s |
| 2 | with shared support, the tray's centre has passed within 25 mm of A, then within 25 mm of B |
| 3 | after state 2, with shared support: the ball is centred and does not roll (moves less than 5 mm relative to the tray) for 1 s |
| 4 | with shared support, the tray's centre is within 40 mm of the exit point (horizontally) |
| 5 | the ball lies in the basin, does not touch the tray, and does not move for 1 s |

The task succeeds when state 5 is complete within 25 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the tray before state 4, or lands anywhere but the basin;
  - the tray falls out of a fork, or the tray's centre goes below z = 170 at any time;
  - the arms or forks touch each other; any part of a robot other than the forks touches the tray or the ball; a part
    of a robot or a fork touches the basin or the table;
  - a state is missing or out of order, or state 5 is not complete within 25 s of the first motion;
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
| `POST /submit` | `actions` (T × 14), `dt`, `cameras`, `fps` | `executed_rows`, `clipped`, `stopped`, `frames`, `state` |
| `POST /finish` | `{}` | ends the episode |
| `POST /kinematics` | `{"fk": q}` or `{"ik": {"link", "pose", "seed"}}` | link poses, or `ok`, `q` (links: `left_hand_tcp`, `right_hand_tcp`) |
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
res = r.submit(A, dt=0.01)                # A: (T, 14) joint targets
r.finish()                                # done: the scene now is judged
r.fk(q); r.ik(link, pose, seed)           # pose: x, y, z, qw, qx, qy, qz
```

## This robot
`franka-panda-bimanual`, controlled at 100 Hz.

**Joints** (the action vector, in this order; rad; left arm (panda-0) joints 1-7, then right arm (panda-1) joints 1-7; the grippers stay closed on the forks):

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
| 0 | `left_joint1` | -2.9 | 2.9 | 1 |
| 1 | `left_joint2` | -1.76 | 1.76 | 1 |
| 2 | `left_joint3` | -2.9 | 2.9 | 1 |
| 3 | `left_joint4` | -3.07 | -0.0698 | 1 |
| 4 | `left_joint5` | -2.9 | 2.9 | 1.3 |
| 5 | `left_joint6` | -0.0175 | 3.75 | 1.3 |
| 6 | `left_joint7` | -2.9 | 2.9 | 1.3 |
| 7 | `right_joint1` | -2.9 | 2.9 | 1 |
| 8 | `right_joint2` | -1.76 | 1.76 | 1 |
| 9 | `right_joint3` | -2.9 | 2.9 | 1 |
| 10 | `right_joint4` | -3.07 | -0.0698 | 1 |
| 11 | `right_joint5` | -2.9 | 2.9 | 1.3 |
| 12 | `right_joint6` | -0.0175 | 3.75 | 1.3 |
| 13 | `right_joint7` | -2.9 | 2.9 | 1.3 |

**State** (`state`, 44 values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
| `joint_pos` | 0–13 | rad, measured; left arm then right arm |
| `joint_vel` | 14–27 | rad/s, measured |
| `tcp_pose` | 28–41 | m + quaternion wxyz: each hand's TCP (between the fingertips) in the world frame, left then right |
| `gripper_opening` | 42–43 | m, measured: the fingers on the forks' grip blocks, left then right |

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
| `overview` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |
| `closeup` | 640 × 480 RGB | fixed; pose `world_to_camera` in /spec |

**World frame**: origin on the table top, 550 mm in front of the left arm's base and 220 mm to its left; x from the left arm towards the right arm, y to the left arm's left, z up; z = 0 at the table top; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: 2 CPUs, 8 GiB of memory, no GPU.

## Time limit
You have 3600 seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
