# Moving fixture unlock (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table. A small fixture with a ball locked inside stands on
a post; the right arm carries a square peg. Working together, in this order:
1. Grip the fixture by its handle with the left gripper and lift it off its stand.
2. While the fixture is still moving, push the peg into the fixture's socket.
3. Press the latch button inside the socket down with the peg until the gate opens.
4. Pull the peg back out, the left hand still holding the fixture.
5. Let the ball run out of the outlet into the top of the chute, down the chute and into the basin at its foot.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their joints and TCPs, from which they compute the peg's tip and, while the left gripper holds it, the
fixture's position.
- **Gripped**: both left fingers hold the fixture by its handle (or its body), not by the latch.
- **Depth**: how far the peg's tip is below the socket's mouth.
- **Lined up**: at the moment the ball's centre passes the outlet, the outlet point lies over the first 60 mm of the
  chute's floor (measured down the chute from its upper end), within 8 mm of the chute's centre line and at most
  70 mm above its floor, and the fixture's channel points down the chute (within 15°, seen from above).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the fixture gripped, off its stand, its origin more than 18 mm from where it started, and moving |
| 2 | the fixture gripped and moving (faster than 3 mm/s), the peg's tip within 5 mm of the socket's axis at a depth of 10 to 35 mm, for 0.3 s |
| 3 | the peg presses the latch button down by more than 17 mm, so that the gate is open |
| 4 | the peg's tip more than 15 mm above the socket's mouth, the peg not touching the latch, the fixture still gripped |
| 5 | the ball, having left the fixture through the outlet while lined up, touches the chute after state 4, and then lies in the basin, at rest, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the ball leaves the fixture other than through the outlet while lined up (over a wall, over the top, or while the
    outlet is not lined up);
  - the fixture is dropped, or its origin goes below z = 40 at any time;
  - a finger touches the latch; the peg touches anything but the fixture, its latch and the ball; any other part of a
    robot touches anything (the stand, the chute, the basin and the table included); the arms touch each other;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a rolling ball keeps rolling while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and the left gripper opens to its start opening as the move begins (whatever it holds falls); if the safe area
  stops that move, the whole trial is void. Before you call it, set the fixture down (on its stand or on the table),
  let go of it, and raise the peg well above the fixture.

## Robot Interface
The left gripper ({{ robot.gripper }}) has no tool; its value in the action is the opening between its fingertips.
The right gripper carries the peg, fixed to the gripper's housing; the peg's adapter runs between the open fingers.
That gripper stays fully open for the whole trial: the driver ignores the right gripper value of the action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−400, −20, 0), facing
  +x; the right arm (`yam-1`, the last 7) stands on a 150 mm riser, its base at (360, 300, 150), facing −x. At the
  start both grippers point straight down. The left TCP (between the fingertips) is at (−172, −50, 185), its fingers
  closing along y and open 32 mm, 26 mm above the top of the fixture's handle. The right TCP is at (80, 250, 320).
- **Peg** (right tool): a square rod, 16 × 16 mm, 70 mm long, hanging straight down when the gripper points down.
  Its tip = TCP position + R · (0.12, 0, 0.09) m, where R is the rotation of the right TCP quaternion; at the start the
  tip is at (80, 130, 230) and the peg's top at (80, 130, 300). A 12 mm bar joins the peg's top to the hand, between
  the open fingers.
- **Fixture** (about {{ fixture.mass_g }} g with its latch): its frame has its origin at the centre of the channel
  floor's top surface, x towards the outlet, z up. A channel 56 mm wide between two walls 12 mm thick and 45 mm high
  (x −68 to 68); its floor runs from x −70 to 20 and ends at the outlet. Behind it, a stem carries the handle, a block
  16 mm along x, 34 mm along y and 39 mm tall (x −120 to −104, from the floor's level up). Across the channel's end
  stands the orange gate (x 20 to 30, 20 mm tall), which holds the ball in; it is part of the latch, which slides
  straight down and is held up by a spring: pressed down by more than 17 mm, the gate is open. Beside the channel on
  the +y side, the socket: a square hole 28 × 28 mm, its axis at (20, 65), its mouth (top) 90 mm above the floor and
  30 mm deep. Below the socket lies the latch's orange button, its top 33 mm below the mouth. The outlet point is
  (30, 0, 0), at floor level just beyond the gate. At the start the fixture stands on a grey post, its origin at
  (−60, −50, 120), its x axis along +x, its floor sloping 1° down towards the gate.
- **Ball**: {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g, blue. At the start it lies on the fixture's floor against the gate.
- **Chute**: an open channel, 66 mm wide inside, walls 22 mm high; its floor's top runs from (65, 50, 62) at the upper
  end down to (225, 50, 45). **Basin**: an open box, inside 130 (x) × 120 (y) mm, walls 28 mm above its floor, centred
  at (270, 50), floor top at z = 5; the chute's lower end hangs over it.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −220 to 20, y −100 to 120,
  z 120 to 220, or the right TCP outside x 0 to 160, y 50 to 300, z 200 to 360; that row and the rest of the call are
  dropped (`meta.stopped` says why). With the right TCP at z 200 and the peg vertical, its tip is at z 110. If the two
  TCPs come closer than 150 mm, the driver stops both arms and the episode ends as a failure.
