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
| `tools/touch_log_check.py` | judging tool: no touch of the ring on the wire during the last attempt (condition 1), and the detector's test touches before the last attempt and after the end | made for this task |

The wire and the ring are not printed (a printed wire is too weak and does not conduct); their shapes are in the
bending template, `wire_centerline_mm.csv` and the SOP.

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence.
- RoboARC ([mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) @ `153eb8c`) is released under the MIT
  License (Copyright (c) 2026 The RoboARC authors). The files whose source is RoboARC were exported from its models
  (in mm) or rendered from them, and are offered under the same MIT License.
- The renders show two YAM arms, from the I2RT YAM model. The MuJoCo Menagerie version of that model (`i2rt_yam`) is
  under the MIT licence, copyright 2025 i2rt robotics; which version of the model the renders used is not recorded.
- The scene is the RoboARC task placed in front of two YAM arms. Its YAM twins in Embodied First Exam are
  `roboarc-buzz-wire-3d-01-i01` in the modes `-standard`, `-privileged`, `-realtime` and `-realtime-sim`
  (`../task.toml`, `[metadata.sim_twins]`). The differences are listed in the benchmark's [README](../../README.md),
  "Changes from upstream".
