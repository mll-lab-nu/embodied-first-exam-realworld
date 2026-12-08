# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the paddle, the puck, the lanes, the kicker, the bridge, the gate, the backstop and the scene controller: parts list, print settings, assembly, the driver's start signal, acceptance checks | made for this task |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %: origin cross with x/y arrows, the footprints of the YAM base, the two lanes, the bridge's motor mount with its start marks and swept circle, the kicker stand, the gate servo holder, the backstop and the lamp, a 200 mm scale bar | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: YAM base, paddle, lanes, puck, kicker, bridge, gate with its angle lines, doorway and goal lines, backstop, lamp, the AI's cameras' directions, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start, from the `overview` camera | rendered from the simulated Panda Dynamic Scenes S12 task on one YAM arm (Embodied First Exam) |
| `firmware/s12_scene_controller/s12_scene_controller.ino` | the scene controller's program (Arduino Uno or Nano): arms the scene, starts the kicker, the bridge and the gate on the robot's first control step, lights the start lamp; the gate follows the simulation's opening cycle | made for this task |
| `tools/s12_record_check.py` | judging tool: from the robot's own record of the judged attempt, the start, the deadline and the judged part as times and video frames, pauses, and two hints (the paddle's clearance above the surfaces, the gate's commanded angle at the crossings) | made for this task |

The printed parts have no model files: `BUILD.md` gives their sizes, which are all simple blocks, plates and bars.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions, sizes, speeds and the
  gate's cycle follow the simulation task, Panda Dynamic Scenes S12, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model (I2RT Robotics, MIT
  License).
