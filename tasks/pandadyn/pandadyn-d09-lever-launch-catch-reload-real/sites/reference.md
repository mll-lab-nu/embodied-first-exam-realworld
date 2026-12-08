# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | I2RT linear two-finger gripper | ★ gripper of each arm, e.g. I2RT linear two-finger gripper | text, ≤ 60 characters |
| `robot.home_pose_left` | joints −0.077, 1.552, 1.541, −1.559, 0.000, −0.077 rad (±0.01), gripper fully open | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.427, 1.485, 1.498, −1.583, 0.000, 0.427 rad (±0.01), gripper fully open | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `ball.diameter_mm` | 36 | ★ ball diameter | 34 ~ 38 mm |
| `ball.mass_g` | 35 | ★ ball mass (measured) | 28 ~ 42 g |
| `ball.source` | PLA print of `files/stl/ball_36mm.stl` at 100 % infill, matte orange; or a bought ball of the same size and mass, not bouncy | how the ball is made or bought | text, ≤ 140 characters |
| `lever.mass_g` | 80 | ★ mass of the lever with its basket, strike arm, pad, spring and screw (measured) | 60 ~ 110 g |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the lever weighs at least twice as much as the ball (simulation: 78 g with the pad, and 35 g)
