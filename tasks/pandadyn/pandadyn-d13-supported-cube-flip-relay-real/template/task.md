# Supported cube flip relay (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table. The left arm holds a shallow tray with a cube on it;
the right arm holds a small pusher plate. Working together, in this order:
1. Bring the tray, with the cube on it, to the presentation point.
2. While the tray keeps moving, tip the cube over with a short push of the pusher, so that its red face (the face
   towards the right arm at the start) ends up on top.
3. Move the cube on the tray to a new place.
4. While the tray keeps moving, tip it once more the same way, so that its blue face (its bottom face at the start)
   ends up on top.
5. Bring the tray to the output point and hold it there, the cube resting on it, blue face up.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute the tray's centre as in Robot Interface.
- **On the tray**: the cube rests on the tray floor or tips on it, touching the tray.
- **A tip**: the pusher pushes the cube and lets go of it before the cube has turned half-way over (45°), while the
  cube still turns; the cube then tips past half-way on its own, with no further pusher contact, and settles on the
  tray floor with the named face on top (within about 10°). From the pusher's first contact of that push until the
  cube passes half-way, the tray moves at 0.08 m/s or faster the whole time.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube on the tray, and the tray's centre within 25 mm of the presentation point |
| 2 | a tip that puts the red face on top; then the cube on the tray, red face up, at rest, for 0.5 s |
| 3 | the cube on the tray, more than 25 mm from where it lay at the end of state 2, not touching the pusher |
| 4 | a second tip that puts the blue face on top; then the cube on the tray, blue face up, at rest, for 0.5 s |
| 5 | the cube on the tray, blue face up, still relative to the tray, and the tray's centre within 25 mm of the output point, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure**:
  - the cube leaves the tray or climbs onto a tray wall (its centre 115 mm or more from the tray's centre along the
    tray's x or y axis);
  - the pusher touches the cube again after letting go and before the cube has passed half-way;
  - the tray moves slower than 0.08 m/s at any moment of a tip (as defined above);
  - the arms or tools touch each other; any part of a robot other than the tray and the pusher touches the cube; a
    part of a robot or a tool touches the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a tipping cube keeps tipping while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if the safe area stops that move, the whole trial is void. Before you call it, bring the tray back level near
  its start position and the pusher back up to its start height, near its start position.

## Robot Interface
Each gripper ({{ robot.gripper }}) carries its tool, fixed to the gripper's housing; the tool's adapter runs
between the open fingers. The grippers stay fully open for the whole trial: the driver ignores the two gripper values
of the action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−330, −120, 0), facing
  +x; the right arm (`yam-1`, the last 7) at (500, 140, 0), facing −x. At the start both grippers point straight down,
  fingers closing along y; the TCPs (between the fingertips) are at (−80, −35, 120) and (320, 20, 180).
- **Tray** (left tool): a light grey square tray, inside 240 × 240 mm, 5 mm floor, walls 12 mm high and 5 mm thick on
  all four sides; its floor is lined with a thin black rubber sheet. The tray's centre (the centre of the floor's top
  surface) is fixed to the left hand: tray centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of
  the TCP quaternion; the tray's x axis points away from the left arm's base. The adapter enters at the middle of the
  tray's −x wall: a 12 mm wide post stands 6 mm inside the wall from the floor up to 35 mm, and a bar reaches 12 mm
  inside the wall 29 to 41 mm above the floor. At the start the tray is level, its centre at (40, −35, 80), its sides
  along x and y.
- **Pusher** (right tool): a flat plate 8 mm thick, 50 mm wide and 12 mm tall, its face normal pointing away from the
  right arm's base (−x at the start). Its centre = TCP position + R · (0.12, 0, 0.04) m. A bar runs from the hand
  35 mm above the plate's centre, then a post and a 12 mm square bridge join it to the back of the plate at the
  plate's height. At the start its centre is at (200, 20, 140), its face towards −x.
- **Cube**: {{ cube.size_mm }} mm, about {{ cube.mass_g }} g, white, with one red face and one blue face. At the start it
  stands on the tray floor with its sides along x and y, its centre at (60, −35, {{ 80 + cube.size_mm / 2 }}), the red face
  towards +x (towards the right arm) and the blue face down.
- **Goal points** for the tray's centre (nothing marks them): the presentation point (80, 15, 80) and the output point
  (−40, 160, 100), each within 25 mm.
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −200 to 0, y −130 to 210,
  z 100 to 200, or the right TCP outside x 90 to 360, y −130 to 210, z 150 to 260; that row and the rest of the call are
  dropped (`meta.stopped` says why). With the TCP pointing down, the right TCP at z 150 puts the pusher's lower edge
  at z 104, above the tray's walls at its start height. If the two TCPs come closer than 150 mm, the driver stops both
  arms and the episode ends as a failure.
