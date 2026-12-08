# Fiber bundling (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
A thick black cable comes out of a fixed box, hangs in a loop and lies in a cradle. Two fine red fibers stick out of
its front end, which points at a fixed copper ring standing on a post.
1. Feed both fibers, tip first, and then the front end of the cable through the ring.
2. Touch only the thick black cable with the grippers, never a fiber.
3. Leave the cable's rear end anchored in its box.

## Goal
The judges check the last episode, from its start to its end. During the episode:

| # | Condition |
|---|---|
| 1 | no part of a gripper (fingers, gripper body, wrist camera) ever touches a fiber, however lightly; the arms' other links may |
| 2 | each fiber goes through the ring's opening tip first, never around the outside of the ring |

At the end:

| # | Condition |
|---|---|
| 3 | both fibers lie entirely beyond the ring, on its far side, each through the opening, none folded back or kinked |
| 4 | the cable's front end is through the ring too: the white band around the cable, 12 mm behind its front face, has come out past the ring's far side |
| 5 | the cable's rear end is still anchored: it has not been pulled out of the box's gland, and the box, the cradle and the ring have not moved |
| 6 | nothing moves for at least 3 s after the end; a gripper may still hold the cable |

- You need not let go of the cable at the end.
- **Failure**:
  - a gripper touches a fiber during the last episode;
  - a fiber passes around the outside of the ring;
  - the cable or a fiber is damaged, or the ring, its post, the cradle or the box is knocked off its place;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of the cable and lift both grippers clear of the cable, the ring and the cradle.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms. Heights are above the table top.
- **The line**: the cradle, the cable's front end and the ring lie on one horizontal line {{ line.height_mm }} mm above
  the table, which runs to the left and a little forward (15° forward of straight left), on the left half of the table.
- **Cable**: a smooth, flexible black tube, {{ cable.diameter_mm }} mm thick, about {{ cable.free_length_mm }} mm long
  from the box to its front end, about {{ cable.mass_g }} g. Its front end is a flat face with a white band around the
  cable 12 mm behind it. Its rear end is anchored inside a fixed dark green box on the right of the table, in front of
  the right arm (210 × 180 mm, 256 mm tall, a handle on top). The cable leaves the box through a round gland on the
  box's left side, {{ line.height_mm }} mm above the table, then hangs in a loop out in front (the bottom of the loop about
  135 mm above the table) and comes back from the right into the cradle.
- **Cradle**: a fixed U-shaped channel on a post, in front of the arms, left of the middle of the table: 130 mm long,
  32 mm wide inside, its floor 228 mm above the table, along the line. The cable lies loose in it and can slide along
  it; the cable's front face sticks out about 155 mm beyond the cradle's left end.
- **Fibers**: two red nylon fibers, {{ fibers.diameter_mm }} mm thick, stick {{ fibers.length_mm }} mm out of the
  cable's front face, 16 mm apart, side by side in a horizontal plane. They are springy and bend easily. Each runs
  straight ahead for about 40 mm and then curves outward: the tips are about 62 mm apart, each about 31 mm to the side
  of the line, about 37 mm short of the ring.
- **Ring**: a fixed copper ring, {{ ring.inner_diameter_mm }} mm across its opening, its rim {{ ring.tube_mm }} mm thick,
  upright on a post on the line, its centre {{ line.height_mm }} mm above the table, facing along the line. The cable's
  front face is 110 mm from the ring. The opening is only {{ ring.inner_diameter_mm - cable.diameter_mm }} mm wider
  than the cable.
- Nothing else is on the table.
