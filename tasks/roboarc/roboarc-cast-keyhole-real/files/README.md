# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes and both plates | made for this task |
| `images/scene_simulation.jpg`, `images/scene_oblique.jpg` | the start state in simulation, from `cam_top` and from the robot's front right (the reference photos until real ones exist; no blue tape in the simulation) | rendered from the simulated YAM twin at its start, once the plates have settled (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square, the blue separator, both plate outlines with their locating dots | made for this task |
| `stl/keyhole_gold.stl` | the gold plate, 207.0 × 78.0 × 9.0 mm, in mm, lying flat, watertight; cut or cast in Zamak 3 (SOP §3) | from the RoboARC model, as the simulated YAM twin uses it (see below) |
| `stl/keyhole_silver.stl` | the silver plate, 207.0 × 78.0 × 9.0 mm; cut or cast in Zamak 3 (SOP §3) | from the RoboARC model (see below) |

The plates for the trials are Zamak 3 (zinc alloy, 6.6 g/cm³, the simulation's density): gold 640 ± 30 g, silver
426 ± 20 g. A plastic print of the STLs is only for checking the fit and is never used in a recorded trial.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (in mm) or rendered from them, and are offered under the same MIT License.
- The puzzle is named after Hanayama's Cast Keyhole (two interlocked keyhole-shaped pieces, gold and silver; design by
  Vesa Timonen). Whether these plates copy that commercial design closely has not been checked; until it is, make
  them only for this task.
- The renders show two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics.
- `stl/keyhole_gold.stl` is the simulated YAM twin's gold piece: the union of its 32 collision prisms (all 9 mm
  thick), extruded as one watertight body; its outline matches the earlier export of the RoboARC model to 0.001 mm.
- The scene is the simulated YAM twin's (named in `task.toml`): the positions, the layout drawing and the templates
  are its start, with the plates as they rest once settled. The remaining differences are listed in the benchmark's
  [README](../../README.md), "Changes from upstream".
