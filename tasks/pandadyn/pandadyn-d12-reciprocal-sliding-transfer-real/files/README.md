# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the scoops, the cube and the output platform, the low-friction film, what the two clamp brackets must do, how to mount the scoops on the YAM grippers, and the operator's acceptance checks | made for this task |
| `stl/scoop.stl` | a scoop (print 2): floor 170 × 170, walls 25 high on three sides, open on +x, with its adapter post and bar; drawn in the scoop frame (origin = centre of the floor's top surface) | made for this task |
| `stl/cube_36mm.stl` | the 36 mm cube (covered with PTFE film after printing; about 45 % infill for 35 g) | made for this task |
| `stl/platform.stl` | the output platform, 200 × 150 × 65 (or build it from MDF or plywood) | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, scoops, TCPs and cube at the start, the output platform and its goal circle, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task, Panda Dynamic Scenes D12, on two YAM arms (Embodied First Exam) |
| `tools/d12_record_check.py` | judging tool: the scoops' centres, velocities and tilts computed from the two arms' recorded TCP poses, checked at the hand-overs the judges time on the video | made for this task |

Every STL is in mm; each is a set of closed shells that the slicer merges. How to orient it on the print bed is in
`BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D12, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model built from I2RT's
  URDF and meshes (MIT License), rendered with ManiSkill 3 (Apache License 2.0).
