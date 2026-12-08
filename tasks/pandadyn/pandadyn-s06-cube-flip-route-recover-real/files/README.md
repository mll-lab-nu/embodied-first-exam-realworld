# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the pusher tool, the cube, the launch surface, the chute with its lining and the pocket, how to mount the pusher on the YAM, and the operator's acceptance checks (including the slide check that sets the chute's friction) | made for this task |
| `stl/pusher_tool.stl` | the pusher tool: blade 8 × 50 × 12, side adapter of 12 mm square bars and post, and the grip block with the two fingertip pockets; drawn in the blade frame | made for this task |
| `stl/cube_44mm.stl` | the 44 mm cube with the recess for the black dot on its −x face (about 35 % infill for 50 g; or a hard cube of the same size and mass) | made for this task |
| `stl/chute.stl` | the chute, inside 100 wide, walls 22 above its lined floor, 27.25° slope, on its ribs; drawn where it stands in the world frame | made for this task |
| `stl/pocket.stl` | the pocket, inside 120 × 120, floor top z = 10, open towards the chute | made for this task |
| `tools/s06_record_check.py` | judging tool: the blade's centre computed from the robot's recorded TCP poses, checked against the floor, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: arm base, pusher at the start, launch surface, cube, chute with its ticks, pocket and its 40 mm target circle, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S06, Embodied First Exam) |

Every STL is in mm, one closed solid. The cube and the pocket are drawn the way they lie on the print bed; print the
pusher on its blade's large face and the chute on its ribs' bottom edges as drawn (`BUILD.md` §2).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S06, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
