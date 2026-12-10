# Blanket flatten (real robot)

| | |
|---|---|
| Task ID | `roboarc-blanket-flatten-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `blanket_flatten`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A soft blanket lies on the table with one corner folded back over itself.
1. Unfold the blanket and spread it flat on the table, with no part folded over another and without stretching it.
2. Let go of it and move both arms clear of it.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera, the final photo and the
height-gauge video):
1. unfolded: at least 95 % of the blanket's area is visible from above; the parts folded over or under, or hidden in
   wrinkles, add up to at most 4 of its 80 grid squares (60 × 60 mm each);
2. flat: the whole blanket lies on the table top, nothing hangs over the edge, and no part stands more than 30 mm
   above the table top (a bar 30 mm above the table passes over the whole blanket without touching it);
3. not stretched or damaged: no side of a grid square measures more than 69 mm, and no tear;
4. released and at rest: neither gripper holds the blanket and no part of the robot touches it; no visible motion for
   at least 3 s in the 10 s recorded after the end.

Where on the table the blanket ends does not matter. A condition that cannot be seen in the photo, the recordings or
the gauge video is not met. Failure: a gripper still holding the blanket, or the robot touching it, at the end; part of
the blanket more than 100 mm below the table top at the end of the last episode; the blanket torn by the robot; the
episode ending during a reset; a protective stop caused by the AI's motion. A blanket that falls in an earlier episode
is put back by the reset.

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

- Robot: two arms with parallel grippers that can pinch the edge of a 3 mm fleece lying on the table and meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps), a camera for the final photo and one (a phone) for the height-gauge video.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  fleece blanket (600 × 480 mm, about 86 g, a 60 mm grid drawn on both faces), the table template, a steel ruler and
  the 30 mm height gauge of SOP §3.

## Others
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
  reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).
- Uncertain: the fleece's stiffness, friction and thickness differ from the simulated cloth (whose mass per area is not
  given in physical units); a stiffer or thicker blanket makes the corner easier to pinch, a thinner one harder. Fleece
  stretches more than woven cloth; whether the grippers' pinch (up to about 50 N, the default limit of I2RT's SDK) can
  stretch it by 15 % is untested, so condition 3 may fail by stretching as well as by damage.
- Uncertain: how repeatably a person lays the fold; the crease marks and the tip dot keep it within a few millimetres,
  but a fold pressed in harder stays folded more readily. The scene SOP says to stroke it flat once and not to press the
  crease in.
- Uncertain: pinching a fleece edge that lies flat on fleece or on the table with parallel jaws: the fingertips may
  pick up both layers. The simulation's reference unfolds the corner by pinching its tip from above; not tried on the
  real robot.
- The 95 % coverage is judged by counting grid squares on the final photo; partly hidden squares are added up by eye,
  so the judges' counts may differ by about one square near the limit; the third person settles it.

## License
The task follows RoboARC's `blanket_flatten` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
