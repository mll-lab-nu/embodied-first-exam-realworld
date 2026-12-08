# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the part, the belt conveyor, the start beam, the carriage on its driven rail, the device controller and the dock: parts list, sizes, assembly, the controller's behaviour, acceptance checks | made for this task |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %: origin cross with x/y arrows, the footprints of the conveyor frame, the beam post and arch legs, the rail and the dock 1:1, the part's start mark and the carriage's start position, a 200 mm scale bar | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: robot base, conveyor with the part at its start, start beam, rail with the carriage at its start and at its end of travel, dock with its circle, the cameras' directions, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the Panda Dynamic Scenes S07 environment (Embodied First Exam), the simulated task on one I2RT YAM arm |
| `tools/s07_record_check.py` | judging tool: from the robot's own record of the judged attempt, the first motion and the 30 s deadline (with their video frames), every grip with the TCP's heights, the two lifts, the hand at rest on the stopped handle, the order, the operator's pauses | made for this task |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S07, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model (MIT, built from
  I2RT's URDF and meshes) in [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache License 2.0).
