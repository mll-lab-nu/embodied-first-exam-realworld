# The task format

One folder per task: `tasks/<benchmark>/<task>/`. A task is a Harbor task directory in the format of Embodied First
Exam ([tasks.md](https://github.com/mll-lab-nu/embodied-first-exam/blob/main/docs/protocol/tasks.md)), with what a real
robot needs on top: the operator's SOP, the scene's values and the robot service's settings. This document says what
each file holds and, in the table at the end, which check enforces each rule.

## Three layers

The AI's prompt and the operator SOP are both built from three layers, each with one source:

| Layer | Files | Content | Written by |
|---|---|---|---|
| Task | `template/task.md`, `template/SOP.md` | request, goal, scene, procedure | the task's author |
| Values | `sites/reference.md` | the scene's numbers: dimensions, objects, camera placement, the reference robot | the task's author |
| Robot | the robot service's `/spec` | client, endpoints, joints, state, cameras, world frame, limits | automatic |

The task and its values are the same for every lab: one SOP per task. Only the robot layer changes, at every trial.

- **`sites/reference.md`**: one row per slot with its key, value, description and allowed range. Slots marked ★ go
  into the AI's prompt.
- **`site_schema.json`** (JSON Schema): the slots, their types and ranges, for `make_task.py`. `x-checks` are
  constraints across slots, e.g. "a cup must fit over a block".
- **Templates** read the values through placeholders such as `{{ blocks.spacing_mm / 10 }}`, Python expressions
  written by the task's author. Numbers are rounded to one decimal.

After editing a template or the values, regenerate the task's `SOP.md`, `instruction.md` (and
`instruction.with_sim.md`) and MCP tool list (`environment/efe_mcp/manifest.json`):

```bash
python3 scripts/make_task.py tasks/<benchmark>/<task> --spec <reference /spec> --in-place
```

The reference `/spec` is the task's `sites/reference_spec.json`, or `testbed/spec.json` when it has none.

## Directory layout

```
tasks/<benchmark>/
  README.md                 the benchmark README (below)
  <benchmark>-<name>-real/
    task.toml               Harbor's task file, with the fields below
    service.json            the robot service's settings for this task
    instruction.md          what the AI reads; generated, never edited by hand
    instruction.with_sim.md with a realtime_sim twin only: the same, with a practice simulator first; generated
    README.md               for people; never given to the AI
    SOP.md                  the operator's procedure; generated, never edited by hand
    template/task.md        the instruction's template
    template/SOP.md         the SOP's template
    sites/reference.md      the scene's values
    sites/reference_spec.json   optional: the reference /spec, when testbed/spec.json does not fit the robot
    site_schema.json        the values' definition
    environment/
      Dockerfile            the AI's image: Python, the client pins, rw_client.py, the MCP server; no robot code
      docker-compose.yaml   ROBOT_URL from RW_ROBOT_URL
      rw_client.py          a byte-identical copy of agent_side/rw_client.py
      efe_mcp/server.py     the MCP server efe-robot: a byte-identical copy of agent_side/efe_mcp/server.py
      efe_mcp/manifest.json its tools; generated from the /spec
      client-requirements.txt
    tests/
      Dockerfile            the verifier's image
      test.sh               executable; marks the trial "pending judges" (reward 0, a placeholder)
    files/
      README.md             every file of files/, its content and its source and licence
      ...                   layout drawings, print files, 3D-print models, judging tools
```

- **Name.** `<benchmark>-<name>-real`, where `<benchmark>` is the folder's name. `-real` is the mode: the robot is
  real hardware behind the robot service. Names carry no versions or durations.
- **Self-contained.** Everything the AI container needs is in `environment/`. Nothing in `environment/` names or
  locates a solution.
- **Not in a task folder:** `results/`, `solution/` (`make_task.py --out --test-agent` adds the scripted test agent
  to a deployment only), a reference `/spec` anywhere but `sites/reference_spec.json`.
- **Changes in place.** A change to a task keeps its name. The README describes the task as it is now.

## `task.toml`

| Field | Meaning | Rule |
|---|---|---|
| `schema_version` | Harbor's schema | `"1.3"` |
| `artifacts` | what Harbor collects | includes `"/app/output/"`; the trial's records stay on the robot PC |
| `[task] name` | the task's name | `"embodied-first-exam-realworld/<directory name>"` |
| `[task] description`, `keywords` | for Harbor's listings | free text; no protocol version |
| `[metadata] task_type` | the deliverable | `"trajectory"`: the live episode |
| `[metadata] simulator` | | `"none"` |
| `[metadata] robot` | the reference robot | e.g. `"arx-x5-bimanual"` |
| `[metadata] family` | the scene and goal | a free-form slug, e.g. the upstream task's name |
| `[metadata] dynamics` | whether something in the scene moves on its own | `"static"` or `"dynamic"` |
| `[metadata] protocol` | the wire protocol | `"eai-standard/3.0"` |
| `[metadata] end_judgement` | how the Goal is judged at `/finish` | `"end"`: only the end state counts; `"history"`: some steps count as they happen, the rest on the end state |
| `[metadata] service_config` | the robot service's settings | `"service.json"` |
| `[metadata] sim_twin` | optional: the simulated task this one follows | `"embodied-first-exam/<task>"`; never named in the README |
| `[metadata] sim_twin_robot` | optional: the robot of the simulated twin | e.g. `"i2rt-yam-bimanual"`; required with `sim_twins` |
| `[metadata.sim_twins]` | optional: the simulated twin in each mode | a table with exactly `standard`, `privileged`, `realtime`, `realtime_sim`, each `"embodied-first-exam/<base>-<mode>"` (`realtime_sim` → `-realtime-sim`), one `<base>` for all four; `sim_twin` equals `standard`; a name may be given before its simulated task exists; never named in the README |
| `[metadata] sim_twin_note` | optional: why a task has `sim_twin_robot` but no `sim_twins` | a short text; required in that case |
| `[metadata] initial_conditions` | optional: the initial conditions | a CSV in the task folder (`files/ic_table.csv`), or a short text ("one start state (SOP section 1)") |
| `[metadata] judging_tool`, `target_picture` | optional: a judges' tool, a picture the AI gets | files of the task folder |
| `[metadata] opponent` | optional: who plays against the AI | a short text |
| `[metadata] expert_time_estimate_hours` | optional | a number |
| `[agent] timeout_sec` | the AI's time limit | a whole number of seconds, at most 14400; equals `service.json` `time_limit_s` |
| `[agent] network_mode`, `allowed_hosts` | the AI's egress | `"allowlist"`: the model APIs, the package registries and `"<robot-pc-lan-address>"`, which `make_task.py --out` replaces with the robot PC's address |
| `[verifier] environment_mode`, `network_mode`, `timeout_sec` | | `"separate"`, `"no-network"`, the task's choice |
| `[[verifier.collect]]` | at the end of the AI's time | stops the AI's processes, so that no script keeps driving the robot |
| `[[environment.mcp_servers]]` | the robot's MCP tools | one entry: `efe-robot`, `stdio`, `python3 /opt/tools/efe_mcp/server.py` |
| `[environment] cpus`, `memory_mb`, `storage_mb`, `build_timeout_sec` | the AI container's caps | rendered into the instruction's Resources line |

A task states each setting once. The mode is the directory suffix; the step limit, the reset budget and the cameras
are in `service.json`. `[metadata]` `mode`, `reset_budget`, `slowdown`, `tier`, `network`, `time_limit_s`,
`step_limit` and `resets` are refused: each copies a setting that lives elsewhere.

## `service.json`

What the robot service reads at every start ([robot_api.md](robot_api.md#3-our-service)). It refuses an unknown or a
missing key.

| Key | Meaning | Default |
|---|---|---|
| `name` | the task's directory name | required |
| `time_limit_s` | the AI's time limit, `/spec.budget.wall_clock_s`; equals `[agent] timeout_sec` | required |
| `step_limit` | control steps of the whole trial, resets included; `/spec.max_control_steps` | required |
| `resets` | the reset budget N: how many times the AI may call `/reset` | 0 |
| `max_chunk_s` | the robot seconds one `/submit` may cover | 10 |
| `max_frames_per_call` | images one answer may carry (cameras × frames) | 600 |
| `cameras` | the cameras the AI may use, the first being the default | all the driver's cameras |
| `assistance` | `"none"`; a deployment may set `"chat"` for an assisted trial | `"none"` |
| `record_fps`, `record_after_end_s` | the recordings' frame rate (also the recorder of `/observe` `last_s`), and how long they go on after the end | 5, 10 |
| `buffer_s` | the seconds the recorder keeps for `/observe` `last_s` | 3 |
| `reset_timeout_s` | how long a `/reset` may wait for the operator | 1800 |
| `required_proprio` | state groups the task needs from the driver (e.g. `tcp_pose` for a judging tool); the service refuses to start without them | `[]` |

## `instruction.md`

What the AI reads, generated by `make_task.py` from `template/task.md`, the values and the robot's `/spec`: in the
task folder from the reference `/spec`, at every trial from that robot's. Never edited by hand. It has a `# ` title
line and then exactly these sections, in this order:

| Section | Source | What goes in it |
|---|---|---|
| `## Task` | the template | the request, in a sentence or a few |
| `## Goal` | the template, then rendered words | the success condition, then the agent-end paragraph, then `Rules:` |
| `## Robot Interface` | the template, then the robot's `/spec` | the scene, then the mode line, the Finish line, `### Client`, `### MCP tools`, `### Endpoints`, `### Actions`, `### Observations` |
| `## Others` | the template | optional; anything the AI needs that fits no other section; left out when empty |
| `## Limits` | rendered | Time, Tokens, Network, Resources, Resets, Steps, Finish |

**Goal.**
- The success condition is written in terms the AI can observe: name each object by its appearance or its starting
  place, describe axes and points physically. Keep it minimal: no grader code and few thresholds; a threshold that is
  stated equals the judges'.
- The template's Goal is followed by one rendered paragraph, by `[metadata] end_judgement`:
  `end`: "When you are done, send `/finish` to end the episode and get it graded. Only the state at that point
  counts." `history`: "... Everything else is judged on the state at that point."
- Rules: `Rules:` and a list. The **No cheating.** rule comes first, the same text as in every Embodied First Exam
  task. Then the template's own rules (its Goal may end with a `Rules:` list), then the rendered rules of every
  real-robot task: one episode or the reset budget, what the AI gets, safety.
- A real-robot instruction has no deliverable and never mentions `/tests/`.

**Robot Interface.**
- The template's text first: the robot and its scene, the directions, the objects.
- The mode line, its own paragraph: "The robot is real hardware, run as a service you reach through its client or
  its MCP tools: one live episode." (with a reset budget, without ": one live episode").
- The Finish line, its own paragraph: "`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the
  scene as it is at that moment is judged." It replaces Embodied First Exam's "it is graded right away", since the
  judges score the recordings later.
- Then, from `/spec`: `### Client` (the `rw_client` calls), `### MCP tools` (the `efe-robot` tools: one per endpoint
  the robot serves), `### Endpoints`, `### Actions` (the joints and their limits), `### Observations` (state groups,
  cameras, the world frame). `###` sub-sections appear only here.

**Limits.** Rendered, one line each, in this order:
- Time: `[agent] timeout_sec` and what it means: everything counts, at the end the AI is stopped without warning and
  the episode is graded as it stands; a call into a long-running process can block for its whole wait. It is the only
  place that states the limit as a duration.
- Tokens: no separate limit.
- Network: the model's API, the package registries and the robot service.
- Resources: the AI container's caps from `[environment]`, and that going over one can get a process killed.
- Resets: "none. You get one episode." or the budget, and that only the last episode is judged.
- Steps: "at most N control steps in all (one step = … s of motion or holding), then the episode ends." (with a
  reset budget: "…in all, resets included (…), then the whole trial ends, with no reset after it.").
- Finish: "if you never send `/finish`, the episode is graded when the step limit is reached or your session ends."
  (with a reset budget: "the last episode is graded when the step limit or the time limit is reached or your session
  ends; that ends the whole trial, and no reset is possible after it.").

## `instruction.with_sim.md`

A task whose `[metadata.sim_twins]` names a `realtime_sim` twin has a second prompt, for a trial with simulator access:
the AI may first practise on that twin, as in the `-realtime-sim` mode of Embodied First Exam. `make_task.py` writes it
from `instruction.md`, for every such task and no other; it is `instruction.md` with:
- a `### Practice simulator` section in Robot Interface, just before `### Client`. In plain words: before the live
  episode the AI may practise on a simulated copy of this task, the twin, named by its directory; it is perturbed and a
  simulation, so it does not match the scene exactly; it is pausable, with resets as often as the AI likes; it never
  shows success and is never graded; it is reached with the same client at `$PRACTICE_URL`; it closes when the live
  clock starts (the AI's first request to the robot service); practising counts against the time limit, and the
  practice time and the live time are recorded apart;
- the Time line counts the practice simulator, and says that `time_left_s` does not count it; the Network line adds
  the practice simulator.

Its SOP has the section `## 5. With simulator access`, generated (never in `template/SOP.md`): start the twin's
practice service, give the AI this prompt (`run_trial.py` with `RW_PRACTICE_URL`, `make_task.py --out
--practice-url`), the live clock, and the two times, `prep_s` and `live_s`, recorded apart.

## `template/task.md`

The instruction's source: a `# ` title (the instruction's, and with ": operator SOP" the SOP's), then `## Task`,
`## Goal`, `## Robot Interface` and optionally `## Others`, in this order. It has no `## Limits` and none of the
rendered words (the No cheating rule, the agent-end paragraph, the mode line, the Finish line): `make_task.py` adds
them.

## `README.md`

Every task folder has a `README.md` for people who read or review the task. It is never given to the AI. It describes
that one task, so a reader needs no other task to understand it. It is written by hand, in exactly this layout:

```
# <the instruction's title>

| | |
|---|---|
| Task ID | `<directory name>` |
| Benchmark | Name (Authors, year), upstream `owner/repo@abc1234` |
| Robot | the reference robot, and what else qualifies (SOP §2) |
| Mode | real |
| Instance | `<family>`, N initial conditions (`files/ic_table.csv`)  or  `<family>`, one start state |
| Time limit | `[agent] timeout_sec` in words: 30 min, 1 h, 1 h 30 min |
| Reference solution | None |

## Task
## Success criteria
## Resource requirements
## Others                     (optional)
## License
```

| Section | What goes in it |
|---|---|
| `## Task` | the instruction's `## Task` body, verbatim |
| `## Success criteria` | the exact pass conditions the judges check, in plain English, thresholds allowed; the failures; which episode is judged (with resets, the last) and what ends it (`/finish`, the step limit, the time limit); what voids a trial. Never a strategy |
| `## Resource requirements` | the caps table (`| `main` (the agent's) | CPUs | Memory | Disk | GPU |` from `[environment]`, and the verifier), then the lab's requirements: the robot (SOP §2, the driver's `required_proprio`), the AI's and the judges' cameras, the robot PC and the AI computer, the operator, the objects and prints (SOP §3) |
| `## Others` | optional: e.g. pointers to `SOP.md`, `sites/reference.md` and `files/README.md`; left out when empty |
| `## License` | the upstream benchmark's licence, and the licences of the assets in `files/` |

A per-task README never contains: rows or sections outside this layout (no simulation twin, difficulty, status,
baselines, "AI settings", file tables or history); the name of another task, simulated or real; a protocol version;
how to solve the task. What every task of a benchmark shares, and the differences from the simulated tasks, go in the
benchmark README.

## `SOP.md`

The operator's procedure for this task, generated by `make_task.py` from `template/SOP.md` and the values, never
edited by hand. Its first line is the comment `<!-- Generated by scripts/make_task.py from template/SOP.md and
sites/reference.md. Edit those, not this file. -->`, then the title `# <the instruction's title>: operator SOP`, an
optional short introduction (the site, the link to [sop.md](sop.md)), and exactly these sections, in this order:

```markdown
## 1. Scene
Two pictures side by side: a top-view layout with the x-y axes, and the same scene from the simulation (or the
source paper) for reference. Coordinate frame; every object's position and tolerance; the initial conditions (IC);
lighting and background; how to set the scene before every trial.

## 2. Robot
What robot qualifies (e.g. any two-arm robot with these grippers and this reach), the reference robot, start pose,
safety limits; the robot's cameras that the AI sees (name, mount, position).

## 3. Objects
| object | quantity | specification | how to make / buy |

## 4. Success
The judges' cameras (position, what they show); states checked in order; failure cases.

## 5. With simulator access        (generated, for a task with a realtime_sim twin only)
How the operator runs a trial with simulator access (instruction.with_sim.md, above).

## Others        (optional)
Anything the operator or the judges need that fits no other section; left out when empty.
```

`template/SOP.md` has the same title and sections, without section 5.

## The benchmark README

Facts every task of a benchmark shares go in `tasks/<benchmark>/README.md`: the upstream, the licence, the changes
from the upstream and from the simulated tasks (robot, objects, success conditions), the interface and the judging. It
may name task folders. Its sections, in this order:

```
## Overview
## Upstream and license
## Changes from upstream
## Interface
## Grading
## Tasks
## Others        (optional)
```

## Grading

Two judges score each trial from its recordings ([sop.md §5](sop.md#5-judging)). The verifier (`tests/test.sh`, no
network) writes `reward.json` `{"reward": 0}` and `verdict.txt` `pending_judges`: a placeholder Harbor needs. The
verdict goes into the trial sheet.

## Checks

`scripts/check_repo.sh` runs every check below. "The task-structure check" is `scripts/check_tasks.py`: it prints one
line per failure, `FAIL <task>: [<rule>] ...`, and its rule names are those in brackets below.

| Rule | Enforced by |
|---|---|
| One protocol id, `eai-standard/3.0`, in every tracked file | `scripts/check_repo.sh` (`git grep`), the task-structure check `[protocol]` |
| The required files exist; `tests/test.sh` is executable; the name ends in `-real` and starts with the benchmark; no `results/`, `solution/` or misplaced reference `/spec` | the task-structure check `[layout]` |
| `environment/rw_client.py` is byte-identical to `agent_side/rw_client.py` | the task-structure check `[client]` |
| `environment/efe_mcp/server.py` is byte-identical to `agent_side/efe_mcp/server.py`; the Dockerfile copies it to `/opt/tools/efe_mcp/`; `task.toml` has the one `[[environment.mcp_servers]]` entry | the task-structure check `[mcp]` |
| `task.toml`: the fields and values above; no copied settings | the task-structure check `[task.toml]` |
| `service.json`: known keys only, the required ones; `name` is the directory; `time_limit_s` equals `[agent] timeout_sec`; `assistance` is `none` | the task-structure check `[service.json]`; the robot service refuses an unknown or missing key |
| `instruction.md`: the sections in order; the agent-end paragraph of `end_judgement`; No cheating first; the mode line and the Finish line; `### Client`, then `### MCP tools`; sub-headings only in Robot Interface; the Limits lines in order, the Time and Finish lines; no `/tests/` | the task-structure check `[instruction]` |
| `template/task.md`: its sections in order; no rendered words; the same title | the task-structure check `[template]` |
| `instruction.md`, `SOP.md` and `environment/efe_mcp/manifest.json` (and `instruction.with_sim.md`) are what `make_task.py` renders from the templates, the values and the reference `/spec` | `scripts/make_task.py --check` |
| A task with a `realtime_sim` twin has `instruction.with_sim.md`, with the `instruction.md` rules, one `### Practice simulator` just before `### Client`, the twin's name, and equal to `instruction.md` with the practice simulator; its `SOP.md` has section 5 as generated. A task without one has neither, and `template/SOP.md` never has section 5 | the task-structure check `[with_sim]` |
| The MCP server's tools work against the robot service (every tool, a pending call, the episode's end) | `agent_side/test_mcp.py` (with the fake robot, in `check_repo.sh`) |
| `README.md`: the title, the key-table rows in order and the derived ones (Task ID, Mode, Instance, Time limit, Reference solution); the sections in order; `## Task` verbatim; the `main` caps row; no other task's name, no protocol version. A Benchmark row without a pinned upstream is a warning | the task-structure check `[readme]` |
| `SOP.md` and `template/SOP.md`: the generated-file comment, the title, the sections in order | the task-structure check `[sop]` |
| `sites/reference_spec.json` is an `eai-standard/3.0` `/spec` | the task-structure check `[refspec]` |
| The benchmark README's sections in order | the task-structure check `[benchmark]` |
| The task's `service.json` fits the robot (cameras, state groups); the service passes the conformance test | `robot_service/service.py --check --task` (with `--driver fake` in `check_repo.sh`) |
| A task with a reset budget: `/reset`, its 503 window and the switch to the new episode work with its `service.json` | `robot_service/test_end_paths.py --task` (in `check_repo.sh`) |
