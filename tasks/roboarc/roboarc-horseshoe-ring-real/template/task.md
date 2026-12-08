# Horseshoe ring (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A puzzle lies on the table: two flat horseshoes joined by two chain links, and a copper ring caught around one of the
horseshoes.
1. Take the ring off the puzzle and lay all of it inside the green square taped on the table.
2. Leave the horseshoes and the chain links left of the blue line taped on the table, every chain link still hooked in
   its horseshoes.
3. Let go of everything.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the whole ring lies inside the green square: it covers no part of the green tape (it may touch the tape's inner edge) |
| 2 | the horseshoes and the chain links lie entirely left of the blue line: no part of them touches or covers the blue tape |
| 3 | every chain link still passes through the eyes it started in, and no part is broken |
| 4 | everything is released: no part of the robot touches the ring, a horseshoe or a chain link, and nothing moves for at least 3 s after the end |

- Moving the whole puzzle into the square does not count: only the ring may be in it.
- **Failure**:
  - a piece is still held or touched by the robot at the end;
  - at the end of the last episode, a piece is off the table (a piece that falls in an earlier episode is put back by
    the reset);
  - a piece is damaged (a horseshoe, an eye or a chain link cracked, broken or bent open); do not force the pieces
    into each other;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of every piece and lift both grippers clear of the puzzle.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Horseshoes**: two identical rigid plates of printed grey plastic, each about {{ horseshoes.mass_g }} g: a flat
  C-shaped band 16 mm wide and 8 mm thick, 138 mm across, with two straight legs. At the end of each leg stands an
  upright closed eye, a loop of 5.6 mm round bar about 37 × 25 mm on the outside.
- **Chain links**: two closed oval links of {{ chains.wire_mm }} mm steel wire, 75 × 23 mm on the outside, about
  {{ chains.mass_g }} g each. Each link passes through one eye of each horseshoe and joins them.
- **Ring**: a closed, rigid, copper-coloured metal ring of {{ ring.wire_mm }} mm round wire, {{ ring.inner_mm }} mm
  across on the inside, about {{ ring.mass_g }} g.
- **Start**: the puzzle lies flat, left of the middle of the table, along the front-to-back direction. The near
  horseshoe's round end is nearest the arms; the far horseshoe lies beyond it, its round end away from the arms; their
  legs point towards each other and the two chain links join the facing eyes. The ring lies around the near
  horseshoe, tilted a little: its near side rests on the horseshoe's round end, its far side lies on the table under
  both chain links.
- **Green square**: {{ tape.width_mm }} mm wide green tape, right of the puzzle; inside its inner edge a square of
  248.5 mm, from about 55 to 303 mm right of the middle and 143 to 392 mm in front of the table's front edge.
- **Blue line**: {{ tape.width_mm }} mm wide blue tape running from the front to the back of the table between the
  puzzle and the square. At the start the horseshoes are 5 mm left of it; the ring lies across it.
- Nothing else is on the table.
