# Files for the operator and the judges

Coordinates are in the task frame of the SOP (section 1): x right, y forward (away from the arms), z up, origin on the
table top at its front edge midway between the arm bases.

| File | Content | Source |
|---|---|---|
| `images/layout_top_view.png` | the start state seen from above, with the x-y axes, the tapes and both claws | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation from `cam_top`, the claws held in the hands at the start (the reference photo for the arms and the square until a real one exists; no red tape in the simulation) | rendered from RoboARC `interlocked_claws` (very easy) on two YAM arms (see below) |
| `stl/claw.stl` | one claw, 169.0 × 28.0 × 46.0 mm, in mm, as it lies at the start with its post up, watertight; print it twice (brown and blue) | from the RoboARC model (see below) |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (in mm) or rendered from them, and are offered under the same MIT License.
- The render shows two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the render used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. The differences from the simulated task are listed in
  the benchmark's [README](../../README.md), "Changes from upstream".
