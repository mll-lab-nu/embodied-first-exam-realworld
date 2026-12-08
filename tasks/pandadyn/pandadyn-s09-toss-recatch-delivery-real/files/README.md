# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the riser, the toss cup and its clamp on the gripper, the ball, the box and its stage: parts list, print settings, assembly, acceptance checks | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: table, riser and arm base, cup with its bar and the ball at the start, the launch point, the box, its rail, travel and speed marks, the directions of the AI's cameras, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start, from the `overview` camera | rendered from the Panda Dynamic Scenes S09 environment (Embodied First Exam) on one I2RT YAM arm |
| `stl/toss_cup.stl` | the toss cup: tray 130 × 130 outside, inside 120 × 120, floor 3 (plus the 2 mm lining), walls 5 thick and 15 above the lining, open +x side, a post and a 33 mm deep socket for the 15 × 15 tube on the +y wall | made for this task |
| `stl/ball_24mm.stl` | the 24 mm ball | made for this task |
| `stl/box.stl` | the box: open, 160 × 160 × 65 outside, inside 150 × 150, floor 3 (plus the 2 mm lining) | made for this task |
| `tools/s09_box_stage.ino` | Arduino sketch of the box stage: homing, START / STOP, the sine y = −250 + 200 sin(2π t / 31.4 s) | made for this task |
| `tools/s09_record_check.py` | judging tool: computes the cup's path from the robot's own record of the judged attempt and checks the launch point, the cup's tilt at the toss, the sideways move between toss and catch, the order, the 30 s deadline and the pauses | made for this task |

Every STL is in mm and already turned the way it lies on the print bed.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S09, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model from I2RT Robotics
  (MIT License).
