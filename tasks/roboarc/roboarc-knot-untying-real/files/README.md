# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The table template was drawn with x forward and y to the
robot's left; its marks are labelled that way.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, both ends and the crossing | made for this task |
| `images/scene_simulation.jpg`, `images/scene_topdown.jpg` | the start state in simulation, from `cam_top` and from straight above (the reference photos until real ones exist) | rendered from the RoboARC `KnotUntying-VeryEasy-v0` scene |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the rope as a band of its true width, a dot every 50 mm from END A, the crossing drawn with the right strand on top | made for this task |
| `rope_centerline_mm.csv` | the rope's start shape: 100 points from END A to END B with the arc length, in the task frame | from the simulation |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |

Everything in this folder is under this repository's MIT licence.
