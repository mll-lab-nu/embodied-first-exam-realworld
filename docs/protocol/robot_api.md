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

Two ways to deploy:
- **A. The ready-made service** (the default): `robot_service/service.py`. The lab fills in one driver class,
  `robot_service/my_robot.py`, that reads the joints, sends joint targets and grabs images (section 3). Everything else
  in this document is already implemented, the same way in every lab.
- **B. Your own implementation**, by agreement with the evaluator: follow this document, then run
  `robot_service/conformance.py` (section 5); it must pass every check.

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
             "units": "rad; grippers 0 = closed .. 1 = open"},
  "state": {"names": ["left_joint1", "...", "left_link6_x", "..."],
            "groups": {"joint_pos": [0, 14, "rad"], "tcp_pose": [14, 14, "m + quaternion wxyz"]}},
  "cameras": {"cam_head": {"width": 640, "height": 480, "intrinsics": [[288.1, 0, 320], [0, 288.1, 240], [0, 0, 1]],
                           "mount": {"type": "static", "world_to_camera": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
              "cam_left_wrist": {"...": "...", "mount": {"type": "link", "link": "left_link6", "link_to_camera": [["..."]]}}},
  "default_cameras": ["cam_head"],
  "world": {"frame": "x right, y forward (away from the arms), z up; z = 0 at the table top", "units": {"length": "m"},
            "quaternion_order": "wxyz"},
  "kinematics_links": ["left_link6", "right_link6"],
  "limits": {"time_s": 3600, "steps": 800, "max_chunk_s": 10, "max_images_per_call": 600},
  "resets": 0,
  "endpoints": ["/spec", "/observe", "/submit", "/finish", "/kinematics"]
}
```

- `execution`: `wait` = `/submit` returns when the motion is done and the robot holds the last target between
  requests; `realtime` = it returns at once (dynamic tasks only).
- `state.groups`: each group is `[first column, number of columns]`, optionally a third item with the unit.
- `world_to_camera` and `link_to_camera` are 3×4 matrices in the OpenCV camera frame. A wrist camera's pose changes
  with the arm and comes with every frame (`camera_poses`).
- `default_cameras`: the cameras `/observe` and `/submit` return when the request names none.
- `kinematics_links`: the links `/kinematics` handles (only with `/kinematics`).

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
  says why. The rows before it run normally; `executed_rows` counts them.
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

- `GET`: the operator's messages with an id above `since`: `{"messages": [{"id", "t", "text"}]}`. It does not start
  the episode clock.
- `POST {"text": "..."}`: a message from the AI to the operator, shown on the console.
- When the operator has sent messages the AI has not received yet, the next response carries them as `operator_messages`.

### `POST /kinematics` (optional)

- Forward: `{"fk": [q...]}` → `{"poses": {"left_link6": [x, y, z, qw, qx, qy, qz], ...}}`
- Inverse: `{"ik": {"link": "left_link6", "pose": [...7...], "seed": [q...]}}` → `{"ok": true, "q": [...]}`

### `episode`

Every successful response except `/spec` carries it:

```json
{"steps_used": 120, "steps_left": 680, "time_left_s": 3012.5, "done": false, "reason": null, "resets_left": 0}
```

`reason`: `finish`, `time_limit`, `step_limit`, `fault: ...`, `operator_fail`, `agent_stopped`, `void`.

### Errors

| Code | Meaning |
|---|---|
| 400 | malformed request; nothing is executed and the episode goes on; `{"error": "..."}` says why |
| 409 | the episode is over |
| 503 | the operator has not pressed "Reset done" yet; retry later |

## 2. What the service must do

1. **No answers.** No object poses, no hint of success. The AI gets only the cameras listed in `/spec` and the robot's
   own state.
2. **Safety.**
   - Clip out-of-range values; refuse motions that are too fast or leave the safe area.
   - Never send two commands closer together than one control period, even after a delay.
   - A protective stop or collision reported by the controller ends the episode (`fault`), during motion or between
     requests.
3. **Timing.**
   - The episode clock starts at the AI's first request other than `/spec` and `GET /message`.
   - The episode ends at the time limit, when the steps run out, or at `/finish`; the robot stops and holds.
   - Between requests the robot holds the last target.
4. **Records.** One folder per trial, `<data>/<trial id>/`:

   | File | Content |
   |---|---|
   | `spec.json` | the `/spec` served in this trial |
   | `calls.jsonl` | every request |
   | `trajectory.csv` | target and measured joints, every control period of motion or watching |
   | `proprio.csv` | the robot's state (`/spec` `state.names`): at "Reset done", every control period of motion, and after the end |
   | `events.jsonl` | buttons, faults, start and end |
   | `messages.jsonl` | the messages between the operator and the AI (assisted trials) |
   | `video/<camera>.mjpeg`, `video/<camera>.jsonl` | every camera for the whole trial, the judges' cameras included, with a timestamp per frame |
   | `final.json` | why it ended, steps and time used, pauses, interventions (messages), the operator's verdict |

5. **One service start per trial.** Start the service with a new trial id for every trial; it refuses a trial id whose
   folder exists. It first waits for the operator's "Reset done"; until then the motion endpoints return 503.

## 3. Deploying the ready-made service (option A)

### Install

On the robot PC: Python 3.11 or newer, then `pip install -r requirements.txt` (numpy, pillow, requests).

### Start it

From the repository root. First check the driver, then one start per trial:

```bash
python3 robot_service/service.py --check --task tasks/robodojo/robodojo-cover-blocks-real
python3 robot_service/service.py --task tasks/robodojo/robodojo-cover-blocks-real --trial T-0001
```

At every start the service checks the driver without moving the robot and refuses to start on a failure; then it
prints the operator console's link, `http://<robot PC>:8080/?token=<token>`.

| Option | Default | Meaning |
|---|---|---|
| `--check` | off | check the driver (read-only, then holding still), then run the conformance test (section 5) against this service on 127.0.0.1, and exit. With `--task`, also what the task needs |
| `--driver` | `robot_service/my_robot.py` | the driver: a file (`path.py`, or `path.py:Class` when it has several), `fake` (`fake_driver.py`), or `module:Class` on the Python path |
| `--driver-args JSON` | `{}` | keyword arguments for the driver's constructor |
| `--task` | required for a trial | the task folder (`tasks/<benchmark>/<task>`) or its `service.json` |
| `--trial` | required for a trial | the trial id; a new one for every trial |
| `--data` | `~/trials` | where trial folders are written |
| `--console-token` | `$RW_CONSOLE_TOKEN`, else a new random one (printed) | the operator console's password |
| `--port`, `--bind` | `8000`, `0.0.0.0` | the AI's API |
| `--console-port`, `--console-bind` | `8080`, `127.0.0.1` | the operator console; `--console-bind 0.0.0.0` to open it from another computer on the LAN |
| `--live-board URL` | `$RW_LIVE_BOARD` | the [live board](../live_board.md)'s link with its token, for the console's AI-container panel |
| `--start` | off | press "Reset done" at start; tests only |

### Network

The API has no password: only the AI host may reach port 8000, and only the lab's LAN may reach port 8080. For
example, with `ufw` on the robot PC (AI host 192.168.1.30, lab LAN 192.168.1.0/24):

```bash
sudo ufw allow from 192.168.1.30 to any port 8000 proto tcp
sudo ufw deny 8000/tcp
sudo ufw allow from 192.168.1.0/24 to any port 8080 proto tcp
sudo ufw deny 8080/tcp
```

### Task settings (`service.json`)

| Key | Meaning |
|---|---|
| `time_limit_s`, `step_limit` | the episode's limits |
| `resets` | how many times the AI may call `/reset` |
| `max_chunk_s`, `max_images_per_call` | limits of one `/observe` or `/submit` |
| `cameras` | the cameras the AI may use (default: all the driver's cameras) |
| `assistance` | `none` for official trials; anything else (e.g. `chat`) enables chat |
| `record_fps`, `record_after_end_s` | the recordings' frame rate, and how long they go on after the end |
| `reset_timeout_s` | how long a `/reset` may wait for the operator |
| `required_proprio` | state groups the task needs from the driver (e.g. `tcp_pose` for a judging tool); the service refuses to start without them |

### The driver

A Python class; [robot_service/driver.py](../../robot_service/driver.py) defines the contract,
[robot_service/my_robot.py](../../robot_service/my_robot.py) is the lab's file to fill in (every method to write is
marked TODO, with its units and frames) and [robot_service/fake_driver.py](../../robot_service/fake_driver.py) is a
working example without hardware.

| Method | Purpose |
|---|---|
| `info()` | joint names, limits, max speeds, start pose, control rate, camera intrinsics and extrinsics, judges' camera names, state layout, world frame, `watchdog_s` |
| `read()` | measured joints and state now, and any fault the controller reports |
| `command(q)` | joint targets for this control period, non-blocking |
| `hold()` | stop and hold the current position |
| `heartbeat()` | called at 10 Hz whatever happens: the service is alive |
| `images(names)` | one frame per camera |
| `link_pose(link)` | pose of the link a wrist camera is mounted on |
| `fk(q)`, `ik(...)` | optional; they enable `/kinematics` and the safe-area check (`workspace` in `info()` requires `fk`) |
| `check_scene()`, `close()` | optional: check the scene after "Reset done"; release the robot |

- The driver runs its own watchdog: no `command()` and no `heartbeat()` for `watchdog_s` → stop the robot.
- The service calls the driver from several threads (control loop, recorder, console): `read()` and `command()` must
  never wait for `images()`.

## 4. The AI's prompt

The evaluator generates the AI's `instruction.md` with `scripts/make_task.py` from three layers ([task_template.md](task_template.md)):
- **task**: goal and success criteria, the same for every lab;
- **site**: the lab's site table, only the slots the task declares;
- **robot**: this service's `/spec`, which fills in the API usage, joints, cameras and limits.

```bash
T=tasks/robodojo/robodojo-cover-blocks-real; ROBOT_PC=192.168.1.20      # the task folder, the robot PC's address
python3 scripts/make_task.py $T --site $T/sites/my-lab.md --spec-url http://$ROBOT_PC:8000/spec --out runs/my-lab/task
```

The AI container has `rw_client.py`, so a few lines of Python reach the robot; plain HTTP works too. The address
comes from `RW_ROBOT_URL` on the machine that runs Harbor; the task's `docker-compose.yaml` passes it into the
container as `ROBOT_URL`.

## 5. Conformance test

`robot_service/conformance.py` checks every endpoint, the errors and the absence of privileged information; the only
motion it makes is holding the robot in place. Every check must pass.

- With the ready-made service, `service.py --check` runs it by itself, in the same process (section 3).
- Against a running service (option B, or the robot PC seen from the AI host): start the service with a test trial
  id, press "Reset done", keep people out of reach, then

  ```bash
  ROBOT_PC=192.168.1.20      # the robot PC's address
  python3 robot_service/conformance.py --url http://$ROBOT_PC:8000 --finish
  ```

  `--finish` ends the test trial.
