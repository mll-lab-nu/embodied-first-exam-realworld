# Cast keyhole (real robot)

| | |
|---|---|
| Simulation task | `roboarc-cast-keyhole-01-i01-standard` (RoboARC `cast_keyhole`, very easy, seed 0) |
| Reference robot | two I2RT YAM arms |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

Two 9 mm keyhole-shaped plates, gold and silver, lie on the table interlocked through each other's slots. The AI must:
1. take the silver plate out of the gold one (stand it on edge, turn it a quarter turn like a key, slide it out along
   the slot channel, while the other hand holds the gold plate still);
2. lay the silver plate entirely inside a green taped square;
3. leave the whole gold plate right of a blue taped line: the gold plate starts about 15 mm across it, so it must be
   moved too;
4. let go of both plates.

The AI's task text states both goals and that the gold plate starts across the blue line. Only the last attempt is
judged.

**Differences from the simulation task**
- Robot: two I2RT YAM arms; the simulation task uses two ALOHA 2 (ViperX) arms. The scene drawings, positions and
  renders in this folder come from the same RoboARC task placed in front of two YAM arms; that YAM version is not part
  of the public release, so the robot-relative positions differ from the public task's.
- Grasping: physical; the simulation task grasps the plates with an assisted grasp.
- The separator: in the simulation it is an invisible plane, 5 mm beyond the gold piece's start position, so the gold
  piece need not move. Here it is a blue tape 30 mm from the square (the simulation's minimum distance) that crosses
  the gold plate by about 15 mm, so the gold plate must be moved too, and the AI is told so.
- Release: required here (both plates released and at rest); the simulation allows the silver piece to be held.
- Attempts: up to three (`/reset`), only the last one judged; the simulation task has one episode.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 10800 steps (1 step = 1/30 s, 6 minutes of robot motion in total) |
| Retries | 2 (`/reset`: up to three attempts; the clock keeps running during a reset) |
| Action | 14 joint targets: left arm 6 joints + left gripper + right arm 6 joints + right gripper |
| The AI's cameras | `cam_top`, `cam_left_wrist`, `cam_right_wrist` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

## Site

What a lab may change (robot, cameras, measured plate masses, tape width, ...), the allowed ranges and the reference
values: [sites/reference.md](sites/reference.md). Everything else is the same in every lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, first setup, setting the scene
2. [Robot](SOP.md#2-robot): any two-arm robot that meets the requirements; its cameras
3. [Objects](SOP.md#3-objects): plates, tapes, table, template
4. [Success](SOP.md#4-success): the judges' camera, 3 conditions on the last attempt, the final photo, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the reference site's SOP and the AI's prompt, **generated, never edited by hand** (with `files/spec_reference.json`); the evaluator generates each lab's with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawing, the table template, 3D-print models, a reference `/spec` ([files/README.md](files/README.md): content and sources) |

The repository's `SOP.md` and `instruction.md` are generated with:

```bash
T=tasks/roboarc/roboarc-cast-keyhole-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec $T/files/spec_reference.json --in-place
```
