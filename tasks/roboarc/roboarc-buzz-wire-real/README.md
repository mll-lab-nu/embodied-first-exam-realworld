# Buzz wire (real robot)

| | |
|---|---|
| Simulation task | `BuzzWire3D-VeryEasy-v0` (RoboARC `buzz_wire_3d`, very easy tier, on the two-arm I2RT YAM workstation) |
| Reference robot | two I2RT YAM arms |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

A brass wire bent into an upside-down U stands on a wooden deck between two end blocks; a wand with a brass ring lies on
the deck, its ring around the start block. The AI must:
1. pick up the wand;
2. guide the ring along the whole wire to the finish block without the ring or its stem ever touching the wire (the
   handle and the robot may touch it);
3. lay the wand down at the finish block, ring around the block and handle pointing back towards the arms, and let go.

An electrical touch detector through the wire and the ring is the judge of a touch; the AI is not told of touches. Only
the last attempt is judged.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 27000 steps (1 step = 1/30 s, 15 minutes of robot motion in total) |
| Retries | 2 (`/reset`: up to three attempts; the clock keeps running during a reset) |
| Action | 14 joint targets: left arm 6 joints + left gripper + right arm 6 joints + right gripper |
| The AI's cameras | `cam_top`, `cam_left_wrist`, `cam_right_wrist` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

**Lab requirement**: a touch detector that logs every touch of the ring on the wire into the trial folder
(`touch_log.csv`, [SOP section 3](SOP.md#3-objects)); the judging tool `files/tools/touch_log_check.py` reads it.

## Site

What a lab may change (robot, cameras, measured part sizes, ...), the allowed ranges and the reference values:
[sites/reference.md](sites/reference.md). Everything else is the same in every lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, first setup, setting the scene
2. [Robot](SOP.md#2-robot): any two-arm robot that meets the requirements; insulated finger pads; its cameras
3. [Objects](SOP.md#3-objects): deck, end blocks, wire, wand, touch detector, templates, finish gauge
4. [Success](SOP.md#4-success): the judges' camera, 3 conditions on the last attempt, the finish photo, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the reference site's SOP and the AI's prompt, **generated, never edited by hand** (with `files/spec_reference.json`); each lab generates its own with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawing, print files, 3D-print models, the wire's centre line, a reference `/spec`, the judging tool ([files/README.md](files/README.md): content and sources) |

The repository's `SOP.md` and `instruction.md` are generated with:

```bash
T=tasks/roboarc/roboarc-buzz-wire-real
python3 scripts/make_task.py $T --site $T/sites/reference.md --spec $T/files/spec_reference.json --in-place
```
