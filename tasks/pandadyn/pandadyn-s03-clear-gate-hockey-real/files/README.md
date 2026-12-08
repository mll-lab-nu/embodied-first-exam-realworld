# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the air table, the rails, the blocker on its rods, the striker and cradle, the beam and the scene controller, how to mount the paddle on the YAM, and the operator's acceptance checks | made for this task |
| `stl/paddle_tool.stl` | the paddle tool: paddle 12 × 100 × 50 with its bridge, post, bar and the grip block with the two fingertip pockets; drawn in the paddle frame | made for this task |
| `stl/puck.stl` | the puck, 44 × 44 × 24 (about 40 % infill for 35 g) | made for this task |
| `stl/blocker_bar.stl` | the blocker bar (a closed shell 30 × 140 × 62, turned −34.4°) with its stem and flange | made for this task |
| `stl/blocker_carriage.stl` | the carriage for two LM8UU bushings on the 8 mm rods | made for this task |
| `stl/rod_hanger.stl` | holds the two rods under the overhead beam (print 2) | made for this task |
| `stl/cradle_wall.stl` | a side wall of the puck's cradle (print 2) | made for this task |
| `stl/striker.stl` | the pendulum striker with its bearing hub and the pocket for the steel insert | made for this task |
| `tools/scene_controller.ino` | Arduino program of the scene controller, with this task's constants: the beam trigger and the striker's latch (`BUILD.md` §4) | made for this task |
| `tools/s03_record_check.py` | judging tool: the paddle's centre computed from the robot's recorded TCP poses, checked against the floor, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: air table, riser and arm base, paddle at the start, rails, goal and recovery lines, blocker and its rods, puck, cradle and striker, beam, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S03, Embodied First Exam) |

Every STL is in mm, one closed solid, drawn the way it lies on the print bed (the blocker bar: print it upright, the
flange on top, with supports under the flange; the striker: on its side).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S03, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
