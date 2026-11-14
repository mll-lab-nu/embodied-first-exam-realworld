# Embodied First Exam: real-robot trials (private)

Evaluates AI coding agents (Claude Code, Codex, ...) on real robots: within a time limit, the AI writes its own program
and controls the robot through an HTTP API to complete a task. The same tasks run in simulation in
[Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam).

Only two things are defined:
1. **The service on the robot PC**: four endpoints, `/spec`, `/observe`, `/submit`, `/finish`
   ([docs/protocol/robot_api.md](docs/protocol/robot_api.md)).
2. **The AI's prompt**: `scripts/make_task.py` builds it from three layers: the task template (the same for every
   lab), the lab's site table (only the slots the task allows) and the robot's `/spec`.

## How it works

```mermaid
flowchart LR
  subgraph AIH["AI host: Linux + Docker"]
    HB["Harbor<br/>runs the lab's task"] --> AC["AI container<br/>agent under test"]
    AW["agent_watch.py<br/>read-only view of the AI"]
  end
  subgraph RPC["Robot PC"]
    SV["service.py<br/>API :8000, console :8080, records"]
    DR["your driver<br/>a Driver subclass"]
  end
  subgraph CELL["Robot cell"]
    ARM["arms + controller<br/>limits, watchdog, e-stop"]
    CAM["AI cameras<br/>calibrated"]
    WIT["judges' cameras"]
  end
  OP(["operator"])
  JG(["judges"])
  AC -- "efe-robot/1 over the LAN" --> SV
  SV -- "info, read, command, hold, images" --> DR
  DR --> ARM
  DR --> CAM
  DR --> WIT
  OP -- "console: Reset done, Fail, Void" --> SV
  AW -. "shown in the console" .-> SV
  SV -- "trial folder" --> JG
  classDef lab fill:#fde2c8,stroke:#d9822b,color:#000
  classDef ours fill:#e3e8ef,stroke:#7a8699,color:#000
  class DR,ARM,CAM,WIT,OP lab
  class HB,AC,AW,SV ours
```

Orange: what the lab provides. Grey: provided by this repository. The AI container calls the robot PC directly;
nothing sits in between, and the AI never sees the judges' cameras.

## Quick start: the whole pipeline without a robot

The testbed is a MuJoCo stand-in for a robot PC: the same service, a simulated driver.

### Before you run

- **Host:** Linux x86_64 with Docker and Harbor 0.23.0 (`uv tool install embodied-first-exam --with-executables-from harbor`).
- **Python 3.10+** with `numpy`, `pillow` and `requests`.
- **No GPU** (the testbed renders on the CPU).

### 1. Build the testbed

```bash
# the stand-in robot PC's image (local only, never pushed)
docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks
```

### 2. Run

```bash
# start the robot PC, press "Reset done", build the task, run Harbor with a scripted test agent
testbed/run_pipeline.sh
```

```bash
# the same with a real AI
RW_AGENT=codex RW_MODEL=openai/gpt-6-astra testbed/run_pipeline.sh
```

More in [testbed/README.md](testbed/README.md).

## Run on your robot

### What you implement

| # | You provide | Where | Checked by |
|---|---|---|---|
| 1 | **A driver**: one Python class that reads joints, sends joint targets and grabs images ([examples/my_driver.py](examples/my_driver.py)) | robot PC | `robot_service/conformance.py` |
| 2 | **Safety on the robot side**: joint limits, collision or protective stop reported by `read()`, a watchdog that stops the arm when commands stop, an e-stop | controller | dry run |
| 3 | **Camera calibration** in the task's coordinate frame (intrinsics, extrinsics), written into `info()` | driver | layout sheet check |
| 4 | **A site table** `sites/<lab>.md`: your dimensions, robot and camera models, within the allowed ranges | this repository | `make_task.py --site`, then project team review |
| 5 | **The scene**: table, objects, cameras, lighting, per the generated `SOP.md` | robot cell | reference photos |
| 6 | **Network**: robot PC port 8000 open to the AI host only, port 8080 to the lab's LAN only | LAN | `conformance.py` from the AI host |
| 7 | **An operator** at every trial, and the trial folders after it | lab | trial sheet |

