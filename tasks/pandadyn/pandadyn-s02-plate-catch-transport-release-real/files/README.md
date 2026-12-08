# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the plate tool, the ball, the basin and its rail, the dropper, the beam and the scene controller, how to mount the plate on the YAM, and the operator's acceptance checks | made for this task |
| `stl/plate_tool.stl` | the plate tool: 220 × 220 × 8 plate with no rim, its adapter web and the grip block with the two fingertip pockets; drawn in the tool frame (origin = centre of the plate's top surface) | made for this task |
| `stl/ball_36mm.stl` | the 36 mm ball (about 80 % infill for 25 g; or a bought ball of the same size and mass) | made for this task |
| `stl/basin.stl` | the basin, inside 150 × 150, walls 62 above its floor | made for this task |
| `stl/sled.stl` | the sled that carries the basin on an MGN12H carriage, with the belt slot | made for this task |
| `stl/dropper_tube.stl` | the dropper tube, inside Ø 40, with the arm mount and the latch servo's pocket | made for this task |
| `tools/scene_controller.ino` | Arduino program of the scene controller: the beam trigger, the dropper's latch and the basin's sine motion (constants in `BUILD.md` §4) | made for this task |
| `tools/s02_record_check.py` | judging tool: the plate's centre computed from the robot's recorded TCP poses, checked against waypoints A and B, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: riser and arm base, plate at the start, dropper, beam, basin and its path, waypoints A and B, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S02, Embodied First Exam) |

Every STL is in mm, one closed solid, drawn the way it lies on the print bed.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S02, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
