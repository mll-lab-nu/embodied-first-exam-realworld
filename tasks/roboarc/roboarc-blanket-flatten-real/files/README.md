# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes: the blanket, its folded corner, the crease and the grid | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists) | rendered from RoboARC `blanket_flatten` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template (an overview page, then 6 A3 or 12 A4 tiles): the blanket's flat outline with its corner dots C1 … C4, the crease ends A and B, the folded corner and its tip T | made for this task |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The render and the blanket's start shape (its outline, the crease
  and the folded corner) come from its simulation, and are offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics.
- The scene is the RoboARC task placed in front of two YAM arms. Its YAM twins in Embodied First Exam are
  `roboarc-blanket-flatten-01-i01` in the modes `-standard`, `-privileged`, `-realtime` and `-realtime-sim`
  (`../task.toml`, `[metadata.sim_twins]`). The differences are listed in the benchmark's [README](../../README.md),
  "Changes from upstream".
