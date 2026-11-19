# Robot service API (efe-robot/1)

An HTTP service on the robot PC, port 8000. The AI container calls it directly; nothing sits in between.

| Endpoint | Required | Purpose |
|---|---|---|
| `GET /spec` | yes | describes the robot |
| `POST /observe` | yes | camera images and robot state |
| `POST /submit` | yes | executes a sequence of joint targets |
| `POST /finish` | yes | the AI ends the episode |
| `POST /reset` | tasks that allow retries | start again |
| `GET /message`, `POST /message` | assisted trials | talk with the operator |
| `POST /kinematics` | optional | forward and inverse kinematics |

Our `robot_service/service.py` implements all of this document; a lab writes only its robot's driver,
`robot_service/my_robot.py` (section 3). A lab may run its own implementation instead: it must pass the same
conformance test (section 5).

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

## 3. Our service

On the robot PC, from the repository root, with Python 3.11+ and `pip install -r requirements.txt`: first check the
driver, then one start per trial.

```bash
python3 robot_service/service.py --check --task tasks/robodojo/robodojo-cover-blocks-real
python3 robot_service/service.py --task tasks/robodojo/robodojo-cover-blocks-real --trial T-0001
```

Every start checks the driver without moving the robot and refuses to start on a failure; then it prints the operator
console's link, `http://<robot PC>:8080/?token=<token>`. The token is kept in `<data>/.console_token`, so the link stays
the same.

| Option | Default | Meaning |
|---|---|---|
| `--check` | | check the driver (read-only, then holding still), then run the conformance test (section 5) against this service on 127.0.0.1, and exit. With `--task`, also what the task needs |
| `--check --url URL` | | only the conformance test, against a running service |
| `--task` | | the task folder (`tasks/<benchmark>/<task>`) or its `service.json` |
| `--trial` | | the trial id; a new one for every trial |
| `--driver` | `robot_service/my_robot.py` | the driver: a file (`path.py`, or `path.py:Class`), `fake` (`fake_driver.py`), or `module:Class` |
| `--driver-args JSON` | `{}` | keyword arguments for the driver's constructor |
| `--data` | `~/trials` | where trial folders are written |

Ports, addresses and the console's token: `--help`.

### Network

The API has no password: only the AI computer may reach port 8000. The console (8080) needs its token; keep it to the
lab's LAN. For example, with `ufw` on the robot PC (AI computer 192.168.1.30, lab LAN 192.168.1.0/24):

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

A Python class: [robot_service/driver.py](../../robot_service/driver.py) defines the contract;
[robot_service/my_robot.py](../../robot_service/my_robot.py) is the lab's file to fill in, with the units and frames of
every method; [robot_service/fake_driver.py](../../robot_service/fake_driver.py) is a working example without hardware.
The driver runs its own watchdog (no `command()` and no `heartbeat()` for `watchdog_s`: stop the robot), and `read()`
and `command()` never wait for `images()`: the service calls the driver from several threads.

## 4. The AI's prompt

`scripts/make_task.py` generates the AI's `instruction.md` from the task's template and values, the same for every lab,
and this service's `/spec`, which fills in the API usage, joints, cameras and limits ([task_template.md](task_template.md));
`scripts/run_trial.py` does it for every trial. The AI container has `rw_client.py`, so a few lines of Python reach the
robot; plain HTTP works too. Its address, `ROBOT_URL`, comes from `RW_ROBOT_URL` on the machine that runs Harbor.

## 5. Conformance test

`robot_service/conformance.py` checks every endpoint, the errors and the absence of privileged information; the only
motion it makes is holding the robot in place. Every check must pass.

- With our service, `service.py --check` runs it by itself, in the same process (section 3).
- Against a running service, e.g. a lab's own implementation: start a test trial, press "Reset done", keep people out
  of reach, then `python3 robot_service/service.py --check --url http://<robot PC>:8000`. It ends the test trial.
