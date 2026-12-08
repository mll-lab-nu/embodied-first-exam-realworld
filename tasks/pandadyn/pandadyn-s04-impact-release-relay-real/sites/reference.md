# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear 4310 parallel gripper | ★ gripper holding the paddle's grip block | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.464, 1.869, 1.967, −1.669, 0.000, 0.907 rad (±0.01); gripper closed on the paddle's grip block | start pose, for the operator | text, ≤ 140 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `paddle.mass_g` | 80 | ★ mass of the paddle tool with its post and grip block (measured) | 50 ~ 200 g |
| `cue.diameter_mm` | 30 | ★ cue ball diameter | 29 ~ 31 mm |
| `cue.mass_g` | 45 | ★ cue ball mass (measured) | 38 ~ 52 g |
| `cue.source` | PLA print of `files/stl/cue_ball_30mm.stl`, 100 % infill, a 20 mm steel ball put in at mid-height, matte orange | how the cue ball is made | text, ≤ 120 characters |
| `ball.diameter_mm` | 36 | ★ ball diameter | 35 ~ 37 mm |
| `ball.mass_g` | 30 | ★ ball mass (measured) | 26 ~ 38 g |
| `ball.source` | PLA print of `files/stl/ball_36mm.stl`, 100 % infill, matte orange; or a hard ball of that size and mass | how the ball is made or bought | text, ≤ 120 characters |
| `controller.release_delay_s` | 0.5 | ★ beam broken to cue ball released (the controller's RELEASE_DELAY_MS / 1000) | 0.3 ~ 1.5 s |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cue ball passes under the paddle at its start (deck top at z = 97, the paddle's lower edge at z = 135)
- the ball fits the chute's 60 mm floor between its walls with room to roll
