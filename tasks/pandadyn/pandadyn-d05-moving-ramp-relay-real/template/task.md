# Moving ramp relay (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table: the left one holds an open square cup with a ball in
it, the right one a straight open channel. Working together, in this order:
1. Pass the ball from the cup into the inlet half of the channel.
2. Let it run out of the channel's outlet end while the outlet is moving briskly, and catch it again in the cup after
   it has flown free.
3. Do this a second time with the channel held at a clearly different angle from the first time.
4. Put the ball into the raised basin.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the cup's centre, the channel's frame and the
outlet's speed as in Robot Interface.
- **Into the inlet half**: the ball, no longer touching the cup, touches the channel at more than 45 mm from the
  channel's middle towards its inlet end.
- **Moving exit**: the ball leaves the channel over its outlet end while that end moves at 100 mm/s or more.
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the ball goes from the cup into the channel's inlet half |
| 2 | it leaves by the outlet end with the outlet moving at 100 mm/s or more |
| 3 | the cup catches it |
| 4 | it goes into the channel's inlet half again, the channel turned by at least 17° (0.3 rad) from its orientation at state 1 |
| 5 | it leaves by the outlet end with the outlet moving at 100 mm/s or more |
| 6 | the cup catches it; then the ball lies in the basin, not touching the cup, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the outlet while the outlet moves slower than 100 mm/s, or leaves the channel any other way than
    over its outlet end;
  - the ball touches the table, the floor or any robot part other than the cup and the channel, or comes to rest
    anywhere but in the cup, the channel or the basin;
  - the arms touch each other; the cup and the channel touch each other or anything but the ball; any other robot part
    touches anything;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a rolling or flying ball keeps moving while you think.
  Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, bring the cup and the channel back level, near their start positions, with nothing in
  them.

## Robot Interface
Each hand ({{ robot.gripper }}) holds its tool by a grip block. The grippers stay closed on the tools for the whole trial
and are not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (the first 6 action values) has its base on the table top at (−360, −80, 0), facing +x; the
  right arm (the last 6) at (500, 140, 80), on an 80 mm riser block, facing −x. At the start both grippers point
  straight down; the TCPs (between the fingertips, on the tools' grip blocks) are at (−227, −152, 110) and
  (240, 120, 190).
- **Cup** (left): blue, about {{ cup.mass_g }} g, an open square box, inside 140 × 140 mm, walls 55 mm high and 5 mm
  thick, floor 5 mm thick. The cup frame (the centre of the floor's top surface, z up out of the cup) is fixed to the
  hand: cup position = TCP position + R · (0.12, 0, 0.04) m, cup orientation = TCP quaternion · (0, 1, 0, 0), where R
  is the rotation of the TCP quaternion. At the start the cup is level, its centre at (−150, −60, 70), turned 50° from
  +x towards +y (quaternion (0.90631, 0, 0, 0.42262); its adapter points away from the channel).
- **Channel** (right): grey, straight, open at both ends and on top, 280 mm long; its floor 72 mm wide and 8 mm thick
  between two walls 40 mm high and 8 mm thick; about {{ channel.mass_g }} g with its adapter. The channel frame is the
  centre of the floor's top surface: x along the channel (the +x end is the outlet, the −x half the inlet side), y
  across it, z up. A side adapter holds it at the middle of one wall: channel position = TCP position + R · (0.12, 0.20,
  0.04) m, channel orientation = TCP quaternion · (0, 1, 0, 0); its outlet end (the middle of the floor's outlet edge) =
  TCP position + R · (0.26, 0.20, 0.04) m. At the start the channel is level, across the table, its frame at
  (40, 0, 150), its outlet end towards −y at (40, −140, 150) (quaternion (0.70711, 0, 0, −0.70711)).
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, not bouncy. At the start it rests on the cup's
  floor, its centre at about (−146, −67, 89).
- **Basin**: an open blue box on four posts, inside 150 × 150 mm, its floor's top 80 mm above the table and its rim
  140 mm, centre at (−160, 300).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −450 to 150, y −350 to
  350, z 80 to 450, or the right TCP outside x −50 to 450, y −250 to 350, z 120 to 450; that row and the rest of the
  call are dropped (`meta.stopped` says why).
