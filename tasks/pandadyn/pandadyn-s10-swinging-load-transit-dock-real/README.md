# Swinging load transit and dock (real robot)

| | |
|---|---|
| Simulation task | `pandadyn-s10-swinging-load-transit-dock-i00-standard` (Panda Dynamic Scenes S10, `SwingingLoadTransitDock`) |
| Reference robot | one Franka Emika Panda (FER) with the Franka Hand |
| Execution | wait (`/submit` returns when the motion is done); the pendulum keeps moving between calls |
| Status | draft: operator SOP only; the AI's prompt (`template/task.md`, `instruction.md`) and the Harbor configuration (`task.toml`, `environment/`, `tests/`) come next |

## Task

A carrier rests on two ledges between the open fingers of the Panda: a 120 mm bar with a pendulum (a 150 mm rod ending
in a 44 mm ball) hanging from a hinge under its centre. The pendulum can swing only along the bar's length. The AI must:
1. grip the bar with both fingers, lift it off the ledges and keep the pendulum settled;
2. carry it, still gripped, past an obstacle block through waypoint A without the carrier or the pendulum touching the
   block;
3. stop at waypoint B (below 25 mm/s for 0.2 s);
4. cancel the swing that the stop causes;
5. lower it slowly (the ball below 50 mm/s near the dock) until the ball rests on the floor of a small open box (the
   dock), within 35 mm of its centre, settled, the bar still gripped;

all within 25 s of the robot's first motion.

**Differences from the simulation task**
- In the simulation the pendulum is released from 0.25 rad at the start, so it is already swinging. In the real scene
  it hangs still: a real swing would die out while the AI is still writing its program, and no fixed holder can release
  it without standing in the ball's path. The swing comes from the robot's own motion, mainly from the stop at B.
- The real world does not pause between the AI's calls, so the simulation's 25 s horizon becomes 25 s of real time
  from the first motion.
- "Settled" is judged on video: the ball within ±5 mm of hanging straight down for 1 s (simulation: hinge angle below
  0.07 rad and rate below 0.18 rad/s for 0.35 s or 0.5 s, about ±3–4 mm at the ball). The positions and speeds of the
  bar's centre (waypoints, braking, floor, slow dock entry) are checked from the robot's own record, where the bar's
  centre is the TCP.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 10000 steps (1 step = 10 ms, 100 s of robot motion in total, for all attempts) |
| Retries | 3 (`/reset`); only the last attempt is judged |
| Action | 8 values: 7 joint targets + the gripper opening |
| The AI's cameras | `overview`, `closeup` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

**Robot requirement**: the driver's state must include the group `tcp_pose` (7 values: the hand TCP's pose in the
world frame, x, y, z, qw, qx, qy, qz). The record check reads it; the service refuses to start without it. The control
rate is 100 Hz, as in the simulation.

## Site

What a lab may change (arm model, pendulum length and ball size within limits, measured masses, camera model), the
allowed ranges and the reference values: [sites/reference.md](sites/reference.md). Everything else is the same in every
lab.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, setting the scene
2. [Robot](SOP.md#2-robot): any 7-joint Franka arm that meets the requirements; its cameras
3. [Objects](SOP.md#3-objects): carrier, pendulum, ledge stand, obstacle, dock, table, layout sheet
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
