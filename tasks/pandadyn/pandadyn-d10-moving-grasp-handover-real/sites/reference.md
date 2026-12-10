# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | I2RT linear parallel gripper | ★ gripper of each arm, e.g. parallel two-finger gripper | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.000, 0.791, 0.776, −1.032, 0.000, 0.000 rad (±0.01), gripper open 48 mm (±2) | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.000, 0.854, 1.000, −1.193, 0.000, 0.000 rad (±0.01), gripper open 48 mm (±2) | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` | Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `conveyor.belt_width_mm` | 110 | ★ width of the conveyor belt | 100 ~ 140 mm |
| `conveyor.speed_mm_s` | 80 | ★ belt speed once started (measured) | 75 ~ 85 mm/s |
| `bar.mass_g` | 65 | ★ mass of the bar (measured) | 55 ~ 75 g |
| `bar.source` | PLA print of `files/stl/bar.stl`, matte orange, lines and ticks drawn in black | how the bar is made | text, ≤ 120 characters |
| `button.diameter_mm` | 60 | ★ diameter of the start button's dome | 40 ~ 100 mm |
| `button.travel_mm` | 4 | ★ how far the dome moves down until it switches (measured) | 2 ~ 8 mm |
| `button.force_n` | 3 | ★ force that switches the button (measured) | 1 ~ 10 N |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the belt is narrower than the bar by at least 60 mm, so that the bar sticks out at least 30 mm on each side (simulation: rollers 136 mm long, bar 220 mm)
