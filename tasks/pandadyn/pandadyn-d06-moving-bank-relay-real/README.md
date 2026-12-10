# Moving bank relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d06-moving-bank-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms on the table facing each other, each holding a 3D-printed paddle clamped in its linear gripper, or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d06_moving_bank_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each holding a flat paddle. Between them stands a wall
of posts with two gaps, a side rail and a backstop; on the left arm's side a motor slides a yellow bank board back and
forth. A puck lies in front of the right paddle. Working together, in this order:
1. Strike the puck with the right paddle briskly back towards the left arm, so that it goes through the gap in front
   of it, bounces off the moving bank board and then hits the left paddle.
2. Strike it back again with the right paddle (after the left paddle has returned it) so that it comes through the
   other gap, next to the side rail, and hits the left paddle, now held at a clearly different place and angle.
3. Send it with the left paddle back out through that gap and across the goal line in front of the middle of the
   backstop.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs, in this order. Each
paddle's centre is fixed to its TCP at (0.12, 0, 0.04) m in the TCP's frame; `files/tools/d06_record_check.py`
computes the paddles' positions and turns from the record. A brisk strike sends the puck towards the left arm at
200 mm/s or more while it is still right of the post wall (x > 180 mm); a hit on the left paddle arrives at 80 mm/s or
more.

1. The right paddle strikes the puck briskly.
2. The puck passes through the first gap (y −60 to 40 mm) towards −x, then, touching nothing else, hits the bank board
   while the board moves (not within 10 mm of either end of its stroke), then hits the left paddle.
3. The right paddle strikes it briskly again.
4. It passes through the second gap, next to the side rail (y 110 to 210 mm), towards −x and hits the left paddle,
   whose centre is then at least 35 mm from where it was at state 2 and turned by at least 14°.
5. The left paddle hits it, it passes through the second gap towards +x and crosses the goal line (x = 420 mm, y 105
   to 215 mm) towards +x; the right paddle does not touch it after it has passed the gap.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the puck leaving the table or flipping over; the paddles or arms touching each other, a paddle touching
anything but the puck, or any other robot part touching anything (the bank board's drive included); a state missing or
out of order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the puck and the board keep moving), a stopped or jammed bank board, a
robot, camera or network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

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
  to the e-stop; a smooth, hard, level table top; the paddles, puck with its three ball transfer units, posts, side
  rail, backstop and the bank board with its belt drive (stepper motor, Arduino) of SOP §3 (3D prints and bought parts;
  `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The bank board: in the simulation it slides in a slot of the table; here it glides on two PTFE pads, pushed along its
  own length by a rod from a belt drive beside it. The rod and the drive are new obstacles near the board's +x end (the
  AI is told where they are), and a puck that hits the board's far end may touch the rod. The board's phase at the
  start is random here (the drive runs all the time and the AI has to watch it), while the simulation's frozen
  instance starts it at a fixed point of its cycle.
- The puck: the simulation's puck slides almost without friction. A puck on three miniature ball transfer units should
  roll about as freely on a smooth, hard table (the acceptance check measures it, and the AI is told the measured
  glide), but its rolling resistance, its rebound off the moving board and its spin after an off-centre hit may differ
  from the simulation's.
- The paddle mount: in the simulation each paddle is fixed rigidly to its hand. To come close to that, each paddle is
  held by a form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by
  finger friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk
  swings load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The housing's
  shape has to be measured on the lab's gripper before the saddle is printed; if the paddle moves when pushed (BUILD.md
  section 5), the mount must be made stiffer before any trial.
- The deadline: the simulation's episode lasts 25 s of simulated time; here the judges allow 30 s of real time from the
  first motion, the common rule of this suite's real tasks. Whether the relay fits with the puck's real glide is
  untested.

## License
The task follows Panda Dynamic Scenes D06, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
