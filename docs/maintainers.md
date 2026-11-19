# For maintainers: everything on our side

A lab writes its robot's driver and runs trials per the task's SOP ([lab_guide.md](lab_guide.md)). Everything else is
ours, the evaluator's in [protocol/sop.md](protocol/sop.md), and is on this page.

- [Who does what](#who-does-what)
- [A new lab](#a-new-lab)
- [Every trial](#every-trial)
- [The testbed: the whole pipeline without a robot](#the-testbed-the-whole-pipeline-without-a-robot)
- [Tasks and repository checks](#tasks-and-repository-checks)
- [A lab's own implementation of the API](#a-labs-own-implementation-of-the-api)

## Who does what

| | The lab | Us (the evaluator) |
|---|---|---|
| Robot PC | `robot_service/my_robot.py`; `service.py --check` passes | `service.py` (API, safety checks, recording, console), `selfcheck.py`, `conformance.py` |
| Scene | built and kept per the task's SOP; an operator at every trial; reports differences from the reference site | the task, its SOP, the lab's site table and SOP |
| AI | network access from our AI host to the robot PC's port 8000 | the AI host, Harbor, the AI's prompt (`scripts/make_task.py`), the live board |
| Results | trial folders, the operator's notes | trial ids, the trial sheet, the judging |

## A new lab

1. **Access**: the repository, and which task it runs.
2. **Its site table and SOP**, only if it reported differences from the reference. Save its form as a file, then:

   ```bash
   T=tasks/robodojo/robodojo-cover-blocks-real
   python3 scripts/make_task.py $T --new-site $T/sites/mylab-ur5e-1.md --changes form.txt
   ```

   This writes two files. `sites/mylab-ur5e-1.md` holds the reference values plus the form, checked against the
   allowed ranges and the task's cross-checks. `sites/mylab-ur5e-1.SOP.md` is the lab's operator SOP. Review both,
   commit them and tell the lab.
   - A later form: `--site <file> --changes <form>`. After editing a table by hand: `--site <file> --sop`.
   - A lab without differences uses `sites/reference.md` and the task's own `SOP.md`.
3. **The AI host**: Linux x86_64 with Docker (usable without `sudo`), Python 3.11+ with
   `pip install -r requirements.txt`, Harbor 0.23.0 (`uv tool install harbor==0.23.0`). It must reach the robot PC's
   port 8000 (the lab's LAN, or a VPN). The model credentials stay on it.
4. **The first session**, with the lab's operator:
   - from the AI host, on a test trial: `python3 robot_service/conformance.py --url http://$ROBOT_PC:8000 --finish`.
     This tests the network path; the lab's `--check` already ran the same test on the robot PC;
   - a dry run with the scripted test agent (below). It lifts the left hand 5 cm and back and opens a gripper: clear
     the table first;
   - one AI run, then three practice resets, each restoring the reference-photo state within 3 minutes.

## Every trial

```mermaid
sequenceDiagram
  autonumber
  participant E as Evaluator
  participant O as Operator
  participant S as Robot service
  participant A as AI container
  participant J as Judges
  E->>O: trial id
  O->>S: service.py --task ... --trial id (self-check, console link)
  O->>O: set up the scene per the SOP, take the start photo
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
  O->>E: trial folder, operator's note
  E->>J: recordings, named by trial id only
  J-->>E: verdict per the SOP's Success section
```

On the AI host:

```bash
T=tasks/robodojo/robodojo-cover-blocks-real
SITE=$T/sites/reference.md         # or the lab's sites/<lab>.md
ROBOT_PC=192.168.1.20              # the robot PC's address
# the lab's runnable task: the AI's prompt from the task, the site and the robot's /spec; the robot PC goes in the
# network allowlist. Build it once per lab and robot, and again (into a new folder) after a change to either.
python3 scripts/make_task.py $T --site $SITE --spec-url http://$ROBOT_PC:8000/spec --out runs/mylab/task
# the AI; the run takes up to the task's time limit
RW_ROBOT_URL=http://$ROBOT_PC:8000 harbor run -p runs/mylab/task -a codex -m openai/gpt-6-astra -o runs/mylab/jobs -n 1
```

- `runs/mylab/task/` holds `instruction.md` (the AI's prompt), `SOP.md`, the Harbor configuration, and `deployment/`
  (the site table and `/spec`, recorded with their hashes in `task.toml`).
- Harbor reports reward 0 for every real-robot trial: a placeholder (`verdict.txt`: `pending_judges`).
- **Dry run without a model**: build with `--test-agent` into another folder, then `harbor run ... -a oracle`. The
  scripted test agent ([agent_side/test_agent.py](../agent_side/test_agent.py)) runs as Harbor's oracle.
- **Watch it live**: before `harbor run`, start the [live board](live_board.md) with the console's token.
  `RW_CONSOLE_TOKEN=... python3 live_board/live_board.py --console http://$ROBOT_PC:8080 --jobs runs/mylab/jobs`
  needs the console open to the LAN (`--console-bind 0.0.0.0` on the robot PC).
- **After it**: get the trial folder from the lab and run the task's checks on it, e.g.
  `python3 $T/files/tools/arms_back_check.py <trial folder>`. Fill in the [trial sheet](protocol/trial_sheet.csv).
  Two judges score the recordings blind ([sop.md](protocol/sop.md#5-judging)).

## The testbed: the whole pipeline without a robot

For our own development: a MuJoCo stand-in for a robot PC, running the same `service.py` with a simulated driver
([testbed/README.md](../testbed/README.md)).

**Host**: Linux x86_64 with Docker (usable without `sudo`, default bridge network at `172.17.0.1`), ports 18000 and
18080 free, no GPU; Python 3.11+ with `pip install -r requirements.txt`; Harbor 0.23.0.

```bash
# 1. the stand-in robot PC's image, built locally
docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks
# 2. start it: service.py with the MuJoCo driver, in a container; AI API 172.17.0.1:18000, console 127.0.0.1:18080
testbed/robot_pc.sh T-0001
# the operator's "Reset done" (normally a button in the console); the console token is in testbed/trials/.console_token
curl -s -X POST -H "X-Token: $(cat testbed/trials/.console_token)" -d '{"kind": "reset_done"}' http://127.0.0.1:18080/api/button
# 3. the task with the scripted test agent, then a run without a model (about 1 minute)
T=tasks/robodojo/robodojo-cover-blocks-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec-url http://172.17.0.1:18000/spec --out runs/testbed/task --test-agent
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a oracle -o runs/testbed/jobs -n 1
```

- An AI instead (`export OPENAI_API_KEY=...` first; up to the task's 60 minutes):
  `RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a codex -m openai/gpt-6-astra -o runs/testbed/jobs -n 1`.
- The testbed's own check of the scene is in the trial folder: `testbed/trials/T-0001/final.json` (`checker`).
- Each trial needs a new trial id: `testbed/robot_pc.sh T-0002`, ...
- Live board, in a second terminal before `harbor run`:
  `RW_CONSOLE_TOKEN=$(cat testbed/trials/.console_token) python3 live_board/live_board.py --console http://127.0.0.1:18080 --jobs runs/testbed/jobs`.
- All of it in one script, with the live board on 127.0.0.1:18090: `testbed/run_pipeline.sh`
  (`RW_AGENT=codex RW_MODEL=...` for an AI).

## Tasks and repository checks

- A task's `SOP.md` and `instruction.md` are generated for the reference site. Regenerate them with
  `python3 scripts/make_task.py $T --site $T/sites/reference.md --spec <reference /spec> --in-place`. The reference
  `/spec` is `testbed/spec.json` for the RoboDojo tasks, and the task's `files/spec_reference.json` or
  `sites/reference_spec.json` for the others.
- **Before merging** a change to the service, the tools or a task, run `scripts/check_repo.sh`. It checks that every
  task's generated files are fresh, and runs `service.py --check` with the fake robot on every task it fits. For the
  whole pipeline, also run `testbed/run_pipeline.sh`.
- The task format: [protocol/task_template.md](protocol/task_template.md).
- Labs edit `robot_service/my_robot.py` in place. Once they have started, change it only with care: a lab's
  `git pull` would conflict.

## A lab's own implementation of the API

The default is our `service.py` with the lab's driver: the safety checks, the recording and the console are then the
same in every lab. A lab that must run its own server implements [robot_api.md](protocol/robot_api.md) and passes
`python3 robot_service/conformance.py --url http://<robot PC>:8000 --finish` on a test trial. Agree on it with us first:
its safety checks and records are the lab's own.
