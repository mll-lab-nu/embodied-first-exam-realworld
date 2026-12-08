# Cube flip, chute run, downstream intercept and pocket delivery (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s06-cube-flip-route-recover-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on the table, its linear 4310 gripper closed on a 3D-printed pusher tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s06_cube_flip_route_recover`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a table beside a short route and holds a small pusher blade. An orange cube
stands on a raised launch surface; past the surface's edge a chute runs down to a pocket on the table. In this order:
1. With a short push of the blade, tip the cube over so that its −x face (the one turned away from the chute, marked
   with a black dot) ends up on top: the blade leaves the cube before it has tipped 45°, and the cube finishes the tip
   on its own.
2. Push the cube onto the chute with that face still on top.
3. Let it slide down by itself, then meet it with the blade near the chute's lower end, from the downhill side, while
   it is still sliding.
4. Bring it to rest in the pocket with the same face on top.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check four states in the recordings, in this order; the robot's own record of its TCP gives the first
motion, the deadline and the grip (`files/tools/s06_record_check.py`).

- Flip: the blade touches the cube, then lets go (no contact for more than 20 ms) while the cube is tilted more than 2°
  and less than 44° and still turning faster than 0.4 rad/s; after that, with no blade contact, the tilt passes 45°.
  The flip is complete when the −x face (black dot) is on top within 10°, the cube touches the launch surface, moves
  slower than 50 mm/s and turns slower than 0.3 rad/s.
- Still in the pocket: the cube touches the pocket, its centre within 40 mm of (410, 0) horizontally, the −x face on
  top within 10°, moving slower than 40 mm/s and turning slower than 0.2 rad/s.

1. A flip to the −x face, complete and held for 0.5 s.
2. The cube touches the chute with its centre at x > 180 mm and the −x face on top, parallel to the chute's floor
   within 20°.
3. The blade touches the cube while the cube's centre is at x > 320 mm, the cube touches the chute, the blade's centre
   is farther down the chute than the cube's, the cube has slid at least 120 mm down the chute since state 2 (or since
   the blade's previous touch), and it slides at 0.33 m/s or faster just before the touch. Any other blade touch in this
   state restarts the 120 mm count.
4. The cube still in the pocket for 0.5 s.

The task succeeds when state 4 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: after a let-go that counts as a flip's, the blade touching the cube before its tilt passes 45°; the cube
falling off the launch surface anywhere but onto the chute, out of the chute or the pocket, or onto the table; any robot
part, the pusher included, touching anything but the cube (the launch surface, the chute, the pocket, the table); the
pusher moving in the fingers, or the blade's centre below z = 4 mm; a state missing or out of order, or state 4 not
complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the cube may keep sliding), a robot, camera or network fault, or a scene set up wrong voids the
trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the pusher's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the pusher tool, cube, launch surface, chute and pocket of SOP §3 (3D prints, plywood, a rubber sheet
  and a cork lining, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

The chute's sliding friction is the scene's least certain value: the cube must keep sliding and reach 0.33–0.5 m/s at
the low end, which the slide check of `files/BUILD.md` §5 sets by choosing the chute's lining; we have not yet built
the scene, so the default lining (1 mm cork) may need to change.

## License
The task follows Panda Dynamic Scenes S06, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
