# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the paddles, the pendulum, its stand and the angle board, how to fix each paddle on its YAM gripper, and the operator's acceptance checks | made for this task |
| `stl/paddle.stl` | paddle (print 2): blade 12 × 140 × 50 with its adapter (bridge, post, the bar between the fingertips) and a riser tab for the bracket; drawn in the tool frame (origin = blade centre, +x = blade normal away from the arm's base, z up; the YAM TCP at (−120, 0, 40)) | made for this task |
| `stl/pendulum_rod.stl` | pendulum rod, 18 × 18, with its hub on the Ø 8 axle; drawn with the origin on the hinge axis, hanging along −z | made for this task |
| `stl/pendulum_ball.stl` | the Ø 52 ball with the socket for the rod; drawn in the rod's frame (ball centre at (0, 0, −220)) | made for this task |
| `stl/bearing_block.stl` | the block that holds the two 608 bearings under the stand's arm; drawn with the origin on the hinge axis | made for this task |
| `print/angle_board_A3_1to1.pdf` | the A3 angle board, printed at 100 %: the 0°, 3.2°, 6°, 6.9° and 10.3° lines and a 10 mm scale, drawn as the judges' side camera W1 sees them through the pendulum's plane | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, paddles at the start, pendulum, stand, angle board | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start, from the `overview` camera | rendered from the Panda Dynamic Scenes D08 environment on two YAM arms (Embodied First Exam) |
| `tools/d08_record_check.py` | judging tool: the paddles' blade centres computed from the two arms' recorded TCP poses; their speeds at the touches the judges name, the deadline and the frames, and flags for blades near the table or the stand | made for this task |

Every STL is in mm, one closed solid; how to orient it on the print bed is in `BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D08, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model (MIT licence,
  copyright I2RT Robotics) in ManiSkill 3 (Apache License 2.0).
