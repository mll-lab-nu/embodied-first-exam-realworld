# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear_4310, parallel, 94 mm stroke | ★ gripper, held open, the tray clamped on its housing | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.245, 1.737, 1.027, −0.861, 0.000, −0.245 rad (±0.01); gripper fully open | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tool.mass_g` | 200 | ★ mass of the tray with its adapter and clamp (measured) | 170 ~ 230 g |
| `cylinder.diameter_mm` | 38 | ★ cylinder diameter | 36 ~ 40 mm |
| `cylinder.length_mm` | 76 | ★ cylinder length, end to end over the rounded ends | 72 ~ 80 mm |
| `cylinder.mass_g` | 35 | ★ cylinder mass (measured) | 30 ~ 45 g |
| `lane.release_to_edge_s` | 1.2 | ★ time from the pad's press to the cylinder's centre passing the lane's end (measured, acceptance check (d)) | 0.9 ~ 1.5 s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cylinder fits the tray lying left to right with at least 15 mm to spare (inside 110 mm)
- the cylinder fits the pocket lying left to right with at least 30 mm to spare (inside 150 mm)
- the cylinder's top stays below the pocket's 60 mm rim
