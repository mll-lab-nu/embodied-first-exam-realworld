# Robot service API

An HTTP service on the robot PC, port 8000. The AI container calls it directly; nothing sits in between. It speaks
`eai-standard/3.0`, the wire protocol of Embodied First Exam's simulated robots
([eai-standard.md](https://github.com/mll-lab-nu/embodied-first-exam/blob/main/docs/protocol/eai-standard.md)): the
same endpoints, `/spec` keys, `meta` counters and episode rules. Where a real robot needs something else, the
difference is in section 6 and in `/spec.timing.deviations`.

| Endpoint | Required | Purpose |
|---|---|---|
| `GET /spec` | yes | describes the robot |
| `GET /status` | yes | the episode's counters, no images |
| `POST /observe` | yes | camera images and robot state; nothing moves |
| `POST /submit` | yes | executes a chunk of joint targets, or holds still for a while |
| `POST /finish` | yes | the AI ends the episode |
| `POST /reset` | tasks with a reset budget | start again |
| `POST /kinematics` | optional | forward and inverse kinematics |
| `GET /message`, `POST /message` | assisted trials | talk with the operator |

Anything else is a 404, and so is `/reset` without a reset budget, `/kinematics` on a robot without it and `/message`
in an official trial.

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
  "protocol": "eai-standard/3.0", "simulator": "none", "robot": "arx-x5-bimanual",
  "control_hz": 25, "control_dt": 0.04, "max_chunk_s": 10, "max_video_fps": 25, "max_frames_per_call": 600,
  "max_control_steps": 800,
  "action_types": {"joint_position": {"dim": 14, "layout": ["left_joint1", "...", "right_gripper"],
                                      "units": "rad; grippers 0 = closed .. 1 = open",
                                      "limits": {"left_joint1": [-2.6, 2.6], "...": "..."},
                                      "velocity_limits": {"left_joint1": 2.0, "...": "..."}, "semantics": "..."}},
  "proprio_layout": ["left_joint1", "...", "left_link6_x", "..."],
  "proprio_groups": {"joint_pos": [0, 14, "rad"], "tcp_pose": [14, 14, "m + quaternion wxyz"]},
  "cameras": {"cam_head": {"rgb": true, "depth": false, "resolution": [640, 480],
                           "intrinsic_cv": [[288.1, 0, 320], [0, 288.1, 240], [0, 0, 1]],
                           "mount": {"type": "static", "extrinsic_cv": [["...3x4..."]], "cam2world_gl": [["...4x4..."]]}},
              "cam_left_wrist": {"...": "...", "mount": {"type": "link", "parent_link": "left_link6",
                                                         "link_T_cam_cv": [["...4x4..."]]}}},
  "default_cameras": ["cam_head"],
  "world": {"frame": "x right, y forward (away from the arms), z up; z = 0 at the table top", "units": {"length": "m"},
            "quaternion_order": "wxyz"},
  "kinematics": {"endpoint": "/kinematics", "joint_names": ["..."], "frame": "world", "quaternion_order": "wxyz",
                 "links": ["left_link6", "right_link6"], "ik_targets": ["left_link6", "right_link6"]},
  "budget": {"reset": 0, "steps": 800, "wall_clock_s": 3600, "clock": "..."},
  "timing": {"realtime": false, "control_dt": 0.04, "submit": "...", "observe": "...",
             "recorder": {"cameras": ["cam_head", "..."], "fps": 5, "buffer_s": 3, "records": "always", "depth": []},
             "deviations": [{"rule": "...", "here": "...", "why": "..."}]},
  "success_signal": "hidden: ...", "on_service_error": "..."
}
```

- `action_types.joint_position`: the action vector in `layout` order, its `limits` (values outside are clipped) and
  `velocity_limits` (a faster row is refused, below).
- `proprio_groups`: each group is `[first column, number of columns, unit]` of `proprio_layout`.
- Camera geometry as in eai-standard: `extrinsic_cv` (3×4) maps world to the camera's OpenCV frame; `cam2world_gl`
  (4×4) is the camera pose with OpenGL axes. A wrist camera's `mount` is its link and `link_T_cam_cv`
  (world_T_cam = FK(link) · link_T_cam_cv); its pose comes with every frame.
- `default_cameras`: the cameras `/observe` and `/submit` return when the request names none.
- `kinematics`: only with `/kinematics`. `budget.reset > 0` adds `reset`; an assisted trial adds `assistance`.
- `max_control_steps` and `budget.steps` are the step limit; `budget.wall_clock_s` is the time limit.

### `GET /status`

`{"calls", "control_steps", "done", "reason", "step_limit", "steps_left", "time_s", "time_left_s", "elapsed_s",
"scene_ready"}`, with a reset budget also `episode`, `control_steps_total` and `resets_left`. It is never refused,
not after `/finish` either.

### `POST /observe`

```json
request   {"cameras": ["cam_head"], "last_s": 0, "video_fps": 5}
response  {"meta": {...}, "frames": [{"frame_step": 40, "frame_time_s": 12.3, "proprio": [...],
                                      "images": {"cam_head": "<base64 jpeg>"}, "extrinsic_cv": {"cam_head": [[...]]}}]}
```

- It only reads: nothing moves and no step is used.
- `last_s = 0` (the default): one frame, now. `last_s = n`: also the frames the recorder kept of the last n seconds
  (at most `timing.recorder.buffer_s`), `video_fps` apart; the frame of now comes last. `meta.last_s` says what they
  cover. `video_fps` defaults to the recorder's rate (`timing.recorder.fps`), at most `max_video_fps`.
- `seconds > 0` is a 400 that names the hold chunk.

### `POST /submit`

```json
request   {"type": "joint_position", "actions": [[...14 values...], ...], "dt": 0.04, "interpolate": "linear",
           "cameras": ["cam_head"], "video_fps": 10}
hold      {"type": "joint_position", "interpolate": "hold", "seconds": 2.0, "cameras": ["cam_head"]}
response  {"meta": {"executed_rows": 25, "control_steps_chunk": 25, "duration_s": 1.0, "planned_duration_s": 1.0,
                    "clipped": [{"row": 3, "index": 6, "reason": "above_limit"}], "n_clipped": 1, "stopped": null, ...},
           "frames": [...]}
```

- Each row is a set of joint targets; rows are `dt` seconds apart. `dt` is a whole multiple of the control period.
  The service streams the rows at the control rate from the target in force, `linear` (default) or `hold` between
  rows, and answers when the motion is done.
- **A hold chunk** (`interpolate: "hold"`, `seconds`, no rows) holds the last target for that long: whole control
  periods, at least one, at most `max_chunk_s`. Its answer has `hold: true` and `executed_rows: 0`. Rows and `seconds`
  together, or no rows without a hold, are a 400.
- Values outside `limits` are clipped and executed; they are listed in `clipped`.
- A step that would exceed a speed limit or leave the safe area is not executed, nor anything after it; `stopped`
  says why. The rows before it run normally; `executed_rows` counts them.
- `frames` are recorded at `video_fps` during the motion. A chunk covers at most `max_chunk_s`; one answer carries at
  most `max_frames_per_call` images (cameras × frames), else the request is a 400 and nothing runs.

### `POST /finish`

`{}` (or no body) → `{"ok": true, ...the /status fields}`. The episode ends here (`reason = "finished"`) and the
current state is judged. After it every call but `GET /spec` and `GET /status` returns 409.

### `POST /reset` (tasks with a reset budget, `budget.reset > 0`)

- The robot returns to its start pose, the operator rebuilds the scene and presses "Reset done", then the new
  episode's first frame comes back (same format as `/observe`). Meanwhile every other call returns 503, until the
  service has checked the scene and switched to the new episode (`episode` + 1, `control_steps` 0).
- The clock keeps running while waiting. Only the last episode is judged.
- 409 when no resets are left (`{"error": "reset budget exhausted", "budget": N}`) or after the episode has ended.

### `POST /kinematics` (optional)

It never moves the robot.

- Forward: `{"op": "fk", "q": [...], "links": [...]?}` → `{"ok": true, "op": "fk", "frame": "world", "poses":
  {"left_link6": [x, y, z, qw, qx, qy, qz], ...}}`
- Inverse: `{"op": "ik", "targets": {"left_link6": [...7...]}, "seed": [...]?}` (one link of `kinematics.ik_targets`)
  → `{"ok": true, "op": "ik", "frame": "world", "q": [...], "error": {"left_link6": {"pos_m", "rot_rad"}}}`; no
  solution is `ok: false`, never an error.

### `GET /message?since=<id>`, `POST /message` (assisted trials)

- `GET`: the operator's messages with an id above `since`: `{"messages": [{"id", "t", "text"}]}`. It does not start
  the AI's clock.
- `POST {"text": "..."}`: a message from the AI to the operator, shown on the console.
- When the operator has sent messages the AI has not received yet, the next answer carries them as `operator_messages`.

### `meta`

Every answer of `/observe`, `/submit` and `/reset` carries it:

```json
{"calls": 12, "control_steps": 120, "step_limit": 800, "steps_left": 680, "time_s": 587.5, "time_left_s": 3012.5,
 "done": false, "reason": null, "proprio": {"layout": [...], "now": [...]}, "frame_step": 120,
 "cameras": {"cam_head": {"intrinsic_cv": [...], "extrinsic_cv": [...], "cam2world_gl": [...]}}, "ok": true}
```

With a reset budget it adds `episode`, `control_steps_total` and `resets_left`. No answer carries a success or
progress field.

### Episode end

The episode ends at whichever comes first. `reason` is in `/status`, `meta` and `final.json`; `ended_by` is in
`final.json`.

| `reason` | `ended_by` | When |
|---|---|---|
| `finished` | `finish` | the AI's `/finish` |
| `step_limit` | `step_limit` | the step limit is used up (the service's `end_step_limit`); the call that reaches it stops there and says so |
| `timeout` | `time_limit` | `time_s` reaches `budget.wall_clock_s` |
| `session_end` | `session_end` | the AI's session ended without `/finish` (`scripts/run_trial.py` tells the service) |
| `fault` | `failed` | the controller reported a protective stop, a collision or an e-stop (`detail` says which) |
| `operator_fail` | `failed` | the operator pressed "Fail" |
| `error` | `error` | the robot's driver raised an error (the call is answered 500) |
| `void` | `void` | the operator pressed "Void", or a reset could not be completed |

A success never ends the episode and is never shown. After a `finished` end every call but `GET /spec` and
`GET /status` is a 409; after any other end `/observe` still answers and `/submit`, `/finish` and `/reset` are 409.

### Errors

| Code | Meaning |
|---|---|
| 400 | malformed request; nothing is executed and the episode goes on; `{"error": "..."}` says why |
| 404 | an endpoint this robot or this task does not serve |
| 409 | the episode is over (`reason`), or no resets are left |
| 413 | a body over 64 MB |
| 500 | the driver failed; the episode has ended (`reason = "error"`) |
| 503 | the operator has not pressed "Reset done" yet, or is resetting the scene; retry later |

## 2. What the service must do

1. **No answers.** No object poses, no hint of success. The AI gets only the cameras listed in `/spec` and the robot's
   own state. `/spec.success_signal` says so.
2. **Safety.**
   - Clip out-of-range values; refuse motions that are too fast or leave the safe area.
   - Never send two commands closer together than one control period, even after a delay.
   - A protective stop or collision reported by the controller ends the episode (`fault`), during motion or between
     requests.
3. **Timing.**
   - The AI's clock (`time_s`) starts at its first request after "Reset done", any endpoint but `GET /message`.
   - The episode ends at the time limit, when the steps run out, or at `/finish`; the robot stops and holds.
   - Between requests the robot holds the last target.
4. **Records.** One folder per trial, `<data>/<trial id>/`:

   | File | Content |
   |---|---|
   | `spec.json` | the `/spec` served in this trial |
   | `calls.jsonl` | every request |
   | `trajectory.csv` | target and measured joints, every control period of motion or holding |
   | `proprio.csv` | the robot's state (`/spec` `proprio_layout`): at "Reset done", every control period of motion, and after the end |
   | `events.jsonl` | buttons, faults, start and end |
   | `messages.jsonl` | the messages between the operator and the AI (assisted trials) |
   | `video/<camera>.mjpeg`, `video/<camera>.jsonl` | every camera for the whole trial, the judges' cameras included, with a timestamp per frame |
   | `final.json` | `reason`, `ended_by`, `detail`, steps and time used, pauses, interventions (messages), the operator's verdict, `success_signal = "hidden"`, `verdict = "pending_judges"` |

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

Ports, addresses and the console's token: `--help`. The task's settings are its `service.json`
([tasks.md](tasks.md#servicejson)); the service refuses one with an unknown or a missing key.

### Network

The API has no password: only the AI computer may reach port 8000. The console (8080) needs its token; keep it to the
lab's LAN. For example, with `ufw` on the robot PC (AI computer 192.168.1.30, lab LAN 192.168.1.0/24):

```bash
sudo ufw allow from 192.168.1.30 to any port 8000 proto tcp
sudo ufw deny 8000/tcp
sudo ufw allow from 192.168.1.0/24 to any port 8080 proto tcp
sudo ufw deny 8080/tcp
```

### The driver

A Python class: [robot_service/driver.py](../../robot_service/driver.py) defines the contract;
[robot_service/my_robot.py](../../robot_service/my_robot.py) is the lab's file to fill in, with the units and frames of
every method; [robot_service/fake_driver.py](../../robot_service/fake_driver.py) is a working example without hardware.
The driver runs its own watchdog (no `command()` and no `heartbeat()` for `watchdog_s`: stop the robot), and `read()`
and `command()` never wait for `images()`: the service calls the driver from several threads.

## 4. The AI's prompt

`scripts/make_task.py` generates the AI's `instruction.md` from the task's template and values, the same for every lab,
and this service's `/spec`, which fills in the robot interface (client, MCP tools, endpoints, joints, state, cameras)
and the limits ([tasks.md](tasks.md#instructionmd)); `scripts/run_trial.py` does it for every trial. The AI container
has `rw_client.py`, so a few lines of Python reach the robot; plain HTTP and the MCP tools (below) work too. Its address, `ROBOT_URL`, comes from
`RW_ROBOT_URL` on the machine that runs Harbor.

The client follows eai-standard's: `Robot()`, `spec()`, `status()`, `wait_ready()`, `get_obs(cameras, last_s=0)`,
`submit(action_type, actions, dt, interpolate)`, `hold(seconds)`, `finish()`, and where the task has them `reset()`,
`fk()`, `ik()`, `say()`, `messages()`. `get_obs(seconds=...)` raises and names `hold`.

### MCP tools

The AI container also has the MCP server `efe-robot` (`agent_side/efe_mcp/server.py`, at `/opt/tools/efe_mcp/`; the
task's `[[environment.mcp_servers]]` entry has Harbor start it for the agent), as in eai-standard's "MCP tools": one
tool per agent-facing endpoint, `spec`, `observe`, `submit` (rows inline, from a file, or a hold chunk), `finish`, and
where the `/spec` has them `kinematics` and `reset` (the task's `environment/efe_mcp/manifest.json`, generated from the
`/spec`). A tool sends its endpoint's request through `rw_client.py` and returns the reply's `meta` unchanged; images
and arrays go to files under `/app/obs/` (`.png`, `.npy`). A call still running after 45 s returns `pending` with an
`operation` id, which `observe(operation=id)` collects. The client and the tools reach the same episode. `/status` and
`/message` have no tool. `agent_side/test_mcp.py` tests it against the service with the fake robot.

## 5. Conformance test

`robot_service/conformance.py` checks every endpoint, the errors and the absence of privileged information; the only
motion it makes is holding the robot in place. Every check must pass.

- With our service, `service.py --check` runs it by itself, in the same process (section 3).
- Against a running service, e.g. a lab's own implementation: start a test trial, press "Reset done", keep people out
  of reach, then `python3 robot_service/service.py --check --url http://<robot PC>:8000`. It ends the test trial.

## 6. Where it differs from eai-standard/3.0

The same differences, all of them, are in every `/spec` as `timing.deviations`.

| eai-standard/3.0 | Here | Why |
|---|---|---|
| RCB1 binary frames (`last/<cam>`, `frames/<cam>`, `proprio`, …) and mp4 video | JSON; each frame is `{frame_step, frame_time_s, proprio, images, extrinsic_cv}`, images base64 JPEG; no `video`, no depth | a lab may implement the API itself; the cameras deliver JPEG |
| The world stands still between calls | the robot holds its last target; real time passes and the scene goes on | a real robot |
| The step limit and `/reset` per episode; after the step cap `/reset` is allowed | the step limit and the time limit count the whole trial, resets included; any end ends the trial | one trial is one physical setup, judged from one recording |
| `/reset` runs no physics | the robot moves home and a person rebuilds the scene; other calls get 503 meanwhile; the clock runs | a real scene |
| The agent's clock starts at its first request | at its first request after "Reset done"; before it, motion calls get 503 | the operator sets the scene while the service is already up |
| The service runs every row it is sent | a row over a speed limit or outside the safe area stops the chunk (`stopped`); a protective stop ends the episode (`fault`) | safety |
| The service judges the live episode | two judges score the recordings afterwards; Harbor's reward is a placeholder (`pending_judges`) | no simulator to read the scene from |
| `ended_by` is `finish`, `step_limit`, `session_end`, `failed` (the task's failure rule) or `error` | also `time_limit` (reason `timeout`: the service's own clock reached `wall_clock_s`) and `void` (reason `void`: the operator's "Void", or a reset that could not be completed); `failed` is a protective stop (reason `fault`) or the operator's "Fail" (reason `operator_fail`) ([Episode end](#episode-end)) | a real trial has its own clock, an operator, and a controller that can stop the robot |
