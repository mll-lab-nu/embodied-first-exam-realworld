# Reciprocal two-cup air relay (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table, each holding an open square cup. A ball waits in a
release holder high above the table. Working together, in this order:
1. Press the start button with the right cup; the holder drops the ball. Catch it in the left cup.
2. Send the ball flying freely through the air from the left cup to the right cup, which must be moving as it catches
   the ball.
3. Carry the ball in the right cup to the second transfer point and send it back through the air from there.
4. Catch it again in the left cup and drop it into the sliding cart while the cart is moving, so that it rests there.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each cup's centre as in Robot Interface.
- **Catch**: the ball drops into a cup from above after flying free (touching nothing) and stays in it.
- **Free flight**: the ball touches nothing, and at some moment of the flight its centre is more than 160 mm above the
  table.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the left cup catches the ball dropped by the holder |
| 2 | the ball leaves the left cup in free flight |
| 3 | the right cup catches it; as the ball drops in, the right cup's centre moves at 150 mm/s or more horizontally and is at least 40 mm from where it started |
| 4 | with the ball in it, the right cup's centre comes within 35 mm of the second transfer point |
| 5 | the ball leaves the right cup in free flight; its centre, when it last touches the cup, is within 35 mm horizontally of the second transfer point |
| 6 | the left cup catches it, then the ball lies in the cart, not touching the left cup, for 1 s while the cart moves (its centre within 85 mm of the middle of its stroke) |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball touches the table, the floor, the release holder or a robot part other than a cup, or lands anywhere but
    in a cup or the cart;
  - the right cup catches the ball while it moves slower than 150 mm/s, or the flight back starts more than 35 mm from
    the second transfer point;
  - the arms or cups touch each other; a cup touches anything but the ball and (the right cup's underside) the start
    button; any other robot part touches anything;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a falling or flying ball keeps moving while you think.
  Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- The start button: the holder drops the ball once, 0.3 s after the button is pressed down; pressing it
  again does nothing until the operator re-arms the holder. Only the right cup may press it.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, bring both cups back level, near their start positions, with nothing in them.

## Robot Interface
Each hand ({{ robot.gripper }}) holds a cup by its grip block. The grippers stay closed on the cups for the whole trial
and are not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (the first 6 action values) has its base at (−350, −120, 200), facing +x; the right arm (the
  last 6) at (350, 300, 200), facing −x. Each base stands on a 200 mm riser block on the table. At the start both
  grippers point straight down; the TCPs (between the fingertips, on the cups' grip blocks) are at (−100, −160, 290)
  and (220, 300, 200).
- **Cups**: blue, each about {{ cup.mass_g }} g, an open square box, inside 120 × 120 mm, walls 28 mm high and 5 mm
  thick, floor 5 mm thick. The cup frame (the centre of the floor's top surface, z up out of the cup) is fixed to the
  hand: cup position = TCP position + R · (0.12, 0, 0.04) m, cup orientation = TCP quaternion · (0, 1, 0, 0), where R
  is the rotation of the TCP quaternion. An adapter bar joins the cup's wall nearest the hand to the grip block. At the
  start both cups are level: the left cup's centre is at (20, −160, 250), its adapter towards −x; the right cup's at
  (100, 300, 160), turned 180° (adapter towards +x, its own base).
- **Ball**: orange, {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, not bouncy. At the start it sits in the
  release holder, its centre at (30, −65, 880). Dropped, it falls straight down and passes the height of the left
  cup's rim at its start height (z = 278) about 0.34 s after it leaves the holder, i.e. about
  0.65 s after the button is pressed.
- **Release holder**: a small grey box with a trapdoor at the end of a horizontal aluminium beam 900 mm above the
  table; the beam comes in from the −y side of the table along x = 30 and its post stands beyond the table's −y edge.
- **Start button**: a red push button, 60 mm across, on a grey box; its top at (100, 300, 110), 45 mm below the right
  cup's underside at the start. It needs about 5 mm of travel and a few newtons.
- **Cart**: an open blue box, inside 150 × 150 mm, walls 60 mm high, its floor's top 40 mm above the table, on a rail
  along x at y = −360. It slides back and forth along x all the time, driven by a motor: its centre moves between
  x = −250 and x = −50 (the middle of the stroke at x = −150), 100 mm each way, about once every 15.7 s, at most
  40 mm/s at the middle and slowing to a stop at each end (x = −150 + 100 · sin(2π t / 15.7 s)). Where it is in that
  cycle when you start is not fixed: watch it.
- **Second transfer point** (nothing marks it): (55, 135, 220), for the right cup's centre.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −350 to 250, y −450 to
  250, or the right TCP outside x −150 to 450, y −200 to 450, or either TCP outside z 120 to 650; that row and the
  rest of the call are dropped (`meta.stopped` says why). The beam of the release holder is above that.
