# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, both ends and the crossing | made for this task |
| `images/scene_simulation.jpg`, `images/scene_topdown.jpg` | the start state in simulation, from `cam_top` and from straight above (the reference photos until real ones exist) | rendered from RoboARC `knot_untying` (very easy) on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the rope as a band of its true width, a dot every 50 mm from END A, the crossing drawn with the right strand on top | made for this task |
| `rope_centerline_mm.csv` | the rope's start shape: 100 points from END A to END B with the arc length, in the task frame | from the RoboARC simulation (see below) |
| `spec_reference.json` | an example `/spec` of a two-arm YAM driver for this task (joint ranges of the I2RT YAM, conservative speed limits, the simulated cameras' calibration); used only to generate the repository's `instruction.md`, a lab's own `/spec` replaces it | made for this task |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC is one of the Embodied First Exam's own simulation suites. Its simulator and models ship in the public
  container image `ghcr.io/mll-lab-nu/efe:roboarc-<version>`; their source files are not public, and no licence
  statement of their own was found for them. The renders and the rope's start shape come from that simulation. They
  are offered under this repository's MIT licence on the understanding that the RoboARC models belong to the same
  project; this has not been confirmed separately.
- The renders show two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the renders used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. That YAM version is not part of the public release;
  the public simulation task (`roboarc-knot-untying-01-i01-standard`) uses two ALOHA 2 arms. The differences are
  listed in the task's [README](../README.md).