You do **not** implement the API, step counting, clipping, recording, the operator console or the prompt:
`robot_service/service.py` and `scripts/make_task.py` do these. A lab that prefers its own server implements
[robot_api.md](docs/protocol/robot_api.md) instead of a driver and must pass the same conformance test.

### Minimal example

Two things are written by hand: **a driver** (step 2) and **a site table** (step 4). The example task is
`tasks/robodojo/robodojo-cover-blocks-real`; robot PC commands run there, AI host commands on the AI host, both from
the repository root.

```bash
T=tasks/robodojo/robodojo-cover-blocks-real
```

**1. Try the robot service without hardware**

```bash
# robot PC: the service with a fake arm (robot_service/fake_driver.py)
PYTHONPATH=robot_service python3 robot_service/service.py --driver fake_driver:FakeArm \
  --task examples/fake_arm.json --trial T-DEMO --data /tmp/trials --console-token demo
```

```bash
# robot PC: the operator's "Reset done" (normally a button in the console, http://<robot-pc>:8080/?token=demo)
curl -X POST -H "X-Token: demo" -d '{"kind": "reset_done"}' http://localhost:8080/api/button
```

```bash
# AI host: every check must pass; --finish ends the test trial
python3 robot_service/conformance.py --url http://<robot-pc>:8000 --finish
```

**2. Write your driver**

Copy [examples/my_driver.py](examples/my_driver.py) and replace each `TODO` with your SDK's calls:

| Method | Fill in |
|---|---|
| `info()` | joint names, safe ranges, max speeds, start pose, control rate, camera intrinsics and extrinsics, judges' camera names |
| `read()` | measured joints now, and `fault` when the controller reports a collision or an error |
| `command(q)` / `hold()` | send joint targets (non-blocking) / stop and hold |
| `heartbeat()` | feed the controller's watchdog (called at 10 Hz) |
| `images(names)` | one RGB frame per camera |
| `link_pose(link)` | pose of the link a wrist camera is mounted on |

The full contract is in [robot_service/driver.py](robot_service/driver.py); a complete two-arm driver is
[testbed/mujoco_cover_blocks/driver.py](testbed/mujoco_cover_blocks/driver.py).

**3. Run the service with your driver and check it**

```bash
# robot PC: one start per trial, each with a new trial id
PYTHONPATH=robot_service:examples python3 robot_service/service.py --driver my_driver:MyArm \
  --driver-args '{"robot_ip": "192.168.1.10"}' --task $T/service.json \
  --trial T-0001 --data /data/trials --console-token <token>
```

```bash
# AI host, after "Reset done", with the robot at its start pose and people out of reach
python3 robot_service/conformance.py --url http://<robot-pc>:8000 --finish
```

