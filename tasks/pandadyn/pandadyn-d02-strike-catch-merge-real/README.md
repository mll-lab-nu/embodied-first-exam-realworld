# Strike, catch and merge (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d02-strike-catch-merge-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms on the table, the left holding a 3D-printed paddle and the right a 3D-printed open cup, each clamped in its linear gripper, or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d02_strike_catch_merge`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms work on a table with two sloping ball lanes: the left arm holds a flat paddle, the
right arm an open square cup. A ball waits at the top of each lane behind a closed gate. Working together, in this
order:
1. Press the start button with the right cup: the first gate opens 0.25 s later and the second about 3.8 s later.
2. Touch each ball with the paddle once it has flown off the end of its lane.
3. Catch the first ball in the cup and carry it well away from where it was caught; then catch the second ball in the
   same cup while still holding the first.
4. Put both balls into the basin.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check six states in the recordings and in the robots' own record of their TCPs, in this order. The cup's
centre (the centre of its floor's top surface) is fixed to the right TCP at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/d02_record_check.py` computes it from the record. A catch is a ball dropping into the cup from above after
flying free and staying in it; a strike in the air is the paddle touching a ball after it has left its lane's end and
before it touches anything else.

1. The paddle strikes the first (orange) ball in the air.
2. The cup catches the first ball.
3. With the first ball in it, the cup's centre is more than 60 mm from where it was at that catch.
4. The paddle strikes the second (green) ball in the air (its gate opens 3.83 s after the start button is pressed).
5. The cup catches the second ball, the first ball still in it.
6. Both balls lie in the basin, not touching the cup, for 1 s.

The task succeeds when state 6 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the first ball leaving the cup between its catch and the second ball's catch; a ball coming to rest anywhere
but in the cup or the basin before state 6; the arms or tools touching each other, the paddle or the cup touching
anything but the balls and (the cup's underside) the start button, or any other robot part touching anything; a state
missing or out of order, or state 6 not complete within the 30 s. A protective stop caused by the AI's motion fails the
trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 6 (the balls keep rolling), a robot, camera or network fault, or a scene
set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two I2RT YAM arms (6 joints, linear gripper) that meet SOP §2, speed limits at most half the maker's, current
  limits and collision detection on; the driver reports the proprio group `tcp_pose` for both TCPs (the service
  refuses to start without it) and keeps each TCP in its box.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the paddle, cup, two balls, two lanes with gates and stands, release box with start button, and basin
  of SOP §3 (3D prints, an Arduino Nano, two servos; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The tool mount: in the simulation each tool is fixed rigidly to its hand. To come close to that, each tool is held by
  a form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by finger
  friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk swings
  load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The housing's shape
  has to be measured on the lab's gripper before the saddle is printed. The paddle hangs 140 mm below the hand on its
  side adapter, so a strike loads the mount with a torque; if the paddle moves when pushed (BUILD.md section 4), the
  mount must be made stiffer before any trial.
- The balls: the simulation's balls are 32 mm, 12 g; a printed or bought ball of that size and mass may bounce more or
  roll differently, which changes where it leaves the lane and how a strike sends it.
- Whether the YAM's paddle can meet a ball leaving the lane at about 1 m/s, and the cup make both catches, within 30 s
  on the real arms is untested.

## License
The task follows Panda Dynamic Scenes D02, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
