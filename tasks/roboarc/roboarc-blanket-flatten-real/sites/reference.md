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
| `table.surface` | plain matte white | table top surface; plain, matte, contrasting with the blanket | text, ≤ 40 characters |
| `blanket.material` | anti-pill polar fleece, about 300 g/m², raw cut edges | blanket material | text, ≤ 60 characters |
| `blanket.colour` | mid-blue | ★ blanket colour | text, ≤ 30 characters |
| `blanket.length_mm` | 600 | ★ blanket size, left to right at the start | 595 ~ 605 mm |
| `blanket.width_mm` | 480 | ★ blanket size, front to back at the start | 475 ~ 485 mm |
| `blanket.thickness_mm` | 3 | ★ blanket thickness, unloaded | 2 ~ 5 mm |
| `blanket.mass_g` | 86 | ★ blanket mass, measured | 65 ~ 110 g |
| `blanket.grid_mm` | 60 | ★ pitch of the grid lines drawn on the blanket | 60 ~ 60 mm |
| `top_camera.model` | RGB camera, 640 × 480 | top camera model | text, ≤ 40 characters |
| `top_camera.position_mm` | 9, −214, 954 | top camera position x, y, z | 3 numbers, mm |
| `top_camera.pitch_deg` | 60 | top camera pitch, down from horizontal, facing +y | 45 ~ 75° |
| `wrist_camera.model` | RGB camera, 640 × 480 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | on link 6, at (0, 70, 73) mm in the link frame, as in the simulation | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- the blanket weighs 250–350 g per square metre
