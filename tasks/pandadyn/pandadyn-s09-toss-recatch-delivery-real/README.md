# Toss, recatch and delivery (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s09-toss-recatch-delivery-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on a 190 mm riser, with a 3D-printed toss cup clamped to its gripper on a 400 mm side bar (SOP §2) |
| Mode | real |
| Instance | `s09_toss_recatch_delivery`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a riser at a table. A shallow cup, open on one side, is clamped to its
gripper on a long side bar, and a small ball lies in the cup. A box slides back and forth on a rail by itself. In this
order:
1. Hold the ball steadily in the cup.
2. Bring the cup to the launch point, the ball still in it.
3. Toss the ball straight up out of the cup with a real throw, the cup about level, so that it flies free.
4. Move the cup sideways and catch the ball again as it comes down.
5. Drop the ball into the sliding box, so that it lies there, clear of the cup, while the box moves.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings and in the robot's own record of its TCP, in this order. The cup's
frame (the centre of the cup floor's top) is fixed to the TCP at (0.06, 0.40, 0.04) m in the TCP's frame;
`files/tools/s09_record_check.py` computes its path from the record.

- In the cup: the ball on the cup floor, inside the walls, moving less than 5 mm relative to the cup.
- Caught: after flying free, the ball comes down into the cup from above, between its walls, and stays in it for 1 s.

1. The ball in the cup, for 1 s.
2. With the ball in the cup, the cup's frame passes within 25 mm of the launch point (210, 211, 176) mm.
3. The ball leaves the cup floor while it rises, the cup's floor within 20° of level; it flies free for at least
   0.06 s, its centre rises at least 60 mm above the cup frame's height at state 2, and its bottom clears the cup's rim.
4. The ball caught, with the cup's frame more than 30 mm horizontally from where it was when the ball left it.
5. For 1 s: the ball in the box (on its floor, inside its walls), not touching the cup, the box moving faster than
   20 mm/s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: the ball falling on the table, the floor, the rail or anywhere but the cup or the box; any part of the robot
or the cup touching anything but the ball (the box, its rail, the riser, the table); a state missing or out of order,
or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the box keeps sliding), a robot, camera or network fault, or a scene
set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: an I2RT YAM (6 joints, linear_4310 gripper held open) on a 190 mm riser that meets SOP §2, speed limits at
  most half the maker's, collision detection on; the toss cup clamped to the gripper housing; the driver reports the
  proprio group `tcp_pose` (the service refuses to start without it).
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the riser, toss cup and clamp, ball, box, box stage (a belt-driven linear module with an Arduino) and
  table of SOP §3 (3D prints, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Open points, not yet tried on a real YAM:
- The toss needs the cup to rise at about 1 m/s and then slow down faster than gravity, with the cup 400 mm from the
  gripper. Within the speed limits here (2.75 rad/s for joints 1–3, 6.25 rad/s for joints 4–6; the simulation's servo
  allowed 3.6 and 8.1 rad/s) the speed is reachable, mostly from the wrist; whether the real YAM tracks such a stop
  without a protective stop, and how repeatable the throw is, is not known.
- The cup's clamp must be fitted to the YAM gripper's housing; we have not drawn it. Its stiffness decides how well the
  cup's frame follows the TCP during the toss.
- The cup with its bar and clamp is about 200 g at 400 mm from the TCP (simulation: 350 g); the static load on the
  wrist is about 0.8 N m, about 2 N m during the toss's stop. We have not checked this against I2RT's rated payload.
- The ball's bounce on the neoprene lining and the box's sine on a hobby linear module are checked by the acceptance
  checks of `files/BUILD.md`, not measured against the simulation.

## License
The task follows Panda Dynamic Scenes S09, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model from
I2RT Robotics (MIT License) ([files/README.md](files/README.md)).
