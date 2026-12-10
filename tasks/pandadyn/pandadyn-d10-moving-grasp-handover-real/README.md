# Moving grasp handover (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d10-moving-grasp-handover-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms (6 joints each, linear parallel grippers) facing each other across a table, or any two 6-joint arms with parallel grippers that meet SOP §2 |
| Mode | real |
| Instance | `d10_moving_grasp_handover`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table. An orange bar lies on a stopped conveyor belt, and a
blue box (the slot) stands on a linear stage that can slide it back and forth. In this order:
1. Press the start button with a gripper's fingertips: the belt and the slot start moving.
2. Grasp the bar with the left gripper while it rides the running belt, and lift it a few centimetres.
3. Carry it, still moving, through the presentation point.
4. Hand it to the right gripper while it keeps moving: both grippers hold it together for a moment, then the left
   gripper opens wide and lets go.
5. Lay the bar into the sliding slot and let go while the slot is moving, so that it lies in the slot as the slot moves.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs and grippers, in this order.
A gripper holds the bar when both its fingers touch it. While the left gripper holds the bar, its centre is computed
from the left TCP (the bar taken as fixed in the gripper from the moment the fingers close, at the place the judges read
on the bar's ticks); `files/tools/d10_record_check.py` does this.

1. The left gripper closes on the bar while the bar rides the running belt; then, still held by it, the bar's centre
   rises above z = 125 mm.
2. Held by the left gripper, the bar's centre passes within 70 mm of the presentation point (70, −50, 140) mm while
   the bar moves faster than 15 mm/s.
3. Both grippers hold the bar while it moves faster than 40 mm/s, for 0.3 s.
4. The left fingers let go of the bar while it moves faster than 40 mm/s; then for 0.3 s the right gripper alone holds
   it, the left gripper open wider than 65 mm, the bar moving faster than 40 mm/s.
5. The right fingers let go of the bar while the slot moves faster than 20 mm/s; then, for 0.7 s, the bar lies in the
   slot (inside its walls, touching it), held by neither gripper, moving less than 10 mm relative to the slot, while
   the slot moves faster than 20 mm/s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: after state 1 and until state 4 is complete, the bar's centre below z = 80 mm (it falls, or comes back down
onto the belt); the arms touching each other, any robot part other than the fingers touching anything, or the fingers
touching anything but the bar and the start button; a state missing or out of order, or state 5 not complete within
the 30 s. A protective stop or the driver's proximity stop (the TCPs closer than 80 mm) caused by the AI's motion
fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the belt and the slot keep moving), a belt or stage that does not start
at the press or does not follow its motion, a robot, camera or network fault, or a scene set up wrong voids the trial;
it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two 6-joint arms with parallel grippers (at least 94 mm stroke) that meet SOP §2, joint position control at
  100 Hz, speed limits at most half the maker's; the driver reports the proprio group `tcp_pose` for both TCPs (the
  service refuses to start without it) and the measured gripper openings, keeps each TCP in its box and stops both
  arms if the TCPs come closer than 80 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the bar and the slot (3D prints), a low belt conveyor (DIY or bought), a belt-driven linear stage, a
  dome start button and a small Arduino controller, and the layout sheet of SOP §3 (`files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Uncertain points, to be confirmed on a real YAM pair:
- The bar is 220 mm long and each gripper holds it at one place (I2RT publishes no rated gripping force; its SDK
  limits the squeeze to 50 N by default); held far from its centre (the simulation's reference holds it 60 mm off), it
  may turn in the grip under its own weight when it is carried fast. The 65 g bar keeps the turning moment small, but no real run has checked it.
- The bar rides the belt for only about 2.2 s from the press before it falls off the belt's end, as in the
  simulation. Whether the YAM's left arm can follow and close on it within that time at half its speed limits is
  untested.
- A bought mini conveyor rarely has its belt top as low as 64 mm with no guards above the belt; the DIY conveyor of
  `files/BUILD.md` does.
- The controller sketch (`files/firmware/d10_devices.ino`) has not run on hardware yet; the acceptance checks of
  `files/BUILD.md` decide whether the stage follows its motion within ±5 mm and the belt runs at 80 mm/s.

## License
The task follows Panda Dynamic Scenes D10, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(I2RT Robotics, MIT License) ([files/README.md](files/README.md)).
