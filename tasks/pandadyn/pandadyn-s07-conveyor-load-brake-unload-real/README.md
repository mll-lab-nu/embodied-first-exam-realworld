# Conveyor load, brake and unload (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s07-conveyor-load-brake-unload-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM with its stock linear two-finger gripper, or any 6-joint arm with a parallel two-finger gripper that meets SOP §2 |
| Mode | real |
| Instance | `s07_conveyor_load_brake_unload`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm with its linear two-finger gripper (parallel, 94 mm stroke) stands at a table.
A small part lies on a belt conveyor, and a carriage stands on a straight rail beside it; both start moving by
themselves when the robot first breaks a light beam over the belt. In this order:
1. Grip the part with both fingers while it is still riding the running belt, and lift it.
2. Set the part on the running carriage's tray and let go of it while the carriage is still running.
3. Grip the carriage's upright handle with both fingers, so that the carriage stops, the part still on its tray.
4. Grip the part again and lift it off the carriage.
5. Set the part down in a small open box (the dock), near its centre, and leave it there at rest.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings and in the robot's own record of its TCP and gripper, in this order;
`files/tools/s07_record_check.py` finds the robot's first motion, the grips and their heights in the record.

- Gripped: both fingers touch the object and hold it. Lifted: the part gripped and the TCP at z = 155 mm or higher.
- At rest: moving less than 5 mm in 1 s.

1. The part gripped while it rides the running belt (it moves with the belt until the fingers close on it), then lifted.
2. The part resting on the carriage's tray with no finger touching it, while the carriage is still running.
3. Both fingers gripping the handle and touching nothing else of the carriage, the carriage stopped, the part on the
   tray within 70 mm of the tray's centre in x and in y, for 1 s.
4. The part gripped again and lifted, touching nothing but the fingers.
5. The part resting on the dock's floor, its centre within 40 mm of the dock's centre (−300, 220) mm, no finger touching
   it, at rest for 1 s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion (the arm's or the gripper's) in the
judged episode; what the robot does after that is not judged.

Failure: the carriage reaching the end of its rail before state 4; the part falling off the carriage, out of the
fingers or onto the table at any time after state 1; the hand pushing or pulling the carriage along its rail after it
has stopped; any part of the robot touching the belt, the conveyor, the start beam's post or arch, the rail, the dock or
the table (only the fingers may touch anything, and only the part and the carriage's tray and handle); a state missing
or out of order (e.g. the part running off the belt's end before it is gripped), or state 5 not complete within the
30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the belt and the carriage keep moving), a device that does not start, run or stop as specified, a
robot, camera or network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel two-finger gripper (stroke at least 60 mm, a steady 8–15 N grip as SOP §2
  requires, as in the simulation; on a YAM, I2RT's SDK force limit is set to 15 N and checked with a force gauge)
  that meets SOP §2, speed limits at most half the maker's, collision detection on; the driver reports the proprio
  group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop and the device controller; the part, the belt conveyor, the start beam, the carriage on its driven rail,
  the device controller, the dock and the layout sheet of SOP §3 (3D prints, aluminium extrusion, two stepper motors,
  a microcontroller board; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

The belt and the carriage start when the robot first breaks a light beam over the belt, and the carriage stops when its
handle senses both fingers; both are stepper-driven (`files/BUILD.md`). Not yet built and tested on a YAM: the
speeds, the start within 20 ms and the stop within 0.1 s are the build's targets (its acceptance checks); a lab that
cannot meet them reports it before its first trial.

## License
The task follows Panda Dynamic Scenes S07, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT, built from I2RT's URDF and meshes) in ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
