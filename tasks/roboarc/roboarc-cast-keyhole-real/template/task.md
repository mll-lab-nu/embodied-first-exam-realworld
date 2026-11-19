# Cast keyhole (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table. You control them
through the robot service (`## Robot API`).
{{ robot.notes }}

Two flat keyhole-shaped plates, one gold and one silver, lie on the table interlocked: each passes through the other's
slot. There are two goals, and both must hold at the end:
1. **Silver in the green square**: take the silver plate out of the gold one and lay it entirely inside the green
   square taped on the table.
2. **Gold right of the blue line**: the whole gold plate must lie to the right of the blue line taped on the table.
   At the start the gold plate lies across the blue line by about 15 mm, so you must move it to the right as well.
3. Let go of both plates.

You get up to three attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged.
On `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before you call
it, let go of both plates and lift both grippers clear of them.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Plates**: rigid, printed plastic, 9 mm thick. Gold: 209.3 × 90.0 mm, about {{ plates.gold_mass_g }} g. Silver:
  207.0 × 78.0 mm, about {{ plates.silver_mass_g }} g. They start interlocked in front of the arms, just right of the
  middle of the table, their long sides running front to back: the gold plate nearer the arms, the silver plate farther
  out. Where they rest on each other they are tilted, the gold plate by about 17° and the silver by about 24°.
- **Taking them apart**: the silver plate comes out of the gold one along one route only: stand it on its edge, turn it
  a quarter turn like a key, then slide it out along the slot channel. The narrowest gap on the way is about 1.1 mm.
  Hold the gold plate still while you do it.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, left of the plates (on the left arm's side),
  256.6 × 256.5 mm measured along the middle of the tape.
- **Blue line**: {{ tape.width_mm }} mm wide blue tape running from the front to the back of the table, between the
  square and the plates, 30 mm right of the square's right side (measured between the middles of the tapes).

## Success
At the end of the last attempt, seen from straight above:

| # | Condition |
|---|---|
| 1 | the silver plate lies entirely inside the green square: it covers no part of the green tape (it may touch the tape's inner edge) |
| 2 | the gold plate lies entirely right of the blue line: it neither touches nor covers the blue tape |
| 3 | both plates are released (neither gripper holds them) and do not move for at least 3 s after the end |

- Moving both plates into the square does not count: the gold plate must end right of the blue line.
- **Failure**:
  - a plate is still held at the end;
  - at the end of the last attempt, a plate is off the table (a plate that falls in an earlier attempt is put back by
    the reset);
  - a plate is damaged (cracked or broken);
  - the episode ends during a reset, before the next attempt has started;
  - your motion triggers a protective stop.

The judges decide from the recordings after the episode. During the episode there is no success signal.
