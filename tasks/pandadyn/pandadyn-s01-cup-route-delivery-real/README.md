# Cup catch, route pour, rebound recatch and cart delivery (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s01-cup-route-delivery-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a 300 mm pedestal, its linear 4310 gripper closed on a 3D-printed cup tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s01_cup_route_delivery`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a pedestal at the edge of a table and holds a square cup. A ball hangs in a
dropper high above the cup; it drops when a light beam beside the cup is first broken. Two level channels run along the
table beside the arm, each ending above a tilted rebound plate, and a small open cart slides to and fro on a rail in
front of the arm, started by the same beam. In this order:
1. Catch the falling ball in the cup.
2. Pour it into the channel farther from the arm, without it touching the nearer channel.
3. Let it roll along the channel by itself, drop off its end and bounce off the rebound plate below.
4. Catch it again in the cup while it is in the air.
5. Put it into the cart while the cart is moving, so that it rests there, clear of the cup.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order; the robot's own record of its TCP gives the first
motion, the deadline and the grip (`files/tools/s01_record_check.py`).

- Catch: the ball, after flying free (touching nothing) for at least 25 ms, drops into the cup from above, over its
  open top, and then stays in it, touching nothing but the cup, for 0.5 s.
- In the cart: the ball lies in the cart, touches nothing but the cart, and moves less than 5 mm relative to the cart,
  for 1 s.

1. A catch of the ball released by the dropper.
2. The ball, no longer touching the cup, touches the floor of the farther channel (x = −140 mm) with its centre at
   y > 120 mm.
3. The ball, after rolling off that channel's low end, touches that channel's rebound plate with its centre at
   y < −100 mm and z > 235 mm.
4. A catch of the ball after it left the rebound plate.
5. The ball in the cart, not touching the cup, for 1 s, while the cart moves at more than 20 mm/s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: the ball touching the nearer channel between states 1 and 2, or the table or the cup between states 2 and 3;
the ball falling to the table or out of the scene at any other time; any robot part, the cup included, touching
anything but the ball (a channel, a rebound plate, the dropper, a beam post, the cart, its rail, the pedestal, the
table); the cup moving in the fingers, or the cup's floor below z = 150 mm; a state missing or out of order, or state
5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the ball and the cart keep moving), the beam fired by anything but the robot, a robot, camera or
network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the cup tool's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the cup tool, ball, two channels, two steel rebound plates, cart with its rail and stepper drive,
  dropper, beam and scene controller (an Arduino) of SOP §3 (3D prints and bought parts, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware: whether the ball keeps rolling along the nearly level channel (1 mm drop over 308 mm, as in
the simulation) instead of stopping on it, how high it bounces off the steel rebound plate compared with the
simulation's restitution of 0.9, and how close the cup's corner comes to the near rebound plate at the start (about
5 mm in the simulation). BUILD.md §6 gives the checks; the channel's slope may need a small shim.

## License
The task follows Panda Dynamic Scenes S01, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
