# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear 4310 parallel gripper | ★ gripper holding the paddle's grip block | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.519, 1.476, 1.029, −1.124, 0.000, −0.519 rad (±0.01); gripper closed on the paddle's grip block | start pose, for the operator | text, ≤ 140 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 80 | ★ mass of the paddle tool with its adapter (measured) | 60 ~ 200 g |
| `puck.mass_g` | 35 | ★ puck mass (measured) | 31 ~ 39 g |
| `puck.speed_mm_s` | 350 | ★ the puck's speed after the striker's shot, set at the striker's calibration (SOP §3) | 310 ~ 390 mm/s |
| `controller.release_delay_s` | 0.1 | ★ beam broken to striker released (the controller's RELEASE_DELAY_MS / 1000) | 0.05 ~ 0.5 s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the puck weighs at most half the paddle tool (simulation: 35 g and 200 g)
