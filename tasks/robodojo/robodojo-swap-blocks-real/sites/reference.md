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
| `blocks.size_mm` | 35 | ★ block edge length | 30 ~ 40 mm |
| `blocks.source` | matte red PLA print of `files/stl/block_35mm_cube.stl`, 100 % infill; or painted hardwood cubes | how the blocks are made or bought | text, ≤ 120 characters |
| `mats.diameter_mm` | 80 | ★ mat diameter | 75 ~ 90 mm |
| `mats.thickness_mm` | 5 | ★ mat thickness | 3 ~ 8 mm |
| `mats.source` | 80 mm unfinished wooden craft discs, 5 mm; or print `files/stl/mat_80mm_disc.stl` in wood-fill PLA | how the mats are made or bought | text, ≤ 120 characters |
| `button.cap_diameter_mm` | 60 | ★ button cap diameter | 40 ~ 70 mm |
| `button.height_mm` | 55 | ★ height of the cap's top above the table | 25 ~ 70 mm |
| `button.travel_mm` | 4 | ★ the cap's travel, top to bottom | 2 ~ 12 mm |
| `button.source` | 60 mm dome arcade button with microswitch, in a low printed or wooden box | the button and its housing | text, ≤ 120 characters |
| `button.logger` | Arduino Nano clone, USB, `files/tools/press_button/press_button.ino` | the press logger board and firmware | text, ≤ 100 characters |
| `head_camera.model` | Orbbec Gemini 335L | head camera model | text, ≤ 40 characters |
| `head_camera.position_mm` | 0, −410, 543 | head camera position x, y, z | 3 numbers, mm |
| `head_camera.pitch_deg` | 30 | head camera pitch, down from horizontal, facing +y | 20 ~ 75° |
| `wrist_camera.model` | Intel RealSense D405 | wrist camera model | text, ≤ 40 characters |
| `wrist_camera.mount` | the YAM's stock wrist mount on link 6, at (0, 70, 73) mm in the link frame | how the wrist cameras are mounted | text, ≤ 80 characters |
| `top_camera.height_mm` | 1000 | judges' top camera W1: height of its lens above the table | 800 ~ 1600 mm |

Also required:
- a block centred on a mat does not overhang it, at any turn (2 mm to spare at its corners)
- a block whose centre is 22 mm off the mat's centre still rests on the mat
- the button's cap stands at least 15 mm clear of the middle mat
- the head camera stands behind the work area (y ≤ −300 mm) and at least 350 mm above the table
