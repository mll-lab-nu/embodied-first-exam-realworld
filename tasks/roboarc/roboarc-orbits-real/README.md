# Orbits (real robot)

| | |
|---|---|
| Task ID | `roboarc-orbits-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `orbits`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A thin post with a wooden ball on top stands on a board fixed to the table. A loop of cord, both ends fixed in a small
wooden handle, lies around the post.
1. Take the cord loop off the post, over the ball, and put the cord and its handle entirely inside the green square
   taped on the table.
2. Leave the board, the post and the ball where they are, and let go of the cord and the handle.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. the whole cord and the handle lie inside the green square: no part of them covers the green tape; touching the
   tape's inner edge is allowed;
2. the board is still on its marks (within 2 mm) and flat, the post upright and the ball on it, none of them damaged;
3. the cord and the handle are released (neither gripper holds them) and at rest: no visible motion for at least 3 s in
   the 10 s recorded after the end.

A condition that cannot be seen in the photo or the recording is not met. Failure: the cord or the handle still held
at the end; the cord or the handle off the table (more than 100 mm below the table top) at the end of the last episode;
the cord torn or pulled out of the handle, or the board, post or ball moved, bent or broken by the robot; the episode
ending during a reset; a protective stop caused by the AI's motion. A cord that falls in an earlier episode is put back
by the reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (16200 control steps in all, resets included) or when the time limit is up; only the
state at that point counts. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run
again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers that can pick up a 4 mm cord and a 12 mm wooden handle from the table, lift
  the loop 180 mm above the table and meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  puzzle of SOP §3 (a 2 mm board, an 8 mm post screwed to it, a 40 mm wooden ball, a 4 mm yellow cord loop glued into
  a beech handle), double-sided tape, the green tape, the table template and a steel ruler.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on a real robot:
- The cord's stiffness is not matched to the simulation's, which keeps the loop springy (it arches up to about 36 mm
  next to the handle). A soft braided cord lies flat and may be harder to pick up from the table with the YAM's
  fingertips; a stiffer cord of the same size (e.g. twisted nylon) is an option if picking fails in the dry run.
- Whether the post's single M4 screw in a 2 mm board stays tight under repeated pulls; the setup check (a 10 N push)
  and the per-trial check catch a loose post.

## License
The task follows RoboARC's `orbits` (MIT License). Everything in this folder is under this repository's MIT licence;
the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
