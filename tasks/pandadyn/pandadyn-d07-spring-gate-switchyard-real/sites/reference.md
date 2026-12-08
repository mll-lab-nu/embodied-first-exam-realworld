# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | YAM linear gripper | ★ gripper of both arms (the left one works the gate; the right one is closed on the paddle's grip block) | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.494, 1.662, 1.514, −1.423, 0.000, 0.494 rad (±0.01), gripper fully open | start pose of the left arm, for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.785, 1.632, 1.182, −1.121, 0.000, 0.785 rad (±0.01) | start pose of the right arm, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 110 | ★ mass of the paddle with its adapter and grip block (measured) | 80 ~ 220 g |
| `puck.mass_g` | 55 | ★ mass of the puck with its ball units (measured) | 35 ~ 70 g |
| `puck.glide_m` | 0.8 | ★ how far the puck slides on the table when sent off at 0.5 m/s (measured, BUILD.md section 6) | 0.6 ~ 1.2 m |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the puck weighs at most half of the paddle
