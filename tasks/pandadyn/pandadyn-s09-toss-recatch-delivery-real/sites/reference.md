# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | I2RT linear_4310, held open; toss cup clamped to its housing | gripper and how the tool is held, for the operator | text, ≤ 60 characters |
| `robot.home_pose` | joints 1.338, 1.629, 1.077, −1.019, 0.000, 0.291 rad (±0.01); gripper fully open (94 mm) | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tool.mass_g` | 200 | ★ mass of the toss cup with its bar and clamp (measured) | 150 ~ 350 g |
| `ball.diameter_mm` | 24 | ★ ball diameter | 22 ~ 26 mm |
| `ball.mass_g` | 9 | ★ ball mass (measured) | 7 ~ 12 g |
| `ball.source` | PLA print of `files/stl/ball_24mm.stl` at 100 % infill, matte orange, sanded; or a bought ball of the same size and mass | how the ball is made or bought | text, ≤ 120 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the resting ball's centre is below the top of the cup's 15 mm walls
- the cup and the ball together weigh at most the simulation's tool and ball (350 g + 10 g)
