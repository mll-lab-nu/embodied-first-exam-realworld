# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to print the bar and the slot, build the belt conveyor, set up the linear stage, the start button and the controller, and the operator's calibration and acceptance checks; parts list | made for this task |
| `stl/bar.stl` | the bar, 220 × 34 × 36 (print 1 + 1 spare; lines and ticks drawn by hand, `BUILD.md`); origin = centre of its bottom face | made for this task |
| `stl/slot_box.stl` | the slot: open box, inside 250 × 130, 60 deep, walls and floor 5; origin = centre of its outer bottom face | made for this task |
| `stl/slot_box_half.stl` | one half of the slot box, cut at its middle, for 256 × 256 print beds (print 2, glue) | made for this task |
| `firmware/d10_devices.ino` | Arduino sketch of the controller: RESET homes the stage and parks the slot; START (the robot's press) starts the belt and the slot's motion y = −19 + 200 sin(0.175 t) mm | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases and start TCPs, conveyor, bar, stage and slot with its travel, start button, presentation point, cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task, Panda Dynamic Scenes D10 on two YAM arms (Embodied First Exam) |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %, with the origin cross, the footprints of the conveyor, the stage and the button box, the bar's end marks, the slot's start mark, the presentation circle and the notch for the right arm's base | made for this task |
| `tools/d10_record_check.py` | judging tool: the bar's centre and speed computed from the two arms' recorded TCP poses and gripper openings, with the times the judges read from the video, checked against the task's geometry and deadline | made for this task |

Every STL is in mm, one closed solid; how to orient it on the print bed is in `BUILD.md`.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D10, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM model from
  [i2rt-robotics](https://github.com/i2rt-robotics/i2rt) (MIT licence).
