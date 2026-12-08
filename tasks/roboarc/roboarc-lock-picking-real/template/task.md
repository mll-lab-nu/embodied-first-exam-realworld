# Lock picking (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A key with two tabs lies on its rest, in line with a lock of three upright plates: two rotor plates that turn and a
fixed END plate.
1. Pick up the key and push it through both rotor plates and the END plate, passing its tabs only through the plates'
   keyways, until its long tab is clear past the END plate.
2. Let go of the key.

## Goal
At the end of the last episode:

| # | Condition |
|---|---|
| 1 | the key's shaft passes through the holes of all three plates at once (rotor 1, rotor 2 and END), the handle on rotor 1's side |
| 2 | the long tab is entirely beyond the END plate's outer face (the face away from the rotors), at least 1 mm clear of it |
| 3 | the key is released (neither gripper holds it) and does not move for at least 3 s after the end |

- Reaching the END plate with only the shaft's tip does not count.
- **Failure**:
  - the key is still held at the end;
  - at the end of the last episode, the key is off the table (a key that falls in an earlier episode is put back by
    the reset);
  - a part is damaged: a plate, a tab or the key cracked or broken, a rotor's stop pin bent or its slot broken (for
    example by forcing a tab or the shaft through solid plate, or a rotor past its stop);
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the key and lift both grippers clear of the lock.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Lock**: a dark base board, 735 × 210 mm, lies on the table in front of the arms. Its long side runs from right to
  left, turned so that its left end is farther from the arms (about 15°). On it stand three plates 120 mm apart,
  centred on one horizontal axis {{ lock.axis_height_mm }} mm above the table: rotor 1 (purple) nearest the key, then
  rotor 2 (blue), then the END plate (green) near the board's left end.
- **Plates**: printed plastic, 10 mm thick. Each has a round hole of 15 mm on the axis and a keyway: a narrow
  wedge-shaped slot from the hole out to 45 mm from the axis, 16° wide. The rotors are discs of 160 mm that turn about
  the axis inside white ring frames; the END plate is a fixed square of 160 mm. A tab passes a plate only through its
  keyway, and the shaft only through the holes.
- **Start angles**: the END plate's keyway points straight up. Seen looking along the key towards END, rotor 1's keyway
  is turned about 20° counterclockwise from straight up and rotor 2's about 25° clockwise.
- **Stops**: each rotor turns between two stops (a pin on its rim in a slot of its ring): from where it starts, only
  slightly one way and much further the other. Seen looking along the key towards END, rotor 1 turns further clockwise
  and rotor 2 further counterclockwise.
- **Key**: white printed plastic, about {{ key.mass_g }} g: a straight shaft 13 mm thick and 320 mm long with a
  handle 36 mm thick and 35 mm long at its rear end. Two tabs, 5 mm thick, stick out of the shaft on the same side: the
  long tab 15 mm from the front tip, reaching 36 mm from the shaft's axis, and the short tab 120 mm behind it, reaching
  22 mm.
- **Key rest**: the key lies in two V-blocks on a white tray on the board's right part, directly below the lock's axis
  and in line with it, its axis 89 mm above the table, tabs pointing straight up, handle to the right (towards the right
  arm). Its long tab is 120 mm short of rotor 1.
