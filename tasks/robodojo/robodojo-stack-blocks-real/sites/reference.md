# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-arx-1 | text, ≤ 40 characters |
| `robot.model` | ARX X5 | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | parallel two-finger gripper | ★ gripper, e.g. parallel two-finger gripper | text, ≤ 60 characters |
| `robot.base_spacing_mm` | 600 | distance between the two arm bases | 500 ~ 800 mm |
| `robot.home_pose` | all 12 joints at 0 rad (±0.01), grippers fully open | start pose, for the operator | text, ≤ 80 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `blocks.size_mm` | 35 | ★ cube edge length, the same for all three | 30 ~ 40 mm |
| `blocks.looks` | one dark purple, one white, one natural wood | ★ the three cubes' colours or surfaces, all different | text, ≤ 80 characters |
| `blocks.source` | 35 mm beech craft cubes, two painted matte (purple, white), one bare; or PLA prints of `files/stl/block_35mm_cube.stl` | how the cubes are made or bought | text, ≤ 120 characters |
| `head_camera.model` | Orbbec Gemini 335L | head camera model | text, ≤ 40 characters |
| `head_camera.position_mm` | 0, −410, 543 | head camera position x, y, z | 3 numbers, mm |
| `head_camera.pitch_deg` | 30 | head camera pitch, down from horizontal, facing +y | 20 ~ 75° |
| `wrist_camera.model` | Orbbec Gemini 305 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | mount `files/stl/x5_wrist_camera_base_mm.stl` | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- at the start any two cubes stand at least 50 mm apart, corner to corner (closest centres in the IC table: 105.6 mm)
- the head camera stands between the two arm bases, at least 100 mm in from each
- the head camera stands behind the cubes (y at most −300 mm) and at least 300 mm above the table
