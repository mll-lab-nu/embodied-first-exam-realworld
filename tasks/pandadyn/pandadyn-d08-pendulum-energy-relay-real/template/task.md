# Pendulum energy relay (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table, each with a flat paddle fixed to its hand; between
them a pendulum hangs still from a stand. Working together, in this order:
1. Push the pendulum with the left paddle so that it swings out towards the right arm.
2. Catch it with the right paddle while it still swings fast, and brake it almost to a stop.
3. Push it back with the right paddle so that it swings out towards the left arm.
4. Touch it again with the left paddle.
5. Let it hang still, straight down, the right paddle no longer touching it.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each blade's centre as in Robot Interface.
Angles are the rod's angle from hanging straight down, seen from the side; the ball's centre is 220 mm below the hinge
axis, so 1° moves it about 3.8 mm sideways.
- **Touch**: a paddle's blade touches the pendulum's rod or ball.
- **Pushing**: at the touch, the paddle's blade centre moves faster than 30 mm/s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the left paddle, pushing, touches the pendulum; after that the rod swings beyond 10.3° towards the right arm (+x) |
| 2 | the right paddle starts touching the pendulum while it still swings fast (its ball travelled at least 22 mm in the 0.1 s before), the left paddle not touching it; within 0.5 s of that first touch, with the right paddle touching and the left one not, the ball slows below 0.1 m/s with the rod within 6° of hanging straight down |
| 3 | the right paddle, pushing, touches the pendulum; after that, the right paddle no longer touching it, the rod swings beyond 6.9° towards the left arm (−x), still moving outwards |
| 4 | the left paddle touches the pendulum |
| 5 | the rod within 3.2° of hanging straight down, its ball moving less than 3 mm in any 0.1 s, the right paddle not touching the pendulum (the left one may), for 1 s |

In state 2, if the 0.5 s pass, or the left paddle touches the pendulum before the brake is complete, only a new first
touch of the right paddle (after it has lost contact) counts. The task succeeds when state 5 is complete within 30 s of
the first motion. What the robots do after that is not judged.

- **Failure**:
  - a paddle touches anything but the pendulum's rod and ball (the stand, its axle or bearing block, the angle board,
    the table, the other paddle); any other part of a robot touches anything; the arms touch each other;
  - the pendulum comes off its axle, or the stand moves;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a swinging pendulum keeps swinging while you think. Run
  the whole sequence from one program, without long pauses between calls. A step takes at least one control period of
  real time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if the safe area stops that move, the whole trial is void. Before you call it, bring both paddles back near
  their start positions, clear of the pendulum. The operator then stops the pendulum and lets it hang still.

## Robot Interface
Each hand ({{ robot.gripper }}) carries a paddle, fixed rigidly to the gripper's housing by a bracket. The grippers
stay fully open around the paddles' adapters for the whole trial: their action values (the 7th and the 14th) are
ignored.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base at (−360, −150, 0), facing +x; the right
  arm (`yam-1`, the last 7) at (600, 150, 0), facing −x. At the start both grippers point straight down; the TCPs
  (between the fingertips) are at (−160, −20, 140) and (400, 20, 140).
- **Paddles**: each a flat blue blade, 12 mm thick, 140 mm wide and 50 mm tall, joined to the hand by a grey adapter
  (a 12 mm square bar between the fingertips, a short post and a bridge to the blade's back face); about
  {{ paddle.mass_g }} g each with its bracket. The blade centre is fixed to the hand: blade centre = TCP position +
  R · (0.12, 0, 0.04) m, where R is the rotation of the TCP quaternion. The blade's faces are normal to the TCP's x
  axis and its width runs along the TCP's y axis (the fingers' closing direction). At the start both blades stand
  upright, facing each other, faces normal to x: the left blade's centre at (−40, −20, 100), the right one's at
  (280, 20, 100).
- **Pendulum**: a grey rod, 18 mm square, hangs from a hinge axis along y at x = 120, z = 320; an orange ball,
  {{ pendulum.ball_diameter_mm }} mm, sits on its end, its centre 220 mm below the axis; together about
  {{ pendulum.mass_g }} g. It swings freely on ball bearings, along x only, in the plane y = 0. At the start it hangs
  still, its ball's centre at (120, 0, 100).
- **Stand**: an aluminium post at (120, 160), from the table up to z = 340, carries an arm along y at z 340 to 360,
  from y = 170 to 14; under the arm's end a bearing block (x 100 to 140, y 14 to 44, z 300 to 340) holds the axle,
  which runs from y = −12 to 52. A flat board with printed angle lines stands upright behind the pendulum, its front
  face in the plane y = 146 (x −28 to 268, z 10 to 430). All of these are off limits.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −250 to 80 or the right
  TCP outside x 160 to 500, or either TCP outside y −60 to 60 or z 90 to 220; that row and the rest of the call are
  dropped (`meta.stopped` says why). If the two TCPs come closer than 300 mm, the driver stops both arms and the
  episode ends as a failure.
