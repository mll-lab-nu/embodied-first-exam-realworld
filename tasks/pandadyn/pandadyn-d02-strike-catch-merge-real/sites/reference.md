# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | YAM linear gripper, closed on the tool's grip block | ★ gripper holding each tool | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.024, 0.931, 1.361, −1.328, −0.878, 0.803 rad (±0.01) | start pose of the left arm, for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 1.234, 1.354, 0.947, −1.165, 0.000, 1.234 rad (±0.01) | start pose of the right arm, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 130 | ★ mass of the paddle with its adapter and grip block (measured) | 90 ~ 220 g |
| `cup.mass_g` | 170 | ★ mass of the cup with its adapter and grip block (measured) | 120 ~ 240 g |
| `ball.diameter_mm` | 32 | ★ ball diameter (both balls) | 30 ~ 34 mm |
| `ball.mass_g` | 12 | ★ mass of each ball (measured) | 8 ~ 20 g |
| `ball.source` | PLA prints of a 32 mm sphere, 2 walls, 15 % infill, one matte orange and one matte green; or bought light plastic balls of the same size | how the balls are made or bought | text, ≤ 140 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- a ball fits the lane's 70 mm floor and stands above its 22 mm walls by less than its radius (it cannot hop out)
- both balls fit side by side in the cup (inside 140 mm)
