# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the riser, the tray and its clamp, the cylinder, the lane with its gate, the start pad, the guide channel, the pocket on its linear stage and the release box: parts list, print settings, assembly, wiring, acceptance checks | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: robot base and riser, lane and gate, cylinder at its start, start pad and LED, tray at its start with its adapter, guide channel, pocket and its travel, the cameras' positions, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start (the `overview` camera) | rendered from the Panda Dynamic Scenes S11 environment on one YAM arm (Embodied First Exam) |
| `stl/cylinder_capsule.stl` | the cylinder: a capsule, 38 across, 76 end to end | made for this task |
| `tools/s11_release_box.ino` | the release box's Arduino sketch: at the pad's press, drops the gate, lights the LED and drives the pocket by the simulation's law; RESET homes it | made for this task |
| `tools/s11_record_check.py` | judging tool: from the robot's own record of the judged attempt, the first motion, the deadline and their frames, the pad press, the operator's pauses, and a hint where the tray may have touched a fixed part | made for this task |

The STL is in mm. The other printed parts are given by their sizes in `BUILD.md` (the gripper clamp is fitted to the
lab's own gripper housing).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S11, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model from I2RT's
  description files (MIT License, I2RT Robotics).
