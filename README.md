# Embodied First Exam: real-robot trials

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
    LB["live_board.py<br/>live page: what the AI sees,<br/>thinks and does; chat"]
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
  LB -. "console API" .-> SV
  VW(["viewers"]) --> LB
  SV -- "trial folder" --> JG
  classDef lab fill:#fde2c8,stroke:#d9822b,color:#000
  classDef ours fill:#e3e8ef,stroke:#7a8699,color:#000
  classDef ext fill:#ffffff,stroke:#7a8699,color:#000
  class DR,ARM,CAM,WIT,OP lab
  class AC,LB,SV ours
  class HB ext
```

Orange: what the lab provides. Grey: this repository. White: [Harbor](https://harborframework.com/docs), the
agent runner. The AI container calls the robot PC directly; nothing sits in between, and the AI never sees the judges'
cameras.

## Quick start: the whole pipeline without a robot

The testbed is a MuJoCo stand-in for a robot PC: the same service, a simulated driver.

### Before you run

- **Host:** Linux x86_64 with Docker (usable without `sudo`, default bridge network at `172.17.0.1`), ports 18000 and
  18080 free. No GPU.
- **Python 3.11+**: `pip install -r requirements.txt`.
- **Harbor 0.23.0**: `uv tool install harbor==0.23.0` (or `pip install harbor==0.23.0`).

### 1. Build the testbed

```bash
# the stand-in robot PC's image, built locally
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
# the AI's prompt and the SOP from the reference site table and the robot's /spec;
# --test-agent adds a scripted test agent for a run without a model
T=tasks/robodojo/robodojo-cover-blocks-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec-url http://172.17.0.1:18000/spec --out runs/testbed/task --test-agent
```

```bash
# the scripted test agent (free, about 1 minute)
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a oracle -o runs/testbed/jobs -n 1
```

Or, instead, an AI (`export OPENAI_API_KEY=...` first; the run takes up to the task's 60 minutes):

```bash
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a codex -m openai/gpt-6-astra -o runs/testbed/jobs -n 1
```

- Harbor reports reward 0 for every real-robot task: a placeholder, as real trials are scored by judges. The
  testbed's own check is in the trial folder, `testbed/trials/T-0001/final.json` (`checker`).
- Each trial needs a new trial id and a new `--out` folder: `testbed/robot_pc.sh T-0002`, ..., `--out runs/testbed/task2`.

### 4. Watch it live

```bash
# in a second terminal, before harbor run: prints a link to open in a browser
RW_CONSOLE_TOKEN=$(cat testbed/trials/.console_token) python3 live_board/live_board.py --console http://127.0.0.1:18080 --jobs runs/testbed/jobs
```

The [live board](docs/live_board.md) shows what the AI sees, its reasoning and commands, the cameras, and a chat with
the AI (assisted trials).

More in [testbed/README.md](testbed/README.md).

## Run on your robot

A lab writes two things: a **driver** for its robot ([examples/my_driver.py](examples/my_driver.py)) and a **site
table** for its scene (`tasks/<task>/sites/<lab>.md`). The API, safety limits, recording, operator console and the AI's
prompt are provided. Step by step, with a minimal example and flowcharts: [docs/lab_guide.md](docs/lab_guide.md).

## Layout

| Path | Content |
|---|---|
| [docs/lab_guide.md](docs/lab_guide.md) | what a lab implements, a minimal example, setup and trial flowcharts |
| [docs/live_board.md](docs/live_board.md) | the live board: watch a trial and chat with the AI |
| [docs/protocol/](docs/protocol/README.md) | the protocol: robot API, operating procedure, task template, trial sheet |
| `robot_service/` | the ready-made robot service: `service.py` (API + operator console), `driver.py` (the driver contract), `conformance.py` (API conformance test), `fake_driver.py` (a driver without hardware) |
| `examples/` | `my_driver.py` (a driver skeleton to copy), `fake_arm.json` (task settings for the fake arm) |
| `live_board/` | the live board: a web page on the AI host that shows a running trial and carries the chat |
| `agent_side/` | the AI container side: `rw_client.py` (the AI's client), `hooks/` (operator messages into the model's context) |
| `scripts/make_task.py` | builds a lab's runnable task: prompt, SOP, Harbor configuration |
| `testbed/` | a MuJoCo stand-in for a robot PC, to test the whole pipeline |
| `tasks/<benchmark>/<task>/` | one folder per real-robot task: `README.md` overview, `SOP.md` operator procedure, `instruction.md` the AI's prompt |

## Tasks

| Task | Robot | Status |
|---|---|---|
| [robodojo-cover-blocks-real](tasks/robodojo/robodojo-cover-blocks-real/README.md) | two ARX X5 arms | example, draft |
| [robodojo-stack-blocks-real](tasks/robodojo/robodojo-stack-blocks-real/README.md) | two ARX X5 arms | draft |
| [robodojo-stack-bowls-real](tasks/robodojo/robodojo-stack-bowls-real/README.md) | two ARX X5 arms | draft |
| [robodojo-push-t-real](tasks/robodojo/robodojo-push-t-real/README.md) | two ARX X5 arms | draft |
| [robodojo-swap-blocks-real](tasks/robodojo/robodojo-swap-blocks-real/README.md) | two ARX X5 arms | draft |
| [robodojo-play-tic-tac-toe-real](tasks/robodojo/robodojo-play-tic-tac-toe-real/README.md) | two ARX X5 arms | draft |
| [robodojo-arrange-largest-number-real](tasks/robodojo/robodojo-arrange-largest-number-real/README.md) | two ARX X5 arms | draft |
| [roboarc-buzz-wire-real](tasks/roboarc/roboarc-buzz-wire-real/README.md) | two I2RT YAM arms | draft |
| [roboarc-cast-keyhole-real](tasks/roboarc/roboarc-cast-keyhole-real/README.md) | two I2RT YAM arms | draft |
| [roboarc-knot-untying-real](tasks/roboarc/roboarc-knot-untying-real/README.md) | two I2RT YAM arms | draft |
| [robopaint-kaishu-yong-real](tasks/robopaint/robopaint-kaishu-yong-real/README.md) | one Franka arm holding a Chinese brush | draft |
| [robopaint-enso-taido-real](tasks/robopaint/robopaint-enso-taido-real/README.md) | one Franka arm holding a Chinese brush | draft |
| [pandadyn-s10-swinging-load-transit-dock-real](tasks/pandadyn/pandadyn-s10-swinging-load-transit-dock-real/README.md) | one Franka Panda | draft |
| [pandadyn-d04-shared-tray-transport-discharge-real](tasks/pandadyn/pandadyn-d04-shared-tray-transport-discharge-real/README.md) | two Franka Pandas | draft |

## License

[MIT](LICENSE). The example task's cup and wrist-mount models are converted from the RoboDojo assets (Apache-2.0); see
[its files/README.md](tasks/robodojo/robodojo-cover-blocks-real/files/README.md).

## Citation

```bibtex
@misc{embodiedfirstexam2026,
  title        = {Embodied First Exam},
  author       = {Kangrui Wang and Qineng Wang and Changhe Chen and Pingyue Zhang and Chi Gui and Feishi Wang and Canyu Chen and Wenli Xiao and Xiaoyu Huang and Tonghe Zhang and Linjie Li and Zihan Wang and Minyeong Kim and Yiyou Sun and Mingkai Deng and Jinyu Hou and Qi Zhu and Han Liu and Eric P. Xing and Huaxiu Yao and Zhiwen Fan and Yuejiang Liu and Dawn Song and Pieter Abbeel and Li Fei-Fei and Jiajun Wu and Yuke Zhu and Guanya Shi and Ruohan Zhang and Manling Li},
  year         = {2026},
  eprint       = {2611.12177},
  archivePrefix = {arXiv},
  url          = {https://arxiv.org/abs/2611.12177}
}
```
