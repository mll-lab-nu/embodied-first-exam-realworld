# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the launcher, the tools, the sliding box and its stage, how to mount each tool on its gripper, and the operator's acceptance checks | made for this task |
| `stl/lever.stl` | the lever: beam, basket (inside 54 × 54) and strike arm, with the bores for the 4 mm shaft and the pad's M6 screw; drawn in the lever frame (origin on the hinge axis, the lever level) | made for this task |
| `stl/strike_pad.stl` | the strike pad, 36 × 50 × 12, with its screw hole, counterbore and spring pocket | made for this task |
| `stl/launcher_stand.stl` | the launcher's stand: foot plate, pedestal (swing stop), bearing cheeks for two 624ZZ bearings, rest stop; drawn in the world frame where it stands | made for this task |
| `stl/mallet_tool.stl` | the mallet (50 × 50 × 30) with its adapter and mounting tab; drawn in the tool frame (origin = the mallet's centre) | made for this task |
| `stl/cup_tool.stl` | the cup (inside 140 × 140, walls 55) with its adapter and mounting tab; drawn in the tool frame (origin = the centre of its inside floor) | made for this task |
| `stl/sliding_box.stl` | the sliding box (inside 150 × 150, walls 60) with the carriage spacer and the belt clamp; drawn in the box frame (origin = the centre of its inside floor) | made for this task |
| `stl/ball_36mm.stl` | the 36 mm ball (100 % infill, about 30 g; or a bought ball of the same size, 35 ± 7 g) | made for this task |
| `firmware/d09_box_stage.ino` | the box stage's controller (Arduino): homing, then the sine y = −30 + 200 · sin(0.2 t) mm without a break, start/stop button, lamp | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, the launcher, the tools and the ball at the start, the sliding box and its travel, the clear zone, the cameras' directions | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the Panda Dynamic Scenes D09 environment on two YAM arms (Embodied First Exam) |
| `tools/d09_record_check.py` | judging tool: the cup's and the mallet's paths computed from the two arms' recorded TCP poses; when the cup leaves the clear zone after each load, the deadline, the pauses | made for this task |

Every STL is in mm, one closed solid; how to orient it on the print bed is in `BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D09, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model (URDF and
  meshes by I2RT Robotics, MIT License), rendered with [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache
  License 2.0).
