# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the tray tool, the cube, the lane with its latch, the platform and its rail, the beam and the scene controller, how to mount the tray on the YAM, and the operator's acceptance checks | made for this task |
| `stl/tray_tool.stl` | the tray tool: floor 190 × 190, inside 180 × 180, walls 30 on three sides, open on −x, with its post, bars and the grip block with the two fingertip pockets; drawn in the tray frame | made for this task |
| `stl/block_36mm.stl` | the 36 mm cube with a dot recess on each face (about 60 % infill for 35 g with its PTFE tape) | made for this task |
| `stl/sled.stl` | the sled that carries the platform on an MGN12H carriage, 37 tall, with the belt slot | made for this task |
| `stl/latch_bracket.stl` | the bracket for the latch's MG90S servo on the lane's +y margin | made for this task |
| `stl/latch_flap.stl` | the latch flap on the servo horn, which holds the cube at the top of the lane | made for this task |
| `tools/scene_controller.ino` | Arduino program of the scene controller, with this task's constants: the beam trigger, the lane's latch and the platform's sine motion (`BUILD.md` §4) | made for this task |
| `tools/s05_record_check.py` | judging tool: the tray frame's origin computed from the robot's recorded TCP poses, checked against the waypoints, the floor, the tray's tilt and push during state 2, the match with the platform, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: arm base, tray at the start, lane with the cube and the latch, waypoints, platform with its rail and path, match point path, beam, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S05, Embodied First Exam) |

Every STL is in mm, one closed solid, drawn the way it lies on the print bed (the latch flap: lay it on its large face).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S05, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
