# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | I2RT YAM linear gripper | ★ gripper of each arm | text, ≤ 60 characters |
| `robot.home_pose_left` | joints −0.131, 1.429, 1.387, −1.529, 0.000, −0.131 rad (±0.01), gripper open 32 mm | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.177, 1.625, 1.514, −1.460, 0.000, −1.394 rad (±0.01), gripper fully open | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` | The grippers squeeze with only 9–14 N, and the fingers hold only with their last 14 mm or so: the fixture, held by its handle, is near the limit of what they hold against tilting. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `fixture.mass_g` | 120 | ★ mass of the fixture with its latch, springs and screws, without the ball (measured) | 100 ~ 140 g |
| `ball.diameter_mm` | 32 | ★ ball diameter | 31 ~ 33 mm |
| `ball.mass_g` | 21 | ★ ball mass (measured) | 18 ~ 27 g |
| `ball.source` | PLA print of `files/stl/ball_32mm.stl` at 100 % infill, matte blue, sanded round; or a bought solid ball of the same size and mass, not bouncy | how the ball is made or bought | text, ≤ 160 characters |
| `latch.force_n` | 1.2 | force that holds the latch pressed down 17 mm (measured with a spring scale) | 0.5 ~ 2.0 N |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the fixture and the ball together weigh at most 160 g, so that the left gripper can hold the fixture by its handle
- the ball's radius is more than four times the 3 mm that the open gate still stands above the floor, so it rolls over it
