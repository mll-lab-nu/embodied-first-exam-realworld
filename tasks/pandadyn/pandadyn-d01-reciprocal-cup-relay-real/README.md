# Reciprocal two-cup air relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d01-reciprocal-cup-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms on 200 mm risers facing each other, each holding a 3D-printed open cup clamped in its linear gripper, or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d01_reciprocal_cup_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each holding an open square cup. A ball waits in a
release holder high above the table. Working together, in this order:
1. Press the start button with the right cup; the holder drops the ball. Catch it in the left cup.
2. Send the ball flying freely through the air from the left cup to the right cup, which must be moving as it catches
   the ball.
3. Carry the ball in the right cup to the second transfer point and send it back through the air from there.
4. Catch it again in the left cup and drop it into the sliding cart while the cart is moving, so that it rests there.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check six states in the recordings and in the robots' own record of their TCPs, in this order. Each cup's
centre (the centre of its floor's top surface) is fixed to its TCP at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/d01_record_check.py` computes the cups' positions and speeds from the record. A catch is the ball dropping
into a cup from above after flying free and staying in it; a free flight touches nothing and rises, at some moment,
above 160 mm.

1. The left cup catches the ball that the holder drops (after the right cup pressed the start button).
2. The ball leaves the left cup in free flight.
3. The right cup catches it while moving: as the ball drops in, the right cup's centre moves at 150 mm/s or more
   horizontally and is at least 40 mm from its start (100, 300, 160) mm.
4. With the ball in it, the right cup's centre comes within 35 mm of the second transfer point (55, 135, 220) mm.
5. The ball leaves the right cup in free flight; when it last touches the cup, its centre is within 35 mm
   horizontally of the second transfer point.
6. The left cup catches it; then the ball lies in the cart, not touching the left cup, for 1 s while the cart moves
   (its centre within 85 mm of the middle of its stroke, where it moves faster than 20 mm/s).

The task succeeds when state 6 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the ball touching the table, the floor, the holder or a robot part other than a cup, or coming to rest
anywhere but in a cup or the cart; the right cup catching the ball while moving slower than 150 mm/s or less than
40 mm from its start; the flight back starting more than 35 mm from the second transfer point; the arms or cups touching
each other, a cup touching anything but the ball and (the right cup's underside) the start button, or any other robot
part touching anything; a state missing or out of order, or state 6 not complete within the 30 s. A protective stop
caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 6 (the ball and the cart keep moving), a robot, camera or network fault,
or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two I2RT YAM arms (6 joints, linear gripper) on 200 mm risers that meet SOP §2, speed limits at most half the
  maker's, current limits and collision detection on; the driver reports the proprio group `tcp_pose` for both TCPs
  (the service refuses to start without it) and keeps each TCP in its box.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the cups, ball, release holder with its beam, post and start button, the cart with its rail and drive,
  and two riser blocks of SOP §3 (3D prints, aluminium extrusion, two Arduino Nanos, a servo, a stepper motor;
  `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The cup mount: in the simulation each cup is fixed rigidly to its hand. To come close to that, each cup is held by a
  form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by finger
  friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk swings
  load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The housing's shape
  has to be measured on the lab's gripper before the saddle is printed; if the cup still moves when pushed (BUILD.md
  section 4), the mount must be made stiffer before any trial.
- The release holder's beam is 900 mm above the table, above the TCPs' safe area (z ≤ 650 mm), but the YAM's elbow can
  rise higher in some poses; the operator watches for it (SOP §2).
- The ball falls straight down from the holder (in the simulation it comes in on an arc from +x at 0.35 m/s), and
  whether the YAM can make the moving catch at 150 mm/s and the flights within 30 s on the real arms is untested.

## License
The task follows Panda Dynamic Scenes D01, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
