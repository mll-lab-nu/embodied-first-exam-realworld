# Stack blocks (real robot): operator SOP

Site: `{{ site.name }}`. This task's scene, robot, objects and success criteria. The procedure shared by all tasks
(console buttons, trial steps, judging, hand-in) is in [docs/protocol/sop.md](https://github.com/mll-lab-nu/embodied-first-exam-realworld/blob/main/docs/protocol/sop.md).

## 1. Scene

| Layout, seen from above, with the x-y axes (IC-01) | The same scene in simulation (RoboDojo `stack_blocks`, head camera, seed 0; RoboDojo's ARX X5 arms) |
|---|---|
| ![Layout of IC-01, seen from above, with the x-y axes](files/images/layout_top_view.png) | ![The stack_blocks scene in simulation](files/images/scene_simulation.jpg) |

**Coordinate frame**
- Origin: on the table top, 450 mm forward (away from the arms) of the midpoint between the two arm bases.
- x to the right (from the left arm to the right arm), y forward, z up; z = 0 at the table top.
- Print `files/print/layout_sheets_A2_1to1.pdf` (two A2 pages, 100 % scale) and tape the two sheets to the table side
  by side, joined at x = 48 mm: the centre of the AprilTag on sheet 1 is the origin. The grid lines are 50 mm apart;
  the two thicker lines are the x and y axes. The sheets are the same for every site.

**Positions**

| Object | x (mm) | y (mm) | Tolerance |
|---|---|---|---|
| Left / right arm base (on the table top, facing +y) | {{ -robot.base_spacing_mm / 2 }} / +{{ robot.base_spacing_mm / 2 }} | −450 | ±1 mm |
| Cubes A, B, C (centres) | per IC, below | per IC, below | ±3 mm; edges parallel to the axes, ±3° |

**Initial conditions (IC)**: 10 in all (`files/ic_table.csv`); the trial sheet names the IC of each trial. IC-01 to
IC-03 are the simulation's layouts for seeds 0 to 2; IC-04 to IC-10 are drawn by the simulation's rule (x from −450 to
+450 mm, y from −250 to 0 mm, outside the box x −170 to +100 mm, y −230 to −100 mm), at least 80 mm apart and clear of
the tag. A, B, C are the three cubes in the order of the site table's `blocks.looks` ({{ blocks.looks }}).

| IC | Source | A: x, y (mm) | B: x, y (mm) | C: x, y (mm) |
|---|---|---|---|---|
| 01 | sim seed 0 | 244.3, −227.9 | 377.9, −169 | 322.8, −54.7 |
| 02 | sim seed 1 | 318.8, −57 | 215.1, −76.7 | −221.4, −71.2 |
| 03 | sim seed 2 | −430.6, −82 | 319.2, −39.8 | −235.6, −47.7 |
| 04 | real only | −315, −30 | 215, −15 | 405, −210 |
| 05 | real only | −150, −250 | 305, −145 | 180, −220 |
| 06 | real only | −425, −185 | 380, −155 | 205, −130 |
| 07 | real only | −440, −130 | −280, −205 | 75, −240 |
| 08 | real only | 150, −185 | 375, −70 | −435, −140 |
| 09 | real only | −300, −90 | 270, −195 | 380, −55 |
| 10 | real only | 165, −210 | 255, −75 | −355, −110 |

**Lighting and background**: diffuse LED, 500–900 lux at the table, 5000–6500 K. The table around the sheets matte and
not white. No people or screens in view, and no other objects in the cubes' colours.

**Setting the scene before every trial**
1. Check that both arms are at their start pose and stopped: {{ robot.home_pose }}.
   If not, return them there with the robot's own controls.
2. Take the cubes off the table. Check the sheets: flat, not shifted, taped at the corners and along the join.
3. Take the IC's card from `files/print/ic_cards_operator.pdf`. Place each cube with its centre on the card's
   coordinates, measured with a steel rule from the nearest grid lines, edges parallel to the grid (±3 mm, ±3°).
4. Compare the scene with the card's drawing. Replace a chipped or dented cube. Put the card out of every camera's view.


## 2. Robot

Any two-arm robot that meets the requirements below. Reference: two I2RT YAM arms with I2RT's linear_4310 parallel
grippers, as in the simulation.

| | Requirement | This site |
|---|---|---|
| Arms | two arms, each with at least 6 joints and a gripper; bases fixed on the table top as in section 1, both facing +y | {{ robot.model }}, {{ robot.mount }} |
| Grippers | open at least {{ blocks.size_mm + 15 }} mm; can pick up a {{ blocks.size_mm }} mm cube and set it down on another; each squeezes with 8–12 N, as the simulation's 12 N per finger (set and checked as in "Grip force setting" below) | {{ robot.gripper }}, {{ robot.gripper_spec }} |
| Reach | each arm reaches, gripper pointing down, from the table top to 200 mm above it, every point with y from −250 to 0 mm and x from its own side's edge (−450 or +450 mm) to 100 mm past the middle | |
| Control | joint position targets; the service's control period is the robot's | |
| State | the driver reports the group `tcp_pose` (each hand's pose in the frame of section 1); the robot service refuses to start without it | |
| Start pose | the same before every trial | {{ robot.home_pose }} |
| Safety | software joint limits per the maker's safe ranges; one workspace box per arm so that the fingers never go below the table top; an e-stop within the operator's reach | |

**Grip force setting.** The simulation limits each finger's drive to 12 N (`YAM_GRIP_FORCE_N` in Embodied First
Exam's `embodied_first_exam/benchmarks/robodojo/yam/rcb_robodojo.py`), so an object is squeezed with at most 12 N. On a
YAM driven through I2RT's SDK, set its gripper force limit to 12 N: `limit_gripper_force=12.0` instead of the 50.0 that
`get_yam_robot` passes (https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/get_robot.py#L610). The SDK turns this force F into a motor torque of
F × 0.096 m / 6.57 rad + 0.3 N m (https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L807-L818, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/utils.py#L924-L930, https://github.com/i2rt-robotics/i2rt/blob/efd1e43186abfc5a9659d8d50823dbc900198447/i2rt/robots/config/linear_4310.yml#L55-L61):
0.096 m is the jaws' whole stroke (both fingers together) over 6.57 rad of motor travel, so F is the squeeze between
the jaws, the force with which each finger presses on the object, the same quantity as the simulation's limit per
finger. The SDK applies the limit only once the gripper has stalled on an object, and it computes the torque from this
model (the 0.3 N m is its allowance for friction) without measuring the force. So check it, on each arm, before the
first trial of the day: close the gripper on a force gauge (a target narrower than the gauge); once steady it must read
8–12 N; if it does not, change `limit_gripper_force` until it does. On another gripper, set its force so that the same
check passes.

**Cameras** (part of the robot; the AI sees only these; 640 × 480 RGB; calibrated in the frame of section 1)

| Name | Mount | Position |
|---|---|---|
| `cam_head` | fixed bracket, {{ head_camera.model }} | ({{ head_camera.position_mm[0] }}, {{ head_camera.position_mm[1] }}, {{ head_camera.position_mm[2] }}) mm ±10, facing +y, pitched down {{ head_camera.pitch_deg }}° ±1° |
| `cam_left_wrist` / `cam_right_wrist` | on each wrist, {{ wrist_camera.model }} | {{ wrist_camera.mount }} |

## 3. Objects

| Object | Quantity | Specification | How to make / buy |
|---|---|---|---|
| Cubes A, B, C | 1 each | {{ blocks.size_mm }} mm cube (±0.5 mm), all three the same size; each a different solid colour or surface ({{ blocks.looks }}); matte; 20–250 g | {{ blocks.source }} |
| Table | 1 | top ≥ 1400 × 1100 mm, flat; matte, not white | lab's own |
| Layout sheets | 2 + 2 spare | A2, matte paper of at least 170 g/m² so that it lies flat; after printing, the scale bar must measure 200 ± 1 mm | print `files/print/layout_sheets_A2_1to1.pdf` at 100 % |
| IC cards | 1 set | A4, one page per IC | print `files/print/ic_cards_operator.pdf` |

## 4. Success

The judges watch two recordings, made by cameras that are never shown to the AI (≥ 1920 × 1080, ≥ 25 fps). Both look
horizontally at the start area (x −450 to +450 mm, y −250 to 0 mm); check at setup that neither arm at its start pose
hides any part of it.

| Camera | Position | Shows |
|---|---|---|
| W1 front, low | (0, +500, 60) mm ±20, horizontal, facing −y | the tower from the front: whether each cube rests on the one below; the left-right offsets |
| W2 side, low | (+750, −120, 60) mm ±20, horizontal, facing −x | the tower from the side: the front-back offsets |

They check the scene at the end of the trial, once the robot has stopped (the last frames of the recordings):

| Condition | Check |
|---|---|
| One tower | Order the three cubes by the height of their centres. The middle cube's centre is at most {{ blocks.size_mm / 2 }} mm (half an edge) from the bottom cube's centre horizontally, and at least 5 mm higher; the same for the top cube over the middle one. In practice: a tower of the three cubes, each resting on the one below. Order and turn of the cubes are not checked. |
| Arms back | Judged from the robot's record, not the video: each hand within 0.15 m of its start position on each of x, y and z, and within 20° of its start orientation: `python3 files/tools/arms_back_check.py <trial folder>` (reads the trial's `proprio.csv` and `spec.json`). The grippers may be open or closed. |

A tower whose cubes are clearly centred needs no measurement. For a borderline one, read the cubes' outlines in the
last frame of W1 and of W2 and run `python3 files/tools/tower_offset_check.py --edge {{ blocks.size_mm }} --w1 ... --w2 ...`
(the tool's help says which 8 pixel values to read from each camera).

**Failure**
- a cube falls off the table (press "Fail" at once);
- a condition above does not hold at the end of the trial.

A cube that falls onto the table, from a gripper or from the tower, is not a failure: the AI may pick it up again.
