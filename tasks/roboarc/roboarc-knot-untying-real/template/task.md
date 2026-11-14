# Knot untying (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table. You control them
through the robot service (`## Robot API`).
{{ robot.notes }}

A soft rope lies flat on the table, crossing over itself once.
1. Untangle the rope so that, seen from straight above, it neither crosses nor overlaps itself anywhere.
2. Leave it lying flat and still on the table, and let go of it.

You get up to three attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged.
On `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before you call
it, let go of the rope and lift both grippers clear of it.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Rope**: a soft, very limp {{ rope.colour }} rope, {{ rope.diameter_mm }} mm thick and {{ rope.length_mm }} mm long. One end, END A,
  has a 10 mm coloured band.
- **Start shape**: a ribbon. Both ends lie near the arms and point towards them, END A on the right and the other end
  on the left. From each end the rope runs forward; the two strands cross once, midway between the arms, and join in a
  loop farther out. At the crossing, the strand coming from END A lies on top.
- Nothing else is on the table.

## Success
At the end of the last attempt, seen from straight above:

| # | Condition |
|---|---|
| 1 | no crossing: following the rope from one end to the other, it never passes over or under itself |
| 2 | no overlap: apart from neighbouring parts within one bend, no part of the rope covers another; parts lying side by side and touching are fine |
| 3 | flat on the table: nothing lies on top of the rope, no loop stands up, nothing hangs over the table's edge |
| 4 | released and at rest: neither gripper holds or presses the rope, and it does not move for at least 3 s after the end |

- Pushing the rope flat does not remove the crossing; which strand would be on top does not matter at the end.
- **Failure**:
  - a gripper still holds or presses the rope at the end;
  - at the end of the last attempt, the rope is off the table (a rope that falls in an earlier attempt is put back by
    the reset);
  - the rope is damaged;
  - the episode ends during a reset, before the next attempt has started;
  - your motion triggers a protective stop.

The judges decide from the recordings after the episode. During the episode there is no success signal.
