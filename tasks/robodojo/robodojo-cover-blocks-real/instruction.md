# RoboDojo · cover_blocks — REAL ROBOT

You control two **real arms with parallel two-finger grippers** at a table in a lab (RoboDojo's dual-arm setup),
through a robot service you cannot open (`## The robot service`, below). You get one episode.
RoboDojo capability dimension: **Memory**.

Nothing is handed in: the episode is judged as it stands when it ends (`## Rules`, below), so the task must be
completed before the time limit (`## Time limit`) is up.

**Task:** Cover the three coloured blocks with the three cups one after another from left to right, remember which colour is under which cup, then uncover them one at a time in the order red, green, blue, and finally return the arm home.

RoboDojo's own instruction for this scene: *"Cover the blocks from left to right, remember their colors, then uncover them in the order: red, green, and blue."*

## Success (RoboDojo's own check for this task)
The objects the check reads (RoboDojo's labels in brackets; left/right = world -x/+x, "away" = +y, away from the arms):
- the three blocks: small cubes, 2.5 cm on each side, one red, one green, one blue [red, green, blue], in a left-to-right
  row across the near half of the table, 20 cm apart. *Left*, *middle* and *right* block below mean the blocks in
  those places at the start of the episode, whatever their colour;
- the three cups: identical yellow cups, 72 mm across at the rim and 72 mm tall, standing upside down (mouth on the table, base
  up), one 10 cm in front of each block, nearer to you [cup0 left, cup1 middle, cup2 right]. Any cup may cover any
  block.

A block is *covered* when one of the cups covers it [is_A_covered_by_any_of_B]: seen from above, the cup's outline
(its rim circle) fully contains the block's outline; the cup's top is higher than the block's top;
and the cup's lowest point (its rim, when upside down) is less than 0.03 m above the block's underside, so a cup held
higher over the block does not count [is_A_cover_B]. *Uncovered* means no cup covers it. The six states, which must
be reached one after another, in this order:
1. left block covered, middle and right uncovered;
2. left and middle covered, right uncovered;
3. all three covered;
4. red uncovered, green and blue covered;
5. red and green uncovered, blue covered;
6. all three uncovered, and both arms back [all_robot_back_to_origin]: each arm's end-effector within 0.15 m of its
   start position on each of x, y and z separately, and within 20 deg of its start orientation. The grippers need not
   be open.

In every state, each cup still upside down, its base up, within 10 deg [cup local -z; is_axis_up,
threshold=10]: true at the start; keep the cups mouth-down while moving them (a cup turned mouth-up or tipped over
breaks the state).

For the whole episode, no block may ever be more than 0.05 m (3-D) from where it started [is_moved,
dis_threshold=0.05; one query per block, allowed count 0]: lower the cups over the blocks and lift them off without
pushing or dragging a block away.

**When it is checked.** Judges check the recordings frame by frame, one frame per control step (never between steps). First the three stay-put tests: a single control step at
which any block is more than 0.05 m from its start marks the episode failed at once. Then only the first state not yet
reached is tested; when it holds at that control step it counts as reached, and the next state is tested from the next control step
on, so at most one state is reached per control step. Each state must therefore be held at some control step boundary of its own:
covering two blocks within one control step skips the one-block state, and the sequence then waits until that state
occurs again. Success is declared when state 6 is reached after states 1-5. A separate
partial-credit score (not part of success) climbs the tiers 0, 0, 5, 15, 30, 100 as states 1 to 6 are reached (state 6
there without the arms)
(the 100 tier counts only if the episode succeeds, otherwise the tier below) [process score, transition mode].

**Episode length.** RoboDojo's own step limit for this task [step_lim] (`## Rules`, below): the episode ends at the
limit and is judged as it stands.

**What you must read or remember.** Note at the start which colour is at the left, middle and right: once the cups are
over the blocks the colours are hidden, and states 4-6 need you to lift the cups off in the order red, green, blue.
Covering goes by place (left, middle, right); uncovering goes by colour.

**At the end.** All blocks uncovered, every cup still upside down, and both arms back near their start poses (state 6
above); the grippers need not be open.

**Notes from RoboDojo's code.** Cover the blocks one at a time and uncover them one at a time, letting the check see
each in-between state after a control step. A cup counts as covering a block only if, seen from above, its whole outline
encloses the block's and it sits low (rim less than 3 cm above the block's underside); it need not be the cup that
started in front of that block. The cups start upside down, which is the attitude the check requires throughout. The
left/middle/right places are fixed from the blocks' start positions.

## Rules (real robot)
- **Real time.** Between your calls the robot holds its last targets; the clock keeps running while you think.
- **No privileged state.** You get the cameras above and the robot's own state. No object poses, no success signal.
- **No reset.** A dropped or knocked-over object stays where it is.
- **Episode end.** The episode ends at your `POST /finish`, after **800 steps** (one step = one 0.04 s
  control period of motion or watching), at the time limit, on a protective stop or emergency stop caused by your
  motion, or when the lab stops the trial for a fault. The state at the end is judged by people watching the recordings.
- **Safety** is enforced by the robot service: clipping, speed limits and a safe area. A collision that triggers the
  robot's protective stop ends the episode as a failure.
- Nothing is handed in. Leave your script at `/app/output/gen.py` for the record.

## The robot service (efe-robot/1)

The robot is a **real arx-x5-bimanual** in a lab. You reach it only through an HTTP service at `$SIM_URL`
(JSON in and out; images are base64 JPEG). The Python client `/opt/tools/rw_client.py` wraps it:

```python
from rw_client import Robot, EpisodeOver
r = Robot()                                     # connects to $SIM_URL
spec = r.spec()                                 # everything below, as JSON
obs = r.observe(cameras=["cam_head"], seconds=0)   # one frame now; seconds > 0: watch (uses steps)
img = obs["frames"][-1]["images"]["cam_head"]      # uint8 (H, W, 3)
state = obs["state"]                            # 58 values, names in spec["state"]["names"]
res = r.submit(A, dt=0.04, fps=5)            # A: (T, 14) joint targets, rows dt apart
res["clipped"], res["stopped"], res["frames"], res["episode"]
r.finish()                                      # you are done: the state now is judged
```

- `POST /observe {"cameras", "seconds", "fps"}` → `{"frames": [{"t", "step", "state", "images", "camera_poses"}], "state", "episode"}`.
  `seconds = 0` costs no step; `seconds > 0` holds the robot and records, 25 steps per second.
- `POST /submit {"actions", "dt", "cameras", "fps"}` → `{"executed_rows", "clipped", "stopped", "frames", "state", "episode"}`.
  Rows are absolute joint targets (rad), `dt` apart (`dt` a multiple of 0.04 s, a chunk at most
  10 s); the service interpolates linearly at 25 Hz from the current target and returns when the
  motion is done. Values outside the limits are clipped (listed in `clipped`). A row that would exceed a joint's speed or
  leave the safe area is not executed, nor anything after it: `stopped` says why; the rows before it ran.
- `POST /finish {}`: ends the episode. Afterwards every action is refused (409).
- `POST /kinematics`: `{"fk": q}` → link poses; `{"ik": {"link", "pose", "seed"}}` → `{"ok", "q"}` (links: `left_link6`, `right_link6`). Python: `r.fk(q)`, `r.ik(link, pose, seed)`.
- Every response has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`. 400 = malformed request
  (nothing ran, the reason is in `error`); 409 = the episode is over; 503 = the scene is still being set up (retry).
- One call returns at most 600 images (cameras × frames).

Joints (the action vector, in this order; limits, max speed):
   0. `left_joint1`: -2.6 .. 2.6, at most 2 /s
   1. `left_joint2`: -0.6 .. 2.9, at most 2 /s
   2. `left_joint3`: -1.2 .. 2.9, at most 2 /s
   3. `left_joint4`: -1.9 .. 1.9, at most 3 /s
   4. `left_joint5`: -1.6 .. 1.6, at most 3 /s
   5. `left_joint6`: -3.1 .. 3.1, at most 3 /s
   6. `left_gripper`: 0 .. 1, at most 2 /s
   7. `right_joint1`: -2.6 .. 2.6, at most 2 /s
   8. `right_joint2`: -0.6 .. 2.9, at most 2 /s
   9. `right_joint3`: -1.2 .. 2.9, at most 2 /s
  10. `right_joint4`: -1.9 .. 1.9, at most 3 /s
  11. `right_joint5`: -1.6 .. 1.6, at most 3 /s
  12. `right_joint6`: -3.1 .. 3.1, at most 3 /s
  13. `right_gripper`: 0 .. 1, at most 2 /s

State (`state`, every frame): `joint_pos` columns 0..13, `tcp_pose` columns 14..27, `gripper_cmd` columns 28..29, `joint_vel` columns 30..43, `gripper_opening` columns 44..45, `joint_effort` columns 46..57; names in `spec["state"]["names"]`.

Cameras:
- `cam_head`: 640×480 RGB, fixed (`world_to_camera` in /spec); intrinsics in /spec
- `cam_left_wrist`: 640×480 RGB, on `left_link6` (it moves; each frame has its pose in `camera_poses`); intrinsics in /spec
- `cam_right_wrist`: 640×480 RGB, on `right_link6` (it moves; each frame has its pose in `camera_poses`); intrinsics in /spec

World frame: task world: scene frame S + 0.765 m in z (table top z = 0.765), x right, y forward, z up; arm bases at (-0.3, -0.45, 0.765) and (0.3, -0.45, 0.765) facing +y; length in m, angle in rad; quaternions wxyz.

## External material
You may install packages you need (pip, apt). Please solve the task yourself: do not search the web for, or download, a
ready-made solution to it. This is an honour rule; trials are reviewed. The network reaches your model's API, the package
registries and the robot service only.

## Resources
Your container: **2 CPUs**, **8 GiB of memory**, no GPU. The robot service runs on its own computer.

## Time limit
You have 3600 seconds to complete this task. The time counts from the start of your session (`episode.time_left_s`
counts from your first request to the robot). When it is up you are stopped without warning and the episode is judged as
it stands.
