# IKEA 365+ serving stand (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table.
On the table lie the parts of an IKEA 365+ serving stand (two wooden members that cross, joined by one screw), a bowl
and a cross-head screwdriver. Rebuild the stand, in this order:
1. Take the screw out of member A by turning it, and set it down on the table by itself, away from both members.
2. Lay member B across member A, down in its notch.
3. Put the screw back and turn it in through member B into member A until its head seats.
4. Lift the stand about a hand's width off the table, turn it upside down in the air and set it down.
5. Put the bowl on the stand.
6. Let go of everything and move both arms clear of the parts.

## Goal
The judges check the last episode, from its start to its end. These steps, in this order:

| # | Step |
|---|---|
| 1 | the screw comes out of member A by being turned |
| 2 | the screw lies on the table by itself: released, touching neither member, at least 30 mm from its hole |
| 3 | member B lies across member A, down in the notch: the two cross at right angles, member B's hole over member A's |
| 4 | the screw goes back through member B's hole and is turned in until its head sits down on member B |
| 5 | the stand is lifted until its lowest point is at least 100 mm above the table, turned upside down in the air (its four ends pointing up) and set down so; member B and the screw stay in place |
| 6 | the bowl is set on the stand, rim up |

And at the end of the episode:

| # | Condition |
|---|---|
| 7 | the stand stands upside down on the table on its own, member B screwed to member A with the screw's head down on member B; the bowl rests on the stand, rim up, touching nothing but the stand |
| 8 | no part of the robot holds or touches the stand, the screw or the bowl, and nothing moves for at least 3 s after the end |

- A step counts only after all the steps above it; one done before its turn must be done again after them.
- You may turn the screw with the screwdriver or with the fingers; no other tool. The screwdriver may end anywhere on
  the table, released.
- **Failure**:
  - a part is still held or touched by the robot at the end;
  - at the end of the last episode, a part or the screwdriver is off the table (one that falls in an earlier episode
    is put back by the reset);
  - a part is damaged: a member cracked or split, the screw's thread or member A's insert stripped, the screw head's
    cross worn so far that it no longer turns, the bowl broken;
  - the episode ends during a reset, before the next episode has started;
  - your motion triggers a protective stop.

Rules:
- Resets: on `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before
  you call it, let go of every part and the screwdriver and lift both grippers clear of them.

## Robot Interface
{{ robot.notes }}

Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Stand**: solid acacia wood. Each member is a bar {{ stand.member_length_mm }} mm long and about
  {{ stand.member_width_mm }} mm wide, with a block standing down at each end: {{ stand.height_mm }} mm tall in all,
  about {{ stand.member_mass_g }} g. At their middles the members have matching notches, member A's on its top face and
  member B's on its underside, so that crossed they lie flush. Member A has a threaded metal insert at its centre;
  member B has a hole through its centre with a seat for the screw's head.
- **Start**: member A stands on its two end blocks midway between the arms, about 150 mm from the table's front edge,
  its long side running left to right; the screw is turned into its centre, head up, down to the notch's floor.
  Member B stands on its end blocks, notch down, on the left arm's side, about 250 mm left of member A, its long side
  running front to back. The bowl stands rim up on the right arm's side, about 250 mm right of member A. The
  screwdriver lies farther out, about 220 mm beyond member A and 100 mm right of the middle, its tip on the left and
  its handle on the right.
- **Screw**: steel, cross-head, head {{ screw.head_mm }} mm across, {{ screw.length_mm }} mm long, about
  {{ screw.mass_g }} g; a right-hand thread (clockwise seen from the head drives it in). It goes in and out only by
  being turned, several turns.
- **Screwdriver**: a manual cross-head screwdriver whose tip fits the screw, {{ driver.length_mm }} mm long, its
  {{ driver.colour }} handle {{ driver.handle_mm }} mm across its flats, about {{ driver.mass_g }} g.
- **Bowl**: a {{ bowl.colour }} {{ bowl.material }} bowl, {{ bowl.diameter_mm }} mm across the rim, {{ bowl.height_mm }} mm high,
  about {{ bowl.mass_g }} g.
- Nothing else is on the table.
