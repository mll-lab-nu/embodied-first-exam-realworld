# Supported cube flip relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d13-supported-cube-flip-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other, the left one carrying a 3D-printed tray and the right one a 3D-printed pusher, each fixed to its gripper's housing, or any two 6-joint arms that meet SOP §2 |
| Mode | real |
| Instance | `d13_supported_cube_flip_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table. The left arm holds a shallow tray with a cube on it;
the right arm holds a small pusher plate. Working together, in this order:
1. Bring the tray, with the cube on it, to the presentation point.
2. While the tray keeps moving, tip the cube over with a short push of the pusher, so that its red face (the face
   towards the right arm at the start) ends up on top.
3. Move the cube on the tray to a new place.
4. While the tray keeps moving, tip it once more the same way, so that its blue face (its bottom face at the start)
   ends up on top.
5. Bring the tray to the output point and hold it there, the cube resting on it, blue face up.

All five must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs, in this order. The tray's
centre (the centre of its floor's top surface) is fixed to the left hand at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/d13_record_check.py` computes its path and speed from the record. A tip: the pusher pushes the cube and
lets go before the cube has turned 45°, while it still turns; the cube passes 45° on its own, with no further pusher
contact, and settles flat (within about 10°) with the named face up; from the push's first contact until the cube
passes 45°, the tray moves at 0.08 m/s or faster the whole time.

1. The cube on the tray, and the tray's centre within 25 mm of the presentation point (80, 15, 80) mm.
2. A tip that puts the red face (towards the right arm at the start) on top; then the cube on the tray, at rest, red
   face up, for 0.5 s.
3. The cube on the tray, more than 25 mm from where it lay at the end of state 2, not touching the pusher.
4. A second tip that puts the blue face (the bottom face at the start) on top; then the cube on the tray, at rest,
   blue face up, for 0.5 s.
5. The cube on the tray, blue face up, at rest relative to the tray, and the tray's centre within 25 mm of the output
   point (−40, 160, 100) mm, for 1 s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the cube leaving the tray or climbing onto a tray wall (its centre 115 mm or more from the tray's centre
along a tray axis); the pusher touching the cube again after letting go and before the cube has passed 45°; the tray
slower than 0.08 m/s at any moment of a tip; the arms or tools touching each other, any robot part other than the tray
and the pusher touching the cube, or a robot part or tool touching the table; a state missing or out of order, or
state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5, a robot, camera or network fault, or a scene set up wrong voids the
trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two 6-joint arms with parallel grippers that meet SOP §2, each carrying its printed tool fixed to the
  gripper's housing, speed limits at most half the maker's; the driver reports the proprio group `tcp_pose` for both
  TCPs (the service refuses to start without it), keeps each TCP in its box and stops both arms if the TCPs come closer
  than 150 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080; the top one at 30 fps, the side one at 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the tray, pusher, clamp brackets and cube of SOP §3 (3D prints, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Open points a lab must check on its own robot:
- The clamp brackets that fix the tools to the YAM grippers' housings are specified by what they must do, not drawn
  (`files/BUILD.md`): their fit to the housing, and that the tool does not shift on a quick stop, must be checked on
  the lab's gripper before the trials.
- The cube must tip, not slide, when the pusher pushes it near its top edge; this depends on the rubber liner's grip
  (simulation: friction 0.65). The acceptance check in `files/BUILD.md` tests it by hand.
- A tip lasts a few tenths of a second; judging the pusher's release before 45° needs the side camera at 60 fps or
  more and frame-by-frame viewing.

## License
The task follows Panda Dynamic Scenes D13, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM arm model
(I2RT's URDF and meshes, MIT) rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
