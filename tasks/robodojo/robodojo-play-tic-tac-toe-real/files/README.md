# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the top view shown in the SOP (the same in every initial condition) | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera, at the start | first frame of a run of the RoboDojo `play_tic_tac_toe` scene in the Embodied First Exam simulation |
| `print/layout_sheet_A1_1to1.pdf` | the A1 layout sheet, printed at 100 %, with the origin, the AprilTag and the board, ring and cross marks | made for this task |
| `print/board_top_A3_1to1.pdf` | the board's top, 1:1 (74 mm cells), to glue on a 222 mm square board | made for this task, after the RoboDojo `checkerboard` asset (black, yellow grid); the centre dots are added |
| `print/ic_cards_operator.pdf` | the opponent's rule for each initial condition, and the board as the operator sees it | made for this task; the picks are RoboDojo's own (`np.random.choice` over the empty cells, re-seeded with the layout number) |
| `ic_table.csv` | positions and tolerances of every object, and the opponent's picks, in every initial condition | made for this task |
| `stl/ring_robodojo_chessman_00000_mm.stl` | the ring, 1:1 in mm (50 mm, 30 mm hole, 10 mm thick) | exported from the RoboDojo asset `chessman/00000` |
| `stl/cross_robodojo_chessman_00001_mm.stl` | the cross, 1:1 in mm (50 mm tip to tip, 10 mm thick) | exported from the RoboDojo asset `chessman/00001` |
| `stl/x5_wrist_camera_base_mm.stl` | the ARX X5 wrist-camera mount, in mm | exported from the RoboDojo asset `x5/meshes/camera_base.glb`; reference geometry, not watertight: repair it before printing, or use the arm maker's mount |

The exported models and the simulation image come from the [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) assets
(Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed under the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the models were converted to STL and scaled to mm, without
other changes. Everything else in this folder is under this repository's MIT licence.
