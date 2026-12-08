# Sliding receive, align and deliver (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s05-sliding-receive-align-deliver-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm clamped on the table, its linear 4310 gripper closed on a 3D-printed tray tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s05_sliding_receive_align_deliver`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a table and holds a shallow square tray, open on one side. A small cube waits at
the top of a slightly sloping, slippery lane; when a light beam under the tray is first broken, a latch lets the cube
go and it slides down the lane and off its end. Beside the lane a flat platform slides slowly to and fro on a rail,
started by the same beam. In this order:
1. Receive the cube on the tray as it slides off the lane.
2. With the tray kept level, move the tray so that the cube slides across it by itself to the staging mark, and comes to
   rest there.
3. Carry the cube on the tray through waypoint A, then waypoint B.
4. Bring the tray to the match point beside the moving platform and move along with the platform.
5. Put the cube onto the platform, so that it rests there, clear of the tray.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order; the robot's own record of its TCP gives the first
motion, the deadline, the grip, the tray's tilt and acceleration, the waypoints and the match with the platform
(`files/tools/s05_record_check.py`). Tray positions are those of the tray frame's origin (the centre of the floor's
top surface).

- Rests on the tray: the cube lies on the tray and moves less than 5 mm relative to the tray.
- Level: the tray's z axis within 2.1° of vertical.

1. The cube, having slid off the lane's end, rests on the tray, not touching the lane, its centre at x > 120 mm, for
   0.3 s.
2. After the TCP has accelerated horizontally at more than 0.54 m/s² and the cube has slid more than 25 mm on the tray
   from where it rested in state 1, the cube rests on the tray within 14 mm of the staging mark (tray frame (30, 0))
   for 0.5 s; the tray stays level from the end of state 1 to the end of state 2.
3. With the cube on the tray, the tray comes within 22 mm of waypoint A (130, −50, 130), later of B (220, −120, 130).
4. With the cube on the tray, the tray is within 12 mm of the match point (the platform's centre + (340, 0, 8) mm)
   while its velocity differs from the platform's by less than 50 mm/s.
5. The cube lies on the platform, not touching the tray, within 70 mm of the platform's centre in x and in y, moving
   less than 5 mm relative to the platform, for 1 s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: from the end of state 1 to the end of state 4 the cube leaving the tray (its centre more than 15 mm below the
floor or more than 110 mm from the tray's centre in x or y); the cube falling to the table or out of the scene at any
time; any robot part, the tray included, touching anything but the cube (the lane, the latch, the platform, its rail, a
beam post, the table); the tray moving in the fingers, or the tray frame's origin below z = 30 mm; a state missing or
out of order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the cube and the platform keep moving), the beam fired by anything but the robot, a robot, camera or
network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the tray tool's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the tray tool, cube, sloping lane with its latch, platform with its rail and stepper drive, beam and
  scene controller (an Arduino) of SOP §3 (3D prints and bought parts, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

How well the lane's slope reproduces the simulation's exit speed (about 0.45 m/s) depends on the PTFE films' friction,
which varies with humidity and wear; `files/BUILD.md` §6 sets the slope by measurement before each session.

## License
The task follows Panda Dynamic Scenes S05, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
