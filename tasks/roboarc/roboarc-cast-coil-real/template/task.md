# Cast coil (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
Two comb-shaped pieces, one gold and one silver, lie apart on the table. Together they make a cube.
1. Fit the two pieces together into the cube: every finger all the way into its slot, the outer faces flush.
2. Leave the cube resting on the table, let go of it and move both grippers clear of it.

## Goal
At the end of the last episode:

| # | Condition |
|---|---|
| 1 | the two pieces form one cube: each finger fully in its slot and the outer faces flush, so that the cube measures at most 52 mm across in every direction |
| 2 | the cube rests on the table, on one of its faces |
| 3 | both pieces are released: no part of the robot touches either piece, and they do not move for at least 3 s after the end |

- Pushing the pieces only partly together, or leaving one finger outside its slot, does not count.
- **Failure**:
  - a piece is still held or touched by the robot at the end;
  - at the end of the last episode, a piece is off the table (a piece that falls in an earlier episode is put back by
    the reset);
  - a piece is damaged (a finger cracked or broken); do not force the pieces into each other;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of both pieces and lift both grippers clear of them.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Pieces**: rigid, printed plastic; together a {{ pieces.cube_mm }} mm cube. Each piece is a solid block 15 mm thick
  with flat fingers 20 mm long sticking out of one side, all {{ pieces.cube_mm }} mm wide; the fingers of one piece fit
  into the slots between the fingers of the other, with about 0.3 mm of play on each side. Gold: three fingers, about
  {{ pieces.gold_mass_g }} g. Silver: two fingers, about {{ pieces.silver_mass_g }} g.
- **Start**: both pieces lie with their fingers horizontal, stacked in layers, about 380 mm in front of the table's
  front edge. The gold piece lies just right of the middle of the table, its fingers pointing left; its lowest finger
  lies on the table. The silver piece lies farther left, its fingers pointing right, towards the gold piece, turned
  about 15° so that their tips point slightly forward; about 110 mm separate the two pieces' finger tips. The silver
  piece stands on its block: its fingers are in the air, at the heights of the gold piece's slots.
- Nothing else is on the table.
