# Knot untying (real robot)

| | |
|---|---|
| Simulation task | `roboarc-knot-untying-01-i01-standard` (RoboARC `knot_untying`, very easy, seed 0) |
| Reference robot | two I2RT YAM arms |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

An 8 mm soft rope, 989 mm long, lies flat on the table in a ribbon shape: both ends towards the arms, a loop on the far
side, one crossing where the rope lies over itself. The AI must:
1. untangle the rope so that, seen from straight above, it neither crosses nor overlaps itself;
2. leave it flat and still on the table;
3. let go of it.

Only the last attempt is judged.

**Differences from the simulation task**
- Robot: two I2RT YAM arms; the simulation task uses two ALOHA 2 (ViperX) arms. The start shape, positions and renders
  in this folder come from the same RoboARC task placed in front of two YAM arms; that YAM version is not part of the
  public release, so the positions (and possibly the start shape) differ from the public task's.
- Attempts: up to three (`/reset`), only the last one judged; the simulation task has one episode.
- Judged by eye: the simulation measures what the judges check here. No crossing, and parts of the rope at least
  16 mm apart along it lie at least one diameter apart (side by side and touching is the limit); flat means at most
  one diameter plus 3 mm high; released means no moving robot part within 1 mm of the rope.
- Same as in the simulation: the rope (8 mm thick, 989 mm long), physical grasping, the release and the rope at rest.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 16200 steps (1 step = 1/30 s, 9 minutes of robot motion in total) |
| Retries | 2 (`/reset`: up to three attempts; the clock keeps running during a reset) |
| Action | 14 joint targets: left arm 6 joints + left gripper + right arm 6 joints + right gripper |
| The AI's cameras | `cam_top`, `cam_left_wrist`, `cam_right_wrist` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

## Site

What a lab may change (robot, cameras, the rope's measured size and colour, the table surface, ...), the allowed ranges
and the reference values: [sites/reference.md](sites/reference.md). Everything else is the same in every lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, first setup, setting the scene
2. [Robot](SOP.md#2-robot): any two-arm robot that meets the requirements; its cameras
3. [Objects](SOP.md#3-objects): rope, marks, table, template
4. [Success](SOP.md#4-success): the judges' camera, 4 conditions on the last attempt, the final photo, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the reference site's SOP and the AI's prompt, **generated, never edited by hand** (with `files/spec_reference.json`); the evaluator generates each lab's with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawing, the table template, the rope's start shape, a reference `/spec` ([files/README.md](files/README.md): content and sources) |

The repository's `SOP.md` and `instruction.md` are generated with:

```bash
T=tasks/roboarc/roboarc-knot-untying-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec $T/files/spec_reference.json --in-place
```
