# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the tray, its adapter, the pusher and the cube, what the two clamp brackets must do, how to mount the tools on the YAM grippers, and the operator's acceptance checks | made for this task |
| `stl/tray.stl` | the tray: inside 240 × 240, walls 12 high and 5 thick, floor 5; drawn in the tray frame (origin = centre of the floor's top surface) | made for this task |
| `stl/tray_adapter.stl` | the tray's adapter: post, bar and outer plate on the −x wall, drawn where it sits in the tray frame | made for this task |
| `stl/pusher.stl` | the pusher: plate 8 × 50 × 12 with its bridge, post and bar; drawn in the pusher frame (origin = centre of the plate, x = the face normal) | made for this task |
| `stl/cube_44mm.stl` | the 44 mm cube (print with about 40 % infill for 50 g) | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, tray, cube, pusher and TCPs at the start, the presentation and output points, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task, Panda Dynamic Scenes D13, on two YAM arms (Embodied First Exam) |
| `tools/d13_record_check.py` | judging tool: the tray's centre computed from the left arm's recorded TCP poses, checked against the presentation and output points, and the tray's speed during the two tips | made for this task |

Every STL is in mm; each is a set of closed shells that the slicer merges. How to orient it on the print bed is in
`BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D13, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model built from I2RT's
  URDF and meshes (MIT License), rendered with ManiSkill 3 (Apache License 2.0).
