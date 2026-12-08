# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear 4310 parallel gripper | ★ gripper holding the pusher's grip block | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.337, 1.375, 1.405, −1.600, 0.000, −1.907 rad (±0.01); gripper closed on the pusher's grip block | start pose, for the operator | text, ≤ 140 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tool.mass_g` | 50 | ★ mass of the pusher tool with its adapter and grip block (measured) | 30 ~ 200 g |
| `cube.size_mm` | 44 | ★ cube edge length | 43 ~ 45 mm |
| `cube.mass_g` | 50 | ★ cube mass (measured) | 40 ~ 60 g |
| `cube.source` | PLA print of `files/stl/cube_44mm.stl`, about 35 % infill, matte orange; or a hard cube of that size and mass | how the cube is made or bought | text, ≤ 120 characters |
| `chute.lining` | 1 mm self-adhesive cork sheet | the chute floor's sliding surface (it must pass the slide check of files/BUILD.md §5) | text, ≤ 80 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cube fits the chute's 100 mm inside width with room to turn (its diagonal at most 70 mm)
- the blade (50 mm wide) covers a face of the cube with at least 2 mm to spare on each side
