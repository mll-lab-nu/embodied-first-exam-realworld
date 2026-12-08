# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the base, the cage, the hedgehog and the green square | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists; the goal square is a thin dashed line there) | rendered from RoboARC `hedgehog_in_cage` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square's inner edge, the base's corners, the cage's outline | made for this task |
| `stl/hedgehog.stl` | the hedgehog: a 54 mm ball with ten spikes 11 mm thick, 123 × 156 × 135 mm, 120.8 cm³, in mm, in its own frame (spike 1 along +x, spike 6 along −z), watertight | from the RoboARC model (see below) |
| `stl/cage_lower.stl`, `stl/cage_upper.stl` | the cage's two halves, each 168 mm across and 120 mm tall, ring down for printing, in mm, watertight; the lower half has three countersunk 4.5 mm screw holes in its floor, both halves have 3.2 mm pin holes, 8 mm deep, in the post ends | from the RoboARC model (see below), cut at mid-height; holes added for this task |
| `hedgehog_spikes_mm.csv` | every spike: its number, length, direction in the STL's frame, and where its tip is at the start, in the task frame | from the RoboARC simulation (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (in mm), taken from its simulation or rendered from it, and are offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms, as in its simulated version on the same robot; that
  YAM placement is not part of RoboARC's public release, which places the puzzle in front of its own robot, so the
  robot-relative positions differ from RoboARC's. The differences are listed in the benchmark's
  [README](../../README.md), "Changes from upstream".
