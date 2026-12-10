# Cooperative puck course (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d03-cooperative-puck-course-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms on the table facing each other, each holding a 3D-printed paddle clamped in its linear gripper, or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d03_cooperative_puck_course`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each holding a flat paddle. Between them a row of four
posts stands across the table, with a side rail beyond its far end and a backstop near the right arm. A puck lies in
front of the left paddle. Hit the puck with the paddles in turn, left, right, left, right:
1. Left: through the end gap of the row away from the side rail, towards the right arm.
2. Right: back through the end gap next to the side rail, towards the left arm.
3. Left: through the middle gap, towards the right arm.
4. Right: across the goal line in front of the middle of the backstop.

All four must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check four states in the recordings and in the robots' own record of their TCPs, in this order. Each
paddle's centre is fixed to its TCP at (0.12, 0, 0.04) m in the TCP's frame; `files/tools/d03_record_check.py`
computes the paddles' positions and speeds from the record. A hit is a paddle touching the puck while the paddle's
centre moves at 35 mm/s or more; a pass is the puck, no longer touching the paddle that hit it, crossing the line of the
posts (x = 120 mm) in the right direction between the posts of the named gap.

1. The left paddle hits the puck, and it passes towards the right arm through the end gap away from the rail (y −195
   to −70 mm).
2. The right paddle hits it, and it passes towards the left arm through the end gap next to the rail (y 120 to 235 mm).
3. The left paddle hits it, and it passes towards the right arm through the middle gap (y −20 to 70 mm).
4. The right paddle hits it, and, free of the paddle, it crosses the goal line in front of the backstop (x = 460 mm,
   y −70 to 30 mm) towards +x.

The hits must alternate left, right, left, right. The task succeeds when state 4 is complete within 30 s of the
robots' first motion in the judged episode; what the robots do after that is not judged.

Failure: the puck leaving the table or flipping over; the paddles or arms touching each other, a paddle touching
anything but the puck, or any other robot part touching anything; a state missing or out of order, or state 4 not
complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 4 (the puck keeps sliding), a robot, camera or network fault, or a scene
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
  to the e-stop; a smooth, hard, level table top; the paddles, puck with its three ball transfer units, posts, side rail
  and backstop of SOP §3 (3D prints; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The puck: the simulation's puck slides with a friction of 0.015 and weighs 35 g. A puck on three miniature ball
  transfer units should roll about as freely on a smooth, hard table (the acceptance check measures it, and the AI is
  told the measured glide), but its rolling resistance, its bounce off the posts and its spin after an off-centre hit
  may differ from the simulation's, and a dusty or uneven table makes it drift.
- The paddle mount: in the simulation each paddle is fixed rigidly to its hand. To come close to that, each paddle is
  held by a form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by
  finger friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk
  swings load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The housing's
  shape has to be measured on the lab's gripper before the saddle is printed; if the paddle moves when pushed (BUILD.md
  section 4), the mount must be made stiffer before any trial.
- Whether four alternating hits fit in 30 s with the puck's real glide is untested.

## License
The task follows Panda Dynamic Scenes D03, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
