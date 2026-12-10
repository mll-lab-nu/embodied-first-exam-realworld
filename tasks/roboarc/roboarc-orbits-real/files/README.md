# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the board, the post and ball, the cord, the handle and the green square | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists) | rendered from RoboARC `orbits` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the board's outline and corners, the post's centre, the handle's outline, the cord as a band of its true width with a dot every 50 mm from END A, the green square's centre line | made for this task |
| `cord_centerline_mm.csv` | the cord's start shape seen from above: 100 points from END A round the post to END B with the arc length, in the task frame | from the RoboARC simulation (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The render and the cord's start shape come from its simulation,
  and are offered under the same MIT License. The cord's shape is the simulated one projected onto the table and cut at
  the handle's end face, where the real cord leaves the handle.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. Its YAM twins in Embodied First Exam are
  `roboarc-orbits-01-i01` in the modes `-standard`, `-privileged`, `-realtime` and `-realtime-sim` (`../task.toml`,
  `[metadata.sim_twins]`). The differences are listed in the benchmark's [README](../../README.md), "Changes from
  upstream".
