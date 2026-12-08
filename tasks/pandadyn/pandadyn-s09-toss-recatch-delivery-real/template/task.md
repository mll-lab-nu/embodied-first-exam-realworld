# Toss, recatch and delivery (real robot)

## Task
One real {{ robot.model }} arm stands on a riser at a table. A shallow cup, open on one side, is clamped to its
gripper on a long side bar, and a small ball lies in the cup. A box slides back and forth on a rail by itself. In this
order:
1. Hold the ball steadily in the cup.
2. Bring the cup to the launch point, the ball still in it.
3. Toss the ball straight up out of the cup with a real throw, the cup about level, so that it flies free.
4. Move the cup sideways and catch the ball again as it comes down.
5. Drop the ball into the sliding box, so that it lies there, clear of the cup, while the box moves.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state), from which they compute the cup's frame as in Robot Interface.
- **In the cup**: the ball lies on the cup floor, inside the walls, and moves less than 5 mm relative to the cup.
- **Caught**: after flying free (touching nothing), the ball comes down into the cup from above, between its walls, and
  then stays in the cup for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the ball in the cup, for 1 s |
| 2 | with the ball in the cup, the cup's frame has passed within 25 mm of the launch point |
| 3 | the ball leaves the cup floor while it rises, with the cup's floor within 20° of level; it then flies free for at least 0.06 s, its centre rises at least 60 mm above the cup frame's height at state 2, and its bottom clears the cup's rim |
| 4 | the ball is caught, with the cup's frame more than 30 mm (horizontally) from where it was when the ball left it in state 3 |
| 5 | the ball lies in the box (on its floor, inside its walls), does not touch the cup, and the box is moving faster than 20 mm/s, all for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the ball falls on the table, the floor, the rail or anywhere but the cup or the box;
  - any part of the robot or the cup touches anything but the ball (the box, its rail, the riser or the table);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and the box keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the arm moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the cup back above its start position,
  level and well clear of the box and its rail.

## Robot Interface
The cup is clamped to the gripper's housing, and the gripper's fingers stay fully open for the whole trial: the
gripper is not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the arm; y to the arm's left; z up;
z = 0 at the table top). `/spec` and the state use metres.
- **Arm**: its base frame is at (−400, 0, 190), facing +x, on a grey riser block 200 × 200 mm that stands on the table
  (x −500 to −300, y −100 to 100, top at z = 190). At the start the TCP (the point between the open fingertips) is at
  (−336, 268, 250), with the gripper pointing straight down.
- **Cup**: blue, about {{ tool.mass_g }} g with its bar; a square tray, inside 120 × 120 mm, its floor 5 mm thick and
  its walls 5 mm thick and 15 mm high above the floor, with no wall on one side (the open lip). The cup's frame has its
  origin at the centre of the floor's top surface, z up out of the cup and x towards the open lip. A grey bar rises
  from the middle of the side wall on the cup's +y side (at right angles to the lip) and runs 400 mm sideways to the
  gripper, so the cup hangs 400 mm to the side of the TCP and 40 mm below it. The cup's frame is fixed to the hand: cup
  point = TCP position + R · (0.06, 0.40, 0.04) m, its z axis −R · (0, 0, 1) and its x axis R · (1, 0, 0), where R is
  the rotation of the TCP quaternion. At the start the cup is level, its centre at (40, 120, 210), its
  open lip facing the direction (0.5, 0.87, 0) (turned 60° from +x), its bar pointing back towards the arm.
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, not bouncy. At the start it lies on the cup
  floor against the middle of the wall opposite the open lip, its centre at about
  ({{ 40 - 0.5 * (60 - ball.diameter_mm / 2) }}, {{ 120 - 0.866 * (60 - ball.diameter_mm / 2) }}, {{ 210 + ball.diameter_mm / 2 }}).
- **Box**: blue, open at the top, inside 150 × 150 mm, walls 5 mm thick, its floor's top at z = 65 and its rim at
  z = 125, centred at x = 220. It slides along y on a grey rail by itself, back and forth along a sine: its centre's
  y = −250 + 200 · sin(2π t / 31.4 s), from y = −450 to y = −50, at most 40 mm/s, slowest at the two ends. It was
  started before the episode, so where it is in that cycle when you start is not fixed: watch it. It moves faster than
  20 mm/s while its centre is between y = −423 and y = −77.
- **Launch point** for the cup's frame (nothing marks it): (210, 211, 176), within 25 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −450 to 250, y −400 to 500,
  z 170 to 550; that row and the rest of the call are dropped (`meta.stopped` says why). The safe area does not keep
  the arm or the cup off the riser, the box or its rail.
