# Lever launch, catch and reload (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table. The left arm carries a mallet, the right arm an open
cup with a ball in it. Between them stands a launcher: a lever with a small basket at one end and a sprung strike pad on
a side arm. Beside it a box slides back and forth on a rail by itself. Working together, in this order:
1. Pour the ball from the cup into the launcher's basket, then move the cup well clear of the launcher.
2. Strike the pad (or the lever) with the mallet so that the ball flies up out of the basket.
3. Catch the ball in the cup.
4. Load it into the basket again and move the cup clear again.
5. Launch it again with the mallet.
6. Get the ball into the sliding box while the box is moving, and let it ride there.

The mallet must never touch the ball. All six must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute where the cup is.
- **Load**: the ball rests in the basket, not touching the cup, with the lever lying on its rest stop (level), for 0.5 s.
- **Clear**: the cup's floor centre (the cup point, Robot Interface) is more than 160 mm from the clear point
  (0, 0, 180), 38 mm above the centre of the basket's floor.
- **Launch**: the mallet strikes the strike pad or the lever, and the ball flies up free of everything, its centre
  rising above z = 200 (about 40 mm above where it rests in the basket).
- **Catch**: after a launch, the ball drops into the cup from above its rim, without touching the table on the way, and
  stays in the cup (it may roll inside) for 0.5 s.

The judges look for these six states, in this order:

| State | Condition |
|---|---|
| 1 | a load; after it, the cup clear |
| 2 | after state 1: a launch |
| 3 | a catch |
| 4 | a load again; after it, the cup clear |
| 5 | after state 4: a launch |
| 6 | the ball lies in the sliding box (inside its walls, on its floor, moving with the box) while the box moves faster than 20 mm/s, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the mallet touches the ball, at any time;
  - the cup touches anything but the ball, the lever and the strike pad (for example the launcher's stand, the sliding
    box or the table); the mallet touches anything but the lever and the strike pad; any other part of a robot touches
    anything; the two arms or their tools touch each other;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a flying ball keeps flying and the box keeps sliding while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- The sliding box runs all the time, from before the episode starts; where it is in its cycle when you start is not
  fixed. Watch it on the cameras: your 30 s start only at your first motion, so you may watch the box before you move.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if that move would leave the safe area it is stopped and the whole trial is void. Before you call it, bring the
  cup back level, near its start, and lift the mallet clear of the launcher, near its start.

## Robot Interface
Each arm's tool is screwed to the housing of its gripper ({{ robot.gripper }}), and the tool's adapter runs
between the open fingers. Both grippers stay fully open for the whole trial: the driver ignores the two gripper values of your
action (send any value from 0 to 0.094).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base at (−220, −280, 100), on a block that rises
  100 mm above the table, facing +x; the right arm (`yam-1`, the last 7) at (480, 260, 0) on the table, facing −x. Each
  TCP is between its fingertips, 130 mm beyond the flange; the fingers close along the TCP's y axis. At the start both
  TCPs point straight down (TCP x along world +x for the left arm, −x for the right) at (40, −300, 295) and
  (260, 160, 200).
- **Mallet** (left arm): a solid block, 50 × 50 × 30 mm (along the tool's x, y, z), about 200 g with its adapter. Its
  centre is fixed to the hand: mallet centre = TCP position + R · (0.12, −0.13, 0.075) m, where R is the rotation of the
  TCP quaternion; with the TCP pointing straight down the mallet hangs 120 mm ahead of the TCP, 130 mm to its +y side
  and 75 mm below it, its faces along the world axes. The adapter: from between the fingers a 12 mm square post goes
  down to 29–41 mm above the mallet's centre, a bar runs forward from there to above the mallet, a cross bar runs along
  y, and a short post comes down onto the mallet's top near its −y edge. At the start the mallet's centre is at
  (160, −170, 220).
- **Cup** (right arm): an open-top square cup, inside 140 × 140 mm, walls 55 mm high and 5 mm thick, 5 mm floor, about
  200 g. The cup point (the centre of its inside floor) = TCP position + R · (0.12, 0, 0.04) m: with the TCP pointing
  straight down the cup is level, 120 mm ahead of the TCP and 40 mm below it. The adapter enters at the middle of the
  cup's back wall (the wall nearer the right arm's base): a 12 mm wide post stands 6 mm inside the wall from the floor up
  to 35 mm, and a bar sticks 12 mm into the cup 29–41 mm above the floor. At the start the cup point is at
  (140, 160, 160), level, and the ball lies on the cup's floor near its centre.
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, not bouncy.
- **Launcher**: a lever, about {{ lever.mass_g }} g, turning on a hinge whose axis runs along y through (120, 0, 130).
  At rest it lies level on its rest stop; struck, its strike side goes down and its basket side flies up, until it
  lands on a rubber stop at about 1.2 rad. The beam is 50 mm wide and 16 mm thick and runs from x = 0 to x = 180. At its
  −x end sits the basket: inside 54 × 54 mm, walls 12 mm high above its floor, its floor's top centre at (0, 0, 142)
  (a resting ball's centre is at about z = 160). A strike arm, 36 mm wide, runs from the beam at x = 142 to 178 along −y
  to y = −105; above its end, the strike pad (36 × 50 mm, 12 mm thick, red) sits on a spring, its top at z = 181,
  centred at (160, −105); pushed down it gives about 30 mm before it presses on the arm. The stand under the hinge (a
  pedestal on the table at about x 88 to 146, y −26 to 26, with a 130 × 130 mm foot plate) is not part of the lever.
- **Sliding box**: green, open-top, inside 150 × 150 mm, walls 60 mm high and 5 mm thick, floor top at z = 25,
  centred on x = 280. It runs along y on a rail by itself, all the time: its centre's y = −30 + 200 · sin(φ) mm, the
  phase φ growing at 0.2 rad/s (one cycle in 31.4 s, at most 40 mm/s, at the middle of its travel). It moves faster than
  20 mm/s while its centre is between y = −203 and y = 143 (two red marks beside the rail). Its rail lies on the table
  along x = 280 from y = −360 to 300, with the drive at the −y end.
- **Clear point**: (0, 0, 180); after each load the cup point must get more than 160 mm away from it.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −60 to 200, y −400 to −100,
  z 190 to 450, or the right TCP outside x −150 to 350, y −20 to 350, z 120 to 450; that row and the rest of the call
  are dropped (`meta.stopped` says why). If the two TCPs come closer than 250 mm, the driver stops both arms and the
  episode ends as a failure.
