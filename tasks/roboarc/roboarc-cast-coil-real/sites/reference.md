# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | parallel two-finger gripper | ★ gripper, e.g. parallel two-finger gripper | text, ≤ 60 characters |
| `robot.base_spacing_mm` | 610 | distance between the two arm bases | 580 ~ 640 mm |
| `robot.base_setback_mm` | 47 | arm base centres behind the table's front edge | 30 ~ 70 mm |
| `robot.home_pose` | all 12 joints at 0 rad, grippers fully open | start pose, for the operator | text, ≤ 80 characters |
| `robot.notes` | Each gripper squeezes with up to about 50 N, the default force limit of I2RT's SDK (limit_gripper_force=50.0 N, doc.i2rt.com/products/yam); I2RT publishes no rated gripping force. Nominal payload 2 kg per arm. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `table.depth_mm` | 702 | table top, front to back | 650 ~ 1000 mm |
| `table.width_mm` | 1100 | table top, left to right | 1000 ~ 1600 mm |
| `pieces.material` | PLA, 100 % infill | how the pieces are made | text, ≤ 60 characters |
| `pieces.cube_mm` | 51 | ★ edge of the assembled cube | 50.5 ~ 51.5 mm |
| `pieces.gold_mass_g` | 88 | ★ gold piece mass, measured | 80 ~ 96 g |
| `pieces.silver_mass_g` | 74 | ★ silver piece mass, measured | 67 ~ 82 g |
| `top_camera.model` | RGB camera, 640 × 480 | top camera model | text, ≤ 40 characters |
| `top_camera.position_mm` | 9, −214, 954 | top camera position x, y, z | 3 numbers, mm |
| `top_camera.pitch_deg` | 60 | top camera pitch, down from horizontal, facing +y | 45 ~ 75° |
| `wrist_camera.model` | RGB camera, 640 × 480 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | on link 6, at (0, 70, 73) mm in the link frame, as in the simulation | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- both pieces printed alike: the gold piece weighs 1.18 ± 0.06 times the silver one (their volumes: 70.6 and 60.0 cm³)
