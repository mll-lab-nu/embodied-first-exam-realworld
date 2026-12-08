# Spring gate switchyard (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table. A small yard on the table is fenced by low rails on
three sides; inside it a spring gate swings on an upright hinge, and it springs back shut whenever it is let go. The
left arm has no tool: its gripper works the gate by the handle on the gate's free end. The right arm holds a flat
paddle, and a puck lies in front of it. Working together, in this order:
1. With the left gripper, take the gate by its handle and swing it open towards the right arm; keep holding the handle
   from then on.
2. Hit the puck with the right paddle so that it runs past the gate's hinge, deep into the yard towards the far rail.
3. While the puck runs round, swing the gate over the other way, towards the left arm, so that it stands open that way
   when the puck hits the side rail on the left arm's left.
4. Intercept the returning puck with the right paddle.
5. Send it across the goal line in front of the middle of the backstop, beyond the yard's open end.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the paddle's centre as in Robot Interface.
- **Gate angle**: the gate's angle about its hinge, 0 when it is shut (its free end towards −y), positive when it is
  swung open towards the right arm (+x), negative towards the left arm.
- **Held**: both left fingertips press on the handle (not merely on the gate's leaf). The gate must be held at every
  moment named in the states below.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the gate is held, open towards the right arm by more than 29° (0.5 rad) |
| 2 | the paddle hits the puck while the gate is held open by more than 17° (0.3 rad) either way; later the puck's centre, free of the paddle, crosses the line x = −50 towards −x while the gate is held open by more than 17° |
| 3 | the puck hits the upper rail (along y = 230) while the gate is held open towards the left arm by more than 20° (0.35 rad) |
| 4 | the paddle touches the puck while the gate is held open by more than 17° |
| 5 | the puck crosses the goal line (x = 430, y 95 to 205) towards +x, not touching the paddle, while the gate is held open by more than 17° |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the puck leaves the table or flips over;
  - the arms touch each other; the left fingers touch anything but the puck and the gate's leaf and handle (not its
    hinge post or spring, the rails, the table); the paddle touches anything but the puck; any other robot part touches
    anything;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a sliding puck keeps moving while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by
  counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and the left gripper opens fully. Before you call it, open the left gripper and lift the hand 50 mm or more
  above the handle (the gate then springs shut), and lift the paddle 50 mm or more above the rails.

## Robot Interface
The left hand ({{ robot.gripper }}) has no tool; its fingers are in your action (`left_gripper`, the total opening:
0 = closed, 0.094 m = fully open). The right hand holds the paddle by its grip block, closed on it for the whole trial;
that gripper is not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 7 action values: 6 joints, then its gripper) has
  its base at (−220, −240, 0), facing +x; the right arm (the last 6) at (620, 120, 0), facing −x. At the start the left
  TCP (between the fingertips) is at (40, −100, 160), pointing straight down, the fingers fully open and closing along
  y; the right TCP (between the fingertips, on the paddle's grip block) at (420, −80, 85), pointing straight down.
- **Paddle**: grey, flat, 100 mm long, 50 mm tall and 12 mm thick, about {{ paddle.mass_g }} g with its adapter (a bar
  from the grip block, 35 mm above the paddle's centre, then a post and a short bridge down to the paddle's back face).
  The paddle frame is its centre: x normal to its faces (away from the hand), y along its length, z up. It is fixed to
  the hand: paddle position = TCP position + R · (0.12, 0, 0.04) m, paddle orientation = TCP quaternion · (0, 1, 0, 0),
  where R is the rotation of the TCP quaternion. At the start its centre is at (300, −80, 45), turned 180° (its hand
  towards +x), faces normal to x; its lower edge is then 20 mm above the table.
- **Puck**: red, a square block 44 × 44 mm and 24 mm tall, about {{ puck.mass_g }} g, riding on three small steel balls
  underneath, so that it slides almost freely on the table: sent off at 0.5 m/s, it slides about {{ puck.glide_m }} m
  before it stops. At the start it lies at rest with its centre at (255, −60), its sides along the axes, 17 mm in front
  of the paddle's face.
- **Rails**: grey walls 16 mm thick and 40 mm tall: the far rail along x = −120 from y = −130 to 230; the upper rail
  along y = 230 and the lower rail along y = −150, both from x = −120 to 280. The yard is open towards +x.
- **Backstop**: a grey block 20 mm (x) × 140 mm (y) and 40 mm tall, centred at (480, 150). The goal line runs in front
  of it at x = 430, from y = 95 to 205 (a line drawn on the table). A line at x = −50, across the yard, is drawn for
  the judges.
- **Gate**: an orange leaf 130 mm long, 55 mm tall and 12 mm thick, its bottom 15 mm above the table, swinging about an
  upright hinge axis at (100, 50) (a steel post 90 mm tall in a hub of 22 mm diameter, a small spring on top of the hub,
  a thin disc 40 mm across under it). Shut, it runs from the hinge towards −y, its free end at (100, −80). On top of its
  free end sits the handle, a dark orange block 32 mm across the leaf, 24 mm along it and 24 mm tall (3 mm above the
  leaf's top), centred at (100, −80, 85) when the gate is shut, 130 mm from the hinge axis. The fingers may close on the
  handle either way (across 32 mm or across 24 mm). The spring is weak: let go, the gate swings back shut within about a
  second, without swinging through; it can turn about 85° either way.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −50 to 250, y −200 to 60,
  z 75 to 350, or the right TCP outside x 200 to 560, y −150 to 240, z 70 to 400; that row and the rest of the call are
  dropped (`meta.stopped` says why). With a level paddle its TCP is 40 mm above its centre, so z ≥ 70 keeps the
  paddle's lower edge at least 5 mm above the table; z ≥ 75 keeps the left fingertips above the rails.
