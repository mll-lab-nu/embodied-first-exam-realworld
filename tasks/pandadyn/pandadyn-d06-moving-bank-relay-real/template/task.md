# Moving bank relay (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table, each holding a flat paddle. Between them stands a wall
of posts with two gaps, a side rail and a backstop; on the left arm's side a motor slides a yellow bank board back and
forth. A puck lies in front of the right paddle. Working together, in this order:
1. Strike the puck with the right paddle briskly back towards the left arm, so that it goes through the gap in front
   of it, bounces off the moving bank board and then hits the left paddle.
2. Strike it back again with the right paddle (after the left paddle has returned it) so that it comes through the
   other gap, next to the side rail, and hits the left paddle, now held at a clearly different place and angle.
3. Send it with the left paddle back out through that gap and across the goal line in front of the middle of the
   backstop.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each paddle's centre as in Robot Interface.
- **Brisk strike**: the right paddle sends the puck towards −x (the left arm) at 200 mm/s or more as it leaves the
  paddle, while the puck is still right of the post wall (x > 180).
- **Hits the left paddle**: the puck reaches the left paddle at 80 mm/s or more.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the right paddle strikes the puck briskly |
| 2 | the puck passes through the first gap (between the posts at y = −85 and y = 65) towards −x, then, touching nothing else, hits the bank board while the board moves (not within 10 mm of either end of its stroke), then hits the left paddle |
| 3 | the right paddle strikes the puck briskly again |
| 4 | the puck passes through the second gap, next to the side rail (between the posts at y = 85 and y = 235), towards −x and hits the left paddle; the left paddle's centre is then at least 35 mm from where it was at state 2 and turned by at least 14° (0.24 rad) |
| 5 | the left paddle hits the puck, which passes through the second gap towards +x and crosses the goal line (x = 420, y 105 to 215) towards +x; the right paddle does not touch it after it has passed the gap |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the puck leaves the table or flips over;
  - the paddles or arms touch each other; a paddle touches anything but the puck (a post, the rail, the backstop, the
    bank board, the table); any other robot part touches anything, the bank board's drive included;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a sliding puck and the bank board keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, lift both paddles 50 mm or more above the posts' tops near their start positions.

## Robot Interface
Each hand ({{ robot.gripper }}) holds a paddle by its grip block. The grippers stay closed on the paddles for the whole
trial and are not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (−450, 0, 0),
  facing +x; the right arm (the last 6) at (680, 0, 0), facing −x. At the start both grippers point straight down; the
  TCPs (between the fingertips, on the paddles' grip blocks) are at (−220, 170, 85) and (370, −10, 80).
- **Paddles**: grey, flat, each 100 mm long, 50 mm tall and 12 mm thick, about {{ paddle.mass_g }} g with its adapter
  (a bar from the grip block, 35 mm above the paddle's centre, then a post and a short bridge down to the paddle's back
  face). The paddle frame is its centre: x normal to its faces (away from the hand), y along its length, z up. It is
  fixed to the hand: paddle position = TCP position + R · (0.12, 0, 0.04) m, paddle orientation = TCP quaternion ·
  (0, 1, 0, 0), where R is the rotation of the TCP quaternion. At the start the left paddle's centre is at
  (−100, 170, 45), its faces normal to x (length along y); the right paddle's at (250, −10, 40), turned 180° (its hand
  towards +x), square across the puck's way to the first gap. Their lower edges are then 20 mm and 15 mm above the
  table.
- **Puck**: red, a square block 44 × 44 mm and 24 mm tall, about {{ puck.mass_g }} g, riding on three small steel
  balls underneath, so that it slides almost freely on the table: sent off at 0.5 m/s, it slides about
  {{ puck.glide_m }} m before it stops. At the start it lies at rest with its centre at (210, −5), its sides along the
  axes, 12 mm in front of the right paddle's face.
- **Post wall**: grey posts along x = 160, each 24 mm (x) × 50 mm (y) and 60 mm tall, centred at y = −85, 65, 85 and
  235 (the middle two touch). The first gap runs from y = −60 to 40, the second gap, next to the side rail, from
  y = 110 to 210.
- **Side rail**: a grey wall 16 mm thick and 70 mm tall along y = 290, from x = −90 to x = 390.
- **Backstop**: a grey block 20 mm (x) × 140 mm (y) and 70 mm tall, centred at (480, 160). The goal line runs in front
  of it at x = 420, from y = 105 to y = 215 (a line drawn on the table).
- **Bank board**: yellow, 80 mm long, 12 mm thick and 32 mm tall (its bottom 3 mm above the table), its faces normal to
  (0.71, 0.71), i.e. facing the first gap and the left paddle at 45°. A motor slides it along its own length, on the
  line through (−40, −32) along (−0.71, 0.71): its centre moves up to 90 mm either way from (−40, −32), i.e. between
  (24, −96) and (−104, 32), about once every 9.4 s, at most 60 mm/s at the middle and slowing to a stop at each end
  (offset = 90 mm · sin(2π t / 9.42 s)). Where it is in that cycle when you start is not fixed: watch it. It is pushed
  by a rod that runs on from its +x end along the same line (at most to (240, −310)), from a belt drive that lies
  on the table beside the rod, on its −y side, from (24, −152) to (264, −392); the rod and the drive are at most 40 mm
  tall.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −350 to 120, y −150 to
  280, or the right TCP outside x 200 to 620, y −150 to 280, or either TCP outside z 70 to 400; that row and the rest
  of the call are dropped (`meta.stopped` says why). With a level paddle the TCP is 40 mm above its centre, so z ≥ 70
  keeps a level paddle's lower edge at least 5 mm above the table.
