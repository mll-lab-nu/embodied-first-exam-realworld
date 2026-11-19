# Buzz wire (real robot)

## Task
Two real {{ robot.model }} arms, each with a {{ robot.gripper }}, stand side by side at a table. You control them
through the robot service (`## Robot API`).
{{ robot.notes }}

A bent metal wire stands on a wooden deck. A wand with a metal ring lies on the deck, its ring around the wire's start
end. This is the classic buzz-wire game:
1. Pick up the wand.
2. Guide the ring along the whole wire, from the start end to the finish end, without the ring or its stem ever
   touching the wire.
3. Lay the wand down on the deck at the finish end, its ring around the finish block, and let go of it.

You get up to three attempts: each `/reset` starts a new one from the same start state. Only the last attempt is judged.
On `/reset` the robot moves straight to its start pose, joint by joint, with no regard for obstacles. Before you call
it, let go of the wand and lift both grippers clear of the wand and the wire. If a gripper still holds the wand when
you call `/reset`, the operator stops the robot and the trial fails.

## Scene
Directions: left/right = world −x/+x; front = +y, away from the arms.
- **Deck**: a wooden stand on four legs, 520 mm (front to back) × 369 mm, its top {{ deck.height_mm }} mm above the
  table, in the middle of the table in front of the arms. It is fixed.
- **Wire**: a {{ wire.diameter_mm }} mm brass rod bent into an upside-down U, standing in a vertical plane that runs
  from front to back, a little right of the middle. Its two legs stand 350 mm apart, each in a small block (8 × 8 mm,
  12 mm tall) glued on the deck: the **start** block nearer the arms, the **finish** block farther out. Each leg rises
  straight up and turns towards the other through a 90° bend of about 41 mm radius; the straight top bar between the
  bends has its centre line 157.5 mm above the deck top. The wire is fixed.
- **Wand**: a closed ring of {{ wand.loop_wire_mm }} mm brass wire, {{ 2 * wand.loop_radius_mm }} mm across its centre line, on a
  short straight stem pointing away from the ring's centre, with a wooden handle 45 mm long, 16 mm tall and 9.8 mm
  thick that spans 31–76 mm from the ring's centre. It weighs about {{ wand.mass_g }} g; a thin flexible lead runs from the
  handle's far end up out of view (part of the touch detector). At the start the wand lies on the deck with its ring
  around the start block, the handle pointing forward and to the left.
- The ring cannot come off the wire. Centred on the wire, it clears it by about 12.6 mm on every side.

## Success
A **touch** is any contact between the wand's metal (the ring and its stem) and the wire. An electrical circuit through
the wire and the ring records every touch. A touch is not reported to you and does not stop the robot.

The judges check the last attempt, from its start to the end of the episode:

| # | Condition |
|---|---|
| 1 | no touch during the attempt |
| 2 | the wand lies on the deck at the finish block: its ring around the block, the ring's centre within 5 mm of the block's centre; the handle points back towards the arms, about 11° to the left of straight back (within ±10°). The ring may lie either side up |
| 3 | the wand is released (neither gripper holds or touches it) and does not move for at least 3 s after the end |

- The wooden handle, the fingers or any other part of the robot touching the wire is not a touch. You may hold the wand
  by its handle or by its ring.
- **Failure**:
  - a touch during the last attempt;
  - the wand is still held at the end;
  - at the end, the wire is bent by more than 1 mm, or another part is damaged;
  - a gripper still holds the wand when you call `/reset`;
  - the episode ends during a reset, before the next attempt has started;
  - your motion triggers a protective stop.

The judges decide from the recordings and the touch log after the episode. During the episode there is no success
signal.
