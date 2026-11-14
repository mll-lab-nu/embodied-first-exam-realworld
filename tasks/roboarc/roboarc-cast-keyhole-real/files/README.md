# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes and both plates | made for this task |
| `images/scene_simulation.jpg`, `images/scene_oblique.jpg` | the start state in simulation, from `cam_top` and from the robot's front right (the reference photos until real ones exist; no blue tape in the simulation) | rendered from RoboARC `cast_keyhole` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the green square, the blue separator, both plate outlines with their locating dots | made for this task |
| `stl/keyhole_gold.stl` | the gold plate, 209.3 × 90.0 × 9.0 mm, in mm, oriented for printing, watertight | from the RoboARC model (see below) |
| `stl/keyhole_silver.stl` | the silver plate, 207.0 × 78.0 × 9.0 mm | from the RoboARC model (see below) |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC is one of the Embodied First Exam's own simulation suites. Its simulator and models ship in the public
  container image `ghcr.io/mll-lab-nu/efe:roboarc-<version>`; their source files are not public, and no licence
  statement of their own was found for them. The files whose source is RoboARC were exported from those models (in
  mm) or rendered from them. They are offered under this repository's MIT licence on the understanding that the
  RoboARC models belong to the same project; this has not been confirmed separately.
- The puzzle is named after Hanayama's Cast Keyhole (two interlocked keyhole-shaped pieces, gold and silver; design by
  Vesa Timonen). Whether these plates copy that commercial design closely has not been checked; until it is, print
  them only for this task.
- The renders show two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the renders used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the public simulation task (`roboarc-cast-keyhole-01-i01-standard`) uses two ALOHA 2 arms. The differences are
  listed in the task's [README](../README.md).
