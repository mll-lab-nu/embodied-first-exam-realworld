# Cover blocks (real robot)

| | |
|---|---|
| Simulation task | `robodojo-cover-blocks-i00-standard` (RoboDojo `cover_blocks`) |
| Reference robot | two ARX X5 arms |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

Red, green and blue blocks stand in a row on the table, each with an upside-down cup in front of it. The AI must:
1. cover the three blocks with the cups, left to right;
2. remember the colour under each cup (it is hidden once covered);
3. uncover them one at a time in the order red, green, blue;
4. return both arms to their start pose.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 800 steps (1 step = 40 ms, 32 s of robot motion in total) |
| Retries | 0 (no `/reset`) |
| Action | 14 joint targets: left arm 6 joints + left gripper + right arm 6 joints + right gripper |
| The AI's cameras | `cam_head`, `cam_left_wrist`, `cam_right_wrist` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

**Robot requirement**: the driver's state must include the group `tcp_pose` (14 values: the left then the right
end-effector pose in the world frame, each x, y, z, qw, qx, qy, qz). The judging tool for state 6 reads it; the service
refuses to start without it.

## Site

What a lab may change (dimensions, cameras, arm model, ...), the allowed ranges and the reference values:
[sites/reference.md](sites/reference.md). Everything else is the same in every lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, 10 initial conditions, setting the scene
2. [Robot](SOP.md#2-robot): any two-arm robot that meets the requirements; its cameras
3. [Objects](SOP.md#3-objects): blocks, cups, table, layout sheet
4. [Success](SOP.md#4-success): the judges' cameras, 6 states in order, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the reference site's SOP and the AI's prompt, **generated, never edited by hand** (with the testbed's `/spec`); the evaluator generates each lab's with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawings, print files, 3D-print models, judging tools ([files/README.md](files/README.md): content and sources) |
