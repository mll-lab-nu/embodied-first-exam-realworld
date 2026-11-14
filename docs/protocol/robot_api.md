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
- **A. The ready-made service** (recommended): `robot_service/service.py`. The lab writes one driver class that reads
  the joints, sends joint targets and grabs images (section 3). Everything else in this document is already implemented.
- **B. Your own implementation**: follow this document, then run `robot_service/conformance.py` (section 5); it must
  pass every check.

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

From the repository root, one start per trial:

```bash
TOKEN=$(openssl rand -hex 12)          # the operator console's password for this trial
PYTHONPATH=robot_service:examples python3 robot_service/service.py \
  --driver my_driver:MyArm --driver-args '{"robot_ip": "192.168.1.10"}' \
  --task tasks/robodojo/robodojo-cover-blocks-real/service.json \
  --trial T-0001 --data ~/trials --console-token "$TOKEN" --console-bind 0.0.0.0
```

The operator opens `http://<robot PC>:8080/?token=<TOKEN>`.

| Option | Default | Meaning |
|---|---|---|
| `--driver module:Class` | required | your driver class; its module must be on `PYTHONPATH`, together with `robot_service/` |
| `--driver-args JSON` | `{}` | keyword arguments for the driver's constructor |
| `--task` | required | the task's `service.json` |
| `--trial` | required | the trial id; a new one for every trial |
| `--data` | `/data/trials` | where trial folders are written |
| `--console-token` | `$RW_CONSOLE_TOKEN` | required: the operator console's password |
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
[examples/my_driver.py](../../examples/my_driver.py) is a skeleton to copy and
[robot_service/fake_driver.py](../../robot_service/fake_driver.py) runs without hardware.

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

The AI's `instruction.md` is generated by `scripts/make_task.py` from three layers ([task_template.md](task_template.md)):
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

Start the service with a test trial id, press "Reset done", keep people out of reach, then on the AI host:

```bash
ROBOT_PC=192.168.1.20      # the robot PC's address
python3 robot_service/conformance.py --url http://$ROBOT_PC:8000 --finish
```

It checks every endpoint, the errors and the absence of privileged information; the only motion it makes is holding
the robot in place. `--finish` ends the test trial. Every check must pass.
