# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.tool` | a printed paddle clamped to the gripper housing | ★ the paddle and how it is fixed, e.g. a printed paddle clamped to the gripper housing | text, ≤ 80 characters |
| `robot.home_pose` | joints 0.460, 1.478, 1.251, −1.343, 0.000, −1.111 rad (±0.01); gripper open 94 mm | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 180 | ★ mass of the paddle with its holder and clamp (measured) | 120 ~ 250 g |
| `puck.mass_g` | 35 | ★ mass of the puck (measured) | 30 ~ 40 g |
| `kicker.speed_mm_s` | 550 | ★ the puck's speed just after the kick, measured as in `files/BUILD.md` check (d) | 500 ~ 600 mm/s |
| `puck.slide_mm` | 207 | ★ how far the kicked puck slides on the source lane before it stops, measured as in `files/BUILD.md` check (d) | 160 ~ 260 mm |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the kicked puck slides at 0.25 m/s or faster for at least its first 120 mm
- the kicked puck stops whole on the source lane (its −x face at or inside the lane's end, x = −220)
