# Cylinder rescue, guide route and oriented delivery (real robot)

## Task
One real {{ robot.model }} arm stands on a riser at a table; a receiver tray, open on one side, is clamped to its
gripper. A cylinder lies on a short sloping lane, held by a gate. In this order:
1. Press the start pad with the tray's underside: the gate drops and the cylinder rolls off the lane's end. Catch it
   in the tray.
2. Bring it to rest in the tray, lying left to right.
3. Put it into the guide channel near its entry and let it roll out past the channel's far end by itself.
4. Catch it again in the tray and bring it to rest there, lying left to right.
5. Lay it, still left to right, into the sliding pocket while the pocket moves, and leave it at rest there.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see).
- **In the tray**: the cylinder lies on the tray's floor inside its walls (seen from above, its centre within 55 mm of
  the tray's centre along both of the tray's axes) and touches the tray.
- **Left to right**: seen from above, its long axis is within 11° (0.2 rad) of the y axis.
- **At rest in** the tray or the pocket: it moves less than 5 mm relative to it, for 1 s.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cylinder is in the tray and touches the lane no more |
| 2 | in the tray, left to right, at rest in the tray |
| 3 | it has touched the channel with its centre less than 100 mm from the entry end (x < −80); later its centre passes the exit end (x = 20) while the tray does not touch it |
| 4 | in the tray again, left to right, not touching the channel, at rest in the tray |
| 5 | in the pocket: lying on its floor, touching only the pocket, left to right and at rest in the pocket, while the pocket slides faster than 20 mm/s; all of this for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - after state 1, the cylinder touches the table, the floor or the start pad;
  - any part of the robot other than the tray touches anything; the tray touches anything but the cylinder (it may
    press the start pad's lid);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a rolling cylinder or the sliding pocket keeps moving
  while you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least
  one control period of real time, often a little more (the robot service also records every step), so time the 30 s
  with a clock, not by counting steps, and keep a margin.
- The start pad works once per episode: the gate and the pocket start at the first press, and a later press does
  nothing.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the tray back level, near its start
  position and at least 50 mm above it.

## Robot Interface
The gripper ({{ robot.gripper }}) stays open, with the tray clamped on its housing; it is not part of your action,
which is the 6 arm joints.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x forward, away from the arm; y to the arm's left; z up;
z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−300, −50, 150), on a 160 × 160 mm riser (x −380 to −220, y −130 to 30, top at z = 150), facing
  +x. At the start the TCP (the point between the fingertips) is at (−20, −120, 170) with the gripper pointing
  straight down (wxyz (0, 1, 0, 0)).
- **Tray**: blue, about {{ tool.mass_g }} g with its adapter; inside 110 × 110 mm, floor 5 mm thick, walls 30 mm high and
  5 mm thick on three sides; the −x side (in the tray's frame) has no wall. The tray's frame has its origin at the centre
  of the floor's top surface and z up out of the tray. It is fixed to the hand: tray centre = TCP position
  + R · (0.12, −0.12, 0.08) m, where R is the rotation of the TCP quaternion, and the tray's axes are the TCP's turned
  half a turn about the TCP's x axis (tray x = TCP x, tray y = −TCP y, tray z = −TCP z). At the start the tray is level,
  its open side facing −x, its centre at (100, 0, 90). A grey adapter of 12 mm square bars joins it to the gripper
  (tray frame): a post on the −y wall at x = 0 up to 41 mm above the floor, a bar from there along −y to y = −120, a bar
  along −x to x = −120, and a riser there up to the gripper.
- **Cylinder**: orange, with rounded ends, {{ cylinder.diameter_mm }} mm across and {{ cylinder.length_mm }} mm long
  end to end, about {{ cylinder.mass_g }} g. At the start it lies on the lane behind the gate, its axis along y, its
  centre at (−160, 50, {{ 107 + cylinder.diameter_mm / 2 }}).
- **Lane**: a grey slab 100 mm wide (y 0 to 100) and 16 mm thick, its top from x = −180 at z = 108 sloping down to its
  end at x = 20, z = 100. It rests on a block under x −180 to −100; under the rest there is free space.
- **Start pad**: a grey lid, 50 × 50 mm, centre (100, −40), top at z = 70: 15 mm under the tray's floor at the start.
  Pressing it down 3 mm lights a red LED at (180, −40), drops the gate and starts the pocket. Released, the cylinder leaves
  the lane's end about {{ lane.release_to_edge_s }} s after the press, rolling at about 0.3 m/s along +x.
- **Guide channel**: grey, inside 140 mm wide (y 180 to 320) and 200 mm long (x −180 to 20); its floor's top slopes
  from z = 150 at the entry end (x = −180) to z = 146 at the exit end (x = 20); side walls 8 mm thick and 22 mm high; at
  the entry end a wall from x = −196 to −180, top at z = 180; the exit end is open. It is held up under x −196 to −80;
  under the rest there is free space.
- **Pocket**: a blue open box, inside 150 × 150 mm, walls 5 mm thick and 60 mm high, floor top at z = 90, its centre at
  y = −240 on a linear stage along x. Before the press it stands still with its centre at x = −40; from the press on
  its centre is at x = −40 + 80 · sin(0.5 · t) mm, t in seconds since the press: it starts towards +x at 40 mm/s, slows
  down and turns at x = 40 and x = −120, and repeats every 12.6 s.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −420 to 220, y −460 to 340,
  z 90 to 450; that row and the rest of the call are dropped (`meta.stopped` says why).
