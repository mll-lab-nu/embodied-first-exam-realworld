# Moving grasp handover (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table. An orange bar lies on a stopped conveyor belt, and a
blue box (the slot) stands on a linear stage that can slide it back and forth. In this order:
1. Press the start button with a gripper's fingertips: the belt and the slot start moving.
2. Grasp the bar with the left gripper while it rides the running belt, and lift it a few centimetres.
3. Carry it, still moving, through the presentation point.
4. Hand it to the right gripper while it keeps moving: both grippers hold it together for a moment, then the left
   gripper opens wide and lets go.
5. Lay the bar into the sliding slot and let go while the slot is moving, so that it lies in the slot as the slot moves.

All of it must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs and grippers (the `tcp_pose` and `joint_pos` states). "Holds" means both fingers of that
gripper touch the bar.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the left gripper closes on the bar while the bar rides the running belt; then, still held by it, the bar's centre rises above z = 125 |
| 2 | held by the left gripper, the bar's centre passes within 70 mm of the presentation point while the bar moves faster than 15 mm/s |
| 3 | both grippers hold the bar while it moves faster than 40 mm/s, for 0.3 s |
| 4 | the left fingers let go of the bar while it moves faster than 40 mm/s; then for 0.3 s the right gripper alone holds it, the left gripper is open wider than 65 mm and the bar moves faster than 40 mm/s |
| 5 | the right fingers let go of the bar while the slot moves faster than 20 mm/s; then the bar lies in the slot, touching it and held by neither gripper, moves less than 10 mm relative to the slot, and the slot moves faster than 20 mm/s, all for 0.7 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - after state 1 and until state 4 is complete, the bar's centre goes below z = 80 (it falls, or comes back down
    onto the belt);
  - the arms touch each other; any part of a robot other than the fingers touches anything; the fingers touch anything
    but the bar and the start button;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop, or the driver's proximity stop (Robot Interface).

Rules:
- Real time: the world does not wait between your calls; once started, the belt and the slot keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the motion with a
  clock, not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other, and both grippers go back to their start opening on the way, so a bar still held is dropped. Before you call
  it, let go of the bar and bring both hands back above z = 200, near their start positions.

## Robot Interface
Each arm has its bare {{ robot.gripper }}, no tool; each arm's gripper opening is the 7th value of its part of the
action (0 = closed .. 0.094 m = open).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base at (−340, −60, 0), facing +x; the right arm
  (`yam-1`, the last 7) at (480, −40, 0), facing −x. At the start each TCP (between the fingertips) points down, tilted
  30° away from its own base: left TCP at (−140, −60, 150), its z axis (0.5, 0, −0.866); right TCP at (280, −40, 200),
  its z axis (−0.5, 0, −0.866). The fingers of both grippers close along y; both grippers are open 48 mm.
- **Conveyor**: a belt about {{ conveyor.belt_width_mm }} mm wide, centred on x = −80, its top at z = 64, running along
  y from y = −220 or further back to its end at y = 45. It stands still until the start button is pressed, then runs
  towards +y at about {{ conveyor.speed_mm_s }} mm/s. Past its end the bar falls onto the table.
- **Bar**: orange, 220 (x) × 34 (y) × 36 (z) mm, about {{ bar.mass_g }} g, a black line along the middle of each long
  side and tick marks every 20 mm. At the start it lies on the belt, its long sides along x, its centre at
  (−80, −131, 82).
- **Start button**: a dome push button, {{ button.diameter_mm }} mm across, its top at (440, −290, 90) on a small black
  box. Pressing it down about {{ button.travel_mm }} mm with the fingertips (a force of about {{ button.force_n }} N)
  starts the belt and the slot at the same moment. Later presses do nothing.
- **Slot**: a blue open box, inside 250 (x) × 130 (y) mm and 60 mm deep, its inner floor's top at z = 90 and its centre
  at x = 240, on a linear stage along y. Before the start its centre is at y = −19. From the press it moves as
  y = −19 + 200 · sin(0.175 · t) mm (t in s since the press): towards +y at 35 mm/s at first, turning back at y = 181
  after 9 s, through −19 again after 18 s, turning back at y = −219 after 27 s. It moves slower than 20 mm/s only within
  3.5 s of a turn.
- **Presentation point** for the bar's centre (nothing marks it): (70, −50, 140).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −300 to 120, y −300 to
  150, or the right TCP outside x 0 to 520, y −360 to 300, or either TCP outside z 80 to 350; that row and the rest of
  the call are dropped (`meta.stopped` says why). If the two TCPs come closer than 80 mm, the driver stops both arms
  and the episode ends as a failure.
