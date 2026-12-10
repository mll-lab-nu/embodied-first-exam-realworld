# Swinging load transit and dock (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s10-swinging-load-transit-dock-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a 280 mm riser, with its stock linear two-finger gripper (SOP §2); other arms do not qualify unless they have the same kinematics |
| Mode | real |
| Instance | `s10_swinging_load_transit_dock`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm with its linear two-finger gripper (parallel, 94 mm stroke) stands on a riser at a table.
A carrier rests on two small ledges just under the gripper's open fingers: a short bar with a pendulum (a rod ending in
a ball) hanging from a hinge under the bar's centre. At the start the pendulum hangs still. In this order:
1. Lower the hand onto the bar, grip the bar at its centre with both fingers, lift it off the ledges and let the
   pendulum settle.
2. Carry the carrier, still gripped, past a block obstacle so that the bar's centre passes through waypoint A. Neither
   the carrier nor the pendulum may touch the obstacle.
3. Stop the bar's centre at waypoint B.
4. Cancel the swing that the stop causes: let the pendulum settle again.
5. Lower the carrier slowly until the ball rests on the floor of a small open box (the dock), near its centre, with
   the pendulum settled and the bar still gripped.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings and in the robot's own record of its TCP, in this order, with the bar
gripped in all of them. The bar's centre is the TCP; `files/tools/s10_record_check.py` checks its path.

- Gripped: both fingers hold the bar at its centre mark (±10 mm), closed with the TCP within 2 mm of the bar's centre
  height (z = 360 mm), and the bar does not slip.
- Settled: seen from the side, the rod within ±2° of hanging straight down from the hinge, relative to the bar (the
  ball within ±5 mm), for 1 s.

1. The carrier off the ledges (touching neither) and settled.
2. The bar's centre passes within 35 mm of waypoint A (−50, 40, 380) mm.
3. The bar's centre within 35 mm of waypoint B (0, 150, 370) mm and slower than 25 mm/s, for 0.2 s.
4. After state 3, settled again.
5. For 0.5 s: the ball on the dock floor (the bar's centre within 3 mm of the height at which the ball touches the floor
   with the rod hanging straight, and within 35 mm horizontally of the dock's centre), settled.

The task succeeds when state 5 is complete within 30 s of the robot's first motion (the arm's or the gripper's) in the
judged episode; what the robot does after that is not judged.

Failure: the carrier slipping out of the fingers or falling, or the bar's centre below z = 160 mm at any time; the
carrier or the pendulum touching the obstacle; any part of the robot other than the fingers on the bar touching
anything (the pendulum, the ledges or their posts, the obstacle, the dock, the table); the fingers closing with the TCP
more than 2 mm off the bar's centre height; the bar's centre or the ball moving faster than 50 mm/s while the ball is
near the dock; a state missing or out of order, or state 5 not complete within the 30 s. A protective stop caused by
the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the pendulum keeps moving), a robot, camera or network fault, or a scene set up wrong voids the
trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: an I2RT YAM arm with its stock linear two-finger gripper (a steady 8–15 N grip as SOP §2 requires, as in
  the simulation: I2RT's SDK force limit set to 15 N and checked with a force gauge), bolted on a 280 mm riser
  block, that meets SOP §2, speed limits at most half the maker's, current limits and collision detection on; the
  driver reports the proprio group `tcp_pose` and the gripper opening (the service refuses to start without
  `tcp_pose`).
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the riser block, carrier, pendulum, ledge stand, obstacle, dock and layout sheet of SOP §3 (3D
  prints, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

## License
The task follows Panda Dynamic Scenes S10, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM arm model
(MIT License), rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
