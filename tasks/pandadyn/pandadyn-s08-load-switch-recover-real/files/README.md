# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the part conveyor, the lane belt with its guides, the switch, the start button and the belt controller: parts list, print settings, assembly, acceptance checks | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: robot base, start TCP, start button, part conveyor and part, lane belt with its guides, marks, switch, divider and end bar, cart at its start, the TCP's safe area and the judges' cameras, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start, rendered from the simulated task on one YAM arm (`overview` camera) | rendered from the Panda Dynamic Scenes S08 environment (Embodied First Exam) |
| `stl/part_cube_36.stl` | the part, a 36 mm cube | made for this task |
| `stl/cart.stl` | the cart: open box, outside 140 × 120, walls 5, floor top 15 above its underside, walls 12 above the floor, underside pocket (120 × 100 × 10) for trim weights, vertical centre grooves on the ±x walls | made for this task |
| `stl/switch_blade.stl` | the switch blade, 140 × 12 × 26, round root with the axle bore and a counterbore for the M6 bolt's head, handle block 32 × 24 × 24 on the tip; drawn in the switch frame (axis = z axis, blade along −y, z = 0 at the blade's bottom) | made for this task |
| `stl/switch_hub.stl` | the switch hub: block over the axis with the axle bore, arm with two M4 holes onto the divider's top, two stop pins, engraved angle lines (0, ±29°, ±34°); same frame | made for this task |
| `stl/switch_pointer.stl` | the pointer: hex socket over the axle's M6 nyloc nut and an arrow along the blade | made for this task |
| `stl/entry_wall_bracket.stl` | entry guide wall bracket (print 4): foot on the side guide's 2020, arm, holder for the 3 mm wall strip | made for this task |
| `tools/s08_record_check.py` | judging tool: from the robot's own record of the judged attempt, the first motion and the 30 s deadline as frames of each recording, the grip on the conveyor, the release over the cart's lane, the grip over the near lane and its 1 s hold | made for this task |

Every STL is in mm, one closed solid.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S08, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model (i2rt URDF and
  meshes, MIT License, copyright I2RT Robotics).
