# Orbits (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A thin post with a wooden ball on top stands on a board fixed to the table. A loop of cord, both ends fixed in a small
wooden handle, lies around the post.
1. Take the cord loop off the post, over the ball, and put the cord and its handle entirely inside the green square
   taped on the table.
2. Leave the board, the post and the ball where they are, and let go of the cord and the handle.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the whole cord and the handle lie inside the green square: no part of them covers the green tape (they may touch the tape's inner edge) |
| 2 | the board, the post and the ball are where they were at the start and undamaged |
| 3 | the cord and the handle are released (neither gripper holds them) and do not move for at least 3 s after the end |

- The cord stays a closed loop fixed in the handle: a cord pulled out of the handle or torn is a failure.
- **Failure**:
  - the cord or the handle is still held at the end;
  - at the end of the last episode, the cord or the handle is off the table (one that falls in an earlier episode is
    put back by the reset);
  - the cord is torn or pulled out of the handle, or the board, the post or the ball is moved, bent or broken;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the cord and the handle and lift both grippers clear of them and of the post.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Board**: a flat, dark brown board, 306 × 195.5 mm and 2 mm thick, fixed to the table in front of the arms, a little
  left of the middle, its long sides running left to right.
- **Post and ball**: a black metal post, 8 mm thick, stands on the board 55 mm left of the middle of the table and
  about 217 mm out from the table's front edge. It rises 130 mm above the table; a light wooden ball 40 mm across is
  fixed on its top (the top of the ball is about 150 mm above the table). Both are fixed and do not move.
- **Cord and handle**: a soft {{ cord.colour }} cord, {{ cord.diameter_mm }} mm thick. Both of its ends go into the same
  end of a light wooden handle, 56 × 31.5 × 12 mm, about {{ handle.mass_g }} g, so the cord forms a closed loop
  {{ cord.length_mm }} mm long. At the start the handle lies flat on the table left of the board, with the cord's ends
  on its right side. From there the two strands spread apart to the right, one passing the post on its far side and one
  on its near side, and meet again just right of the post: the loop lies around the post.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, right of the board, in front of the right arm:
  400 × 400 mm measured along the middle of the tape. Its left side is 188 mm right of the post and its near side 17 mm
  from the table's front edge.
