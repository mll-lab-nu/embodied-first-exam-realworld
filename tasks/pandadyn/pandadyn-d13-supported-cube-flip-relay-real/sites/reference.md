# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | I2RT YAM linear gripper | ★ gripper carrying each tool | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.328, 1.542, 1.231, −1.260, 0.000, 0.328 rad (±0.01), gripper fully open | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.588, 1.375, 1.323, −1.519, 0.000, 0.588 rad (±0.01), gripper fully open | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` | The tray with its bracket weighs about 0.27 kg, the pusher with its bracket about 0.1 kg; the arms are light, so keep the motions smooth. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tray.mass_g` | 220 | mass of the tray with its liner and adapter, without the clamp bracket (measured) | 190 ~ 250 g |
| `cube.size_mm` | 44 | ★ edge length of the cube | 42 ~ 46 mm |
| `cube.mass_g` | 50 | ★ cube mass (measured) | 45 ~ 55 g |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cube weighs at most a quarter of the tray (simulation: 50 g and 220 g)
