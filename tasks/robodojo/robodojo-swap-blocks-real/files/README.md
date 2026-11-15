# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the top view of IC-01 shown in the SOP | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera (start of IC-01) | the first frame of a simulated run of the RoboDojo `swap_blocks` scene in the Embodied First Exam simulation |
| `layouts/layouts_IC-01_to_IC-10.pdf` | top views of the 10 initial conditions, one per page | made for this task |
| `print/layout_sheet_A3.pdf` | the A3 layout sheet, printed at 100 %: circles for the three mats and the button, four ArUco markers, centre ticks, a scale bar | made for this task |
| `ic_table.csv` | positions, turns and tolerances of every object in every initial condition | made for this task, from RoboDojo's evaluation layouts `swap_blocks_0` … `swap_blocks_9` |
| `stl/block_35mm_cube.stl` | the block, a 35 mm cube | made for this task (the size of the RoboDojo asset `cube/00003`) |
| `stl/mat_80mm_disc.stl` | the mat, an 80 mm disc, 5 mm thick | made for this task (the size of the RoboDojo asset `cube_cushion/00001`) |
| `stl/x5_wrist_camera_base_mm.stl` | the ARX X5 wrist-camera mount, in mm | exported from the RoboDojo asset `x5/meshes/camera_base.glb`; reference geometry, not watertight: repair it before printing, or use the arm maker's mount |
| `tools/press_button/press_button.ino` | the button logger's firmware (Arduino) | made for this task |
| `tools/press_logger.py` | writes the button's presses into the trial folder, `press_log.csv` | made for this task |
| `tools/swap_check.py` | judging tool: which mats hold a block over time (top camera), the moves, the presses and their order, the end state | made for this task; tested on synthetic recordings |
| `tools/arms_back_check.py` | judging tool: are both arms back at their start pose | made for this task |

The layouts, the object sizes, the wrist-camera mount and the simulation image come from the
[RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed
under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the mount was converted to STL and scaled to
mm, without other changes. Everything else in this folder is under this repository's MIT licence.

`swap_check.py` needs Python 3 with `numpy` and `opencv-python` (4.7 or newer); `press_logger.py` needs `pyserial`.
