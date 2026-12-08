# Clear the blocker, recover and bank into the goal (real robot)

## Task
One real {{ robot.model }} arm stands at the edge of an air table (a puck floats on it, nearly without friction) and
holds an upright paddle. A puck waits in a cradle at the far end of the table; it is knocked towards the arm when a light
beam across the table is first broken. A blue blocker bar, free to slide sideways on a rail, stands in front of the
goal. In this order:
1. Touch the incoming puck with the paddle.
2. Strike it into the blocker bar hard enough to push the bar aside.
3. Let the puck slide back towards you by itself.
4. Strike it again so that it banks off the green rail, without touching the grey one, and crosses the goal line in
   front of the middle of the backstop while the bar is still pushed aside.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **Free**: the time since the paddle last touched the puck.
- **Blocker position**: how far the bar has slid along its rail (+y) from where it starts; **pushed aside** means more
  than 65 mm.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle touches the puck |
| 2 | the puck hits the blocker while free for at least 0.15 s, moving at 150 mm/s or faster just before the hit; after that the blocker is pushed aside |
| 3 | the puck's centre crosses the recovery line x = 160 moving towards −x, not touching the paddle and free for at least 0.15 s |
| 4 | the paddle touches the puck |
| 5 | since the paddle's last touch, the puck has hit the green rail while free for at least 0.1 s and has not touched the grey rail; it then crosses the goal line x = 460 moving towards +x, its centre between y = 5 and 115, not touching the paddle, with the blocker still pushed aside |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the paddle touches the blocker, at any time;
  - the puck touches the blocker while free for less than 0.15 s (pushed rather than struck) during state 2;
  - in state 5, the puck crosses the goal line after touching the grey rail, without the bank, while touching the
    paddle, or with the blocker back in the way;
  - the puck leaves the air table (over its edge);
  - any part of the robot touches anything other than the puck (the paddle may touch only the puck): the air table, a
    rail, the backstop, the blocker or its rods, the striker, the cradle, a beam post, the riser;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a sliding puck keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting steps,
  and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the puck is launched, as Robot
  Interface says; it cannot be launched again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the paddle back upright, near its start
  position, clear of the rails and the blocker.

## Robot Interface
The hand ({{ robot.gripper }}) holds the paddle's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the air table's top surface). `/spec` and the state use metres.
- **Robot**: base at (−300, −80, 0) on a riser beside the air table's −x edge, its mounting face level with the air
  table's surface, facing +x. At the start the paddle is upright, its axes along the world axes, its centre at
  (30, −200, 45) (lower edge 20 mm above the surface), and the gripper points straight down; the TCP (between the
  fingertips) is at (−90, −200, 85).
- **Paddle**: blue, 12 mm thick (its x) × 100 mm wide (y) × 50 mm tall (z), centred at its frame's origin; its striking
  faces are normal to its x axis. About {{ paddle.mass_g }} g with its adapter. A dark-grey adapter behind it (on its −x
  side) joins it to the hand: a short bridge from its back face to a post, and a horizontal bar 35 mm above its centre
  back to a grip block that the fingers hold. The paddle's frame is fixed to the hand: origin = TCP position +
  R · (0.12, 0, 0.04) m, where R is the rotation of the TCP quaternion; the paddle's x axis is the TCP's x axis and its
  z axis is opposite to the TCP's.
- **Puck**: orange, square, 44 × 44 mm, 24 mm tall, about {{ puck.mass_g }} g; it floats on the air table. At the start
  it rests in a cradle, its centre at (485, −115). {{ controller.release_delay_s }} s after the beam is first broken, a
  striker (a short pendulum behind the cradle) knocks it towards −x at about {{ puck.speed_mm_s }} mm/s along
  y = −115; it passes x = 230 about 1 s after the beam fired. Left alone it slides past the paddle's start and on
  towards the robot's base.
- **Cradle and striker**: the cradle is two low side walls (8 mm high, x 460 to 510, at y = −143 to −139 and −91 to
  −87); the striker's head (30 × 40 mm, 20 mm tall) hangs behind the puck from a pivot at (522, −115, 176), held by a
  post at (565, −155). After the shot the striker hangs still, its head at x = 507 to 537.
- **Blocker**: a blue bar 30 mm thick, 140 mm long, 64 mm tall (from 2 mm above the surface), turned −34.4° about z
  (its far end leans towards +x), its centre at (290, 60, 33). It hangs from a carriage on two steel rods along y; from
  its start, where a collar keeps it from moving towards −y, it slides on them towards +y with very little friction, up
  to 170 mm, where a foam pad stops it. The rods run at
  x = 270 and 310, z = 148, from y = −10 to 330, held from above by an aluminium beam (x 280 to 300, z 163 to 183) on a
  post at (290, 420).
- **Rails** (70 mm tall): the **green** return rail along y, x = −148 to −132, y = −65 to 135 (in front of the robot);
  the **grey** bank rail along x, x = 130 to 470, y = −238 to −222; the orange backstop along y, x = 510 to 530,
  y = −40 to 160. The goal line x = 460 (between y = 5 and 115) and the recovery line x = 160 are drawn on the surface.
- **Beam**: an invisible light beam along y, from (80, −400, 45) to (80, 380, 45), between two sensors on short black
  posts beyond the air table's edges. At the start every part of the robot is at x < 40.
- **Air table**: its top surface spans x −200 to 620 and y −360 to 340; it has no walls beyond the rails.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −250 to 300, y −400 to 250,
  z 68 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).
