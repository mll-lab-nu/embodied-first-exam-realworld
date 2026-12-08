# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are drawn and labelled in the same
frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes and both pieces | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists) | rendered from RoboARC `cast_coil` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: both piece outlines with a locating dot at every corner and an arrow for the fingers' direction, the front edge and the midline | made for this task |
| `stl/coil_gold.stl` | the gold piece, 51.0 × 51.0 × 35.55 mm, three fingers, in mm, standing on its block for printing, watertight (70.6 cm³) | from the RoboARC model (see below) |
| `stl/coil_silver.stl` | the silver piece, 51.0 × 51.0 × 35.55 mm, two fingers, the same way (60.0 cm³) | from the RoboARC model (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (the five boxes of each piece's collision model, joined, in mm) or rendered from them, and are offered under the same
  MIT License.
- The puzzle is named after Hanayama's Cast Coil. The very easy pieces here are two plain interleaving combs, not the
  commercial design's helical shape; print them only for this task.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the public simulated tasks use other robots. The differences are listed in the benchmark's
  [README](../../README.md), "Changes from upstream".