**4. Fill in your site table**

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
# check it, then send it to the project team for review
python3 scripts/make_task.py $T --site $T/sites/my-lab.md
```

**5. Build your lab's task**

```bash
# the AI's prompt and the operator SOP for your site and your robot; the robot PC goes in the network allowlist
python3 scripts/make_task.py $T --site $T/sites/my-lab.md --spec-url http://<robot-pc>:8000/spec --out runs/my-lab/task
```

It writes `runs/my-lab/task/`: `instruction.md` (the AI's prompt), `SOP.md` (the operator's procedure for your site),
the Harbor configuration, and `deployment/` (your site table and `/spec`, recorded with their hashes).

**6. Run a trial**

```bash
# robot PC: start the service with a new trial id (step 3); the operator sets up the scene per
# runs/my-lab/task/SOP.md and presses "Reset done"
```

```bash
# AI host: run the AI
RW_ROBOT_URL=http://<robot-pc>:8000 harbor run -p runs/my-lab/task -a codex -m openai/gpt-6-astra -o runs/my-lab/jobs -n 1
```

```bash
# AI host, optional: the console's view of the AI container; start service.py with
# --agent-watch "http://<ai-host>:8798/?token=<token>"
python3 agent_side/agent_watch.py --log "runs/my-lab/jobs/*/*/agent/*.txt" --token <token> --port 8798
```

After the trial, upload the trial folder `/data/trials/<trial id>/` (request log, joint trajectory, every camera
recording, events, `final.json`) and log it in the trial sheet. Two judges score the recordings blind
([sop.md](docs/protocol/sop.md#5-judging)).

### Setting up a task, once per lab

```mermaid
flowchart TD
  A["1. Run the testbed<br/>testbed/run_pipeline.sh"] --> B["2. Write your driver<br/>from examples/my_driver.py"]
  B --> C["3. Start service.py with it<br/>press Reset done"]
  C --> D{"conformance.py<br/>all checks pass?"}
  D -- no --> B
  D -- yes --> E["4. Fill in sites/my-lab.md<br/>make_task.py --new-site, --site"]
  E --> F{"project team<br/>review passed?"}
  F -- no --> E
  F -- yes --> G["5. Build the lab's task<br/>make_task.py --spec-url ... --out"]
  G --> H["Set up the scene per the generated SOP.md<br/>calibrate cameras, take reference photos"]
  H --> I["Dry runs with the project team<br/>scripted test agent, then one AI<br/>3 practice resets, each within 3 min"]
  I --> Z(["ready for official trials"])
```

### One trial

```mermaid
sequenceDiagram
  autonumber
  participant T as Project team
  participant O as Operator
  participant S as Robot service
  participant A as AI container
  participant J as Judges
  T->>O: trial id
  O->>S: start service.py --trial id
  O->>O: set up the scene per SOP.md, take the start photo
  O->>S: press Reset done in the console
  O->>T: ready
  T->>A: harbor run
  loop until /finish, the time limit or the step limit
    A->>S: POST /observe
    S-->>A: images and joint state
    A->>S: POST /submit with joint targets
    S->>S: clip, check, execute, record
    S-->>A: result and episode status
  end
  S->>S: stop and hold, record 10 s more
  O->>T: upload the trial folder, fill in the trial sheet
  T->>J: recordings, named by trial id only
  J-->>T: verdict per the SOP's Success section
```

The operator never touches the scene during a trial; "Fail" ends it at once (e.g. a block knocked away), "Void" when
the cause is not the AI (robot, camera or network fault). Full procedure: [docs/protocol/sop.md](docs/protocol/sop.md).

## Layout

| Path | Content |
|---|---|
| [docs/protocol/](docs/protocol/README.md) | the protocol: robot API, operating procedure, task template |
| `robot_service/` | the ready-made robot service: `service.py` (API + operator console), `driver.py` (the driver contract), `conformance.py` (API conformance test), `fake_driver.py` (a driver without hardware) |
| `examples/` | `my_driver.py` (a driver skeleton to copy), `fake_arm.json` (task settings for the fake arm) |
| `agent_side/` | the AI host side: `rw_client.py` (client in the AI container), `agent_watch.py` (console view of the AI container), `hooks/` (operator messages into the model's context) |
| `scripts/make_task.py` | builds a lab's runnable task: prompt, SOP, Harbor configuration |
| `testbed/` | a MuJoCo stand-in for a robot PC, to test the whole pipeline |
| `tasks/<benchmark>/<task>/` | one folder per real-robot task: `README.md` overview, `SOP.md` operator procedure, `instruction.md` the AI's prompt |

## Tasks

| Task | Robot | Status |
|---|---|---|
| [robodojo-cover-blocks-real](tasks/robodojo/robodojo-cover-blocks-real/README.md) | two ARX X5 arms | example, draft |

This repository is private. Never put model keys or tokens in it or in any uploaded record.
