# Impact release, interception and passage relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s04-impact-release-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm on the table, its linear 4310 gripper closed on a 3D-printed paddle tool, or any 6-joint arm that meets SOP §2 |
| Mode | real |
| Instance | `s04_impact_release_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands on a table and holds an upright paddle. On a raised deck beside it a small cue
ball waits at the top of a short launch ramp; it is let go when a light beam across the deck is first broken, and rolls
along the deck past the paddle. Next to the deck a ball rests in a sloping chute behind a gate; the gate's long tail
reaches across the deck. In this order:
1. Strike the rolling cue ball with the paddle.
2. Send it into the gate's tail so that the gate swings open and the ball rolls down the chute.
3. Once the ball has left the chute, hit it with the paddle through the passage between two walls.
4. Touch it again beyond the passage and stop it in the target circle.

All of it must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order; the robot's own record of its TCP gives the first
motion, the deadline and the grip (`files/tools/s04_record_check.py`).

1. The paddle touches the cue ball after its launch.
2. The cue ball hits the latch; the gate then opens beyond 26° (the centre of its tip block past x = −131); and within
   1 s of that hit the ball's centre is past the open gate's tip, clear of it, and the ball rolls down the chute at
   0.4 m/s or more.
3. After the ball has rolled down the chute, the paddle touches it while its centre is at x > 100.
4. The ball, not touching the paddle, is more than 105 mm into the passage (from the entry (298, −233) along
   (0.343, −0.939)) and within 45 mm of its centre line.
5. After the paddle has touched the ball again, the ball's centre is within 50 mm of the target (367, −437), it touches
   the table and moves slower than 35 mm/s, for 1 s.

The task succeeds when state 5 is complete within 30 s of the robot's first motion in the judged episode; what the
robot does after that is not judged.

Failure: the paddle touching the latch (gate, tail, tip block or post) at any time; 1 s passing after the cue ball's
first hit on the latch without state 2; the cue ball or the ball leaving the table; any robot part, the paddle
included, touching anything but the cue ball and the ball (the deck or its curbs, the launch ramp, the latch, the
chute, a passage wall, a beam post, the table); the paddle moving in the fingers, or the paddle's centre below
z = 25 mm; a state missing or out of order, or state 5 not complete within the 30 s. A protective stop caused by the
AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the balls keep rolling), the beam fired by anything but the robot, a robot, camera or network fault,
or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: a 6-joint arm with a parallel gripper that holds the paddle tool's grip block (the YAM's fingertips), meeting
  SOP §2: joint targets at 100 Hz, speed limits at most 2.75 rad/s (joints 1–3) and 6.25 rad/s (joints 4–6); the
  driver reports the proprio group `tcp_pose` (the service refuses to start without it) and the gripper opening.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the paddle tool, cue ball, ball, deck, launch ramp, chute, latch, passage walls, beam and scene
  controller (an Arduino) of SOP §3 (3D prints and bought parts, `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

What we are less sure of, to be confirmed in the first dry runs:
- The cue is a rolling ball here, not a sliding block: its spin and its lighter, rounder contact change how it leaves
  the paddle and how hard it hits the gate's tail. The magnets' hold must be set so that the gate keeps the ball yet
  opens past 26° from a cue ball at the speeds a strike gives (`files/BUILD.md` §6).
- The start pose has joint 4 only 0.024 rad above its lower limit (as in the simulation): a downward strike right
  after the start may need the wrist to move away from that limit first.
- The launch speed depends on the ramp's surface and the deck's level; it is checked and shimmed to 0.35 ± 0.05 m/s,
  and the table must be smooth and level enough for the ball to roll into the target circle.

## License
The task follows Panda Dynamic Scenes S04, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model built
from I2RT's URDF and meshes (MIT licence) ([files/README.md](files/README.md)).
