# Pendulum energy relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d08-pendulum-energy-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other, each with a 3D-printed paddle fixed to its gripper, or any two 6-joint arms with parallel grippers that meet SOP §2 |
| Mode | real |
| Instance | `d08_pendulum_energy_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each with a flat paddle fixed to its hand; between
them a pendulum hangs still from a stand. Working together, in this order:
1. Push the pendulum with the left paddle so that it swings out towards the right arm.
2. Catch it with the right paddle while it still swings fast, and brake it almost to a stop.
3. Push it back with the right paddle so that it swings out towards the left arm.
4. Touch it again with the left paddle.
5. Let it hang still, straight down, the right paddle no longer touching it.

All five must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs, in this order. Angles are
the rod's angle from hanging straight down (the ball's centre 220 mm below the hinge axis), read in the judges' side
camera against a printed angle board; a "pushing" touch is one where the paddle's blade centre (fixed to the hand at
(0.12, 0, 0.04) m in the TCP's frame) moves faster than 30 mm/s, computed by `files/tools/d08_record_check.py`.

1. The left paddle, pushing, touches the pendulum; after that the rod swings beyond 10.3° towards the right arm.
2. The right paddle starts touching the pendulum while it still swings fast (the ball travelled at least 22 mm in the
   0.1 s before), the left paddle not touching it; within 0.5 s, with the right paddle touching and the left one not,
   the ball slows below 0.1 m/s with the rod within 6° of hanging straight down.
3. The right paddle, pushing, touches the pendulum; after that, no longer touched by the right paddle, the rod swings
   beyond 6.9° towards the left arm, still moving outwards.
4. The left paddle touches the pendulum.
5. The rod within 3.2° of hanging straight down, the ball moving less than 3 mm in any 0.1 s, the right paddle not
   touching it, for 1 s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: a paddle touching anything but the pendulum's rod and ball (the stand, its axle or bearing block, the angle
board, the table, the other paddle); any other robot part touching anything, or the arms touching each other; the
pendulum coming off its axle or the stand moving; a state missing or out of order, or state 5 not complete within the
30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the pendulum keeps swinging), a robot, camera or network fault, or a
scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two 6-joint arms with parallel grippers that meet SOP §2, each carrying a paddle of about 200 g fixed to its
  gripper housing, speed limits at most half the maker's, joint position control at 100 Hz; the driver holds both
  grippers open, reports the proprio group `tcp_pose` for both TCPs (the service refuses to start without it), keeps
  each TCP in its box and stops both arms if the TCPs come closer than 300 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps), the side one placed to ±10 mm because the angle board is drawn for it.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the paddles and their brackets, the pendulum, its stand and the angle board of SOP §3 (3D prints,
  aluminium extrusion, two ball bearings, `files/BUILD.md`).

## Others
- The bracket that fixes each paddle to the gripper's housing depends on the lab's gripper; `files/BUILD.md` gives what
  it must hold (blade centre at (120, 0, 40) mm in the TCP frame, ±2 mm, no play) but no model. Check its fit on the
  lab's gripper before the first trial, and that the open fingers never touch the paddle's adapter.
- The real pendulum swings on ball bearings and loses a little of its swing every second; the simulation's hinge has no
  friction. The acceptance check in `files/BUILD.md` (still beyond 3.2° after 10 s, released from 10.3°) keeps that
  loss small, but how much it eases the final hold or makes the return swing harder has not been measured.
- The ball speeds of state 2 (at least 0.22 m/s before the catch, below 0.1 m/s after it) and of state 5 are judged
  frame by frame on 30 fps video against the board's scale; near the limits the judges' reading is uncertain to about
  one frame's travel.
- Whether a YAM, at half its maker's speed limits, brakes the pendulum within 0.5 s as the simulation's arm does has
  not been tried on hardware.
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md);
  the reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).

## License
The task follows Panda Dynamic Scenes D08, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model (MIT
licence, copyright I2RT Robotics) in ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
