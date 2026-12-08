# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are drawn and labelled in the same
frame. The 3D-print models are in mm, oriented for printing; their axes: X along the key (towards END), angles seen
looking along the key towards END.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the board, the three plates, the key on its rest and the judges' close-up camera | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until real ones exist) | rendered from RoboARC `lock_picking` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the board's outline and corners, the key axis, the plates, frames, END post and key rest | made for this task |
| `stl/key.stl` | the key: shaft 13 × 320 mm, handle 36 × 35 mm, long tab to 36 mm, short tab to 22 mm, 120 mm apart; printed on its side | sizes from RoboARC (see below) |
| `stl/rotor.stl` | a rotor disc, 160 × 10 mm, hole 15 mm, keyway 16° to 45 mm, index lines, a 3 mm rim hole for the stop pin; print two | sizes from RoboARC |
| `stl/ring_1_entry_half.stl`, `stl/ring_1_end_half.stl` | rotor 1's ring frame, 225 × 36 mm in two halves; stop slot for keyway angles −29° … +24°; start tick at +20° | made for this task, sizes from RoboARC |
| `stl/ring_2_entry_half.stl`, `stl/ring_2_end_half.stl` | rotor 2's ring frame; stop slot for −29° … +4°; start tick at −25° | made for this task, sizes from RoboARC |
| `stl/frame_stand.stl` | the stand that holds a ring with the axis 157 mm above the board; print two | made for this task |
| `stl/end_plate.stl` | the END plate, 160 × 160 × 10 mm, hole 15 mm, keyway straight up | sizes from RoboARC |
| `stl/end_post.stl` | the END plate's post, 35 × 80 × 92 mm, with a slot for the plate | made for this task, sizes from RoboARC |
| `stl/key_rest.stl` | the key rest: tray 310 × 70 × 12 mm on two 40 mm posts, two 90° V-blocks | made for this task, sizes from RoboARC |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The printed parts were modelled for this task from the sizes of its
  `lock_picking` puzzle (plates, bores, keyways, tabs, stops, rest), and the render comes from its simulation; they are
  offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. The differences from the simulation are listed in the
  benchmark's [README](../../README.md), "Changes from upstream".
