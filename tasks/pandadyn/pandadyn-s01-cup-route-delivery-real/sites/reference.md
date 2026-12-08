# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear 4310 parallel gripper | ★ gripper holding the cup's grip block | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.813, 1.942, 1.066, −0.694, 0.000, 0.017 rad (±0.01); gripper closed on the cup's grip block | start pose, for the operator | text, ≤ 140 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `cup.mass_g` | 160 | ★ mass of the cup tool with its adapter and foam (measured) | 130 ~ 230 g |
| `ball.diameter_mm` | 36 | ★ ball diameter | 34 ~ 38 mm |
| `ball.mass_g` | 20 | ★ ball mass (measured) | 16 ~ 26 g |
| `ball.source` | PLA print of `files/stl/ball_36mm.stl`, about 55 % infill, matte orange; or a hard ball of that size and mass | how the ball is made or bought | text, ≤ 120 characters |
| `controller.release_delay_s` | 1.0 | ★ beam broken to ball released (the controller's RELEASE_DELAY_MS / 1000) | 0.5 ~ 2 s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the ball passes freely through the dropper's 40 mm tube
- the ball weighs at most a sixth of the cup (simulation: 20 g and 200 g; the print is lighter)
