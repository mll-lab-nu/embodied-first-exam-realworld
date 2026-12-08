# Knot untying (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A soft rope lies flat on the table, crossing over itself once.
1. Untangle the rope so that, seen from straight above, it neither crosses nor overlaps itself anywhere.
2. Leave it lying flat and still on the table, and let go of it.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | no crossing: following the rope from one end to the other, it never passes over or under itself |
| 2 | no overlap: apart from neighbouring parts within one bend, no part of the rope covers another; parts lying side by side and touching are fine |
| 3 | flat on the table: nothing lies on top of the rope, no loop stands up, nothing hangs over the table's edge |
| 4 | released and at rest: neither gripper holds or presses the rope, and it does not move for at least 3 s after the end |

- Pushing the rope flat does not remove the crossing; which strand would be on top does not matter at the end.
- **Failure**:
  - a gripper still holds or presses the rope at the end;
  - at the end of the last episode, the rope is off the table (a rope that falls in an earlier episode is put back by
    the reset);
  - the rope is damaged;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the rope and lift both grippers clear of it.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Rope**: a soft, very limp {{ rope.colour }} rope, {{ rope.diameter_mm }} mm thick and {{ rope.length_mm }} mm long. One end, END A,
  has a 10 mm coloured band.
- **Start shape**: a ribbon. Both ends lie on the far side of the table and point away from the arms, END A on the left
  and the other end on the right. From each end the rope runs back towards the arms; the two strands cross once, midway
  between the arms, and join in a loop close to them. At the crossing, the strand coming from END A lies on top.
- Nothing else is on the table.
