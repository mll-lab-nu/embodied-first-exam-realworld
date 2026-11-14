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

### 2. Start the stand-in robot PC

```bash
# robot_service/service.py with the MuJoCo driver, in a container: AI API 172.17.0.1:18000, console 127.0.0.1:18080
testbed/robot_pc.sh T-0001
```

```bash
# the operator's "Reset done" (normally a button in the console); the console token is in testbed/trials/.console_token
curl -s -X POST -H "X-Token: $(cat testbed/trials/.console_token)" -d '{"kind": "reset_done"}' http://127.0.0.1:18080/api/button
```

### 3. Build the task and run

```bash
# the AI's prompt and the SOP from the reference site table and the robot's /spec
T=tasks/robodojo/robodojo-cover-blocks-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec-url http://172.17.0.1:18000/spec --out runs/testbed/task
```

```bash
# run an AI on it
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a codex -m openai/gpt-6-astra -o runs/testbed/jobs -n 1
```

The trial folder is `testbed/trials/T-0001/`; start the robot PC again with a new trial id for the next run. More in
[testbed/README.md](testbed/README.md).

## Run on your robot

A lab writes two things: a **driver** for its robot ([examples/my_driver.py](examples/my_driver.py)) and a **site
table** for its scene (`tasks/<task>/sites/<lab>.md`). The API, safety limits, recording, operator console and the AI's
prompt are provided. Step by step, with a minimal example and flowcharts: [docs/lab_guide.md](docs/lab_guide.md).

## Layout

| Path | Content |
|---|---|
| [docs/lab_guide.md](docs/lab_guide.md) | what a lab implements, a minimal example, setup and trial flowcharts |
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
