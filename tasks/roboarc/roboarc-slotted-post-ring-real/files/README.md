# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes, the post, the ring, the cord, the beads and the discs | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists; no blue tape in the simulation) | rendered from RoboARC `slotted_post_ring` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square, the blue separator, the base board's corners, the post, the ring, the cord's centre line with a dot every 50 mm from the far disc's tie, the beads and the discs | made for this task |
| `stl/ring_half.stl` | one half of the ring (cut at its mid-plane), 148.0 × 148.0 × 10.0 mm, in mm, flat face down, watertight; print two | from the RoboARC model (see below) |
| `cord_centerline_mm.csv` | the cord's start shape: 89 points from the tie of the disc farther from the arms to the tie of the other disc, with the length along the cord, in the task frame | from the RoboARC simulation (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its model and
  its simulation (in mm) or rendered from them, and are offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics.
- The scene is the RoboARC task placed in front of two YAM arms, as in the simulated task on two YAM arms; the
  differences are listed in the benchmark's [README](../../README.md), "Changes from upstream".
