# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the scene seen from above, in the task frame, with the reference solution's brush-tip range | made for this task |
| `images/reference_vs_target.png` | the target picture, the simulation's reference solution, and their overlay | rendered in the RoboPaint simulation (Embodied First Exam) |
| `print/corner_marks_A3.pdf` | the main sheet: 227.18 mm square with the four corner marks the scorer needs, on A3, printed at 100 % | made for this task |
| `print/origin_sheet_A3.pdf` | calibration only: the main sheet's place with an AprilTag (tag36h11, id 0) whose centre is the origin | made for this task (the same tag as the cover-blocks layout sheet) |
| `print/brush_adapter_sketch.pdf` | dimensioned drawing of the brush adapter | made for this task |
| `stl/brush_adapter_franka_hand_bore8.2mm.stl` | the brush adapter for the stock Franka Hand, 8.2 mm bore, in mm | made for this task |
| `tools/make_adapter.py` | `python3 make_adapter.py OUT_DIR BORE_MM`: the adapter for another handle diameter (STL + sketch) | made for this task |
| `judges/` | **judges only, never on the AI host**: the scorer, the graders' instance with the stroke outlines, the reference solution ([judges/README.md](judges/README.md)) | RoboPaint |
| `NOTICE-exemplar.md`, `ARPHICPL.TXT` | the licence of the exemplar character | see below |

The target picture (`../environment/target.png`, the same file as `judges/target.png`) renders the character 永 from
Make Me a Hanzi, derived from the Arphic fonts and distributed under the Arphic Public License: see
`NOTICE-exemplar.md` and `ARPHICPL.TXT`; `judges/instance.json` holds the same outlines under the same licence.
Everything else in this folder is under this repository's MIT licence.
