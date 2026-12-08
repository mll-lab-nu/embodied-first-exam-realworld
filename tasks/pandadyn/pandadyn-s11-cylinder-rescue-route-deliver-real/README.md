# Cylinder rescue, guide route and oriented delivery (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s11-cylinder-rescue-route-deliver-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a 150 mm riser, with a 3D-printed receiver tray clamped on its gripper (SOP §2); other arms do not qualify |
| Mode | real |
| Instance | `s11_cylinder_rescue_route_deliver`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a riser at a table; a receiver tray, open on one side, is clamped to its
gripper. A cylinder lies on a short sloping lane, held by a gate. In this order:
1. Press the start pad with the tray's underside: the gate drops and the cylinder rolls off the lane's end. Catch it
   in the tray.
2. Bring it to rest in the tray, lying left to right.
3. Put it into the guide channel near its entry and let it roll out past the channel's far end by itself.
4. Catch it again in the tray and bring it to rest there, lying left to right.
5. Lay it, still left to right, into the sliding pocket while the pocket moves, and leave it at rest there.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order. `files/tools/s11_record_check.py` gives them the robot's
first motion, the deadline, the moment the tray came down on the start pad and the operator's pauses, from the robot's
own record of its TCP; the states themselves are judged on video.

- In the tray: the cylinder lies on the tray's floor inside its walls (its centre within 55 mm of the tray's centre
  along both of the tray's axes, seen from above) and touches the tray.
- Left to right: seen from above, the cylinder's long axis within 11° (0.2 rad) of the y axis.
- At rest in the tray or the pocket: moving less than 5 mm relative to it, for 1 s.

1. The cylinder in the tray, no longer touching the lane.
2. In the tray, left to right, at rest in the tray.
3. The cylinder touches the channel with its centre less than 100 mm from the entry end (x < −80 mm); later its
   centre passes the exit end (x = 20 mm) while the tray does not touch it.
4. In the tray again, left to right, not touching the channel, at rest in the tray.
5. For 1 s: in the pocket, lying on its floor and touching only the pocket, left to right, at rest in the pocket, while
   the pocket slides faster than 20 mm/s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: after state 1, the cylinder touching the table, the floor or the start pad; any part of the robot other than
the tray touching anything, or the tray touching anything but the cylinder and the start pad's lid; a state missing or
out of order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the cylinder and the pocket keep moving), a gate or stage that does not start at the pad's press, a
robot, camera or network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: one I2RT YAM arm (6 joints, linear_4310 gripper held open) on a 150 mm riser, with the receiver tray clamped
  on the gripper housing, that meets SOP §2, speed limits at most half the maker's; the driver reports the proprio
  group `tcp_pose` (the service refuses to start without it).
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the tray and clamp, cylinder, lane with gate, start pad, guide channel, pocket on a linear stage and
  release box of SOP §3 (3D prints, a belt-driven linear module, an Arduino Nano; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Uncertain, to be confirmed on the first build:
- The clamp on the gripper housing is printed to the lab's own housing, which we have not measured; the tray must sit
  rigidly at its offset from the TCP (`files/BUILD.md` check (a)). If the housing gives no hold, a plate between the
  flange and the gripper is the fallback, with the TCP offset measured again.
- The cylinder's run off the lane (about 1.2 s after the press, about 0.3 m/s) depends on the print's rolling
  friction; the lane's slope is set by acceptance check (d), and the measured time goes into the instruction.
- The YAM runs at half its maker's joint speeds here (the simulation's servo allows 65 %); whether the catch after
  the release and the 30 s are reachable at that speed is not yet tried on a real YAM.

## License
The task follows Panda Dynamic Scenes S11, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model (MIT
License, I2RT Robotics) ([files/README.md](files/README.md)).
