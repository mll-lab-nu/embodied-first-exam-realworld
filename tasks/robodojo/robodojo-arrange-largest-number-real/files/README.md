# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the top view of IC-01 shown in the SOP | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera (start of IC-01) | first frame of a run of the RoboDojo `arrange_largest_number` scene in the Embodied First Exam simulation |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %, with the origin, the AprilTag and a 50 mm grid | made for this task |
| `print/ic_cards_operator.pdf` | one page per initial condition: a top view and the position and yaw of every mat and block | made for this task, from the RoboDojo evaluation layouts |
| `ic_table.csv` | positions, yaws (as set, and as in the simulation) and tolerances of every object, and the answer, in every initial condition | made for this task, from the RoboDojo evaluation layouts `arx_x5/0/arrange_largest_number_0` to `_7`, `arx_x5/1/..._0` and `arx_x5/2/..._0` |
| `stl/digit_0_robodojo_number_00000_mm.stl` … `digit_9_robodojo_number_00009_mm.stl` | the ten numerals, 1:1 in mm, face up along +z, top of the numeral along +y | exported from the RoboDojo assets `number/00000` to `number/00009` |
| `stl/mat_80mm_robodojo_cube_cushion_00001_mm.stl` | the mat, 1:1 in mm (80 mm, 5 mm thick) | exported from the RoboDojo asset `cube_cushion/00001` |
| `stl/x5_wrist_camera_base_mm.stl` | the ARX X5 wrist-camera mount, in mm | exported from the RoboDojo asset `x5/meshes/camera_base.glb`; reference geometry, not watertight: repair it before printing, or use the arm maker's mount |
| `tools/arms_back_check.py` | judging tool: are both arms back at their start pose | made for this task |

The exported models, the layouts and the simulation image come from the [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo)
assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed under the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the models were converted to STL and scaled to mm, without
other changes. Everything else in this folder is under this repository's MIT licence.
