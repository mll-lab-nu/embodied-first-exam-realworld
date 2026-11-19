# Embodied First Exam: real-robot trials

Evaluates AI coding agents (Claude Code, Codex, ...) on real robots: within a time limit, the AI writes its own program
and controls the robot through an HTTP API to complete a task. The same tasks run in simulation in
[Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam).

Only two things are defined:
1. **The service on the robot PC**: four endpoints, `/spec`, `/observe`, `/submit`, `/finish`
   ([docs/protocol/robot_api.md](docs/protocol/robot_api.md)). We provide it, `robot_service/service.py`; a lab fills in
   the part that is specific to its robot.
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
    SV["service.py<br/>API :8000, console :8080, records,<br/>safety checks, self-check"]
    DR["my_robot.py<br/>the lab's driver"]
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

## For labs: run a task on your robot

We provide the tasks, their operator SOPs, the robot service and everything on the AI side. A lab writes one thing:
**the service for its robot**, that is, the robot-specific part of it, one file. The API, the safety checks, the
recording and the operator console stay ours, the same in every lab.

1. **Write** [robot_service/my_robot.py](robot_service/my_robot.py): fill in its `TODO` methods (read the joints, send
   joint targets, grab camera images; units and frames in each docstring). A working example:
   [robot_service/fake_driver.py](robot_service/fake_driver.py).
2. **Check** it, on the robot PC: `python3 robot_service/service.py --check --task tasks/<benchmark>/<task>`.
3. **Run a trial**: `python3 robot_service/service.py --task tasks/<benchmark>/<task> --trial <id>`. Set the scene per
   the task's `SOP.md` and press "Reset done" in the console; we run the AI.

The lab's guide, one page: [docs/lab_guide.md](docs/lab_guide.md).

## For maintainers

The AI host and Harbor, a lab's site table and prompt, dry runs, judging, the repository's checks, and the testbed (the
whole pipeline without a robot, on a MuJoCo stand-in): [docs/maintainers.md](docs/maintainers.md).

## Layout

| Path | Content |
|---|---|
| [docs/lab_guide.md](docs/lab_guide.md) | the lab's guide: what you write, how to check it, how a trial runs |
| [docs/maintainers.md](docs/maintainers.md) | our side: AI host, site tables, running the AI, judging, testbed, checks |
| [docs/live_board.md](docs/live_board.md) | the live board: watch a trial and chat with the AI |
| [docs/protocol/](docs/protocol/README.md) | the protocol: robot API, operating procedure, task template, trial sheet |
| `robot_service/` | the robot service: `my_robot.py` (the lab's driver, to fill in), `fake_driver.py` (a working example without hardware), `service.py` (API, safety checks, records, operator console; `--check`), `driver.py` (the driver contract), `selfcheck.py` and `conformance.py` (the checks) |
| `live_board/` | the live board: a web page on the AI host that shows a running trial and carries the chat |
| `agent_side/` | the AI container side: `rw_client.py` (the AI's client), `hooks/` (operator messages into the model's context), `test_agent.py` (a scripted agent for dry runs) |
| `scripts/` | `make_task.py` (a lab's site table and SOP; its runnable task: prompt, SOP, Harbor configuration), `check_repo.sh` (the repository's checks) |
| `testbed/` | a MuJoCo stand-in for a robot PC, to test the whole pipeline (maintainers) |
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
