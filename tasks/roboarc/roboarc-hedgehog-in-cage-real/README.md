# Hedgehog in cage (real robot)

| | |
|---|---|
| Task ID | `roboarc-hedgehog-in-cage-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `hedgehog_in_cage`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A spiky ball, the hedgehog, lies inside a cage with three wide windows; the cage is fixed to the table.
1. Take the hedgehog out of the cage and lay all of it, every spike included, inside the green square taped on the
   table.
2. Let go of it.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. the whole hedgehog lies inside the green square: no part of it, spike tips included, covers the green tape;
   touching the tape's inner edge is allowed;
2. the hedgehog is released (neither gripper holds or touches it) and at rest: no visible sliding, rolling or rocking
   for at least 3 s in the 10 s recorded after the end;
3. the cage and its base are where they were set: the base on its corner marks, the cage firmly fixed and undamaged.

A condition that cannot be seen in the photos or the recording is not met. Failure: the hedgehog still held at the
end; the hedgehog off the table (more than 100 mm below the table top) at the end of the last episode; the cage or its
base moved or loosened, or a part damaged by the robot (a spike bent, cracked or broken, the cage cracked); the
episode ending during a reset; a protective stop caused by the AI's motion. The robot may touch the cage. A hedgehog
that falls in an earlier episode is put back by the reset.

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

- Robot: two arms with parallel grippers (about 95 mm stroke) that meet SOP §2; the right arm must reach into the cage
  through its windows and the whole green square.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; a 3D
  printer with at least 168 × 168 × 135 mm of build volume for the printed hedgehog and the two cage halves, the base
  block, screws and pins, the green tape, the table template and a steel ruler of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on a real robot:
- The printed hedgehog weighs about 150 g; the simulated one is denser (about 330 g). Held by one spike (the YAM pinches
  with up to about 50 N), it may turn in the fingers under its own weight; held across the ball it is secure. Whether a
  light grip is enough has not been tested.
- Laying the hedgehog in its start pose by hand (on three spike tips, ±5 mm at every tip) is expected to be
  repeatable, because it rests on three points, but the 3-minute reset has not been timed.
- The cage halves are glued at the posts (24 × 9 mm joints with steel pins). The robot may push against the cage; the
  joint's strength against a stalled YAM arm has not been measured. Check the cage before every trial.
- The near edge of the green square lies 74 mm in front of the right arm's base. Placing the hedgehog close to that
  edge may be at the limit of what the right arm reaches with the gripper pointing down; the rest of the square is
  well within reach.

## License
The task follows RoboARC's `hedgehog_in_cage` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
