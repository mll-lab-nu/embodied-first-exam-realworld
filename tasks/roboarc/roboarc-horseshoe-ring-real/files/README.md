# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are drawn and labelled in the same
frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes and every piece | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists; dashed goal line, no blue tape) | rendered from RoboARC `horseshoe_ring` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square and the blue separator (centre lines), every piece seen from above, a locating dot at each horseshoe's round end and eye centres, four dots on the ring's outer edge | made for this task |
| `stl/horseshoe.stl` | one horseshoe (both are the same), 164.3 × 137.8 × 24.8 mm, in mm, lying flat, watertight (46.8 cm³) | from the RoboARC model (see below) |
| `stl/chain_link.stl` | the shape of a chain link, 74.8 × 22.8 × 2.8 mm (0.95 cm³); a reference for bending, not for printing | from the RoboARC model (see below) |
| `stl/ring.stl` | the shape of the ring, 155.2 mm outside, 5.6 mm wire (11.4 cm³); a reference, not for printing | from the RoboARC model (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (the convex pieces and capsules of each part's collision model, joined, in mm) or rendered from them, and are offered
  under the same MIT License.
- The puzzle is modelled after Hanayama's Cast Horseshoe (two horseshoes joined by chain links, with a ring), here at
  twice its size. Whether these parts copy that commercial design closely has not been checked; until it is, print them
  only for this task.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the public simulated tasks use other robots. The differences are listed in the benchmark's
  [README](../../README.md), "Changes from upstream".
