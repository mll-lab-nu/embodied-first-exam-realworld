# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | linear two-finger gripper | ★ gripper carrying each paddle, e.g. linear two-finger gripper | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.576, 1.443, 1.220, −1.347, 0.000, 0.576 rad (±0.01), gripper fully open | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.576, 1.443, 1.220, −1.347, 0.000, 0.576 rad (±0.01), gripper fully open | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 200 | ★ mass of one paddle with its bracket (measured) | 150 ~ 260 g |
| `pendulum.ball_diameter_mm` | 52 | ★ ball diameter | 48 ~ 56 mm |
| `pendulum.mass_g` | 75 | ★ mass of the swinging part: rod, hub and ball (measured) | 65 ~ 85 g |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the pendulum weighs at most half a paddle (simulation: 75 g and 200 g)
- the ball sticks out at least 15 mm beyond the 18 mm rod on each side, so that a blade meets the ball before the rod
