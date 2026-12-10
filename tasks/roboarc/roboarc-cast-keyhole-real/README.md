# Cast keyhole (real robot)

| | |
|---|---|
| Task ID | `roboarc-cast-keyhole-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 (one arm is not enough) |
| Mode | real |
| Instance | `cast_keyhole`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
Two flat keyhole-shaped plates, one gold and one silver, lie on the table interlocked: each passes through the other's
slot. There are two goals, and both must hold at the end:
1. **Silver in the green square**: take the silver plate out of the gold one and lay it entirely inside the green
   square taped on the table.
2. **Gold left of the blue line**: the whole gold plate must lie to the left of the blue line taped on the table,
   on the side away from the square. At the start the gold plate lies across the blue line by about 16 mm, so you
   must move it to the left as well.
3. Let go of both plates.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. the silver plate lies entirely inside the green square: it covers no part of the green tape; touching the tape's
   inner edge is allowed;
2. the gold plate lies entirely left of the blue line: it neither touches nor covers the blue tape, overhanging parts
   included;
3. both plates are released (neither gripper holds them) and at rest: no visible sliding, rocking or settling for at
   least 3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photo or the recording is not met. Failure: a plate still held at the end; a
plate off the table (more than 100 mm below the table top) at the end of the last episode; a plate cracked or broken
by the robot; the episode ending during a reset; a protective stop caused by the AI's motion. A plate that falls in an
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

- Robot: two arms with parallel grippers (about 95 mm stroke) that meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  two Zamak 3 plates, the green and blue tapes, the table template, a steel ruler and a scale of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

## License
The task follows RoboARC's `cast_keyhole` (MIT License). Everything in this folder is under this repository's MIT
licence; the renders in `files/images/` show the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT). The puzzle is
named after Hanayama's Cast Keyhole; make the plates only for this task ([files/README.md](files/README.md)).
