# Swinging load transit and dock (real robot)

| | |
|---|---|
| Simulation task | `pandadyn-s10-swinging-load-transit-dock-i00-standard` (Panda Dynamic Scenes S10, `SwingingLoadTransitDock`) |
| Reference robot | one Franka Emika Panda (FER) with the Franka Hand |
| Execution | wait (`/submit` returns when the motion is done); the pendulum keeps moving between calls |
| Status | draft |

## Task

A carrier rests on two ledges just under the open fingers of the Panda: a 120 mm bar with a pendulum (a 150 mm rod
ending in a 44 mm ball) hanging from a hinge under its centre. The pendulum can swing only along the bar's length. The
AI must:
1. lower the hand onto the bar, grip the bar with both fingers, lift it off the ledges and keep the pendulum settled;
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
- "Settled" is judged on video, in the side camera W1: the rod within ±2° of hanging straight down (the ball within
  ±5 mm) for 1 s (simulation: hinge angle below 0.07 rad and rate below 0.18 rad/s for 0.35 s or 0.5 s, about ±3–4 mm
  at the ball). States 1, 4 and 5 all hold for 1 s (simulation 0.35, 0.5 and 0.5 s). The positions and speeds of the
  bar's centre (waypoints, braking, floor, slow dock entry) are checked from the robot's own record, where the bar's
  centre is the TCP.
- The start pose is 50 mm higher, with the fingers 40 mm apart (simulation: the fingers around the bar, 32 mm apart).
  A person cannot set the carrier between the open fingers: along x, the only open way between them, its lugs and rod
  hit the ledges, and from below the bar does not fit between the ledges. So the operator slides it in under the
  fingers from +y, and the AI first lowers the hand onto the bar (about 0.5 s of the 25 s). It must close the gripper
  with the TCP at the bar's centre (±2 mm), because the record's TCP stands for the bar's centre (the record check's
  `grip_height`).
- State 1 asks for the carrier to be lifted off the ledges (simulation: gripped and settled).
- The ball on the dock floor: no camera can see it touch the floor (the dock's walls hide it), so the record decides:
  the bar's centre within 3 mm of the height at which the ball touches the floor (simulation: the ball supported by
  the floor, its height within 3 mm). The simulation's dock-entry speed rule is kept; there is no separate rule for
  touching the dock.
- Safe area: the TCP is kept in a box (SOP section 2); the AI is told the box, and a row outside it is not run.
- Pauses: the operator's "Pause" holds the robot while the pendulum keeps moving, so a pause inside the judged part
  of the attempt voids the trial.
- Resets: 3, as in the simulation, but a person rebuilds the scene while the AI's clock keeps running. On `/reset` the
  robot drives straight home and its gripper opens on the way, so the AI is told to put the carrier down first.
- Speed: the joint speed limits in `/spec` are about half the Panda's maximum (the simulation's servo allows 65 %).

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 15000 steps (1 step = 10 ms, 150 s of robot motion in total, for all attempts) |
| Retries | 3 (`/reset`); only the last attempt is judged |
| Action | 8 values: 7 joint targets + the gripper opening |
| The AI's cameras | `overview`, `closeup` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start.

**Robot requirement**: the driver's state must include the group `tcp_pose` (7 values: the hand TCP's pose in the
world frame, x, y, z, qw, qx, qy, qz). The record check reads it; the service refuses to start without it. The control
rate is 100 Hz, as in the simulation.

## Site

The scene's values (arm model, pendulum length and ball size within limits, measured masses, camera model):
[sites/reference.md](sites/reference.md), filled into `SOP.md` and `instruction.md`. Every lab builds the same scene.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame, positions, setting the scene
2. [Robot](SOP.md#2-robot): any 7-joint Franka arm that meets the requirements; safety limits; its cameras
3. [Objects](SOP.md#3-objects): carrier, pendulum, ledge stand, obstacle, dock, table, layout sheet
4. [Success](SOP.md#4-success): the judges' cameras, the record check, 5 states in order, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | `reference.md`: the scene's values |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the operator SOP and the AI's prompt, **generated, never edited by hand** (with `files/spec_reference.json`); each trial's prompt is generated again from its robot's `/spec` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | layout drawing, print file, 3D-print models, build instructions, the record check, a reference `/spec` ([files/README.md](files/README.md): content and sources) |

The repository's `SOP.md` and `instruction.md` are generated with:

```bash
T=tasks/pandadyn/pandadyn-s10-swinging-load-transit-dock-real
python3 scripts/make_task.py $T --spec $T/files/spec_reference.json --in-place
```
