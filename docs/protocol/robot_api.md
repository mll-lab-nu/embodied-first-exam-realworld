# Robot service API (efe-robot/1)

The lab runs an HTTP service on the robot PC, port 8000. The AI container calls it directly; nothing sits in between.

| Endpoint | Required | Purpose |
|---|---|---|
| `GET /spec` | yes | describes the robot |
| `POST /observe` | yes | camera images and robot state |
| `POST /submit` | yes | executes a sequence of joint targets |
| `POST /finish` | yes | the AI ends the episode |
| `POST /reset` | tasks that allow retries | start again |
| `GET /message`, `POST /message` | assisted trials | talk with the operator |
| `POST /kinematics` | optional | forward and inverse kinematics |

Two ways to deploy, pick one:
- **A. Our ready-made service** (recommended): `robot_service/service.py`. The lab writes one driver class
  (`robot_service/driver.py`) that reads the joints, sends joint targets and grabs images. The rules, records and
  operator console below are already implemented.
- **B. Your own implementation**: follow this document, then run `robot_service/conformance.py`; it must pass every check.

Requests and responses are JSON. Images are base64-encoded JPEG. Lengths in metres, angles in radians, quaternions
`[w, x, y, z]`.

## 1. Endpoints

### `GET /spec`

The robot description; it does not change during a trial. The AI reads it to learn how to control the robot, and the
AI's `instruction.md` is generated from it (section 4).

```json
{
  "api": "efe-robot/1",
  "robot": "arx-x5-bimanual",
  "control_hz": 25,
  "execution": "wait",
  "action": {"type": "joint_position",
             "names": ["left_joint1", "...", "left_gripper", "right_joint1", "...", "right_gripper"],
             "lo": [-3.1, "..."], "hi": [3.1, "..."], "vmax": [2.0, "..."],
             "units": "rad; gripper 1 = open .. 0 = closed"},
  "state": {"names": ["left_joint1", "...", "left_link6_x", "..."],
            "groups": {"joint_pos": [0, 14], "tcp_pose": [14, 14]}},
  "cameras": {"cam_head": {"width": 640, "height": 480, "intrinsics": [[288.1, 0, 320], [0, 288.1, 240], [0, 0, 1]],
                           "mount": {"type": "static", "world_to_camera": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
              "cam_left_wrist": {"...": "...", "mount": {"type": "link", "link": "left_link6", "link_to_camera": [["..."]]}}},
  "world": "x right (from the left arm to the right arm), y forward, z up; table top z = 0.765 m; ...",
  "limits": {"time_s": 3600, "steps": 800, "max_chunk_s": 10, "max_images_per_call": 600},
  "resets": 0,
  "endpoints": ["/spec", "/observe", "/submit", "/finish", "/kinematics"]
}
```

- `execution`: `wait` = `/submit` returns when the motion is done and the robot holds the last target between
  requests; `realtime` = it returns at once (dynamic tasks only).
- `state.groups`: each group is `[first column, number of columns]`, optionally a third item with the unit.
- `world_to_camera` is a 3×4 matrix in the OpenCV camera frame. A wrist camera's pose changes with the arm and comes
  with every frame.

### `POST /observe`

```json
request   {"cameras": ["cam_head"], "seconds": 0, "fps": 10}
response  {"frames": [{"t": 12.3, "step": 40, "state": [...], "images": {"cam_head": "<base64 jpeg>"},
                       "camera_poses": {"cam_left_wrist": [[...3x4 world_to_camera...]]}}],
           "state": [...], "episode": {...}}
```

- `seconds = 0`: one frame now; uses no steps.
- `seconds > 0`: the robot holds still and the service records at `fps` for that time; uses `seconds × control_hz` steps.

### `POST /submit`

```json
request   {"actions": [[...14 values...], ...], "dt": 0.04, "cameras": ["cam_head"], "fps": 10}
response  {"executed_rows": 25, "clipped": [[row, column], ...], "stopped": null, "frames": [...], "state": [...], "episode": {...}}
```

- Each row is a set of joint targets; rows are `dt` seconds apart. `dt` is a whole multiple of the control period;
  the service interpolates linearly between rows at the control rate, starting from the current target.
- Values outside `lo`/`hi` are clipped and executed; they are listed in `clipped`.
- A step that would exceed a speed limit or leave the safe area is not executed, nor anything after it; `stopped`
  says why. The rows before it run normally.
- `frames` are recorded at `fps` during the motion.

### `POST /finish`

`{}` → `{"ok": true, "episode": {...}}`. The episode ends here and the current state is judged; after it every
`/submit`, `/finish` and `/reset` returns 409.

