# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print and assemble the forks, tray, ball, basin and riser, how to mount each fork in its Franka Hand, and the operator's acceptance checks | made for this task |
| `stl/support_fork.stl` | support fork (print 2): open cradle, inside 70 × 70, with its arm and the grip block for the Franka Hand; drawn in the fork frame (origin = centre of the cradle floor's top surface, +x toward the open side, z up) | made for this task |
| `stl/tray_body.stl` | tray body: inside 200 × 240, walls 5, rim 9, floor 5, two stubs for the tabs, engraved 90 mm circle and centre cross on the floor; drawn in the tray frame (origin = centre of the floor's top surface) | made for this task |
| `stl/tray_tab.stl` | tray tab (print 2), screwed under a stub of the body with 2 × M3 × 8 countersunk screws and nuts; drawn where it sits on the +x side, in the tray frame | made for this task |
| `stl/ball_36mm.stl` | the 36 mm ball (100 % infill, about 30 g; or a bought ball of the same size, 35 ± 7 g) | made for this task |
| `stl/basin.stl` | the basin, inside 210 × 200 × 80 deep | made for this task |
| `stl/basin_riser.stl` | the riser that puts the basin's inner floor 80 mm above the table, with corner guides for the basin | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, forks, tray and ball at the start, basin, waypoints A and B, exit | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the Panda Dynamic Scenes D04 environment (Embodied First Exam) |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %, with the origin cross, the basin riser outline, the projections of the forks, tray, waypoints and exit, and the directions to the two arm bases | made for this task |
| `tools/d04_record_check.py` | judging tool: the tray point's path computed from the two arms' recorded TCP poses, checked against the task's geometry | made for this task |
| `spec_reference.json` | an example `/spec` of a two-Panda driver for this task: the Panda's joint limits, speed limits about half the maker's (SOP section 2), both hands' `tcp_pose` in the state, the two cameras at the SOP's positions with the nominal intrinsics of a RealSense D435 colour stream at 640 × 480. Used only to generate the repository's `instruction.md`; a lab's own `/spec` replaces it | made for this task |

Every STL is in mm, one closed solid; how to orient it on the print bed is in `BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D04, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the Franka Panda model shipped with
  [ManiSkill 3](https://github.com/haosulab/ManiSkill) (Apache License 2.0).
