# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear two-finger gripper (parallel, 94 mm stroke) | ★ gripper, e.g. linear two-finger gripper (parallel, 94 mm stroke) | text, ≤ 60 characters |
| `robot.home_pose` | joints −0.478, 1.692, 1.428, −1.307, 0.000, −0.478 rad (±0.01); gripper open 40 mm | start pose, for the operator | text, ≤ 120 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `carrier.bar_mass_g` | 55 | ★ mass of the carrier bar with its hinge lugs, without the pendulum (measured) | 40 ~ 70 g |
| `pendulum.length_mm` | 150 | ★ hinge axle to ball centre (measured) | 120 ~ 180 mm |
| `pendulum.ball_diameter_mm` | 44 | ★ ball diameter | 38 ~ 50 mm |
| `pendulum.mass_g` | 60 | ★ mass of rod + ball (measured) | 45 ~ 75 g |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- with the ball resting on the dock floor, the bar centre is at least 10 mm above the 160 mm floor
- at the start height the hanging ball clears the 110 mm obstacle by at least 40 mm
