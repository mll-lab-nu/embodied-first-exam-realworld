# Strike, catch and merge (real robot)

## Task
Two real {{ robot.model }} arms work on a table with two sloping ball lanes: the left arm holds a flat paddle, the
right arm an open square cup. A ball waits at the top of each lane behind a closed gate. Working together, in this
order:
1. Press the start button with the right cup: the first gate opens 0.25 s later and the second about 3.8 s later.
2. Touch each ball with the paddle once it has flown off the end of its lane.
3. Catch the first ball in the cup and carry it well away from where it was caught; then catch the second ball in the
   same cup while still holding the first.
4. Put both balls into the basin.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the cup's centre as in Robot Interface.
- **Struck in the air**: the paddle touches the ball after it has left the end of its lane and before it touches
  anything else; where it goes after that does not matter.
- **Catch**: the ball drops into the cup from above after flying free (touching nothing) and stays in it.

The judges look for these states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle strikes the first ball in the air |
| 2 | the cup catches the first ball |
| 3 | with the first ball in it, the cup's centre is more than 60 mm from where it was at that catch |
| 4 | the paddle strikes the second ball in the air |
| 5 | the cup catches the second ball, the first ball still in it |
| 6 | both balls lie in the basin, not touching the cup, for 1 s |

The task succeeds when state 6 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the first ball leaves the cup between its catch and the catch of the second ball;
  - a ball comes to rest anywhere but in the cup or the basin before state 6;
  - the arms or tools touch each other; the paddle or the cup touches anything but the balls and (the cup's underside)
    the start button; any other robot part touches anything;
  - a state is missing or out of order, or state 6 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a rolling or flying ball keeps moving while you think.
  Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- The start button: once pressed, it opens the first gate 0.25 s later and the second gate 3.83 s
  later, whatever has happened meanwhile; pressing it again does nothing until the operator re-arms the gates. Only the
  cup may press it.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other. Before you call it, bring the cup and the paddle back near their start positions, the cup level and empty.

## Robot Interface
Each hand ({{ robot.gripper }}) holds its tool by a grip block. The grippers stay closed on the tools for the whole trial
and are not part of your action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x along the table's front edge towards the right arm; y
away from the front edge; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: both bases stand on the table top. The left arm (the first 6 action values) has its base at (50, −420, 0),
  at the table's front edge, facing 60° from +x towards +y (towards (0.5, 0.87)); the right arm (the last 6) at
  (460, 80, 0), facing −x. At the start the right gripper points straight down; the TCPs (between the fingertips, on
  the tools' grip blocks) are at (21, −208, 341) and (390, −120, 90).
- **Paddle** (left): grey, flat, 140 mm long, 50 mm tall and 12 mm thick, about {{ paddle.mass_g }} g with its adapter.
  The paddle frame is its centre: x normal to its faces, y along its length, z along its height. It is fixed to the
  hand: paddle position = TCP position + R · (0.12, 0.14, 0.04) m, paddle orientation = TCP quaternion · (0, 1, 0, 0),
  where R is the rotation of the TCP quaternion. A side adapter runs from the grip block to the paddle's upper end. At
  the start the paddle's centre is at (140, −170, 200), its faces' normal horizontal along (0.83, 0.56, 0), its length
  rising along (−0.28, 0.41, 0.87) (quaternion (0.8282, 0.4782, 0.1462, 0.2532)).
- **Cup** (right): blue, about {{ cup.mass_g }} g, an open square box, inside 140 × 140 mm, walls 55 mm high and 5 mm
  thick, floor 5 mm thick. The cup frame (the centre of the floor's top surface, z up out of the cup) is fixed to the
  hand: cup position = TCP position + R · (0.12, 0, 0.04) m, cup orientation = TCP quaternion · (0, 1, 0, 0). At the
  start the cup is level, its centre at (270, −120, 50), turned 180° (its adapter towards +x, its own base).
- **Lanes**: two straight sloping channels along x, at y = −90 (the first ball's) and y = 90 (the second's), each with a
  floor 70 mm wide between two walls 22 mm high. Each floor's centre line runs from (−220, y, 310) down to its open end
  at (60, y, 220). A gate, a grey shutter that lifts straight up, closes each lane at x = −160.
- **Balls**: {{ ball.diameter_mm }} mm, about {{ ball.mass_g }} g each, the first orange, the second green. At the
  start each rests on its lane's floor against its closed gate, its centre at about (−190, ±90, 317). Released, a ball
  rolls down and leaves the lane's end at about 1 m/s.
- **Start button**: a red push button, 30 mm across, on a low grey box; its top at (270, −120, 40), 5 mm below the cup's
  underside at the start. It needs about 4 mm of travel and a few newtons.
- **Basin**: an open blue box standing on the table, inside 160 × 160 mm, walls 75 mm high above its 5 mm floor, centre
  at (300, 240).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −150 to 350, y −400 to
  200, z 180 to 500, or the right TCP outside x 100 to 500, y −300 to 400, z 75 to 450; that row and the rest of the
  call are dropped (`meta.stopped` says why). The right TCP's floor lets the cup's underside go 10 mm below the button's
  top.
