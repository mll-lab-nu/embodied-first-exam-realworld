# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the paddle tool, the cue ball, the ball, the deck, the launch ramp, the chute, the latch, the passage walls, the beam and the scene controller, how to mount the paddle on the YAM, and the operator's acceptance checks | made for this task |
| `stl/paddle_tool.stl` | the paddle tool: paddle 12 × 100 × 50 with its post and the grip block with the two fingertip pockets; drawn in the tool frame | made for this task |
| `stl/cue_ball_30mm.stl` | the 30 mm cue ball with the void for its 20 mm steel core (100 % infill, 45 g with the core) | made for this task |
| `stl/ball_36mm.stl` | the 36 mm ball (100 % infill for about 30 g; or a hard ball of the same size and mass) | made for this task |
| `stl/launch_ramp.stl` | the launch ramp (7°, up to 11.5 mm) with its guide ridges and the release servo's housing | made for this task |
| `stl/chute_half.stl` | one half of the chute (print 2), inside 60 wide, walls 12 | made for this task |
| `stl/chute_stand_high.stl`, `stl/chute_stand_mid.stl` | the two stands under the chute, their tops sloping 17.1° | made for this task |
| `stl/latch_gate.stl` | the latch's gate: plate, tail, tip block and hub with the bearing and magnet pockets | made for this task |
| `stl/latch_base.stl` | the latch's post with its flange, the pivot's insert hole and the magnet pocket | made for this task |
| `stl/passage_wall.stl` | a passage wall, 20 × 130 × 60 (print 2) | made for this task |
| `tools/scene_controller.ino` | Arduino program of the scene controller, with this task's constants: the beam trigger and the launch finger (`BUILD.md` §4) | made for this task |
| `tools/s04_record_check.py` | judging tool: the paddle's centre computed from the robot's recorded TCP poses, checked against the table, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: arm base, paddle at the start, deck, launch ramp and cue ball, beam, latch, chute and ball, passage walls, target, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S04, Embodied First Exam) |

Every STL is in mm, one closed solid, drawn the way it lies on the print bed (the latch gate: turn it on its side, the
plate flat on the bed).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S04, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
