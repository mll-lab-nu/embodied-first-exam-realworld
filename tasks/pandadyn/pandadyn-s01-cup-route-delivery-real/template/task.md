# Cup catch, route pour, rebound recatch and cart delivery (real robot)

## Task
One real {{ robot.model }} arm stands on a pedestal at the edge of a table and holds a square cup. A ball hangs in a
dropper high above the cup; it drops when a light beam beside the cup is first broken. Two level channels run along the
table beside the arm, each ending above a tilted rebound plate, and a small open cart slides to and fro on a rail in
front of the arm, started by the same beam. In this order:
1. Catch the falling ball in the cup.
2. Pour it into the channel farther from the arm, without it touching the nearer channel.
3. Let it roll along the channel by itself, drop off its end and bounce off the rebound plate below.
4. Catch it again in the cup while it is in the air.
5. Put it into the cart while the cart is moving, so that it rests there, clear of the cup.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **Catch**: the ball, after flying free (touching nothing) for at least 25 ms, drops into the cup from above, over
  its open top, and then stays in it, touching nothing but the cup, for 0.5 s.
- **In the cart**: the ball lies in the cart, touches nothing but the cart, and moves less than 5 mm relative to the
  cart, for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | a catch of the ball released by the dropper |
| 2 | the ball, no longer touching the cup, touches the floor of the farther channel (x = −140) with its centre at y > 120 |
| 3 | the ball, after rolling off that channel's low end, touches that channel's rebound plate with its centre at y < −100 and z > 235 |
| 4 | a catch of the ball after it left the rebound plate |
| 5 | the ball is in the cart, not touching the cup, for 1 s, while the cart moves at more than 20 mm/s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the ball touches the nearer channel (x = −300) between states 1 and 2;
  - the ball touches the table or the cup between states 2 and 3;
  - the ball falls to the table, or out of the scene, at any other time;
  - any part of the robot touches anything other than the ball (the cup may touch only the ball): the channels, the
    rebound plates, the dropper, the beam posts, the cart, its rail, the pedestal, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a rolling ball keeps rolling and the cart keeps moving while
  you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one
  control period of real time, often a little more (the robot service also records every step), so time the 30 s with
  a clock, not by counting steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the ball drops and the cart
  starts, as Robot Interface says; neither can be started again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the cup back level, near its start
  position, clear of the channels, the dropper and the cart.

## Robot Interface
The hand ({{ robot.gripper }}) holds the cup's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−550, 0, 300) on a 300 mm pedestal at the table's −x edge, facing +x. At the start the cup is
  level, its frame's origin at (−250, −320, 230), and the gripper points straight down; the TCP (between the
  fingertips) is at (−331, −231, 270).
- **Cup**: blue, square, closed on all four sides: inside 140 × 140 mm, walls 28 mm high and 5 mm thick; about
  {{ cup.mass_g }} g with its adapter. Its frame's origin is the centre of its inner floor's top surface (z up out of the
  opening, x and y along the walls). A dark-grey adapter on the cup's −x side joins it to the hand: a post at the middle
  of the −x wall (rising 13 mm above the rim, 6 mm into the cup) and a short bar back to a grip block that the fingers
  hold. The cup's frame is fixed to the hand: origin = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of
  the TCP quaternion; the cup's x axis is the TCP's x axis and its z axis is opposite to the TCP's. At the start the cup
  is turned −47.6° about z (cup frame quaternion (0.9151, 0, 0, −0.4032)): its +x wall faces away from the arm.
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, hard. At the start it hangs in the dropper, its
  centre at (−250, −329, 848); released, it falls straight down, about 0.34 s to the height of the cup's rim.
- **Dropper**: a grey tube, outside diameter 50 mm, from z = 833 to 893, its axis through (−250, −329), on a horizontal
  arm along y at z = 893 to 913 from a post at (−250, −620); a latch flap under the tube's lower end (z = 827 to 830)
  lets the ball fall {{ controller.release_delay_s }} s after the beam is first broken.
- **Beam**: an invisible light beam along y, from (−60, −540, 230) to (−60, −240, 230), between two black posts (20 × 20
  mm, 280 mm tall) at its ends. The cup's corner nearest +x is at x = −144 at the start.
- **Channels**: two grey U-channels along y, from y = 208 (closed by an end wall 70 mm high) to y = −100 (open):
  inside 100 mm wide, walls 45 mm high and 8 mm thick, floor top at z = 320 at the high end and 319 at the low end. Their
  centre lines are at x = −300 (the nearer one) and x = −140 (the farther one).
- **Rebound plates**: one under the low end of each channel, a grey steel plate 110 (x) × 130 mm, its top centre at
  (x, −148, 248) with x as its channel's, tilted 20° about x so that it faces −y and up; it bounces the ball back up
  towards −y.
- **Cart**: a blue open box, inside 150 × 150 mm, walls 5 mm, inner floor top at z = 80, rim at z = 140, on a sled that
  slides along x on a low rail at y = −360. Until the beam fires the cart stands still, its centre at (−298, −360). From
  the moment the beam fires (t = 0) its centre is at x = −298 + 200 sin(0.2 t) mm (t in s): it starts towards +x at
  40 mm/s, reaches x = −98 at about 7.9 s, and turns back.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −500 to 50, y −560 to 300,
  z 170 to 700; that row and the rest of the call are dropped (`meta.stopped` says why).
