# Load, switch and recover (real robot)

## Task
One real {{ robot.model }} arm with an {{ robot.gripper }} stands at a table with two belts.
A short conveyor carries a small cube (the part) under the gripper; a wide, slow lane belt carries an open cart
towards a switch, a pivoting blade that sends the cart into one of two lanes. First press the start button with a
fingertip: it starts both belts. Then, in this order:
1. Grip the part with both fingers while it still rides the conveyor, and lift it about a hand's width.
2. Drop it into the moving cart and let go, without stopping the cart.
3. Before the cart reaches the switch, push the switch over with a finger so that it sends the cart into the lane
   nearer to you; it must stay there.
4. Let the switch turn the cart into that lane.
5. Grip the part again, lift it out of the cart and hold it up, clear of the cart, before the cart runs far down the
   lane.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and three more that you never see) and from the
robot's own record of its TCP and gripper (the `tcp_pose` and `joint_pos` states).
- **Gripped**: both fingers hold the part.
- **The cart's centre** is the middle of its floor's top surface; the judges read its y against marks on the near
  lane's outer guide.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the part is gripped while it still rides the conveyor (its centre not yet past the conveyor's end); then, still gripped, its centre is above z = 200 |
| 2 | the part is let go (no finger touches it) and lies in the cart, while the cart moves with the belt |
| 3 | after state 2, a finger touches the blade or its handle; then the blade stands turned by at least 29° (0.5 rad) with its tip towards +x, and stays still there, while the cart's centre is still before y = 105 |
| 4 | the cart has touched the blade and passed it on its −x side, into the near lane; its centre is past y = 230 |
| 5 | after state 4, for 1 s: the part gripped, its centre at least 100 mm above the cart's floor (z ≥ 145), not touching the cart; the cart's centre still before y = 430 |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged, but hold state 5 for at least 1 s before you call `/finish` or let go.

- **Failure**:
  - the cart touches the blade, or its centre passes y = 105, before state 3;
  - before state 4, the cart stops moving with the belt (held, pushed back or blocked) for more than 0.1 s;
  - after state 2, the part falls out of the cart onto the belt or the table before state 5;
  - the cart's centre passes y = 430 before state 5 is complete;
  - any part of the robot touches anything but the start button's cap, the part, the cart, and the blade with its
    handle (only the fingers may touch those);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and the belts keep running while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- The belts start when the start button is pressed, and stop 40 s later; nothing else starts them. The 30 s count
  from the robot's first motion (the arm's or the gripper's), not from the press.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles, and the
  gripper opens fully on the way, so anything it holds falls; if the safe area stops that move, the whole trial is
  void. Before you call it, put the part down, open the gripper and lift the hand to z = 200 or higher.

## Robot Interface
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−290, 60, 0) on the table top, facing +x. At the start the TCP (between the fingertips, 130 mm
  beyond the flange) is at (−130, −130, 200), the gripper pointing straight down, the fingers closing along y and
  fully open (94 mm). The gripper value is the opening between the fingers in m; a target narrower than the part grips
  it with the gripper's own force (up to about 50 N, the default force limit of I2RT's SDK; I2RT publishes no rated
  gripping force).
- **Part**: an orange cube, {{ part.size_mm }} mm, about {{ part.mass_g }} g. At the start it rests on the conveyor,
  its centre at (−160, −180, {{ 115 + part.size_mm / 2 }}).
- **Conveyor**: a grey belt 80 mm wide along y, its centre line at x = −160, its top at z = 115, from y = −255 to its
  end at y = −5. From the press of the start button it carries the part towards +y at about
  {{ belts.part_speed_mm_s }} mm/s: the part's centre reaches the end about {{ 175 / belts.part_speed_mm_s }} s later,
  and the part falls off. The conveyor's frame fills x −210 to −110, y −270 to 10, from z = 80 up to the belt; it
  stands on two legs at (−230, −260) and (−230, −60).
- **Lane belt**: a wide flat belt, its top at z = 30, from x −170 to 170 and y −500 to 560, between two side guides
  (inner faces at x = ±170, tops at z = 70). From the press it runs towards +y at about {{ belts.lane_speed_mm_s }} mm/s
  and carries the cart.
- **Cart**: a blue open box, outside 140 (x) × 120 (y) mm, walls 5 mm, its floor's top at z = 45 and its walls' tops
  at z = 57, about {{ cart.mass_g }} g, loose on the belt. Its centre starts at (0, −410, 45). Two guide walls (inner
  faces at x = ±75, y −320 to −120, tops at z = 70) keep it in the middle of the belt; from y = −120 on it runs free.
- **Switch**: a yellow blade, 140 mm long and 12 mm thick, from z = 32 to 58, which turns about a vertical axis at
  (0, 300) at its downstream end. At the start it is straight along y, its tip at (0, 160). An orange handle block,
  32 (x) × 24 (y) mm, its top at z = 82, sits on the tip. The blade turns stiffly (it stays where it is pushed), at
  most 34° (0.6 rad) either way, against stops at its axis. With its tip turned towards +x it sends the cart into the
  near lane (−x); straight, it stops the cart at its tip.
- **Lanes**: beyond the axis a divider (x −6 to 6, y 312 to 560, top at z = 70) splits the belt into the near lane
  (x −170 to −6) and the far lane (x 6 to 170); a bar across the belt at y = 560 stops the cart. The marks on the near
  lane's outer guide are at y = 105, 230 and 430.
- **Start button**: a black 20 mm square post at (−235, −160) with a red round cap, 30 mm across, on top, its top at
  z = 140. Pressing the cap down about 3 mm (with less than 3 N) starts the belts.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −260 to 120, y −450 to 450,
  z 50 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).
