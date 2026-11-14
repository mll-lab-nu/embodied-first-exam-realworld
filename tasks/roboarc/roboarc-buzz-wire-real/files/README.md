# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes | made for this task |
| `images/scene_simulation.jpg`, `images/scene_oblique.jpg` | the start state in simulation, from `cam_top` and from the robot's front right (the reference photos until real ones exist) | rendered from RoboARC `buzz_wire_3d` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the deck's leg squares | made for this task |
| `print/deck_top_template_A3.pdf`, `_A4.pdf` | 1:1 deck-top template: end blocks, wire footprint, the wand's start pose with its two handle dots, the three wire-check dots | made for this task |
| `print/wire_bending_template_A3.pdf`, `_A4.pdf` | 1:1 shape of the wire, with the arc length from the start end | made for this task |
| `print/finish_gauge_A4.pdf` | 1:1 finish gauge for the photo: circles r 11.7 / 21.7 mm around the block, the handle's sector 258.7° ± 10° (from +x towards +y), axis arrows | made for this task |
| `wire_centerline_mm.csv` | the wire's centre line, 219 points with the arc length, in the task frame | from the RoboARC model (see below) |
| `stl/deck.stl` | the deck, 520.1 × 368.9 × 142.5 mm (only for a large printer; usually built from wood) | from the RoboARC model (see below) |
| `stl/stop_0.stl`, `stl/stop_1.stl` | the start and finish blocks, 8 × 8 × 12 mm (solid: drill the 3 mm hole after printing) | from the RoboARC model (see below) |
| `stl/wand_handle.stl` | the wand's handle, 45 × 16 × 9.8 mm, with the socket for the stem | from the RoboARC model (see below) |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |
| `tools/touch_log_check.py` | judging tool: no touch of the ring on the wire during the last attempt (condition 1), and the detector's test touches before the last attempt and after the end | made for this task |

The wire and the ring are not printed (a printed wire is too weak and does not conduct); their shapes are in the
bending template, `wire_centerline_mm.csv` and the SOP.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC is one of the Embodied First Exam's own simulation suites. Its simulator and models ship in the public
  container image `ghcr.io/mll-lab-nu/efe:roboarc-<version>`; their source files are not public, and no licence
  statement of their own was found for them. The files whose source is RoboARC were exported from those models (in
  mm) or rendered from them. They are offered under this repository's MIT licence on the understanding that the
  RoboARC models belong to the same project; this has not been confirmed separately.
- The renders show two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the renders used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the public simulation task (`roboarc-buzz-wire-3d-01-i01-standard`) uses a Franka Panda arm. The differences are
  listed in the task's [README](../README.md).
