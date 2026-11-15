# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the top view of IC-01 shown in the SOP | made for this task (same as `layouts/layout_IC-01.png`) |
| `images/scene_simulation.jpg` | the scene in simulation, seen from the head camera (start of seed 0, IC-01) | first frame of a run of the RoboDojo `stack_bowls` scene in the Embodied First Exam simulation |
| `layouts/layout_IC-01.png` … `layout_IC-10.png` | top views of the 10 initial conditions, to scale (dotted circle: the foot ring) | made for this task |
| `print/layout_sheets_A2_1to1.pdf` | the two A2 layout sheets, printed at 100 %: brown, a faint 50 mm grid, the origin tag (AprilTag 36h11 id 0, 80 mm), a 200 mm scale bar | made for this task |
| `print/ic_cards_operator.pdf` | one A4 card per initial condition: drawing and coordinates | made for this task |
| `ic_table.csv` | position and tolerance of every bowl in every initial condition | IC-01 to IC-03: the RoboDojo layouts `arx_x5/{0,1,2}/stack_bowls_0.json`; IC-04 to IC-10: drawn by the same rule with a fixed random seed |
| `stl/bowl_robodojo_00010_mm.stl` | the bowl, 1:1 in mm: 120 mm across, 50 mm tall, foot ring 55 mm, wall about 4 mm; watertight, about 75 cm³; nested, each bowl sits 9.5 mm higher | the cross-section of the RoboDojo bowl asset `bowl/00010` (the bowl of seed 0), revolved |
| `stl/x5_wrist_camera_base_mm.stl` | the ARX X5 wrist-camera mount, in mm | exported from the RoboDojo asset `x5/meshes/camera_base.glb`; reference geometry, not watertight: repair it before printing, or use the arm maker's mount |
| `tools/arms_back_check.py` | judging tool: are both arms back at their start pose | made for this task |

The layouts, the two models and the simulation image come from the [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo)
assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`), licensed under the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0); the bowl was reduced to its cross-section and revolved
(the original mesh has 283 000 faces), the camera mount converted to STL and scaled to mm. Everything else in this folder
is under this repository's MIT licence.
