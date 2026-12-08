# Interlocked claws (real robot)

| | |
|---|---|
| Task ID | `roboarc-interlocked-claws-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `interlocked_claws`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
Two claw-shaped pieces, one brown and one blue, lie on the table hooked into each other. There are two goals, and both
must hold at the end:
1. **Brown claw in the green square**: take the brown claw off the blue one and lay all of it inside the green square
   taped on the table.
2. **Blue claw stays left of the red line**: the blue claw stays behind; no part of it may reach the red line taped
   between the claws and the square.
3. Let go of both claws.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. the brown claw lies entirely inside the green square: it covers no part of the green tape, overhanging parts
   included; touching the tape's inner edge is allowed;
2. the blue claw lies entirely left of the red line: it neither touches nor covers the red tape, overhanging parts
   included;
3. both claws are released (neither gripper holds them) and at rest: no visible sliding, rocking or settling for at
   least 3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photo or the recording is not met. Failure: a claw still held at the end; a
claw off the table (more than 100 mm below the table top) at the end of the last episode; a claw cracked or broken by
the robot; the episode ending during a reset; a protective stop caused by the AI's motion. A claw that falls in an
earlier episode is put back by the reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (10800 control steps in all, resets included) or when the time limit is up; only the
state at that point counts. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run
again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers (about 95 mm stroke) that can hold a 28 mm block or a 12 mm bar and meet
  SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  two printed claws, the green and red tapes, a steel ruler and a try square of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on a real robot: whether the pair rests the same way every time when laid by hand (the blue post on the
brown bar, about 15 mm of hook), and whether printed claws of about 30 g behave like the simulated ones (about 27 g).
The claws start on the table, not in the robot's hands as in the simulation, because a reset opens the grippers.

## License
The task follows RoboARC's `interlocked_claws` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
