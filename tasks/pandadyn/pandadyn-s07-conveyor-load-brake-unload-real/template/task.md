# Conveyor load, brake and unload (real robot)

## Task
One real {{ robot.model }} arm with its {{ robot.gripper }} stands at a table.
A small part lies on a belt conveyor, and a carriage stands on a straight rail beside it; both start moving by
themselves when the robot first breaks a light beam over the belt. In this order:
1. Grip the part with both fingers while it is still riding the running belt, and lift it.
2. Set the part on the running carriage's tray and let go of it while the carriage is still running.
3. Grip the carriage's upright handle with both fingers, so that the carriage stops, the part still on its tray.
4. Grip the part again and lift it off the carriage.
5. Set the part down in a small open box (the dock), near its centre, and leave it there at rest.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP and gripper (the `tcp_pose` and `joint_pos` states).
- **Gripped**: both fingers touch the object and hold it.
- **Lifted**: the part gripped and the TCP at z = 155 or higher.
- **At rest**: moving less than 5 mm in 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the part gripped while it rides the running belt (it moves with the belt until the fingers close on it), then lifted |
| 2 | the part rests on the carriage's tray and no finger touches it, while the carriage is still running |
| 3 | both fingers grip the handle, and touch nothing else of the carriage; the carriage has stopped; the part is on the tray within 70 mm of the tray's centre in x and in y; for 1 s |
| 4 | the part gripped again and lifted, touching nothing but the fingers |
| 5 | the part rests on the dock's floor, its centre within 40 mm of the dock's centre (inside the circle drawn there), no finger touching it, at rest for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - the carriage reaches the end of its rail (its light turns red) before state 4;
  - the part falls off the carriage, out of the fingers or onto the table at any time after state 1;
  - after the carriage has stopped, the hand pushes or pulls it along its rail;
  - any part of the robot touches the belt, the conveyor, the start beam's post or arch, the rail, the dock or the
    table (only the fingers may touch anything, and only the part and the carriage's tray and handle);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; once started, the belt and the carriage keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion (the arm's or the gripper's). On `/reset` the robot moves to
  its start pose with all joints together, on a straight line in joint space at half the speed limits, with no regard
  for obstacles, and the gripper opens to 48 mm on the way, so anything it holds falls; if the safe area stops that
  move, the whole trial is void. Before you call it, set the part down, open the gripper and lift the TCP to z = 200 or
  higher.

## Robot Interface
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the robot; y to the robot's left;
z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−480, 0, 0), facing +x. At the start the TCP (the point between the fingers, 130 mm beyond the
  flange) is at (−260, −200, 150), with the gripper pointing straight down; the fingertips reach 17 mm below the TCP.
  The fingers close along y and start 48 mm apart. The gripper value is the opening between the fingers (0 to 0.094 m);
  a target narrower than the object grips it with a steady force of about 10 N.
- **Conveyor**: a dark belt, 100 mm wide, running along y with its top at z = 74; it carries from y = −330 to y = −70,
  its centre line at x = −260. Its frame spans x −340 to −180. Past y = −70 the part falls off the belt's end.
- **Part**: an orange cube, {{ part.size_mm }} mm, about {{ part.mass_g }} g. At the start it lies still on the belt, its
  centre at (−260, −260, {{ 74 + part.size_mm / 2 }}), its faces along the axes.
- **Start beam**: an invisible light beam along the belt's centre line (x = −260) at z = 122, between a post at the
  belt's upstream end (y = −355) and an arch just past its downstream end (y = −25, legs at x = −340 and −180, top
  bar 130 mm high). The belt and the carriage stand still until something first breaks the beam; from that moment on
  they run by themselves, whatever the robot does: the belt carries the part towards +y at {{ conveyor.speed_mm_s }} mm/s
  (for 8 s, then it stops), and the carriage runs towards +y at {{ carriage.speed_mm_s }} mm/s. Lowering the fingertips
  below z = 122 anywhere over the belt breaks the beam; at the start they are 11 mm above it. The part passes under the
  beam.
- **Carriage**: on a straight rail along y at x = −40. A blue open tray, inside 170 (x) × 110 (y) mm, its floor top at
  z = 64, walls 9 mm high (rim at z = 73) and 5 mm thick. An upright grey handle stands at the tray's −x end, 6 mm
  from its wall: x −164 to −136 (28 mm), 36 mm wide along y, centred on the carriage, from z = 61 to 137. At the start
  the carriage's centre is at y = −157. When both fingers press the handle's two side faces (its ±y faces), the handle
  senses the grip and the carriage's drive stops it within 0.1 s and keeps it there for the rest of the episode; the
  hand must come to rest with it. Otherwise the drive stops it at the end of the rail, with its centre at y = 290, and
  its light turns red.
- **Dock**: a blue open box, inside x −365 to −235 and y 160 to 280 (centre (−300, 220)), walls 5 mm, floor top at
  z = 15, rim at z = 55. A circle of radius 40 mm around its centre is drawn on its floor.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −380 to 100, y −380 to 340,
  z 25 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).
