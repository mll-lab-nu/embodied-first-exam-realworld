# Plate catch, transport and release (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s02-plate-catch-transport-release-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a 160 mm riser, its linear 4310 gripper closed on a 3D-printed plate tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s02_plate_catch_transport_release`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a riser at a table and holds a flat square plate with no rim. A ball hangs in
a dropper above the plate; it drops when a light beam in front of the plate is first broken. A small open basin slides
to and fro on a rail beside the plate, started by the same beam. In this order:
1. Catch the falling ball on the plate and bring it to rest near the plate's centre.
2. Carry it on the plate through waypoint A, then waypoint B, without letting it roll off.
3. Bring it to rest near the plate's centre again.
4. Tip it from the plate into the basin while the basin is moving, so that it rests there, off the plate.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings and in the robot's own record of its TCP, in this order. The plate's
centre (the centre of its top surface) is fixed to the hand at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/s02_record_check.py` computes its path from the record.

- On the plate: the ball rests on the plate's top surface, inside its edges, touching nothing else.
- Centred: the ball's centre within 35 mm of the plate's centre, seen from above (inside the circle drawn on the
  plate), moving less than 5 mm relative to the plate, for 1 s.

1. The ball, after falling free from the dropper, first touches the plate (nothing else before it) and stays on it.
2. The ball on the plate and centred.
3. With the ball on the plate, the plate's centre passes within 25 mm of waypoint A (70, 80, 210) mm, then within
   25 mm of waypoint B (180, 110, 200) mm.
4. After state 3, the ball on the plate and centred again.
5. The ball in the basin, not touching the plate, moving less than 5 mm relative to the basin, for 1 s, while the
   basin moves at more than 20 mm/s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: the ball touching anything but the plate before state 1, leaving the plate between state 2 and the tip into
the basin, or landing anywhere but the basin; any robot part, the plate included, touching anything but the ball (the
dropper, a beam post, the basin, its rail, the riser, the table); the plate moving in the fingers; a state missing or
out of order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the ball and the basin keep moving), the beam fired by anything but the robot, a robot, camera or
network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the plate tool's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the plate tool, ball, basin with its rail and stepper drive, dropper, beam and scene controller
  (an Arduino) of SOP §3 (3D prints and bought parts, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware: how much the ball bounces on the foam-lined plate after its drop (the catch needs it to
stay on), how repeatable the dropper's release time is, and whether the basin's belt stage follows its sine smoothly
enough that a ball resting in it stays still relative to it. BUILD.md gives the acceptance checks for each.

## License
The task follows Panda Dynamic Scenes S02, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
