# Cover blocks (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand at a table. You control them through the robot
service (`## Robot API`).
{{ robot.notes }}

1. Cover the three blocks with the three cups, one at a time: left block first, then middle, then right.
2. Remember which colour is under which cup. Once covered, the colours are hidden.
3. Uncover the blocks one at a time, in the order red, green, blue.
4. Return both arms to their start pose.

You get one episode.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Blocks**: three {{ blocks.size_mm }} mm cubes, one red, one green, one blue, in a left-to-right row on the near half of
  the table, {{ blocks.spacing_mm / 10 }} cm apart. The colour order changes between trials. *Left*, *middle* and *right* mean the places at the start.
- **Cups**: three identical yellow cups, {{ cups.rim_diameter_mm }} mm across the rim and {{ cups.height_mm }} mm tall, standing mouth
  down, one {{ cups.offset_mm / 10 }} cm behind each block (towards −y, nearer to the arms). Any cup may cover any block.

## Success
A block is **covered** when a cup sits over it: seen from above, the cup's rim encloses the whole block, and the rim is
less than 3 cm above the table. **Uncovered** means no cup covers it.

The judges look for these six states, in this order:

| State | Condition |
|---|---|
| 1 | left covered; middle, right uncovered |
| 2 | left, middle covered; right uncovered |
| 3 | all three covered |
| 4 | red uncovered; green, blue covered |
| 5 | red, green uncovered; blue covered |
| 6 | all three uncovered, and both arms back |

- **Arms back**: each arm's end-effector within 0.15 m of its start position on each of x, y, z, and within 20° of its
  start orientation. The grippers may be open or closed.
- Each state must be seen on its own, so move one cup at a time.
- **Failure**:
  - any block is ever more than 5 cm from where it started (lower the cups onto the blocks; do not push them);
  - a cup is tilted more than 10° from mouth-down in any state, or is left tipped over;
  - the episode ends before state 6.

The judges decide from the recordings after the episode. During the episode there is no success signal.
