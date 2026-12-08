# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | I2RT linear gripper (parallel, 94 mm stroke) | ★ gripper, e.g. I2RT linear gripper (parallel, 94 mm stroke) | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.871, 1.510, 1.521, −1.581, 0.000, −0.871 rad (±0.01); gripper fully open (94 mm) | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `part.size_mm` | 36 | ★ edge of the cube (measured) | 34 ~ 38 mm |
| `part.mass_g` | 35 | ★ mass of the cube (measured) | 28 ~ 42 g |
| `cart.mass_g` | 160 | ★ mass of the cart (measured) | 120 ~ 250 g |
| `belts.part_speed_mm_s` | 80 | ★ speed of the conveyor that carries the part (measured, BUILD.md check (b)) | 76 ~ 84 mm/s |
| `belts.lane_speed_mm_s` | 40 | ★ speed of the lane belt that carries the cart (measured, BUILD.md check (b)) | 38 ~ 42 mm/s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the part rides the conveyor for at least 2 s before its centre passes the conveyor's end
- the cart's centre reaches the switch deadline (y = 105) no sooner than 12 s after the start
- the cart's centre reaches the end of the recovery window (y = 430) within 22.5 s of the start
- the cart weighs at least four times the part, so that the dropped part does not tip it or slow it
