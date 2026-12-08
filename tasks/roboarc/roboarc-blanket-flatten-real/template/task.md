# Blanket flatten (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A soft blanket lies on the table with one corner folded back over itself.
1. Unfold the blanket and spread it flat on the table, with no part folded over another and without stretching it.
2. Let go of it and move both arms clear of it.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | unfolded: at least 95 % of the blanket's area is visible from above. Parts folded over or under, and cloth hidden in wrinkles, may hide at most 4 of its {{ blanket.length_mm / blanket.grid_mm }} × {{ blanket.width_mm / blanket.grid_mm }} grid squares in all |
| 2 | flat: the whole blanket lies on the table top, no part of it more than 30 mm above the table top (no raised corner, no standing fold) and nothing hanging over the table's edge |
| 3 | not stretched: no side of a grid square is longer than {{ blanket.grid_mm * 1.15 }} mm ({{ blanket.grid_mm }} mm unstretched), and the blanket is undamaged |
| 4 | released and at rest: neither gripper holds it, no part of the robot touches it, and it does not move for at least 3 s after the end |

- Where on the table the blanket ends up does not matter, as long as all of it lies on the table top.
- Pulling the blanket taut in the air or holding a corner up does not count.
- **Failure**:
  - a gripper still holds the blanket, or the robot still touches it, at the end;
  - at the end of the last episode, part of the blanket hangs more than 100 mm below the table top (a blanket that
    falls in an earlier episode is put back by the reset);
  - the blanket is torn;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the blanket and lift both grippers clear of it.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Blanket**: a soft, limp {{ blanket.colour }} fleece blanket, {{ blanket.length_mm }} × {{ blanket.width_mm }} mm,
  about {{ blanket.thickness_mm }} mm thick, about {{ blanket.mass_g }} g. Light lines every {{ blanket.grid_mm }} mm,
  parallel to its edges, draw a grid of squares on both faces.
- **Start**: the blanket lies on the table in front of the arms, right of the middle, its long sides running left to
  right. Laid out flat it would reach from about 173 mm left of the middle to about 427 mm right of it, and from about
  139 mm to 619 mm out from the table's front edge (the edge nearer the arms). Its front-right corner (the one nearest
  the right arm) is folded back over the top along a straight crease that runs from the front edge, 282 mm from that
  corner, to the right edge, 282 mm from that corner. The folded triangle lies flat on top of the blanket, its tip
  about 150 mm right of the middle and about 420 mm out.
- Nothing else is on the table.
