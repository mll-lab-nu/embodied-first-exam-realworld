# Reciprocal sliding transfer (real robot)

## Task
Two real {{ robot.model }} arms face each other across a table, each holding a flat scoop open towards the other; a
cube lies on the left scoop. Without tilting the scoops, in this order:
1. Let the cube slide along the left scoop towards its open edge.
2. Slide it onto the right scoop, which must be moving along with the left one when the cube arrives, then stop the
   right scoop with the cube resting on it.
3. Carry the cube on the right scoop to a new place.
4. Slide it back the same way onto the left scoop, which must be moving along with the right one when the cube
   arrives, then stop the left scoop with the cube resting on it.
5. Set the cube down on the output platform and leave it there at rest, clear of both scoops.

All five must be done within **30 s of the robots' first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robots'
own record of their TCPs (the `tcp_pose` state), from which they compute each scoop's centre, velocity and tilt as in
Robot Interface.
- **On a scoop**: the cube rests on that scoop's floor, touching it.
- **Arrival**: the moment the cube first touches the receiving scoop in a hand-over. At that moment the receiving
  scoop moves horizontally at 0.2 m/s or faster, and the two scoops' horizontal velocities differ by at most 0.05 m/s.
- **Braked**: within 1.5 s of the arrival, the receiving scoop comes to rest (slower than 0.02 m/s) and stays at rest.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube on the left scoop has slid more than 28 mm towards its open edge from where it started |
| 2 | an arrival on the right scoop; then, braked, the cube on the right scoop only, within 65 mm of its centre (along both scoop axes), at rest on it, for 0.5 s |
| 3 | the cube on the right scoop, and the right scoop's centre more than 60 mm from where it was at the end of state 2 |
| 4 | an arrival on the left scoop; then, braked, the cube on the left scoop only, within 65 mm of its centre, at rest on it, for 0.5 s |
| 5 | the cube on the output platform, touching neither scoop, its centre within 65 mm of (180, −220) horizontally, at rest, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robots do after that is not
judged.

- **Failure** (the first two only before state 4 is complete):
  - a scoop tilted more than 2.1° from level;
  - the cube touching neither scoop for more than 0.1 s (in a hand-over it may lose contact only for a moment);
  - the cube falling off the scoops, or landing anywhere but on the output platform;
  - the arms or scoops touching each other; any part of a robot other than the scoops touching the cube; a part of a
    robot or a scoop touching the platform or the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls, and a sliding cube keeps sliding while you think. Run the
  whole sequence from one program, without long pauses between calls. A step takes at least one control period of real
  time, often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` both arms move to their start poses with all
  joints together, on straight lines in joint space at half the speed limits, with no regard for obstacles or for each
  other; if the safe area stops that move, the whole trial is void. Before you call it, bring both scoops back level,
  near their start positions, with a gap between them.

## Robot Interface
Each gripper ({{ robot.gripper }}) carries a scoop, fixed to the gripper's housing; the scoop's adapter runs between
the open fingers. The grippers stay fully open for the whole trial: the driver ignores the two gripper values of the
action.
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x from the left arm towards the right arm; y to the left
arm's left; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Arms**: the left arm (`yam-0`, the first 7 action values) has its base on the table top at (−340, −100, 0), facing
  +x; the right arm (`yam-1`, the last 7) at (530, 20, 0), facing −x. At the start both grippers point straight down,
  fingers closing along y; the TCPs (between the fingertips) are at (−135, −40, 160) and (295, −40, 157).
- **Scoops**: two blue square scoops, each a 5 mm floor 170 × 170 mm with walls 25 mm high and 5 mm thick on three
  sides, inside 160 × 160 mm, open (no wall) on the side away from its own arm; the floors are covered with a thin
  low-friction film. A scoop's centre (the centre of its floor's top surface, 80 mm from each wall's inside face) is
  fixed to its hand: scoop centre = TCP position + R · (0.12, 0, 0.04) m, where R is the rotation of the TCP
  quaternion; the scoop's x axis points towards its open side, its z axis is the floor's normal; a scoop is level when
  that normal is vertical. The adapter enters at the middle of the back wall: a 12 mm wide post stands 6 mm inside the
  wall from the floor up to 35 mm, and a bar reaches 12 mm inside the wall 29 to 41 mm above the floor. At the start
  both scoops are level, sides along x and y: the left centre at (−15, −40, 120), open side +x; the right centre at
  (175, −40, 117), open side −x. The open edges face each other across a gap of 20 mm, the right floor 3 mm lower.
- **Cube**: yellow, {{ cube.size_mm }} mm, about {{ cube.mass_g }} g, covered with the same low-friction film: it slides
  easily on the scoops' floors. At the start it lies on the left scoop, sides along x and y, its centre at
  (25, −40, {{ 120 + cube.size_mm / 2 }}), 40 mm towards the open edge from the scoop's centre.
- **Output platform**: a wooden-brown block standing on the table, 200 (x) × 150 (y) mm, top at z = 65, centre of its
  top (180, −220, 65); x 80 to 280, y −295 to −145. The cube's goal: its centre within 65 mm of (180, −220).
- **Safe area**: the robot service does not run a row that would put the left TCP outside x −310 to 20, y −260 to 40,
  z 120 to 220, or the right TCP outside x 130 to 460, y −90 to 60, z 120 to 220; that row and the rest of the call are
  dropped (`meta.stopped` says why). If the two TCPs come closer than 400 mm, the driver stops both arms and the
  episode ends as a failure: at the start they are 430 mm apart, the scoops' open edges 20 mm apart.
