# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are drawn and labelled in the same
frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes: the box, the cable and its loop, the cradle, the fibers, the ring | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists) | rendered from the simulated task on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the footprints of the ring base plate, the cradle base plate and the box's feet, the line, the cable's start position (the loop dashed), the white band, both fibers and the ring's middle plane | made for this task |
| `cable_centerline_mm.csv` | the cable's start shape: 29 points from inside the gland to the front face, with the length along the cable, in the task frame | from the RoboARC simulation (see below) |
| `fibers_mm.csv` | both fibers' start shape: 11 points each from root to tip | from the RoboARC simulation (see below) |
| `stl/ring_with_post.stl` | the ring (27 mm opening, 8 mm rim) on its 12 × 16 mm post, one piece; ring centre 240 mm above the table once in its base | made for this task, sizes from the RoboARC model |
| `stl/ring_base.stl` | the ring's base plate, 100 × 130 × 12 mm, with a 10 mm pocket for the post | made for this task, sizes from the RoboARC model |
| `stl/cradle_channel.stl`, `stl/cradle_post.stl`, `stl/cradle_base.stl` | the cradle: U-channel (130 mm long, 32 mm inside, floor 228 mm above the table), post 24 × 26 mm, base plate 150 × 110 × 12 mm | made for this task, sizes from the RoboARC model |
| `stl/cable_front_plug.stl` | the cable's front plug: 24 mm across, a 16 mm spigot, two 2.5 mm fiber holes 16 mm apart | made for this task |

All STL files are in mm, watertight, standing as mounted (z up).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The render and the start shapes come from its simulation, and are
  offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the differences are listed in the benchmark's [README](../../README.md), "Changes from upstream".
