# Running a real-robot trial: the lab's guide

What a lab implements, a minimal example from a fake arm to a real trial, and the flow of setup and of one trial.
Run the pipeline on the testbed first ([README quick start](../README.md#quick-start-the-whole-pipeline-without-a-robot)).

- [What you implement](#what-you-implement)
- [Minimal example](#minimal-example)
- [Setting up a task, once per lab](#setting-up-a-task-once-per-lab)
- [One trial](#one-trial)

## What you implement

| # | You provide | Where | Checked by |
|---|---|---|---|
| 1 | **A driver**: one Python class that reads joints, sends joint targets and grabs images ([examples/my_driver.py](../examples/my_driver.py)) | robot PC | `robot_service/conformance.py` |
| 2 | **Safety on the robot side**: joint limits, collision or protective stop reported by `read()`, a watchdog that stops the arm when commands stop, an e-stop | controller | dry run |
| 3 | **Camera calibration** in the task's coordinate frame (intrinsics, extrinsics), written into `info()` | driver | layout sheet check |
| 4 | **A site table** `sites/<lab>.md`: your dimensions, robot and camera models, within the allowed ranges | this repository | `make_task.py --site`, then the evaluator's review |
| 5 | **The scene**: table, objects, cameras, lighting, per the generated `SOP.md` | robot cell | reference photos |
| 6 | **Network**: robot PC port 8000 open to the AI host only, port 8080 to the lab's LAN only ([firewall example](protocol/robot_api.md#network)) | LAN | `conformance.py` from the AI host |
| 7 | **An operator** at every trial, and the trial folders after it | lab | [trial sheet](protocol/trial_sheet.csv) |

You do **not** implement the API, step counting, clipping, recording, the operator console or the prompt:
`robot_service/service.py` and `scripts/make_task.py` do these. A lab that prefers its own server implements
[robot_api.md](protocol/robot_api.md) instead of a driver and must pass the same conformance test.

"Evaluator" is whoever runs the AI and the judging ([roles](protocol/sop.md)): your own group, or a separate team.

## Minimal example

Two things are written by hand: **a driver** (step 2) and **a site table** (step 4). The example task is
`tasks/robodojo/robodojo-cover-blocks-real`.

**Before you start**, on both the robot PC and the AI host: clone this repository, use Python 3.11 or newer, and
`pip install -r requirements.txt`. On the AI host also Docker and Harbor 0.23.0 (`uv tool install harbor==0.23.0`).
Run every command from the repository root, with these variables set in each terminal:

```bash
T=tasks/robodojo/robodojo-cover-blocks-real
ROBOT_PC=192.168.1.20            # the robot PC's LAN address (localhost when you are on the robot PC)
```

If port 8000 or 8080 is taken on the robot PC, add `--port` / `--console-port` to `service.py` and use those ports below.

### 1. Try the robot service without hardware

```bash
# robot PC, terminal 1: the service with a fake arm (robot_service/fake_driver.py); prints the console's address
export RW_CONSOLE_TOKEN=$(openssl rand -hex 12); echo "console: http://localhost:8080/?token=$RW_CONSOLE_TOKEN"
PYTHONPATH=robot_service python3 robot_service/service.py --driver fake_driver:FakeArm \
  --task examples/fake_arm.json --trial T-DEMO-1 --data ~/trials
```

Open the console and press "Reset done". Then:

```bash
# AI host (or the robot PC): every check must pass; --finish ends the test trial
python3 robot_service/conformance.py --url http://$ROBOT_PC:8000 --finish
```

The trial's records are in `~/trials/T-DEMO-1/`. Each start of the service needs a new trial id.

### 2. Write your driver

Edit [examples/my_driver.py](../examples/my_driver.py) and replace each `TODO` with your SDK's calls (or copy it
elsewhere and put that folder on `PYTHONPATH` in step 3):

| Method | Fill in |
|---|---|
| `info()` | joint names, safe ranges, max speeds, start pose, control rate, camera intrinsics and extrinsics, judges' camera names, the state layout |
| `read()` | measured joints and state now, and `fault` when the controller reports a collision or an error |
| `command(q)` / `hold()` | send joint targets (non-blocking) / stop and hold |
| `heartbeat()` | feed the controller's watchdog (called at 10 Hz) |
| `images(names)` | one RGB frame per camera |
| `link_pose(link)` | pose of a link in the world frame (wrist cameras, and `tcp_pose` for this task) |
| `fk(q)`, `ik(...)` | optional: they enable `/kinematics` for the AI and the safe-area check (`workspace` in `info()`) |

- The example task needs the state group `tcp_pose` (both hands' poses) for its judging tool; the skeleton builds it
  with `link_pose()`. The service refuses to start without it.
- The service calls the driver from several threads: `read()` and `command()` must never wait for `images()`.

The full contract is in [robot_service/driver.py](../robot_service/driver.py); a complete two-arm driver is
[testbed/mujoco_cover_blocks/driver.py](../testbed/mujoco_cover_blocks/driver.py).

### 3. Run the service with your driver and check it

```bash
# robot PC (RW_CONSOLE_TOKEN set as in step 1): one start per trial, each with a new trial id;
# --console-bind 0.0.0.0 opens the console to the LAN
PYTHONPATH=robot_service:examples python3 robot_service/service.py --driver my_driver:MyArm \
  --driver-args '{"robot_ip": "192.168.1.10"}' --task $T/service.json \
  --trial T-TEST-1 --data ~/trials --console-bind 0.0.0.0
```

Press "Reset done" in the console with the robot at its start pose and people out of reach, then:

```bash
# AI host
python3 robot_service/conformance.py --url http://$ROBOT_PC:8000 --finish
```

### 4. Fill in your site table

```bash
# a table pre-filled with the reference values
python3 scripts/make_task.py $T --new-site $T/sites/my-lab.md
```

Edit only the "value" column, for example:

```
| `robot.model`           | UR5e | ★ arm model                                         | text, ≤ 40 characters |
| `head_camera.pitch_deg` | 55   | head camera pitch, down from horizontal, facing +y  | 20 ~ 75°              |
```

```bash
# check it, then have the evaluator review it
python3 scripts/make_task.py $T --site $T/sites/my-lab.md
```

### 5. Build your lab's task

With the robot service running (step 3):

```bash
# the AI's prompt and the operator SOP for your site and your robot; the robot PC goes in the network allowlist
python3 scripts/make_task.py $T --site $T/sites/my-lab.md --spec-url http://$ROBOT_PC:8000/spec --out runs/my-lab/task
```

It writes `runs/my-lab/task/`: `instruction.md` (the AI's prompt), `SOP.md` (the operator's procedure for your site),
the Harbor configuration, and `deployment/` (your site table and `/spec`, recorded with their hashes). After you
change the site table or the robot, build again into a new `--out` folder.

### 6. Run a trial

Robot PC: start the service with a new trial id (step 3). The operator sets up the scene per
`runs/my-lab/task/SOP.md` and presses "Reset done".

**Dry run, without a model.** The scripted test agent lifts the left hand 5 cm and back, opens the left gripper and
finishes; clear the table first.

```bash
# AI host: the same task with the test agent added as Harbor's oracle
python3 scripts/make_task.py $T --site $T/sites/my-lab.md --spec-url http://$ROBOT_PC:8000/spec --out runs/my-lab/dryrun --test-agent
RW_ROBOT_URL=http://$ROBOT_PC:8000 harbor run -p runs/my-lab/dryrun -a oracle -o runs/my-lab/jobs -n 1
```

**An AI.** Harbor needs the model's credentials on the AI host: an API key (e.g. `OPENAI_API_KEY`,
`ANTHROPIC_API_KEY`) or a subscription login (see the [Harbor docs](https://harborframework.com/docs)). The run lasts up to the task's time limit
(60 minutes here).

```bash
# AI host
RW_ROBOT_URL=http://$ROBOT_PC:8000 harbor run -p runs/my-lab/task -a codex -m openai/gpt-6-astra -o runs/my-lab/jobs -n 1
```

- Harbor reports reward 0 for every real-robot trial: a placeholder (`verdict.txt`: `pending_judges`). The judges
  score the recordings.
- If the AI's session ends without `/finish`, the operator presses "End (AI stopped)".

**Optional: watch the AI from the console.** Before starting the service, start `agent_watch` on the AI host, then add
`--agent-watch` to `service.py`:

```bash
# AI host: serves Harbor's agent log to the console (read-only), protected by its own token
export WATCH_TOKEN=$(openssl rand -hex 12); echo "$WATCH_TOKEN"
python3 agent_side/agent_watch.py --log "runs/my-lab/jobs/*/*/agent/*.txt" --token "$WATCH_TOKEN" --bind 0.0.0.0
```

```bash
# robot PC: the same service command as in step 3, plus (AI_HOST = the AI host's LAN address, WATCH_TOKEN as printed)
  --agent-watch "http://$AI_HOST:8798/?token=$WATCH_TOKEN"
```

### 7. After the trial

- The trial folder `~/trials/<trial id>/` holds the request log, joint trajectory, robot state, every camera
  recording, events and `final.json` ([records](protocol/robot_api.md#2-what-the-service-must-do)).
- Task-specific checks run on it, e.g. this task's arms check:
  `python3 $T/files/tools/arms_back_check.py ~/trials/<trial id>`.
- Give the folder to the evaluator and fill in the [trial sheet](protocol/trial_sheet.csv). Two judges score the
  recordings blind ([sop.md](protocol/sop.md#5-judging)).

## Setting up a task, once per lab

```mermaid
flowchart TD
  A["Run the testbed<br/>README quick start"] --> B["Write your driver<br/>from examples/my_driver.py"]
  B --> C["Start service.py with it<br/>press Reset done"]
  C --> D{"conformance.py<br/>all checks pass?"}
  D -- no --> B
  D -- yes --> E["Fill in sites/my-lab.md<br/>make_task.py --new-site, --site"]
  E --> F{"evaluator's<br/>review passed?"}
  F -- no --> E
  F -- yes --> G["Build the lab's task<br/>make_task.py --spec-url ... --out"]
  G --> H["Set up the scene per the generated SOP.md<br/>calibrate cameras, take reference photos"]
  H --> I["Dry runs<br/>scripted test agent, then one AI<br/>3 practice resets, each within 3 min"]
  I --> Z(["ready for official trials"])
```

## One trial

```mermaid
sequenceDiagram
  autonumber
  participant E as Evaluator
  participant O as Operator
  participant S as Robot service
  participant A as AI container
  participant J as Judges
  E->>O: trial id
  O->>S: start service.py --trial id
  O->>O: set up the scene per SOP.md, take the start photo
  O->>S: press Reset done in the console
  O->>E: ready
  E->>A: harbor run
  loop until /finish, the time limit or the step limit
    A->>S: POST /observe
    S-->>A: images and joint state
    A->>S: POST /submit with joint targets
    S->>S: clip, check, execute, record
    S-->>A: result and episode status
  end
  S->>S: stop and hold, record 10 s more
  O->>E: trial folder, trial sheet row
  E->>J: recordings, named by trial id only
  J-->>E: verdict per the SOP's Success section
```

The operator never touches the scene during a trial. "Fail" ends it at once (e.g. a block knocked away), "Void" when
the cause is not the AI (robot, camera or network fault), "End (AI stopped)" when the AI's session ended without
`/finish`. Full procedure: [protocol/sop.md](protocol/sop.md).
