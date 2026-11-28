# Knot untying (real robot)

| | |
|---|---|
| Task ID | `roboarc-knot-untying-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `knot_untying`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A soft rope lies flat on the table, crossing over itself once.
1. Untangle the rope so that, seen from straight above, it neither crosses nor overlaps itself anywhere.
2. Leave it lying flat and still on the table, and let go of it.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. no crossing: following the rope from END A to the other end, it never passes over or under itself;
2. no overlap: apart from neighbouring parts within one bend, no part of the rope covers another, and both edges of
   every part are visible; parts lying side by side and touching pass, one covering the other's edge fails;
3. flat: nothing lies on top of the rope, no loop stands up, nothing hangs over the table's edge;
4. released and at rest: neither gripper holds or presses the rope, and no visible motion for at least 3 s in the 10 s
   recorded after the end.

A condition that cannot be seen in the photo or the recording is not met. Failure: a gripper still holding or pressing
the rope at the end; the rope off the table at the end of the last episode; the rope damaged by the robot; the episode
ending during a reset; a protective stop caused by the AI's motion. A rope that falls in an earlier episode is put back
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

- Robot: two arms with parallel grippers that can pick up an 8 mm rope from the table and meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  rope (soft braided cotton, 8 mm, 989 mm), the table template and a steel ruler of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

## License
The task follows RoboARC's `knot_untying` (MIT License). Everything in this folder is under this repository's MIT
licence; the renders in `files/images/` show the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
