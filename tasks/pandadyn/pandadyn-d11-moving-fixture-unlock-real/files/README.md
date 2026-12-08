# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the fixture with its spring latch, the stand, the chute, the basin, the peg and the ball, what the peg's clamp bracket must do, how to mount the peg, and the operator's acceptance checks | made for this task |
| `stl/fixture_body.stl` | the fixture's body: channel, walls with the latch's grooves and guides, stem and handle, socket; drawn in the fixture frame (origin = centre of the channel floor's top surface, x towards the outlet) | made for this task |
| `stl/fixture_latch.stl` | the latch: gate, bar, stem and button, in one part, drawn where it sits (closed) in the fixture frame | made for this task |
| `stl/fixture_stand.stl` | the stand: post with a top sloping 1° towards +x, on a foot | made for this task |
| `stl/chute.stl`, `stl/chute_legs.stl` | the chute (inside 66 wide, 161 long) and its two legs, in the chute frame (origin = top of the floor at the upper end) | made for this task |
| `stl/basin.stl` | the basin, inside 130 × 120, walls 28 high | made for this task |
| `stl/peg.stl` | the peg: 16 × 16 × 70 rod with its bridge, post and bar; drawn in the peg frame (origin = centre of the peg's top) | made for this task |
| `stl/ball_32mm.stl` | the 32 mm ball (100 % infill, about 21 g) | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases and riser, fixture on its stand with the ball, socket, peg, chute, basin, TCPs at the start, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task, Panda Dynamic Scenes D11, on two YAM arms (Embodied First Exam) |
| `tools/d11_record_check.py` | judging tool: the peg's tip and, while the left gripper holds it, the fixture's pose computed from the recorded TCP poses, checked against the socket, the latch depth, the withdrawal and the chute | made for this task |

Every STL is in mm; each is a set of closed shells that the slicer merges. How to orient it on the print bed is in
`BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D11, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model built from I2RT's
  URDF and meshes (MIT License), rendered with ManiSkill 3 (Apache License 2.0).
