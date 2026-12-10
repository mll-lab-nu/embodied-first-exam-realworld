# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases. The print templates are
drawn and labelled in the same frame.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes: both members, the screw, the bowl and the screwdriver | made for this task |
| `images/scene_simulation.jpg` | the start state in simulation, from `cam_top` (the reference photo until a real one exists) | rendered from RoboARC's IKEA 365+ serving stand scene on two YAM arms (see below) |
| `print/table_template_A3.pdf`, `_A4.pdf` | 1:1 table template: the outlines of both members, the bowl and the screwdriver at the start, with their centre dots | made for this task |

No 3D-print or cut files: the stand and its screw are bought from IKEA, the screwdriver and the bowl are ordinary
shop items (SOP section 3).

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The positions come from its scene, and the render is offered
  under the same MIT License. The stand's parts in the render are RoboARC's reconstruction from IKEA's assembly
  instructions (meshes under CC BY 4.0, Hugging Face dataset `MLL-Lab/embodied-first-exam-public`, `ikea-mujoco/`),
  not IKEA's CAD.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. Its YAM twins in Embodied First Exam are
  `roboarc-ikea-ikea365-i00` in the modes `-standard` and `-privileged` (`../task.toml`). The differences are listed in
  the benchmark's [README](../../README.md), "Changes from upstream".
- IKEA and IKEA 365+ are names of Inter IKEA Systems B.V.
