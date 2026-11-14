# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The table template was drawn with x forward and y to the
robot's left; its marks are labelled that way.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes and both plates | made for this task |
| `images/scene_simulation.jpg`, `images/scene_oblique.jpg` | the start state in simulation, from `cam_top` and from the robot's front right (the reference photos until real ones exist; no blue tape in the simulation) | rendered from the RoboARC `CastKeyhole-VeryEasy-v0` scene |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square, the blue separator, both plate outlines with their locating dots | made for this task |
| `stl/keyhole_gold.stl` | the gold plate, 209.3 × 90.0 × 9.0 mm, in mm, oriented for printing, watertight | from the simulation model |
| `stl/keyhole_silver.stl` | the silver plate, 207.0 × 78.0 × 9.0 mm | from the simulation model |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |

Everything in this folder is under this repository's MIT licence.
