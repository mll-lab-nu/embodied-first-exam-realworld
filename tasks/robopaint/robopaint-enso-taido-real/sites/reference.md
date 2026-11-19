# Site: reference

The task's values, the same for every lab; `scripts/make_task.py` fills them into `SOP.md` and `instruction.md` (slots
marked ★ go into the AI's prompt). Units are in the "allowed" column; the coordinate frame is in section 1 of the task
SOP. Only the task's author edits this file, then regenerates the task (docs/maintainers.md#tasks-and-checks).

| slot | value | description | allowed |
|---|---|---|---|
| `site.name` | reference | site id, e.g. mylab-franka-1 | text, ≤ 40 characters |
| `robot.model` | Franka Emika Panda (FER) | ★ arm model | text, ≤ 40 characters |
| `robot.gripper` | stock Franka Hand, closed on a printed brush adapter | ★ how the arm holds the brush | text, ≤ 80 characters |
| `robot.home_pose` | joints (0, 22.5, 0, -112.5, 0, 135, 45) deg +-0.5, gripper closed on the adapter | start pose, for the operator | text, ≤ 80 characters |
| `robot.notes` |  | ★ robot notes for the AI that /spec cannot express (reviewed) (may be empty) | text, ≤ 300 characters |
| `brush.tuft_mm` | 30 | ★ free tuft length | 25 ~ 35 mm |
| `brush.tip_below_flange_mm` | 180 | brush tip below the flange, along the flange axis | 170 ~ 190 mm |
| `brush.source` | large regular-script (大楷) brush, mixed hair (兼毫), ~9 mm at the ferrule | which brush | text, ≤ 120 characters |
| `paper.surface_z_mm` | 0.3 | ★ height of the main sheet's surface above the board top (measured) | 0 ~ 1.5 mm |
| `paper.kind` | smooth drawing or watercolour paper, 200-250 g/m2 | paper of the main and practice sheets | text, ≤ 80 characters |
| `dish.inner_diameter_mm` | 40 | ★ ink dish inner diameter | 40 ~ 56 mm |
| `dish.floor_mm` | 6 | ink dish inner floor above the paper surface | 4 ~ 8 mm |
| `dish.ink_mm` | 8 | ★ ink surface above the paper surface, at the ink line | 7 ~ 9 mm |
| `dish.rim_mm` | 12 | ★ ink dish rim above the paper surface | 9 ~ 12 mm |
| `cameras.model` | any fixed, calibrated RGB cameras | camera models | text, ≤ 60 characters |
| `cameras.canvas_height_mm` | 600 | canvas_cam height above the paper | 500 ~ 700 mm |

Also required:
- at least 1.5 mm of ink in the dish
- the dish rim at least 2 mm above the ink surface
