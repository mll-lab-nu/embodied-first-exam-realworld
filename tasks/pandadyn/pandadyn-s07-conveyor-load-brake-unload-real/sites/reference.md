# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear two-finger gripper (parallel, 94 mm stroke) | ★ gripper, e.g. linear two-finger gripper (parallel, 94 mm stroke) | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.740, 1.669, 1.482, −1.383, 0.000, −0.740 rad (±0.01); gripper open 48 mm | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `part.size_mm` | 36 | ★ edge of the cube | 34 ~ 38 mm |
| `part.mass_g` | 35 | ★ mass of the part (measured) | 28 ~ 45 g |
| `conveyor.speed_mm_s` | 80 | ★ belt speed (measured, SOP section 3) | 75 ~ 85 mm/s |
| `carriage.speed_mm_s` | 35 | ★ carriage speed (measured, SOP section 3) | 32 ~ 38 mm/s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the part fits between the open fingers at the start (48 mm) with at least 8 mm to spare
- the part's top stays at least 8 mm below the start beam (z = 122)
- the carriage, started at y = −157, reaches the end of its rail (y = 290) no sooner than 11 s after the start
