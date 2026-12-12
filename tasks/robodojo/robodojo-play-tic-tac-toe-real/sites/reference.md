# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-yam-1 | text, ≤ 40 characters |
| `robot.model` | I2RT YAM | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | linear_4310 parallel two-finger gripper | ★ gripper, e.g. parallel two-finger gripper | text, ≤ 60 characters |
| `robot.gripper_spec` | opening 0 to about 95 mm (each finger 0–47.5 mm), grip force 12 N per finger (SDK setting) | gripper opening and grip force, for the operator | text, ≤ 100 characters |
| `robot.base_spacing_mm` | 600 | distance between the two arm bases | 500 ~ 800 mm |
| `robot.mount` | bases bolted on the table top (no riser) | how the arm bases are fixed | text, ≤ 60 characters |
| `robot.home_pose` | all 12 arm joints at 0 rad (±0.01), the YAM's folded rest pose (each gripper pointing forward, about 0.19 m above the table, near its base), grippers fully open | start pose, for the operator | text, ≤ 160 characters |
| `robot.notes` | The grippers open from 0 to about 95 mm and squeeze with only about 12 N. At the start pose all 12 arm joints are at 0 rad: each arm is folded near its base, its gripper pointing forward about 0.19 m above the table and open. | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `board.cell_mm` | 74 | ★ cell size, centre to centre (the board is 3 cells square) | 70 ~ 80 mm |
| `board.thickness_mm` | 16 | ★ board thickness | 10 ~ 20 mm |
| `board.y_mm` | −75 | y of the board centre (x = 0) | −100 ~ −50 mm |
| `pieces.ring_outer_mm` | 50 | ★ ring outer diameter | 45 ~ 55 mm |
| `pieces.ring_hole_mm` | 30 | ★ ring hole diameter (half of it is the placing tolerance) | 28 ~ 32 mm |
| `pieces.cross_mm` | 50 | ★ cross size, tip to tip along x and along y | 45 ~ 55 mm |
| `pieces.thickness_mm` | 10 | ★ ring and cross thickness | 8 ~ 12 mm |
| `pieces.source` | yellow or gold PLA prints of `files/stl/ring_*.stl` and `cross_*.stl` (1:1 from the simulation models) | how the rings and crosses are made or bought | text, ≤ 120 characters |
| `rings.spacing_mm` | 100 | ring row spacing, centre to centre | 90 ~ 110 mm |
| `rings.y_mm` | −250 | y of the ring row | −275 ~ −225 mm |
| `crosses.spacing_mm` | 100 | cross row spacing, centre to centre | 90 ~ 110 mm |
| `crosses.y_mm` | 200 | y of the cross row | 150 ~ 250 mm |
| `head_camera.model` | Orbbec Gemini 335L | head camera model | text, ≤ 40 characters |
| `head_camera.position_mm` | 0, −410, 543 | head camera position x, y, z | 3 numbers, mm |
| `head_camera.pitch_deg` | 30 | head camera pitch, down from horizontal, facing +y | 20 ~ 75° |
| `wrist_camera.model` | Intel RealSense D405 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | the YAM's stock wrist mount on link 6, at (0, 70, 73) mm in the link frame | how the wrist cameras are mounted | text, ≤ 80 characters |

Also required:
- a centred ring leaves at least 8 mm of its cell free on each side
- a centred cross leaves at least 8 mm of its cell free on each side
- the rings stand at least 30 mm apart at the start
- the crosses stand at least 30 mm apart at the start
- the ring row stays at least 20 mm clear of the board's near edge
- the cross row stays at least 100 mm clear of the board's far edge
- the outer rings stay within 40 mm of the line of an arm base (in x), within reach
