# Lock picking (real robot)

| | |
|---|---|
| Task ID | `roboarc-lock-picking-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `lock_picking`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A key with two tabs lies on its rest, in line with a lock of three upright plates: two rotor plates that turn and a
fixed END plate.
1. Pick up the key and push it through both rotor plates and the END plate, passing its tabs only through the plates'
   keyways, until its long tab is clear past the END plate.
2. Let go of the key.

## Success criteria
Two judges check the end of the last episode (the judges' top and close-up cameras and the final photos):
1. the key's shaft passes through the holes of rotor 1, rotor 2 and the END plate at once: the shaft is seen on both
   sides of every plate, the handle on rotor 1's side;
2. the long tab lies entirely beyond the END plate's outer face, at least 1 mm clear of it: a 1.0 mm feeler gauge, held
   flat on the outer face, slides in between the face and the tab without moving the key;
3. the key is released (neither gripper holds it) and at rest: no visible sliding, turning or settling for at least
   3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photos or the recordings is not met. Failure: the key still held at the end; the
key off the table (more than 100 mm below the table top) at the end of the last episode; a part damaged by the robot (a
plate, a ring, a tab or the key cracked or broken, a stop pin bent or loose); the lock moved (the board, a stand or the
END post shifted or loose); the episode ending during a reset; a protective stop caused by the AI's motion. A key that
falls in an earlier episode is put back by the reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (16200 control steps in all, resets included) or when the time limit is up; only the
state at that point counts. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run
again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers that can hold a 36 mm handle or a 13 mm shaft, turn the key about its axis,
  and together reach the key's whole path (SOP §2).
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  and close-up camera of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; a 3D
  printer (a bed at least 330 mm long, or 270 × 270 mm, for the key), the printed lock and key of SOP §3 (PLA, about
  2.5 kg in all), a base board 735 × 210 × 28 mm, M4 bolts, 3 mm dowel pins, felt pads, epoxy, a yellow paint marker,
  the table template, a 1.0 mm feeler gauge and a steel ruler.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on the real robot:
- Reach: the key's end position puts its handle about 680 mm from the right arm's base and 530 mm from the left's, near
  the edge of a YAM's reach; a lab may find that only a hand-over between the arms gets the key all the way in.
- The printed key: a 13 mm PLA shaft 320 mm long sags about 0.3 mm when held by the handle, well inside the bores'
  1 mm play, but a print that is not straight within 0.5 mm may jam; reprint it then.
- The rotors' drag: the felt pad must hold a rotor where it is set and still let the key's tab turn it; the 20 g / 100 g
  check of SOP §3 is a first guess.
- The lock's frames and rest are drawn for this task from the simulation's sizes (rings with an inner rim and a stop
  slot, printed stands); the simulation's rotors turn on an ideal hinge.

## License
The task follows RoboARC's `lock_picking` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
