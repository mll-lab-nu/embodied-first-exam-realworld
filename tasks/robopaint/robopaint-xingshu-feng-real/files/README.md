# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the scene seen from above, in the task frame, with the reference solution's brush-tip range | made for this task |
| `images/scene_simulation.png` | the same scene in simulation, seen from `scene_cam` (across the board, towards the robot), during the reference solution's third stroke | rendered with the RoboPaint simulation of Embodied First Exam on the I2RT YAM (`rcb_brush.py`, see `judges/README.md`) |
| `images/reference_vs_target.png` | the target picture, the simulation's reference solution, and their overlay | rendered in the RoboPaint simulation |
| `print/corner_marks_A3.pdf` | the main sheet: 227.18 mm square with the four corner marks the scorer needs, on A3, printed at 100 % | made for this task |
| `print/origin_sheet_A3.pdf` | calibration only: the main sheet's place with an AprilTag (tag36h11, id 0) whose centre is the origin | made for this task (the same tag as the cover-blocks layout sheet) |
| `print/brush_adapter_sketch.pdf` | dimensioned drawing of the brush adapter | made for this task |
| `stl/brush_adapter_yam_bore8.2mm.stl` | the brush adapter for the YAM's linear 4310 gripper, 8.2 mm bore (for an 8 mm handle), in mm | made for this task |
| `tools/make_adapter.py` | `python3 make_adapter.py OUT_DIR BORE_MM`: the adapter for another handle diameter (STL + sketch) | made for this task |
| `judges/` | **judges only, never in the AI container**: the scan scorer, the stroke and path-rule tool, the graders' instance with the outlines of the target's parts, the reference solution ([judges/README.md](judges/README.md)) | the picture-scoring code is from Embodied First Exam (MIT); the rest made for this task |
| `NOTICE-exemplar.md` | the source and licence (public domain) of the exemplar | see below |

The target picture (`../environment/target.png`, the same file as `judges/target.png`) is the character 風 from
the Shenlong copy of the Preface to the Orchid Pavilion Poems (神龍本《蘭亭序》), a public-domain work on Wikimedia Commons, thresholded and divided into regions by the RoboPaint benchmark: see
`NOTICE-exemplar.md` (the AI container gets the short notice `../environment/NOTICE-exemplar.md` next to the picture).
Everything else in this folder is under this repository's MIT licence.
