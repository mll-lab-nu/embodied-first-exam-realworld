# Stack blocks (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand at a table. You control them through the robot
service (`## Robot API`).
{{ robot.notes }}

1. Stack the three cubes on top of each other into one tower, anywhere on the table. Any cube may be at the bottom,
   in the middle or on top.
2. Return both arms to their start pose.

You get one episode.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Cubes**: three cubes of the same size, {{ blocks.size_mm }} mm on each edge, each with a different look:
  {{ blocks.looks }}.
  They lie apart on the table in front of the arms, edges parallel to the table edges, somewhere between
  x = −45 and +45 cm and between y = −25 and 0 cm. The places change between trials.
- **Table**: covered with brown printed sheets with a faint 5 cm grid; a black-and-white square tag in a white square
  marks the world origin.

## Success
The judges look at the scene at the end of the episode, once the robot has stopped. Both must hold:

| Condition | Meaning |
|---|---|
| One tower | Order the three cubes by the height of their centres. The middle cube's centre is at most {{ blocks.size_mm / 2 }} mm (half an edge) from the bottom cube's centre, measured horizontally, and at least 5 mm higher; the same for the top cube over the middle one. |
| Arms back | Each arm's end-effector within 0.15 m of its start position on each of x, y, z, and within 20° of its start orientation. |

- In practice: a tower of the three cubes, each resting on the one below and centred on it to within half an edge.
  The order of the cubes and how they are turned are not checked. The grippers may be open or closed.
- A cube that falls onto the table may be picked up again. **Failure**: a cube falls off the table, or the two
  conditions do not both hold at the end.

The judges decide from the recordings after the episode. During the episode there is no success signal.
