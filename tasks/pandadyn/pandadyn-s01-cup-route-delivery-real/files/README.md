# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the cup tool, the ball, the channels, the rebound plates, the cart and its rail, the dropper, the beam and the scene controller, how to mount the cup on the YAM, and the operator's acceptance checks | made for this task |
| `stl/cup_tool.stl` | the cup tool: square cup, inside 140 × 140, walls 28, with its post, bar and the grip block with the two fingertip pockets; drawn in the cup frame | made for this task |
| `stl/ball_36mm.stl` | the 36 mm ball (about 55 % infill for 20 g; or a hard ball of the same size and mass) | made for this task |
| `stl/channel_half_low.stl`, `stl/channel_half_high.stl` | the two halves of a channel (print 2 of each), inside 100 wide, walls 45; the high half with its end wall | made for this task |
| `stl/channel_saddle.stl` | saddle on a 2020 post under a channel's floor (print 4) | made for this task |
| `stl/rebound_head.stl` | head on a 2020 post with the 20° face for a rebound plate (print 2) | made for this task |
| `stl/cart.stl` | the cart, inside 150 × 150, walls 62 above its floor | made for this task |
| `stl/sled.stl` | the sled that carries the cart on an MGN12H carriage, 57 tall, with the belt slot | made for this task |
| `stl/dropper_tube.stl` | the dropper tube, inside Ø 40, with the arm mount and the latch servo's pocket | made for this task |
| `tools/scene_controller.ino` | Arduino program of the scene controller, with this task's constants: the beam trigger, the dropper's latch and the cart's sine motion (`BUILD.md` §4) | made for this task |
| `tools/s01_record_check.py` | judging tool: the cup frame's origin computed from the robot's recorded TCP poses, checked against the floor, the grip and the 30 s deadline | made for this task |
| `images/layout_top_view.png` | the layout seen from above, to scale: pedestal and arm base, cup at the start, channels, rebound plates, dropper, beam, cart and its path, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task on one YAM arm (Panda Dynamic Scenes S01, Embodied First Exam) |

Every STL is in mm, one closed solid, drawn the way it lies on the print bed (the rebound head: turn it over, its
tilted face on the bed).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S01, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model built from I2RT's
  URDF and meshes (MIT licence).
