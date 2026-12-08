# Sliding receive, align and deliver (real robot)

## Task
One real {{ robot.model }} arm stands on a table and holds a shallow square tray, open on one side. A small cube waits at
the top of a slightly sloping, slippery lane; when a light beam under the tray is first broken, a latch lets the cube
go and it slides down the lane and off its end. Beside the lane a flat platform slides slowly to and fro on a rail,
started by the same beam. In this order:
1. Receive the cube on the tray as it slides off the lane.
2. With the tray kept level, move the tray so that the cube slides across it by itself to the staging mark, and comes to
   rest there.
3. Carry the cube on the tray through waypoint A, then waypoint B.
4. Bring the tray to the match point beside the moving platform and move along with the platform.
5. Put the cube onto the platform, so that it rests there, clear of the tray.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state). Tray positions are those of the tray frame's origin (Robot Interface).
- **Rests on the tray**: the cube lies on the tray and moves less than 5 mm relative to the tray.
- **Level**: the tray's z axis is within 2.1° of vertical.

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the cube, having slid off the lane's end, rests on the tray, not touching the lane, its centre at x > 120, for 0.3 s |
| 2 | after the tray has accelerated horizontally at more than 0.54 m/s² (the TCP), and the cube has slid more than 25 mm on the tray from where it rested in state 1, the cube rests on the tray with its centre within 14 mm of the staging mark, for 0.5 s; the tray stays level from the end of state 1 to the end of state 2 |
| 3 | with the cube on the tray, the tray comes within 22 mm of waypoint A (130, −50, 130), and later within 22 mm of waypoint B (220, −120, 130) |
| 4 | with the cube on the tray, the tray is within 12 mm of the match point (the platform's centre + (340, 0, 8), on its top surface: z = 98) while its velocity differs from the platform's by less than 50 mm/s |
| 5 | the cube lies on the platform, not touching the tray, its centre within 70 mm of the platform's centre in x and in y, and moves less than 5 mm relative to the platform, for 1 s |

The task succeeds when state 5 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - from the end of state 1 to the end of state 4, the cube leaves the tray (its centre more than 15 mm below the tray
    floor or more than 110 mm from the tray's centre in x or in y);
  - the cube falls to the table, or out of the scene, at any time;
  - any part of the robot touches anything other than the cube (the tray may touch only the cube): the lane, the latch,
    the platform, its rail, the beam posts, the table;
  - a state is missing or out of order, or state 5 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; a sliding cube keeps sliding and the platform keeps moving
  while you think. Run the whole sequence from one program, without long pauses between calls. A step takes at least
  one control period of real time, often a little more (the robot service also records every step), so time the 30 s
  with a clock, not by counting steps, and keep a margin.
- The beam fires once per episode: the first time anything breaks it, by your motion, the latch opens and the platform
  starts, as Robot Interface says; neither can be started again within the episode.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the tray back level, near its start
  position, clear of the lane and the platform.

## Robot Interface
The hand ({{ robot.gripper }}) holds the tray's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x to the robot's left, along the lane towards its exit; y
towards the robot; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−50, 280, 0) on the table top, facing −y. At the start the tray is level, its frame's origin at
  (240, −60, 100), and the gripper points straight down; the TCP (between the fingertips) is at (120, 60, 140).
- **Tray**: blue, floor 190 × 190 mm and 5 mm thick, inside 180 × 180 mm, walls 30 mm high and 5 mm thick on its +x, +y
  and −y sides, open (no wall) on its −x side; its floor is covered with a slippery film; about {{ tray.mass_g }} g with
  its adapter. Its frame's origin is the centre of the floor's top surface (z up, x and y along the walls). The staging
  mark is a circle drawn on the floor around the point (30, 0) of the tray frame. A dark-grey adapter joins the tray to
  the hand: a post on the middle of the +y wall (rising 6 mm above it, 6 mm into the tray), a bar from there to tray
  frame (0, 120, 35), and a bar along −x to a grip block that the fingers hold. The tray's frame is fixed to the hand:
  origin = TCP position + R · (0.12, 0.12, 0.04) m, where R is the rotation of the TCP quaternion; the tray's x axis is
  the TCP's x axis and its z axis is opposite to the TCP's.
- **Cube**: orange, {{ block.size_mm }} mm, about {{ block.mass_g }} g, slippery faces. At the start it rests on the
  lane, its centre at (−230, 3), held by the latch flap on its +x side.
- **Lane**: orange, 110 mm wide (y −55 to 55), from x = −258 (its high end, with an end wall) to x = 102 (its exit
  edge, top surface at z = 75), sloping down towards +x by about 6°; slippery top; two 8 mm guide strips keep the cube
  on the line y = 3 until x = 60. Released, the cube slides down by itself and leaves the exit edge at about 0.45 m/s,
  about 1.5 s after the beam fires.
- **Beam**: an invisible light beam along y, from (300, −300, 85) to (300, 100, 85), between two black posts (20 × 20 mm,
  110 mm tall) at its ends; it runs 10 mm under the tray's floor at the start.
- **Platform**: blue, 280 (x) × 160 mm, top surface at z = 90, on a carriage that slides along x on a rail at y = −160
  (rail and carriage below z = 70). Its centre is the centre of its top surface. Until the beam fires it stands still,
  its centre at (−309.2, −160). From the moment the beam fires (t = 0) its centre is at x = −309.2 + 200 sin(0.2 t) mm
  (t in s): it starts towards +x at 40 mm/s, reaches x = −109.2 at about 7.9 s, and turns back. The match point is
  thus at x = 30.8 + 200 sin(0.2 t), y = −160, z = 98.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −650 to 450, y −250 to 350,
  z 70 to 400; that row and the rest of the call are dropped (`meta.stopped` says why).
