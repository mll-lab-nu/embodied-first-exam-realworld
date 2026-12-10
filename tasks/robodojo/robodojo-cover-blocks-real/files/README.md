# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `layouts/layout_IC-01.png` … `layout_IC-10.png`, `layout_overview_IC-01_to_IC-10.pdf` | top views of the 10 initial conditions | made for this task |
| `print/layout_sheet_A2_1to1.pdf` | the A2 layout sheet, printed at 100 %, with the origin tag and the block and cup marks | made for this task |
| `print/ic_cards_operator.pdf` | one card per initial condition, for the operator | made for this task |
| `images/layout_top_view.png` | the top view of IC-01 shown in the SOP | made for this task (`layouts/layout_IC-01.png` without its title) |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera (start of IC-01) | rendered from the RoboDojo `cover_blocks` scene in the Embodied First Exam simulation; the arms shown are RoboDojo's ARX X5, not the YAM |
| `ic_table.csv` | positions, colour order and tolerances of every object in every initial condition | made for this task |
| `stl/block_25mm_cube.stl` | 25 mm cube | made for this task |
| `stl/cup_robodojo_00001_mm.stl` | the cup, 1:1 in mm | exported from the RoboDojo cup asset `cup_00001` |
| `tools/arms_back_check.py` | judging tool: are both arms back at their start pose (state 6) | made for this task |

The exported cup model and the simulation image come from the [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) assets
(Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed under the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the model was converted to STL and scaled to mm, without
other changes. Everything else in this folder is under this repository's MIT licence.
