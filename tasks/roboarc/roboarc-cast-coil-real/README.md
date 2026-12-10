# Cast coil (real robot)

| | |
|---|---|
| Task ID | `roboarc-cast-coil-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `cast_coil`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
Two comb-shaped pieces, one gold and one silver, lie apart on the table. Together they make a cube.
1. Fit the two pieces together into the cube: every finger all the way into its slot, the outer faces flush.
2. Leave the cube resting on the table, let go of it and move both grippers clear of it.

## Success criteria
Two judges check the end of the last episode on the judges' top and side cameras, the final photos and the caliper
readings taken after the end:
1. the two pieces form one cube: no gap between them visible from above or from the side, and the caliper reads at most
   52.0 mm across the cube in each of the three directions (along the fingers, across the fingers, top to bottom);
2. the cube rests on the table on one of its faces;
3. both pieces released: no part of the robot touches either piece, and no visible sliding, rocking or settling for at
   least 3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photos or the recordings is not met. Failure: a piece still held or touched by
the robot at the end; a piece off the table (more than 100 mm below the table top) at the end of the last episode; a
piece cracked or broken by the robot; the episode ending during a reset; a protective stop caused by the AI's motion. A
piece that falls in an earlier episode is put back by the reset.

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

- Robot: two arms with parallel grippers (at least 60 mm stroke) that can pick up a 51 mm wide piece of about 90 g and
  meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top and side
  cameras of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  two printed pieces, the table template, a digital caliper and a steel ruler of SOP §3.

## Others
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
  reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).
- Not yet tried on real hardware: how much sanding a printed pair needs to slide together with the gripper's pinch
  (up to about 50 N; the simulation's play is about 0.3 mm per side, which a well-tuned printer holds, but layer seams
  can bind). Real
  PLA pieces are much lighter (88 and 74 g) than the simulation's cast-metal pieces (about 470 and 400 g), so they are
  easier to carry and easier to push away.
- The silver piece stands on its block with its centre of mass only about 1.5 mm inside the block's edge (as in the
  simulation); a light touch on its fingers tips it over onto them. Setting it down is in SOP §1; a tip-over during the
  trial is part of the task.
- The caliper check after the end (SOP §4) stands in for the simulation's 1 mm / 0.02 rad pose check: 52.0 mm in every
  direction allows about 1 mm of offset or 1° of twist between the pieces.

## License
The task follows RoboARC's `cast_coil` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT). The puzzle is
named after Hanayama's Cast Coil; print the pieces only for this task ([files/README.md](files/README.md)).
