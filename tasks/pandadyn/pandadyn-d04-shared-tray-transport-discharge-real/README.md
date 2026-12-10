# Shared tray transport and discharge (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d04-shared-tray-transport-discharge-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other on the table top, each holding a 3D-printed support fork in its closed linear gripper (SOP §2); other arms do not qualify |
| Mode | real |
| Instance | `d04_shared_tray_transport_discharge`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each holding a support fork; the two forks
hold one tray between them, with a ball in it. Working together, in this order:
1. Hold the tray steadily, both forks supporting it.
2. Carry it through waypoint A, then waypoint B, both forks supporting it.
3. After B, bring the ball to rest near the tray's centre and hold it there.
4. Move the tray to the exit point beside a basin, both forks still supporting it.
5. Tip the ball out of the tray so that it comes to rest in the basin.

All five must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs, in this order. The tray's
centre is the midpoint of the two fork points (each fixed to its hand at (0.12, 0, 0.04) m in the TCP's frame), 4 mm
higher; `files/tools/d04_record_check.py` computes its path from the record.

1. Shared support (each tab resting in its fork's cradle) with the ball in the tray, for 1 s.
2. With shared support, the tray's centre passes within 25 mm of waypoint A (120, −60, 130) mm, then within 25 mm of
   waypoint B (20, 80, 130) mm.
3. After state 2, with shared support: the ball's centre within 45 mm of the tray's centre, seen from above (inside
   the circle drawn on the tray floor), moving less than 5 mm relative to the tray, for 1 s.
4. With shared support, the tray's centre within 40 mm horizontally of the exit point (70, 0) mm.
5. The ball in the basin, not touching the tray, still for 1 s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the ball leaving the tray before state 4 or landing anywhere but the basin; the tray falling out of a fork, or
its centre below z = 45 mm at any time; the arms or forks touching each other, any robot part other than the forks
touching the tray or the ball, or a robot part or fork touching the basin or the table; a state missing or out of
order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the ball keeps rolling), a robot, camera or network fault, or a scene
set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two I2RT YAM arms bolted or clamped to the table top, each gripper closed on its fork's grip block, that meet
  SOP §2, speed limits at most half the maker's, current limits and collision detection on; the driver reports the
  proprio group `tcp_pose` for both arms (the service refuses to start without it), and stops both arms if the TCPs
  come closer than 400 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the forks, tray, ball, basin and layout sheet of SOP §3 (3D prints, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

## License
The task follows Panda Dynamic Scenes D04, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM arm model
(MIT License), rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
