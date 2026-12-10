# Swinging load transit and dock (real robot)

## Task
One real {{ robot.model }} arm with its {{ robot.gripper }} stands on a riser at a table.
A carrier rests on two small ledges just under the gripper's open fingers: a short bar with a pendulum (a rod ending in
a ball) hanging from a hinge under the bar's centre. At the start the pendulum hangs still. In this order:
1. Lower the hand onto the bar, grip the bar at its centre with both fingers, lift it off the ledges and let the
   pendulum settle.
2. Carry the carrier, still gripped, past a block obstacle so that the bar's centre passes through waypoint A. Neither
   the carrier nor the pendulum may touch the obstacle.
3. Stop the bar's centre at waypoint B.
4. Cancel the swing that the stop causes: let the pendulum settle again.
5. Lower the carrier slowly until the ball rests on the floor of a small open box (the dock), near its centre, with
   the pendulum settled and the bar still gripped.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). The bar's centre is taken to be the TCP, so close the gripper with the
TCP at the bar's centre, (−30, −140, 360).
- **Gripped**: both fingers hold the bar at its centre mark (±10 mm), closed with the TCP within 2 mm of the bar's
  centre height (z = 360), and the bar does not slip.
- **Settled**: the rod stays within ±2° of hanging straight down from the hinge, relative to the bar (the ball within
  ±5 mm), for 1 s.
- **Speed**: displacement over the last 50 ms, divided by 50 ms.

The judges look for these five states, in this order, with the bar gripped in all of them:

| State | Condition |
|---|---|
| 1 | the carrier is off the ledges (touching neither) and settled |
| 2 | the bar's centre has passed within 35 mm of A |
| 3 | the bar's centre is within 35 mm of B and slower than 25 mm/s, for 0.2 s |
| 4 | after state 3, settled again |
| 5 | the ball rests on the dock floor: the bar's centre within 3 mm of z = {{ 15 + pendulum.ball_diameter_mm / 2 + pendulum.length_mm + 12 }} and within 35 mm of the dock's centre (horizontally), for 0.5 s; settled |

The cameras cannot see the ball touch the dock floor, so state 5's height is judged from the robot's record. The task
succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not judged, but
hold state 5 for at least 0.5 s before you call `/finish`, open the gripper or lift.

- **Failure**:
  - the carrier slips out of the fingers or falls; the bar's centre goes below z = 160 at any time;
  - the carrier or the pendulum touches the obstacle;
  - any part of the robot touches the pendulum, the ledges or their posts, the obstacle, the dock or the table (only
    the fingers may touch anything, and only the bar);
  - near the dock (the ball's lowest point below the rim, its centre within {{ 57 + pendulum.ball_diameter_mm / 2 }} mm in x
    and {{ 55 + pendulum.ball_diameter_mm / 2 }} mm in y of the dock's centre), the bar's centre or the ball moves faster than
    50 mm/s;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a moving pendulum keeps swinging while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion (the arm's or the gripper's). On `/reset` the robot moves to
  its start pose with all joints together, on a straight line in joint space at half the speed limits, with no regard
  for obstacles, and the gripper opens to 40 mm on the way, so anything it holds falls; if the safe area stops that
  move, the whole trial is void. Before you call it, lower the carrier until the ball rests on the dock floor or on the
  table, open the gripper, and lift the hand at least 100 mm.

## Robot Interface
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arm**: its base frame is at (−300, 0, 280), facing +x, on a grey riser block 200 × 200 mm that stands on the
  table (x −400 to −200, y −100 to 100, top at z = 280). At the start the TCP (the point between the fingertips, 130 mm
  beyond the flange) is 50 mm straight above the bar's centre, at (−30, −140, 410), with the gripper pointing straight
  down; the fingertips reach about 17 mm below the TCP, so they are about 24 mm above the bar. The fingers close along y
  and start 40 mm apart: lowered 50 mm, they are around the 30 mm wide bar. The gripper value is the opening between
  the fingers (0 to 94 mm); a target narrower than the bar grips it with a steady force.
- **Carrier**: a blue-grey bar, 120 × 30 × 18 mm, about {{ carrier.bar_mass_g }} g, its long side along x; a black line on
  both side faces marks its centre. The hinge axle runs along y, 12 mm below the bar's centre. The pendulum,
  about {{ pendulum.mass_g }} g, is a grey 12 mm square rod ending in an orange ball {{ pendulum.ball_diameter_mm }} mm across;
  the ball's centre is {{ pendulum.length_mm }} mm below the hinge. It swings freely, only along the bar's length.
  The carrier is fixed to nothing: if the fingers let go, it falls.
- **Ledges**: two thin ledges, tops at z = 351, under the bar's two ends (x −87 to −79 and 19 to 27, y −222 to
  −132), each on a post at y = −215.
- **Obstacle**: an orange box, x 40 to 120, y −60 to 60, z 0 to 110.
- **Dock**: a blue open box, inside x 18 to 122 and y 140 to 240 (centre (70, 190)), walls 5 mm, floor top at z = 15,
  rim at z = 70. With the ball resting on its floor and the pendulum hanging straight, the bar's centre is at
  z = {{ 15 + pendulum.ball_diameter_mm / 2 + pendulum.length_mm + 12 }}.
- **Waypoints** for the bar's centre (nothing marks them): A (−50, 40, 380) and B (0, 150, 370), each a sphere of
  radius 35 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −250 to 250, y −300 to 350,
  z 150 to 600; that row and the rest of the call are dropped (`meta.stopped` says why). The safe area does not keep
  the arm off the riser.
