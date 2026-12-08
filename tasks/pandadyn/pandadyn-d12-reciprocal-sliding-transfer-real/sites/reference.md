# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-pair-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model (both arms) | text, ≤ 40 characters |
| `robot.gripper` | I2RT YAM linear gripper | ★ gripper carrying each scoop | text, ≤ 60 characters |
| `robot.home_pose_left` | joints 0.285, 1.353, 1.225, −1.443, 0.000, 0.285 rad (±0.01), gripper fully open | start pose of the left arm (yam-0), for the operator | text, ≤ 120 characters |
| `robot.home_pose_right` | joints 0.250, 1.461, 1.303, −1.413, 0.000, 0.250 rad (±0.01), gripper fully open | start pose of the right arm (yam-1), for the operator | text, ≤ 120 characters |
| `robot.notes` | Each scoop with its bracket weighs about 0.25 kg; the arms are light, so keep the motions smooth. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `scoop.mass_g` | 200 | mass of one scoop with its film and adapter, without the clamp bracket (measured) | 170 ~ 230 g |
| `cube.size_mm` | 36 | ★ edge length of the cube, film included | 35 ~ 37 mm |
| `cube.mass_g` | 35 | ★ cube mass, film included (measured) | 30 ~ 40 g |
| `film.source` | skived PTFE film tape, 0.1–0.15 mm, with silicone adhesive (e.g. 3M 5490 or 5491) | the low-friction film on the scoop floors and the cube | text, ≤ 120 characters |
| `cameras.model` | Intel RealSense D435 | model of the AI's two cameras | text, ≤ 40 characters |

Also required:
- the cube weighs at most a fifth of a scoop (simulation: 35 g and 200 g)
