# Interlocked claws (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
Two claw-shaped pieces, one brown and one blue, lie on the table hooked into each other. There are two goals, and both
must hold at the end:
1. **Brown claw in the green square**: take the brown claw off the blue one and lay all of it inside the green square
   taped on the table.
2. **Blue claw stays left of the red line**: the blue claw stays behind; no part of it may reach the red line taped
   between the claws and the square.
3. Let go of both claws.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the brown claw lies entirely inside the green square: it covers no part of the green tape (it may touch the tape's inner edge) |
| 2 | the blue claw lies entirely left of the red line: it neither touches nor covers the red tape |
| 3 | both claws are released (neither gripper holds them) and do not move for at least 3 s after the end |

- Moving both claws into the square does not count: the blue claw must stay left of the red line.
- Do not force the claws through each other: a cracked or broken claw fails the trial.
- **Failure**:
  - a claw is still held at the end;
  - at the end of the last episode, a claw is off the table (a claw that falls in an earlier episode is put back by
    the reset);
  - a claw is damaged (cracked or broken);
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of both claws and lift both grippers clear of them.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Claws**: two identical rigid pieces of printed plastic, brown (about {{ claws.brown_mass_g }} g) and blue (about
  {{ claws.blue_mass_g }} g). Each is a straight bar 169 mm long and 12 × 12 mm thick, with a grip block
  30 × 28 × 24 mm on the bar 10 mm from one end and a 12 × 12 mm post sticking out 28 mm from the bar at the other end.
- **Start**: both claws lie in front of the arms, just right of the middle of the table, their bars running front to
  back, their centre lines about 22 mm apart, the blue bar on the right. The brown claw is the farther one: its block at the far end,
  its post standing up at its near end. The blue claw is the nearer one: its block at the near end, its post at its
  far end pointing left, lying across the brown bar just beyond the brown post. So the two posts hook behind each
  other, and the blue claw rests partly on the brown bar. The bars overlap by about 28 mm, front to back.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, right of the claws (on the right arm's side);
  inside the tape it measures 205.4 × 205.4 mm.
- **Red line**: {{ tape.width_mm }} mm wide red tape running from the front to the back of the table, between the claws
  and the square; its left edge is 5 mm right of the blue claw's rightmost point at the start.
