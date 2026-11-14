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
| `judges/` | **judges only, never on the AI host**: the scorer, the graders' instance with the ring-section outlines, the reference solution ([judges/README.md](judges/README.md)) | RoboPaint |
| `NOTICE-exemplar.md` | the source and licence (public domain) of the exemplar | see below |

The target picture (`../environment/target.png`, the same file as `judges/target.png`) is Taidō Sōtō's *Ensō*
(19th century, Minneapolis Institute of Art 2001.267.2, public domain), thresholded and divided into regions by the
RoboPaint benchmark: see `NOTICE-exemplar.md`. Everything else in this folder is under this repository's MIT licence.
