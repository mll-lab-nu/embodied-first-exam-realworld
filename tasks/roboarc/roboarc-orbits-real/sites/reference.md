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
| `table.surface` | plain matte light grey | table top surface; plain, matte, contrasting with the cord and the board | text, ≤ 40 characters |
| `cord.material` | braided polyester cord, 4 mm | cord material | text, ≤ 60 characters |
| `cord.colour` | yellow | ★ cord colour | text, ≤ 30 characters |
| `cord.diameter_mm` | 3.7 | ★ cord diameter, measured unloaded | 3.5 ~ 4.2 mm |
| `cord.length_mm` | 819 | ★ free length of the loop, from the handle round and back to it | 814 ~ 824 mm |
| `cord.mass_g` | 8 | cord mass, measured (the whole piece, ends included) | 4 ~ 13 g |
| `handle.material` | beech wood, natural, unvarnished | handle material | text, ≤ 60 characters |
| `handle.mass_g` | 15 | ★ handle mass, measured, without the cord | 10 ~ 20 g |
| `tape.width_mm` | 4 | ★ width of the green tape | 3 ~ 5 mm |
| `top_camera.model` | RGB camera, 640 × 480 | top camera model | text, ≤ 40 characters |
| `top_camera.position_mm` | 9, −214, 954 | top camera position x, y, z | 3 numbers, mm |
| `top_camera.pitch_deg` | 60 | top camera pitch, down from horizontal, facing +y | 45 ~ 75° |
| `wrist_camera.model` | RGB camera, 640 × 480 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | on link 6, at (0, 70, 73) mm in the link frame, as in the simulation | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- the cord weighs 6–14 g per metre (its whole piece: the free loop plus 2 × 20 mm inside the handle)