### `POST /reset` (tasks that allow retries, `spec.resets > 0`)

- The robot returns to its start pose, the operator rebuilds the scene and presses "Reset done", then the new start
  frames come back (same format as `/observe`).
- The clock keeps running while waiting.
- Returns 400 when no resets are left.

### `GET /message?since=<id>`, `POST /message` (assisted trials)

- `GET`: the operator's messages with an id above `since`: `{"messages": [{"id", "t", "text"}]}`.
- `POST {"text": "..."}`: a message from the AI to the operator, shown on the console.
- Every response carries `operator_messages`: the operator messages not yet delivered.

### `POST /kinematics` (optional)

- Forward: `{"fk": [q...]}` → `{"poses": {"left_link6": [x, y, z, qw, qx, qy, qz], ...}}`
- Inverse: `{"ik": {"link": "left_link6", "pose": [...7...], "seed": [q...]}}` → `{"ok": true, "q": [...]}`

### `episode` (in every response)

```json
{"steps_used": 120, "steps_left": 680, "time_left_s": 3012.5, "done": false, "reason": null, "resets_left": 0}
```

`reason`: `finish`, `time_limit`, `step_limit`, `fault: ...`, `operator_fail`, `void`.

### Errors

| Code | Meaning |
|---|---|
| 400 | malformed request; nothing is executed, `{"error": "..."}` says why |
| 409 | the episode is over |
| 503 | the operator has not pressed "Reset done" yet; retry later |

## 2. What the service must do

1. **No answers.** No object poses, no hint of success. The AI gets only the cameras listed in `/spec` and the robot's
   own state.
2. **Safety.** Clip out-of-range values; refuse motions that are too fast or leave the safe area; a protective stop
   or collision reported by the controller ends the episode (`fault`).
3. **Timing.**
   - The AI's time starts at its first request.
   - The episode ends at the time limit, when the steps run out, or at `/finish`; the robot stops and holds.
   - Between requests the robot holds the last target.
4. **Records.** One folder per trial:

   | File | Content |
   |---|---|
   | `calls.jsonl` | every request |
   | `trajectory.csv` | target and measured joints, every control period |
   | `events.jsonl` | buttons, messages, faults, start and end |
   | `video/<camera>.mjpeg` | every camera for the whole trial, the judges' cameras included |
   | `final.json` | why it ended, steps and time used, interventions |

5. **One service start per trial.** Start the service with a new trial id for every trial. It first waits for the
   operator's "Reset done"; until then the motion endpoints return 503.

## 3. Deploying the ready-made service (option A)

```bash
python3 robot_service/service.py \
  --driver my_robot_driver:MyDriver --driver-args '{"ip": "192.168.1.10"}' \
  --task tasks/robodojo/robodojo-cover-blocks-real/service.json \
  --trial T-0001 --data /data/trials \
  --console-token <token>
```

- Port 8000: the AI's API.
- Port 8080: the operator console, behind a token. Open it to the lab's LAN only, not to the AI host.
- Task settings (time limit, steps, retries, the AI's cameras) are in the task's `service.json`.

The driver class implements:

| Method | Purpose |
|---|---|
| `info()` | joint names, limits, max speeds, start pose, control rate, camera intrinsics and extrinsics, judges' camera names |
| `read()` | measured joints and state now, and any fault the controller reports |
| `command(q)` | joint targets for this control period, non-blocking |
| `hold()` | stop and hold the current position |
| `images(names)` | one frame per camera |
| `link_pose(link)` | pose of the link a wrist camera is mounted on |
| `fk(q)`, `ik(...)` | optional; they enable `/kinematics` and the safe-area check |

The driver runs its own watchdog: no `command()` and no `heartbeat()` for 0.5 s → stop the robot.
`robot_service/fake_driver.py` is the smallest working driver; `examples/my_driver.py` is a skeleton to copy for a real robot.

## 4. The AI's prompt

The AI's `instruction.md` is generated by `scripts/make_task.py` from three layers ([task_template.md](task_template.md)):
- **task**: goal and success criteria, the same for every lab;
- **site**: the lab's site table, only the slots the task declares;
- **robot**: this service's `/spec`, which fills in the API usage, joints, cameras and limits.

```bash
python3 scripts/make_task.py tasks/<task> --site tasks/<task>/sites/<lab>.md --spec-url http://<robot-pc>:8000/spec --out <dir>
```

The AI container has `rw_client.py`, so a few lines of Python reach the robot; plain HTTP works too. The task's
`docker-compose.yaml` passes the address as `SIM_URL=http://<robot-pc>:8000`.
