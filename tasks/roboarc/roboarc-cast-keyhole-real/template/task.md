# Cast keyhole (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
Two flat keyhole-shaped plates, one gold and one silver, lie on the table interlocked: each passes through the other's
slot. There are two goals, and both must hold at the end:
1. **Silver in the green square**: take the silver plate out of the gold one and lay it entirely inside the green
   square taped on the table.
2. **Gold left of the blue line**: the whole gold plate must lie to the left of the blue line taped on the table,
   on the side away from the square. At the start the gold plate lies across the blue line by about 16 mm, so you
   must move it to the left as well.
3. Let go of both plates.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the silver plate lies entirely inside the green square: it covers no part of the green tape (it may touch the tape's inner edge) |
| 2 | the gold plate lies entirely left of the blue line: it neither touches nor covers the blue tape |
| 3 | both plates are released (neither gripper holds them) and do not move for at least 3 s after the end |

- Moving both plates into the square does not count: the gold plate must end left of the blue line.
- **Failure**:
  - a plate is still held at the end;
  - at the end of the last episode, a plate is off the table (a plate that falls in an earlier episode is put back by
    the reset);
  - a plate is damaged (cracked or broken);
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of both plates and lift both grippers clear of them.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Plates**: rigid metal (zinc alloy), 9 mm thick. Gold: 207.0 × 78.0 mm, about {{ plates.gold_mass_g }} g. Silver:
  207.0 × 78.0 mm, about {{ plates.silver_mass_g }} g. They start interlocked in front of the arms, right of the middle
  of the table, their long sides running front to back but turned about 15° (the far ends to the right): the gold plate
  farther out, the silver plate nearer the arms. Where they rest on each other they are tilted, the gold plate by about
  15° and the silver by about 19°.
- **Taking them apart**: the silver plate comes out of the gold one along one route only: stand it on its edge, turn it
  a quarter turn like a key, then slide it out along the slot channel. The narrowest gap on the way is about 1.1 mm.
  Hold the gold plate still while you do it.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, right of the plates (in front of the right
  arm), 256.5 × 256.5 mm measured along the middle of the tape, turned 15° like the plates.
- **Blue line**: {{ tape.width_mm }} mm wide blue tape running from the front to the back of the table, between the
  plates and the square, parallel to the square's left side and 30 mm left of it (measured between the middles of the
  tapes), so it is turned 15° too.
