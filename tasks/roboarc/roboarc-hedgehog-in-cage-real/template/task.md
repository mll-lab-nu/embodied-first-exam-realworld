# Hedgehog in cage (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A spiky ball, the hedgehog, lies inside a cage with three wide windows; the cage is fixed to the table.
1. Take the hedgehog out of the cage and lay all of it, every spike included, inside the green square taped on the
   table.
2. Let go of it.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the whole hedgehog, every spike included, lies inside the green square: no part of it covers the green tape (it may touch the tape's inner edge) |
| 2 | the hedgehog is released (neither gripper holds or touches it) and does not move for at least 3 s after the end |

- The cage stays where it is: it is fixed to the table and must not be moved, loosened or damaged.
- **Failure**:
  - the hedgehog is still held at the end;
  - at the end of the last episode, the hedgehog is off the table (a hedgehog that falls in an earlier episode is put
    back by the reset);
  - the cage or its base is moved or loosened, or a part is damaged (a spike bent or broken, the cage cracked);
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the hedgehog and move both grippers out of the cage and clear of it.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Cage**: {{ cage.colour }}, rigid printed plastic, fixed. A round barrel 168 mm across and 240 mm tall, standing on a
  {{ base.colour }} square base 250 × 250 × 40 mm, so that the cage's floor is 58 mm above the table. The base lies in
  front of the right arm on the far half of the table: its front edge about 305 mm from the table's front edge, its
  sides about 166 mm and 416 mm right of the middle; the cage stands on its centre.
- **Cage shape**: a ring 18 mm thick closes the bottom and another the top, each with a 66 mm hole in the middle; the
  inside is 150 mm across. Between the rings three narrow posts, about 24 mm wide, hold the barrel together, one on
  its right side and two on its left; everything else is open: three windows, each about 118 mm wide and 203 mm tall
  (the full height between the rings). One window faces left, one faces the arms and the green square, one faces away
  from the arms.
- **Hedgehog**: {{ hedgehog.colour }}, rigid printed plastic, about {{ hedgehog.mass_g }} g: a ball 54 mm across with
  ten round spikes, 11 mm thick, sticking 30 to 60 mm out of it in different directions. All of it fits in a box of
  about 125 × 155 × 135 mm. At the start it rests on the cage's floor on three spike tips, a little left of the cage's
  centre; one long spike sticks out through the left window by about 30 mm.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, in front of the right arm, between the arm and
  the cage; its inside measures 241.6 × 241.6 mm, from about 27 mm to 269 mm from the table's front edge and from
  about 170 mm to 412 mm right of the middle.
- Nothing else is on the table.
