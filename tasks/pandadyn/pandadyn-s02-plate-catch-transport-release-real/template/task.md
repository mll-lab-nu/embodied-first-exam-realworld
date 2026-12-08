# Plate catch, transport and release (real robot)

## Task
One real {{ robot.model }} arm stands on a riser at a table and holds a flat square plate with no rim. A ball hangs in
a dropper above the plate; it drops when a light beam in front of the plate is first broken. A small open basin slides
to and fro on a rail beside the plate, started by the same beam. In this order:
1. Catch the falling ball on the plate and bring it to rest near the plate's centre.
2. Carry it on the plate through waypoint A, then waypoint B, without letting it roll off.
3. Bring it to rest near the plate's centre again.
4. Tip it from the plate into the basin while the basin is moving, so that it rests there, off the plate.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state), from which they compute the plate's centre as in Robot Interface.
- **On the plate**: the ball rests on the plate's top surface, inside its edges, touching nothing else.
- **Centred**: the ball's centre is within 35 mm of the plate's centre, seen from above (inside the 70 mm circle
  drawn on the plate), and the ball moves less than 5 mm relative to the plate, for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the ball, after falling free from the dropper, first touches the plate (nothing else before it) and stays on the plate |
| 2 | the ball is on the plate and centred |
| 3 | with the ball on the plate, the plate's centre has passed within 25 mm of A, then within 25 mm of B |
| 4 | after state 3, the ball is on the plate and centred again |
| 5 | the ball lies in the basin, does not touch the plate, and moves less than 5 mm relative to the basin, for 1 s, while the basin moves at more than 20 mm/s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the ball touches anything but the plate before state 1, or leaves the plate between state 2 and the tip into the
    basin, or lands anywhere but the basin;
  - any part of the robot touches anything other than the ball (the plate may touch only the ball): the dropper, the
    beam posts, the basin, its rail, the riser, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a rolling ball keeps rolling and the basin keeps moving while
  you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one
  control period of real time, often a little more (the robot service also records every step), so time the 30 s with
  a clock, not by counting steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the ball drops and the basin
  starts, as Robot Interface says; neither can be started again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the plate back level, near its start
  position, clear of the dropper and the basin.

## Robot Interface
The hand ({{ robot.gripper }}) holds the plate's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−250, 0, 160) on a 160 mm riser, facing +x. At the start the plate is level, its centre at
  (152, −15, 245), and the gripper points straight down; the TCP (between the fingertips) is at (32, −15, 285).
- **Plate**: a white square plate with no rim, 220 × 220 × 8 mm, about {{ plate.mass_g }} g with its adapter; a 70 mm
  circle is drawn around the centre of its top surface. A dark-grey adapter at the middle of the plate's −x edge (a post
  up from the edge and a short bar back to a grip block) joins it to the hand. The plate's centre (the centre of its top
  surface) is fixed to the hand: plate centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP
  quaternion; the plate's own x axis is the TCP's x axis and its top faces against the TCP's z axis.
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, hardly bouncing. At the start it hangs in the
  dropper, its centre at (135, −8, 346); released, it falls straight down.
- **Dropper**: a grey tube, outside diameter 50 mm, from z = 328 to 388, its axis through (135, −8), on a horizontal arm
  at z = 388 to 408 from a post at (400, −8); a latch flap under the tube's lower end (z = 325 to 328) lets the ball fall
  {{ controller.release_delay_s }} s after the beam is first broken.
- **Beam**: an invisible light beam along y, from (310, −250, 255) to (310, 250, 255), between two black posts
  (20 × 20 mm, 300 mm tall) at its ends. The plate's +x edge is at x = 262 at the start.
- **Basin**: a blue open box, inside 150 × 150 mm, walls 5 mm, inner floor top at z = 45, rim at z = 105, on a sled
  that slides along y on a low rail at x = 170. Until the beam fires the basin stands still, its centre at
  (170, −229). From the moment the beam fires (t = 0) its centre is at y = −229 + 200 sin(0.2 t) mm (t in s): it
  starts towards +y at 40 mm/s, reaches y = −29 at about 7.9 s, and turns back.
- **Goal points** for the plate's centre (nothing marks them): waypoint A (70, 80, 210) and waypoint B (180, 110, 200),
  each a sphere of radius 25 mm.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −150 to 350, y −450 to 300,
  z 140 to 500; that row and the rest of the call are dropped (`meta.stopped` says why).
