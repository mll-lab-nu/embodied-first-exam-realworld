# Clear the blocker, recover and bank into the goal (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s03-clear-gate-hockey-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a riser beside an air table, its linear 4310 gripper closed on a 3D-printed paddle tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s03_clear_gate_hockey`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands at the edge of an air table (a puck floats on it, nearly without friction) and
holds an upright paddle. A puck waits in a cradle at the far end of the table; it is knocked towards the arm when a light
beam across the table is first broken. A blue blocker bar, free to slide sideways on a rail, stands in front of the
goal. In this order:
1. Touch the incoming puck with the paddle.
2. Strike it into the blocker bar hard enough to push the bar aside.
3. Let the puck slide back towards you by itself.
4. Strike it again so that it banks off the green rail, without touching the grey one, and crosses the goal line in
   front of the middle of the backstop while the bar is still pushed aside.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order; the robot's own record of its TCP gives the first
motion, the deadline and the grip (`files/tools/s03_record_check.py`). "Free" is the time since the paddle last
touched the puck; the blocker is "pushed aside" when it has slid more than 65 mm along its rods.

1. The paddle touches the puck.
2. The puck hits the blocker while free for at least 0.15 s, at 150 mm/s or faster just before the hit; after that the
   blocker is pushed aside.
3. The puck's centre crosses the recovery line x = 160 mm moving towards −x, not touching the paddle and free for at
   least 0.15 s.
4. The paddle touches the puck.
5. Since the paddle's last touch the puck has hit the green rail while free for at least 0.1 s and has not touched the
   grey rail; it then crosses the goal line x = 460 mm moving towards +x, its centre between y = 5 and 115 mm, not
   touching the paddle, with the blocker still pushed aside.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: the paddle touching the blocker at any time; in state 2, the puck touching the blocker while free for less
than 0.15 s; in state 5, a goal-line crossing without all of state 5's conditions; the puck leaving the air table; any
robot part, the paddle included, touching anything but the puck (the air table, a rail, the backstop, the blocker or
its rods, the striker, the cradle, a beam post, the riser); the paddle moving in the fingers, or the paddle's centre
below z = 25 mm; a state missing or out of order, or state 5 not complete within the 30 s. A protective stop caused by
the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the puck keeps sliding), the beam fired by anything but the robot, a robot, camera or network fault,
or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the paddle tool's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the paddle tool, puck, air table, rails, blocker on its rods, striker and cradle, beam and scene
  controller (an Arduino) of SOP §3 (3D prints and bought parts, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware: how close a home-made air table comes to the simulation's nearly frictionless rink (the
puck must keep its speed across the table and not drift at rest), how repeatable the striker's shot is, and how hard
the acrylic rails and the hanging blocker bounce the puck back compared with the simulation. BUILD.md §6 gives the
checks.

## License
The task follows Panda Dynamic Scenes S03, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
