# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the top view of IC-01 shown in the SOP | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera (start of IC-01) | the first frame of a simulated run of the RoboDojo `push_T` scene in the Embodied First Exam simulation |
| `layouts/layouts_IC-01_to_IC-10.pdf` | top views of the 10 initial conditions, one per page | made for this task |
| `print/sheets_A4.pdf` | for each IC, two A4 pages: the target sheet (the grey T, four ArUco markers, centre ticks, a scale bar) and the start stencil for the T block; print at 100 % | made for this task |
| `ic_table.csv` | the T's start and the target of every initial condition, with tolerances and the sheet's marker ids | made for this task, from RoboDojo's evaluation layouts `push_T_0` … `push_T_9` |
| `stl/t_block.stl` | the T block, 1:1 in mm (crossbar 60 × 20, stem 60 × 20, 15 thick) | made for this task from the dimensions of the RoboDojo asset `t/00000` |
| `stl/x5_wrist_camera_base_mm.stl` | the ARX X5 wrist-camera mount, in mm | exported from the RoboDojo asset `x5/meshes/camera_base.glb`; reference geometry, not watertight: repair it before printing, or use the arm maker's mount |
| `tools/t_pose_check.py` | judging tool: the T's centre and heading relative to the target, from the top camera; also whether the target sheet moved | made for this task; tested on synthetic images |
| `tools/arms_back_check.py` | judging tool: are both arms back at their start pose | made for this task |

The target T's shape (crossbar 68 × 20 mm, stem 20 mm wide, 84 mm overall) is that of the RoboDojo asset `t_cushion/00000`.
The layouts, the asset dimensions, the wrist-camera mount and the simulation image come from the
[RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed
under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the mount was converted to STL and scaled to
mm, without other changes. Everything else in this folder is under this repository's MIT licence.

`t_pose_check.py` needs Python 3 with `numpy` and `opencv-python` (4.7 or newer).
