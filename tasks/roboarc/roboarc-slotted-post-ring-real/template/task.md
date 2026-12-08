# Slotted post ring (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A wooden post with a slot stands on a base board fixed to the table. A dark brown ring lies around the foot of the
post, and a cord runs through the slot and under the ring; each end of the cord carries a wooden bead and is tied to a
dark brown disc.
1. Take the ring off the post and lay it entirely inside the green square taped on the table, right of the post.
2. Leave the cord, the beads and the discs left of the blue line taped between the post and the square.
3. Let go of the ring.

## Goal
At the end of the last episode, seen from straight above:

| # | Condition |
|---|---|
| 1 | the ring lies entirely inside the green square: it covers no part of the green tape (it may touch the tape's inner edge) |
| 2 | the cord, both beads and both discs lie entirely left of the blue line: none of them touches or covers the blue tape |
| 3 | the ring is released (neither gripper holds it) and does not move for at least 3 s after the end |

- The post and its base board are fixed to the table; they stay where they are.
- **Failure**:
  - the ring is still held at the end;
  - at the end of the last episode, the ring is off the table (a ring that falls in an earlier episode is put back by
    the reset);
  - the puzzle is damaged: the post loosened from the table or broken, the cord torn from a disc;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the ring and the cord and lift both grippers clear of the post.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Post**: wood, fixed. Its base board, 190 mm (left to right) × 260 mm (front to back) × 22 mm thick, lies in front
  of the arms just right of the middle of the table. On it stand two uprights, each 28 mm (left to right) × 22 mm
  (front to back), one in front of the other with a 28 mm gap between them: the slot, open from left to right. A block
  closes the slot from the board up to 72 mm above the table, another from 276 mm up to the post's top, 312 mm above
  the table.
- **Ring**: rigid, printed plastic, dark brown, round in section: 148 mm across outside, 108 mm inside, 20 mm thick,
  about {{ ring.mass_g }} g. It lies around the foot of the post, almost flat (tilted by about 5°), on the base board
  and the cord.
- **Cord**: soft {{ cord.colour }} cord, {{ cord.diameter_mm }} mm thick, {{ cord.length_mm }} mm long between its
  discs. From the disc farther from the arms it runs right to the post, through the slot just above the lower block, down on
  the right side of the post under the ring, around the post's right side and back left in front of the post (nearer
  the arms) to the other disc.
- **Beads**: one on each end part of the cord, wooden, natural colour, 39 mm across, about {{ bead.mass_g }} g each;
  the cord passes through them and they slide on it.
- **Discs**: dark brown, 110 mm across, 11 mm thick, about {{ disc.mass_g }} g each, lying flat on the table left of
  the post, one farther from the arms and one nearer; each cord end is tied to its disc 43 mm from the disc's centre.
- **Green square**: {{ tape.width_mm }} mm wide green tape on the table, right of the post and partly farther out,
  240.3 × 240.3 mm measured along the middle of the tape.
- **Blue line**: {{ tape.width_mm }} mm wide blue tape running from the front to the back of the table, between the
  post and the square: its middle 5 mm right of the base board's right edge and 30 mm left of the middle of the
  square's left side.
