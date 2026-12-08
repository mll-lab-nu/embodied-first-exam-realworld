# Lever launch, catch and reload (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d09-lever-launch-catch-reload-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other (the left one on a 100 mm block), a 3D-printed mallet and cup fixed to their grippers, or any two arms that meet SOP §2 |
| Mode | real |
| Instance | `d09_lever_launch_catch_reload`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table. The left arm carries a mallet, the right arm an open
cup with a ball in it. Between them stands a launcher: a lever with a small basket at one end and a sprung strike pad on
a side arm. Beside it a box slides back and forth on a rail by itself. Working together, in this order:
1. Pour the ball from the cup into the launcher's basket, then move the cup well clear of the launcher.
2. Strike the pad (or the lever) with the mallet so that the ball flies up out of the basket.
3. Catch the ball in the cup.
4. Load it into the basket again and move the cup clear again.
5. Launch it again with the mallet.
6. Get the ball into the sliding box while the box is moving, and let it ride there.

The mallet must never touch the ball. All six must be done within **30 s of the robots' first motion**.


## Success criteria
Two judges check six states in the recordings and in the robots' own record of their TCPs, in this order. The cup
point (the centre of the cup's inside floor) is fixed to the right hand at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/d09_record_check.py` computes its path from the record.

1. A load: the ball rests in the launcher's basket, not touching the cup, the lever lying level on its rest stop, for
   0.5 s; after it, the cup point gets more than 160 mm from the clear point (0, 0, 180) mm.
2. After state 1, a launch: the mallet strikes the strike pad or the lever, and the ball flies up free of everything,
   its centre above z = 200 mm.
3. A catch: the ball drops into the cup from above its rim, without touching the table on the way, and stays in the
   cup for 0.5 s.
4. A load again, then the cup clear again, as in state 1.
5. After state 4, a launch again.
6. The ball lies in the sliding box (on its floor, inside its walls, moving with it) while the box moves faster than
   20 mm/s (its centre between the two speed marks), for 1 s.

The task succeeds when state 6 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the mallet touching the ball at any time; the cup touching anything but the ball, the lever and the strike
pad; the mallet touching anything but the lever and the strike pad; any other robot part touching anything; the arms
or their tools touching each other; a state missing or out of order, or state 6 not complete within the 30 s. A
protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 6 (the ball and the box keep moving), a robot, camera or network fault, a
stall of the box stage, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with at least 6 joints that meet SOP §2 (reference: I2RT YAM with the I2RT linear gripper), speed
  limits at most half the maker's, each carrying its tool (about 200 g) in a clamp bracket on the gripper housing with
  the fingers held open; the driver reports the proprio group `tcp_pose` for both TCPs (the service refuses to start
  without it), keeps each TCP in its box and stops both arms if the TCPs come closer than 250 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the launcher, tools, brackets, ball, sliding box and its stage of SOP §3 (3D prints, a linear rail, a
  stepper motor with a small controller, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on a real robot: whether a strike that the YAM can make at half its maximum joint speeds flings the
ball high and far enough for the catch and for the box (the lever and the pad follow the simulation's sizes and
masses); whether a printed ball is damped enough not to bounce out of the cup or the box (a dense rubber ball of the
same size and mass may be needed); and the clamp brackets, which are made by each lab for its own gripper housing:
their fit, and that each tool stays put under the strikes, must be checked on the lab's gripper (`files/BUILD.md`,
section 4).

## License
The task follows Panda Dynamic Scenes D09, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model (I2RT
Robotics, MIT License), rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
