# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | YAM linear gripper, closed on the fork's grip block | ★ gripper holding each fork | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.471, 1.624, 1.378, −1.325, 0.000, 0.471 rad (±0.01) | start pose of the left arm, for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.588, 1.701, 1.454, −1.324, 0.000, 0.588 rad (±0.01) | start pose of the right arm, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `tray.mass_g` | 250 | ★ mass of the tray with its two tabs (measured) | 190 ~ 310 g |
| `ball.diameter_mm` | 36 | ★ ball diameter | 32 ~ 40 mm |
| `ball.mass_g` | 30 | ★ ball mass (measured) | 28 ~ 42 g |
| `ball.source` | PLA print of `files/stl/ball_36mm.stl` at 100 % infill, matte orange; or a bought ball of the same size and mass | how the ball is made or bought | text, ≤ 120 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the ball weighs at most a fifth of the tray (simulation: 35 g and 250 g)
- the ball's centre is at least 7 mm above the tray's 9 mm rim, so a tilted tray can roll it out
