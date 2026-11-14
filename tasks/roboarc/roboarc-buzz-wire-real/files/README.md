# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates were drawn with x forward and y to the
robot's left; their marks are labelled that way.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes | made for this task |
| `images/scene_simulation.jpg`, `images/scene_oblique.jpg` | the start state in simulation, from `cam_top` and from the robot's front right (the reference photos until real ones exist) | rendered from the RoboARC `BuzzWire3D-VeryEasy-v0` scene |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the deck's leg squares | made for this task |
| `print/deck_top_template_A3.pdf`, `_A4.pdf` | 1:1 deck-top template: end blocks, wire footprint, the wand's start pose | made for this task |
| `print/wire_bending_template_A3.pdf`, `_A4.pdf` | 1:1 shape of the wire, with the arc length from the start end | made for this task |
| `print/finish_gauge_A4.pdf` | 1:1 finish gauge for the photo: circles r 11.7 / 21.7 mm around the block, the handle's sector 168.7° ± 10° measured from its "+x" arrow (away from the robots, +y in the task frame) | made for this task |
| `wire_centerline_mm.csv` | the wire's centre line, 219 points with the arc length, in the task frame | from the simulation model |
| `stl/deck.stl` | the deck, 520.1 × 368.9 × 142.5 mm (only for a large printer; usually built from wood) | from the simulation model |
| `stl/stop_0.stl`, `stl/stop_1.stl` | the start and finish blocks, 8 × 8 × 12 mm | from the simulation model |
| `stl/wand_handle.stl` | the wand's handle, 45 × 16 × 9.8 mm, with the socket for the stem | from the simulation model |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |
| `tools/touch_log_check.py` | judging tool: no touch of the ring on the wire during the last attempt (condition 1) | made for this task |

The wire and the ring are not printed (a printed wire is too weak and does not conduct); their shapes are in the
bending template, `wire_centerline_mm.csv` and the SOP. Everything in this folder is under this repository's MIT
licence.
