# Shared tray transport and discharge (real robot)

| | |
|---|---|
| Simulation task | `pandadyn-d04-shared-tray-transport-discharge-i00-standard` (Panda Dynamic Scenes D04, `SharedTrayTransportDischarge`) |
| Reference robot | two Franka Emika Pandas (FER), each holding a 3D-printed support fork in its Franka Hand |
| Execution | wait (`/submit` returns when the motion is done); the ball keeps moving between calls |
| Status | draft: operator SOP only; the AI's prompt (`template/task.md`, `instruction.md`) and the Harbor configuration (`task.toml`, `environment/`, `tests/`) come next |

## Task

Two Pandas face each other across the table. Each holds a small open cradle (a support fork); the two forks hold one
tray by the tabs on its two long sides, and a ball lies in the tray against the wall nearer the right arm. Working
together, the arms must:
1. hold the tray steadily, both forks under it;
2. carry it through waypoint A, then waypoint B (a turn), both forks supporting it;
3. bring the ball to rest within 45 mm of the tray's centre;
4. move the tray to the exit point beside a basin;
5. tip the ball out so that it comes to rest in the basin;

all within 25 s of the first motion, without the ball leaving the tray before step 5, and without the tray's centre
ever going below 170 mm.

**Differences from the simulation task**
- In the simulation the ball starts at the tray's centre and the environment pushes it along +x (0.007 N s, about
  0.2 m/s) the moment the tray reaches B. A real push of that kind needs a device in the middle of the tray, which no
  simple, repeatable setup gives. In the real scene the ball starts against the tray's +x wall (where the push would
  send it), and after B the arms must bring it back to the centre and hold it there at rest for 1 s.
- The real world does not pause between the AI's calls, so the simulation's 25 s horizon becomes 25 s of real time
  from the first motion.
- The ball's states are judged on video; the tray's path (waypoints, exit point, floor) is checked from the robots' own
  record, where the tray's centre is the midpoint of the two forks.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 10000 steps (1 step = 10 ms, 100 s of robot motion in total, for all attempts) |
| Retries | 3 (`/reset`); only the last attempt is judged |
| Action | 14 joint targets: left arm (`panda-0`) 7 joints, then right arm (`panda-1`) 7 joints; the grippers stay closed on the forks |
| The AI's cameras | `overview`, `closeup` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

**Robot requirement**: the driver's state must include the group `tcp_pose` (14 values: the left then the right hand
TCP's pose in the world frame, each x, y, z, qw, qx, qy, qz). The record check reads it; the service refuses to start
without it. The control rate is 100 Hz, as in the simulation.

## Site

What a lab may change (arm model, ball size and mass within limits, measured tray mass, camera model), the allowed
ranges and the reference values: [sites/reference.md](sites/reference.md). Everything else is the same in every lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, setting the scene
2. [Robot](SOP.md#2-robot): any two 7-joint Franka arms that meet the requirements; their cameras
3. [Objects](SOP.md#3-objects): forks, tray, ball, basin, table, layout sheet
4. [Success](SOP.md#4-success): the judges' cameras, the record check, 5 states in order, failures

## Files

| File | Content |
|---|---|
| `template/SOP.md` | template of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md` | the reference site's SOP, **generated, never edited by hand**; each lab generates its own with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `files/` | layout drawing, print file, 3D-print models, build instructions, the record check ([files/README.md](files/README.md): content and sources) |
