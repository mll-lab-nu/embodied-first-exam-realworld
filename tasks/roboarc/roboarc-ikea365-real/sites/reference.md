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
| `table.surface` | plain matte light grey | table top surface; plain, matte, contrasting with the wood, the bowl and the screwdriver | text, ≤ 40 characters |
| `stand.product` | IKEA 365+ serving stand, acacia, 16x16 cm, 206.023.21 | the product bought | text, ≤ 60 characters |
| `stand.member_length_mm` | 160 | ★ length of each member, measured | 150 ~ 165 mm |
| `stand.member_width_mm` | 12 | ★ width of each member's bar, measured | 10 ~ 20 mm |
| `stand.height_mm` | 40 | ★ height of a member standing on its end blocks, measured | 35 ~ 55 mm |
| `stand.member_mass_g` | 40 | ★ mass of one member, measured (the heavier) | 25 ~ 60 g |
| `screw.head_mm` | 8 | ★ screw head diameter, measured | 6 ~ 10 mm |
| `screw.length_mm` | 19 | ★ screw length, head included, measured | 12 ~ 30 mm |
| `screw.mass_g` | 2 | ★ screw mass, measured | 0.5 ~ 6 g |
| `driver.kind` | manual cross-head screwdriver | screwdriver type, never powered | text, ≤ 40 characters |
| `driver.length_mm` | 122 | ★ screwdriver length, tip to handle end | 100 ~ 150 mm |
| `driver.handle_mm` | 22 | ★ screwdriver handle, across its flats | 18 ~ 26 mm |
| `driver.mass_g` | 40 | ★ screwdriver mass, measured | 15 ~ 80 g |
| `driver.colour` | red | ★ handle colour | text, ≤ 20 characters |
| `bowl.colour` | blue | ★ bowl colour | text, ≤ 20 characters |
| `bowl.material` | plastic or melamine | ★ bowl material; unbreakable | text, ≤ 40 characters |
| `bowl.diameter_mm` | 100 | ★ bowl diameter across the rim | 90 ~ 130 mm |
| `bowl.height_mm` | 35 | ★ bowl height | 30 ~ 60 mm |
| `bowl.mass_g` | 150 | ★ bowl mass, measured | 60 ~ 250 g |
| `top_camera.model` | RGB camera, 640 × 480 | top camera model | text, ≤ 40 characters |
| `top_camera.position_mm` | 9, −214, 954 | top camera position x, y, z | 3 numbers, mm |
| `top_camera.pitch_deg` | 60 | top camera pitch, down from horizontal, facing +y | 45 ~ 75° |
| `wrist_camera.model` | RGB camera, 640 × 480 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | on link 6, at (0, 70, 73) mm in the link frame, as in the simulation | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- the bowl is narrower than a member is long, so that it rests on the stand and not on the table
