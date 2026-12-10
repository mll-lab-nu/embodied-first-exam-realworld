# For us: the evaluator's side

A lab writes its robot's driver and runs the robot service ([lab_guide.md](lab_guide.md)). The rest is ours.

## A new lab

1. Tell it which task to run; it follows the lab guide.
2. On its AI computer (our login): Docker usable without `sudo`, Python 3.11+ with `pip install -r requirements.txt`,
   Harbor 0.23.0 (`uv tool install harbor==0.23.0`) and the model keys (e.g. `OPENAI_API_KEY`). The lab sends the
   console's link once; its token is `RW_CONSOLE_TOKEN` below.
3. The first session: a dry run with the scripted test agent (agent `oracle`: it lifts the left hand 5 cm and back and
   opens a gripper, so clear the table first), one AI run, and three practice resets.

Every lab runs the task's one SOP. A lab that cannot match it tells us: we change the task for every lab (its
templates or `sites/reference.md`, then regenerate it, below), or that lab does not run the task.

## Every trial

The operator starts the robot service with the trial id. Then, on the AI computer:

```bash
export RW_CONSOLE_TOKEN=...      # once per lab
python3 scripts/run_trial.py tasks/<benchmark>/<task> <robot PC address> codex openai/gpt-6-astra
```

It finds the operator's trial and checks that it runs this task; builds the task from the robot's `/spec` into
`runs/<trial id>/task` (the AI's prompt, the robot PC in Harbor's network allowlist); waits for "Reset done"; runs the
AI with Harbor; ends the trial if the AI's session ends without `/finish` (reason `session_end`); and collects the trial folder into
`runs/<trial id>/trial`, with a row in `runs/trial_sheet.csv`.

- `oracle` instead of an agent and model: the dry run with the scripted test agent.
- `RW_BOARD_PORT=8090`: also the live board (below). Other settings: `python3 scripts/run_trial.py --help`.
- `RW_PRACTICE_URL=http://<host>:<port>`: a trial with simulator access, for a task with a realtime-sim twin: the AI
  gets `instruction.with_sim.md` and the twin's practice service at that address (the task SOP's section 5).
- Harbor's reward is 0 for every real-robot trial, a placeholder (`pending_judges`): the judges decide.
- A lab's own implementation of the API has no console: `run_trial.py` cannot wait for "Reset done" or collect the
  trial folder there. Run `make_task.py --spec-url ... --out` and `harbor run` by hand, and agree on the hand-in.

## Judging

Give the judges each trial folder, named by trial id only, and run the task's own checks on it if it has any (e.g.
`python3 <task>/files/tools/arms_back_check.py runs/<trial id>/trial`). What they get and how they score:
[sop.md §5](protocol/sop.md#5-judging). Their verdicts go in the trial sheet.

## The live board

![The live board during a testbed trial](images/live_board.png)

A page on the AI computer that shows a trial as it runs: what the AI sees, its reasoning and commands (from Harbor's
agent log), the robot's cameras (the judges' cameras included, marked) and the AI's calls; in assisted trials, a chat
with the AI. `RW_BOARD_PORT=8090` with `run_trial.py` starts it and prints its link; open it through
`ssh -L 8090:127.0.0.1:8090 <AI computer>`. Codex shows its reasoning with
`RW_HARBOR_ARGS="--ak reasoning_summary=detailed"`.

In assisted trials (`"assistance": "chat"` in `service.json`), a message reaches the AI with the response to its next
robot call; with [agent_side/hooks/](../agent_side/hooks/operator_messages.py), Claude Code also gets it in its context.

## The testbed

A MuJoCo stand-in for a robot PC, to run the whole pipeline without a robot: [testbed/README.md](../testbed/README.md).

## Tasks and checks

- A task's `SOP.md` and `instruction.md` are generated from its `template/` and `sites/reference.md`. After editing
  them: `python3 scripts/make_task.py <task> --spec <reference /spec> --in-place`; the reference `/spec` is the task's
  `sites/reference_spec.json`, else `testbed/spec.json`. The task format and the check of each rule:
  [protocol/tasks.md](protocol/tasks.md).
- Before merging a change to the service, the tools or a task, run `scripts/check_repo.sh`: one protocol id
  (`eai-standard/3.0`), `/spec.timing.deviations` as robot_api.md section 6 lists them, every task's structure
  (`scripts/check_tasks.py`), every task's generated files fresh, `service.py --check` passing with the fake robot
  for every task (it serves the task's cameras), `robot_service/test_end_paths.py`: every end of an episode and
  `/reset` with its 503 window, with the fake robot, and `agent_side/test_mcp.py`: every MCP tool against it. For the
  whole pipeline: `testbed/run_pipeline.sh`.
- Labs edit `robot_service/my_robot.py` in place: once they have started, change it only with care.
