# Cooperative puck course (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table, each holding a flat paddle. Between them a row of four
posts stands across the table, with a side rail beyond its far end and a backstop near the right arm. A puck lies in
front of the left paddle. Hit the puck with the paddles in turn, left, right, left, right:
1. Left: through the end gap of the row away from the side rail, towards the right arm.
2. Right: back through the end gap next to the side rail, towards the left arm.
3. Left: through the middle gap, towards the right arm.
4. Right: across the goal line in front of the middle of the backstop.

All four must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each paddle's centre as in Robot Interface.
- **Hit**: a paddle touches the puck while the paddle's centre moves at 35 mm/s or more.
- **Pass**: after a hit, the puck slides free of the paddle that hit it (no longer touching it) and its centre crosses
  the line of the posts (x = 120) in the right direction between the posts of the named gap.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the left paddle hits the puck, and the puck passes towards +x through the end gap away from the rail (between the posts at y = −220 and y = −45) |
| 2 | the right paddle hits it, and it passes towards −x through the end gap next to the rail (between the posts at y = 95 and y = 260) |
| 3 | the left paddle hits it, and it passes towards +x through the middle gap (between the posts at y = −45 and y = 95) |
| 4 | the right paddle hits it, and, free of the paddle, its centre crosses the goal line (x = 460, from y = −70 to y = 30) towards +x |

The task succeeds when state 4 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the puck leaves the table or flips over;
  - the paddles or arms touch each other; a paddle touches anything but the puck (a post, the rail, the backstop, the
    table); any other robot part touches anything;
  - a state is missing or out of order (e.g. two hits by the same paddle count as one turn; the other paddle must hit
    next), or state 4 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a sliding puck keeps sliding while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, lift both paddles 50 mm or more above the posts' tops near their start positions.

## Robot Interface
Each hand ({{ robot.gripper }}) holds a paddle by its grip block. The grippers stay closed on the paddles for the whole
trial and are not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (−450, 20, 0),
  facing +x; the right arm (the last 6) at (650, 100, 0), facing −x. At the start both grippers point straight down;
  the TCPs (between the fingertips, on the paddles' grip blocks) are at (−195, −130, 77) and (450, 70, 100).
- **Paddles**: grey, flat, each 100 mm long, 50 mm tall and 12 mm thick, about {{ paddle.mass_g }} g with its adapter
  (a bar from the grip block, 35 mm above the paddle's centre, then a post and a short bridge down to the paddle's back
  face). The paddle frame is its centre: x normal to its faces (away from the hand), y along its length, z up. It is
  fixed to the hand: paddle position = TCP position + R · (0.12, 0, 0.04) m, paddle orientation = TCP quaternion ·
  (0, 1, 0, 0), where R is the rotation of the TCP quaternion. At the start the left paddle's centre is at
  (−75, −130, 37), its faces normal to x (length along y); the right paddle's at (330, 70, 60), turned 180° (its hand
  towards +x). Their lower edges are then 12 mm and 35 mm above the table.
- **Puck**: red, a square block 44 × 44 mm and 24 mm tall, about {{ puck.mass_g }} g, riding on three small steel
  balls underneath, so that it slides almost freely on the table: sent off at 0.5 m/s, it slides about {{ puck.glide_m }} m before it
  stops. At the start it lies at rest with its centre at (−20, −126), its sides along the axes, 27 mm in front of the
  left paddle's face.
- **Posts**: four grey blocks along x = 120, each 32 mm (x) × 50 mm (y) and 70 mm tall, centred at y = −220, −45, 95
  and 260. The gaps between them: y −195 to −70 (the end gap away from the rail), −20 to 70 (the middle gap) and
  120 to 235 (the end gap next to the rail).
- **Side rail**: a grey wall 16 mm thick and 70 mm tall along y = 310, from x = −120 to x = 400.
- **Backstop**: a grey block 20 mm (x) × 130 mm (y) and 70 mm tall, centred at (530, −20). The goal line runs in front
  of it at x = 460, from y = −70 to y = 30 (a line drawn on the table).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −350 to 200, y −350 to
  350, or the right TCP outside x 150 to 600, y −300 to 330, or either TCP outside z 70 to 400; that row and the rest
  of the call are dropped (`meta.stopped` says why). With a level paddle the TCP is 40 mm above its centre, so z ≥ 70
  keeps a level paddle's lower edge at least 5 mm above the table.
