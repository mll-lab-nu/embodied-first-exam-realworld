# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | YAM linear gripper, closed on the tool's grip block | ★ gripper holding each tool | text, ≤ 60 characters |
| `robot.home_pose_left` | joints −0.496, 1.094, 0.860, −1.337, 0.000, −1.369 rad (±0.01) | start pose of the left arm, for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.077, 1.533, 1.183, −1.221, 0.000, −1.494 rad (±0.01) | start pose of the right arm, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `cup.mass_g` | 170 | ★ mass of the cup with its adapter and grip block (measured) | 120 ~ 240 g |
| `channel.mass_g` | 190 | ★ mass of the channel with its adapter and grip block (measured) | 130 ~ 260 g |
| `ball.diameter_mm` | 36 | ★ ball diameter | 34 ~ 40 mm |
| `ball.mass_g` | 35 | ★ ball mass (measured) | 25 ~ 45 g |
| `ball.source` | PLA print of a 36 mm sphere, 4 walls, 60 % infill, matte orange; or a bought rubber or wooden ball of the same size and mass | how the ball is made or bought | text, ≤ 140 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the ball runs freely in the channel (72 mm floor between the walls) and stays below the walls' 40 mm tops at its centre
- the ball weighs at most a quarter of the cup
