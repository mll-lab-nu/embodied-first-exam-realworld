# Task template

One folder per task: `tasks/<benchmark>/<task>/`.

## Three layers

The AI's prompt and the operator SOP are both built from three layers, each with one source:

| Layer | Files | Content | Written by |
|---|---|---|---|
| Task | `template/task.md`, `template/SOP.md` | goal, success criteria, procedure | the task's author |
| Values | `sites/reference.md` | the scene's numbers: dimensions, objects, camera placement, the reference robot | the task's author |
| Robot | the robot service's `/spec` | API, joints, cameras, world frame | automatic |

The task and its values are the same for every lab: one SOP per task. Only the robot layer changes, at every trial.

- **`sites/reference.md`**: one row per slot with its key, value, description and allowed range. Slots marked ★ go
  into the AI's prompt.
- **`site_schema.json`** (JSON Schema): the slots, their types and ranges, for `make_task.py`. `x-checks` are
  constraints across slots, e.g. "a cup must fit over a block".
- **Templates** read the values through placeholders such as `{{ blocks.spacing_mm / 10 }}`, Python expressions
  written by the task's author. Numbers are rounded to one decimal.

After editing a template or the values, regenerate the task's `SOP.md` and `instruction.md`:

```bash
python3 scripts/make_task.py tasks/<task> --spec testbed/spec.json --in-place   # the reference /spec: scripts/check_repo.sh
```

## Folder

| File | Content |
|---|---|
| `README.md` | overview: basics, task, AI settings, SOP contents, file table (hand-written) |
| `template/task.md` | the AI's task text template, 3 fixed sections: Task, Scene, Success |
| `template/SOP.md` | the operator SOP template, 5 fixed sections (below) |
| `sites/reference.md` | the task's values |
| `site_schema.json` | the values' definition (for `make_task.py`) |
| `SOP.md`, `instruction.md` | generated; **never edited by hand** |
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
The scene's values: points to `sites/reference.md`.

## Operator procedure
The 4 sections of SOP.md, each linked.

## Files
The folder's file table.
```

## SOP.md: 4 sections

```markdown
# <task name> (real robot): operator SOP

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
```

## instruction.md: sections

| Section | Source |
|---|---|
| Task, Scene, Success | `template/task.md` + the values |
| Rules | `/spec`: steps, control period, retries |
| Robot API | `/spec`: endpoints, limits |
| This robot | `/spec`: joints, state, cameras, world frame |
| External material, Resources, Time limit | fixed text + the container resources in `task.toml` + the time limit |
