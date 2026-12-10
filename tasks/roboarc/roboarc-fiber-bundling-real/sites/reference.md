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
| `line.height_mm` | 240 | ★ height of the line (cradle channel, cable, ring centre) above the table top | 238 ~ 242 mm |
| `cable.material` | black PVC or EPDM hose, 16 mm bore, smooth outside | the cable's tube | text, ≤ 60 characters |
| `cable.diameter_mm` | 24 | ★ the cable's outer diameter, measured | 23.7 ~ 24.3 mm |
| `cable.free_length_mm` | 1050 | ★ the cable from the gland's face to its front face | 1040 ~ 1060 mm |
| `cable.mass_g` | 330 | ★ the cable's free part with its front plug, measured | 250 ~ 450 g |
| `fibers.material` | red round nylon trimmer line | the fibers | text, ≤ 60 characters |
| `fibers.diameter_mm` | 2.4 | ★ fiber diameter | 2.0 ~ 2.7 mm |
| `fibers.length_mm` | 80 | ★ fiber length out of the front face | 78 ~ 82 mm |
| `ring.inner_diameter_mm` | 27 | ★ the ring's opening | 26.8 ~ 27.4 mm |
| `ring.tube_mm` | 8 | ★ the thickness of the ring's rim | 7.5 ~ 8.5 mm |
| `top_camera.model` | RGB camera, 640 × 480 | top camera model | text, ≤ 40 characters |
| `top_camera.position_mm` | 9, −214, 954 | top camera position x, y, z | 3 numbers, mm |
| `top_camera.pitch_deg` | 60 | top camera pitch, down from horizontal, facing +y | 45 ~ 75° |
| `wrist_camera.model` | RGB camera, 640 × 480 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | on link 6, at (0, 70, 73) mm in the link frame, as in the simulation | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- the ring's opening is 2.7–3.3 mm wider than the cable (3 mm in the simulation)
