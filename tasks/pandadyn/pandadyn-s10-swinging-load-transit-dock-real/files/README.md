# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to build the carrier, the stand, the obstacle and the dock: parts list, print settings, assembly, acceptance checks | made for this task |
| `print/layout_sheet_A2_1to1.pdf` | the A2 layout sheet, printed at 100 %: origin cross with x/y arrows, the stand-base, obstacle and dock footprints 1:1, the carrier and waypoint A/B projections, a 200 mm scale bar | made for this task |
| `images/layout_top_view.png` | the top view shown in the SOP: robot base, stand, carrier at its start, obstacle, dock, waypoints A and B, 50 mm grid | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the Panda Dynamic Scenes S10 environment (Embodied First Exam) |
| `stl/carrier_bar.stl` | the carrier bar, 120 × 30 × 18, with the hinge lugs, the underside slot, the 3.2 mm axle hole, the nut pocket and the engraved centre lines | made for this task |
| `stl/pendulum_rod.stl` | the pendulum rod, 12 × 12, 150 from the axle to the ball's centre, pockets for two 683ZZ bearings, plug for the ball | made for this task |
| `stl/pendulum_ball.stl` | the 44 mm ball, with the socket for the rod's plug | made for this task |
| `stl/ledge_head.stl` | ledge head (print 2): sleeve for the top of a 2020 post and the 8 mm wide ledge, top at 351 above the table | made for this task |
| `stl/stand_base.stl` | stand base: plate with two sleeves for the 2020 posts (x = −83 and 23, y = −215) | made for this task |
| `stl/obstacle.stl` | obstacle, 80 × 120 × 110, hollow shell with 3 mm walls, open bottom | made for this task |
| `stl/dock.stl` | dock: open box, inside 104 × 100, walls 5, floor top 15 and rim 70 above the table | made for this task |
| `tools/s10_record_check.py` | judging tool: checks the robot's own record of the judged attempt (waypoints A and B, braking at B, bar floor, slow dock entry, final position, 25 s deadline) | made for this task |
| `spec_reference.json` | an example `/spec` of a Panda driver for this task: the Panda's joint limits, speed limits about half the maker's (SOP section 2), `tcp_pose` in the state, the two cameras at the SOP's positions with the nominal intrinsics of a RealSense D435 colour stream at 640 × 480. Used only to generate the repository's `instruction.md`; a lab's own `/spec` replaces it | made for this task |

Every STL is in mm and already turned the way it lies on the print bed.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes S10, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the Franka Panda model shipped with
  [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache License 2.0).
