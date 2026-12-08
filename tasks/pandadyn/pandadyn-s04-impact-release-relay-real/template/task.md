# Impact release, interception and passage relay (real robot)

## Task
One real {{ robot.model }} arm stands on a table and holds an upright paddle. On a raised deck beside it a small cue
ball waits at the top of a short launch ramp; it is let go when a light beam across the deck is first broken, and rolls
along the deck past the paddle. Next to the deck a ball rests in a sloping chute behind a gate; the gate's long tail
reaches across the deck. In this order:
1. Strike the rolling cue ball with the paddle.
2. Send it into the gate's tail so that the gate swings open and the ball rolls down the chute.
3. Once the ball has left the chute, hit it with the paddle through the passage between two walls.
4. Touch it again beyond the passage and stop it in the target circle.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). They look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle touches the cue ball after its launch |
| 2 | the cue ball hits the latch; the gate then opens beyond 26° (its tip's centre past x = −131); and within 1 s of that hit the ball has rolled past the gate's tip, clear of the gate, and rolls on down the chute at 0.4 m/s or more |
| 3 | after the ball has rolled down the chute, the paddle touches it while its centre is at x > 100 |
| 4 | the ball, not touching the paddle, is more than 105 mm into the passage and within 45 mm of its centre line (between the walls, past the line marked across the passage) |
| 5 | after the paddle has touched the ball again, the ball's centre is within 50 mm of the target (367, −437), it touches the table and moves slower than 35 mm/s, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the paddle touches the latch (its gate, tail, tip or post) at any time;
  - 1 s passes after the cue ball's first hit on the latch without state 2;
  - the cue ball or the ball leaves the table;
  - any part of the robot touches anything other than the cue ball and the ball (only the paddle may touch those two):
    the deck and its curbs, the launch ramp, the latch, the chute, the passage walls, the beam posts, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a rolling ball keeps rolling while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the cue ball is launched, as
  Robot Interface says; it cannot be launched again within the episode. Nothing in the scene moves before that.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the paddle back upright, near its start
  position, above the deck and clear of the beam posts and the launch ramp.

## Robot Interface
The hand ({{ robot.gripper }}) holds the paddle's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x to the robot's right; y forward, away from the robot;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (50, −150, 0) on the table top, facing +y. At the start the paddle is upright, its centre at
  (200, 150, 160), turned 11.5° about z (its striking faces normal to (0.980, 0.199, 0)); the gripper points straight
  down and the TCP (between the fingertips) is at (200, 150, 210).
- **Paddle**: blue, 12 mm thick (tool x) × 100 mm wide (tool y) × 50 mm tall (tool z), centred at the tool frame's
  origin; its striking faces are normal to the tool x axis. It hangs from a 14 × 14 mm dark-grey post on the tool z axis
  that rises from its top edge to a grip block held by the fingers; about {{ paddle.mass_g }} g in all. The tool frame
  is fixed to the hand: origin = TCP position + R · (0, 0, 0.05) m, where R is the rotation of the TCP quaternion; the
  tool's x axis is the TCP's x axis and its z axis is opposite to the TCP's. The fingers close along the paddle's width.
- **Deck**: blue, level, top at z = 97, from x = −330 to 450 and y = 20 to 210, on legs; 14 mm high curbs along its
  −x end (x = −330 to −318) and its +y edge (y = 204 to 210). Its −y edge and +x end are open.
- **Cue ball**: orange, {{ cue.diameter_mm }} mm, about {{ cue.mass_g }} g, hard (it has a steel core). At the start
  it rests at the top of the launch ramp, its centre at (430, 152, 121), against a latch finger.
  {{ controller.release_delay_s }} s after the beam is first broken the finger lifts and the cue ball rolls down the
  ramp and along the deck towards −x: it passes x = 328 at about 0.35 m/s, about 1.0 s after the beam fired, and,
  untouched, keeps rolling straight along y = 152.
- **Launch ramp**: grey, on the deck at its +x end, x = 360 to 450, y = 122 to 182, rising from the deck towards +x to
  11.5 mm, with two low guide ridges; the finger's servo sits in a dark-grey housing on its −y side (x = 418 to 448,
  y = 92 to 121, 40 mm high).
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, hard. At the start it rests in the chute
  against the gate, its centre at (−233, −60, 118).
- **Chute**: grey, straight, along x at y = −60: floor 60 mm wide inside, side walls 8 mm thick and 12 mm high; its
  floor's top falls from z = 120 at x = −300 to z = 12 at x = 50 (17°), where it ends just above the table.
- **Latch**: an orange gate on a vertical pivot at (−185, 0, 102), on a grey post. Its plate (12 mm thick, z = 102 to
  147) reaches 125 mm towards −y across the chute and ends in a tip block; a light tail (6 mm thick, z = 103 to 127)
  reaches 130 mm towards +y, over the deck. A small magnet holds the gate shut; a push towards −x on the tail swings the
  gate open (its tip towards +x), and the gate stays where the push leaves it.
- **Beam**: an invisible light beam along y at x = 200 and z = 125, from y = −10 to 240, between two black posts
  (20 × 20 mm, 140 mm tall) at its ends: 10 mm below the paddle's lower edge at the start.
- **Passage**: two orange walls, 20 mm thick, 130 mm long and 60 mm high, 90 mm apart inside. Their centre line starts
  at the entry (298, −233) and runs along (0.343, −0.939) (towards −y, 20° towards +x); the wall centres are at
  (372, −275) and (269, −313). A line across the passage, 105 mm from the entry, is marked on the table.
- **Target**: a circle of radius 50 mm around (367, −437), marked on the table.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −100 to 550, y −550 to 280,
  z 80 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).
