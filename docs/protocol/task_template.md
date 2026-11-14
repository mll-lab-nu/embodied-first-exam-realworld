# Task template

One folder per task: `tasks/<benchmark>/<task>/`.

## Three layers

The AI's prompt and the operator SOP are both built from three layers, each with one source:

| Layer | Files | Content | Written by | What can change |
|---|---|---|---|---|
| Task | `template/task.md`, `template/SOP.md` | goal, success criteria, procedure | the task's author | nothing: the same for every lab |
| Site | `sites/<lab>.md` | scene dimensions, objects, camera placement, robot notes | the lab, reviewed by the evaluator | a fixed table; only the "value" column, within the allowed ranges |
| Robot | the robot service's `/spec` | API, joints, cameras, world frame | automatic | — |

- **Site table** (`sites/<lab>.md`): one row per slot with its key, value, description and allowed range. Slots
  marked ★ go into the AI's prompt.
- **`site_schema.json`** (JSON Schema): the definition of the site table, for the tools and the task's author; labs do
  not need to read it. `x-checks` are constraints across slots, e.g. "a cup must fit over a block".
- **Templates** read the site table through placeholders such as `{{ blocks.spacing_mm / 10 }}`
  Placeholders are Python expressions written by the task's author; the lab's values are only substituted into them,
  never evaluated. Numbers are rounded to one decimal.
- **Scores** are reported per task × site.

```bash
# a lab's site table, pre-filled with the reference values
python3 scripts/make_task.py tasks/<task> --new-site tasks/<task>/sites/<lab>.md
# the lab checks its table
python3 scripts/make_task.py tasks/<task> --site tasks/<task>/sites/<lab>.md
# the lab's runnable task: prompt, SOP, robot PC in the allowlist, the site table and /spec recorded
python3 scripts/make_task.py tasks/<task> --site ... --spec-url http://<robot-pc>:8000/spec --out <dir>
# the repository's SOP.md and instruction.md (reference site + the testbed's /spec)
python3 scripts/make_task.py tasks/<task> --site tasks/<task>/sites/reference.md --spec testbed/spec.json --in-place
```

## Folder

| File | Content |
|---|---|
| `README.md` | overview: basics, task, AI settings, SOP contents, file table (hand-written) |
| `template/task.md` | the AI's task text template, 3 fixed sections: Task, Scene, Success |
| `template/SOP.md` | the operator SOP template, 5 fixed sections (below) |
| `sites/reference.md` | the reference site table; each lab's table goes in `sites/` too |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | generated for the reference site; **never edited by hand** |
| `service.json` | task settings the robot service reads: time limit, steps, retries, the AI's cameras, whether chat is allowed |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: only the AI container, which reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawings, print files, 3D-print models, judging tools |

## README.md

```markdown
# <task name> (real robot)

| | |
|---|---|
| Simulation task | `<EFE task name>` |
| Reference robot | <model> |
| Execution | wait / realtime |
| Status | draft / pilot / final |

## Task
What the AI must do, step by step.

## AI settings
| time limit | step limit | retries | action | the AI's cameras | chat with the operator |

## Site
Points to `sites/reference.md`.

## Operator procedure
The 5 sections of SOP.md, each linked.

## Files
The folder's file table.
```

## SOP.md: 5 sections

```markdown
# <task name> (real robot): operator SOP

## 1. Scene
Layout drawing; coordinate frame; every object's position and tolerance; the initial conditions (IC) table.

## 2. Robot and cameras
Arm model, mounting, start pose; the AI's cameras (name, mount, position); judges' cameras (position, what they show); lighting.

## 3. Materials
| item | quantity | specification | how to make / buy |

## 4. Success
States checked in order; failure cases; what the judges look at (recordings or joint trajectories).

## 5. Reset
Steps that restore the start state before each trial.
```

## instruction.md: sections

| Section | Source |
|---|---|
| Task, Scene, Success | `template/task.md` + the site table |
| Rules | `/spec`: steps, control period, retries |
| Robot API | `/spec`: endpoints, limits |
| This robot | `/spec`: joints, state, cameras, world frame |
| External material, Resources, Time limit | fixed text + the container resources in `task.toml` + the time limit |
