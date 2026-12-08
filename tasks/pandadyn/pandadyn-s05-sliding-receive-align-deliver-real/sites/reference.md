# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear 4310 parallel gripper | ★ gripper holding the tray's grip block | text, ≤ 60 characters |
| `robot.home_pose` | joints 0.658, 1.593, 1.361, −1.339, 0.000, −0.913 rad (±0.01); gripper closed on the tray's grip block | start pose, for the operator | text, ≤ 140 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tray.mass_g` | 150 | ★ mass of the tray tool with its adapter and film (measured) | 120 ~ 220 g |
| `block.size_mm` | 36 | ★ cube edge | 35 ~ 37 mm |
| `block.mass_g` | 35 | ★ cube mass with its PTFE tape (measured) | 30 ~ 40 g |
| `block.source` | PLA print of `files/stl/block_36mm.stl`, about 60 % infill, matte orange, faces taped with 0.08 mm PTFE tape | how the cube is made | text, ≤ 120 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cube fits between the lane's guide strips (50 mm apart) with play
- the cube weighs at most a third of the tray (simulation: 35 g and 200 g)
