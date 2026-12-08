# Cube flip, chute run, downstream intercept and pocket delivery (real robot)

## Task
One real {{ robot.model }} arm stands on a table beside a short route and holds a small pusher blade. An orange cube
stands on a raised launch surface; past the surface's edge a chute runs down to a pocket on the table. In this order:
1. With a short push of the blade, tip the cube over so that its −x face (the one turned away from the chute, marked
   with a black dot) ends up on top: the blade leaves the cube before it has tipped 45°, and the cube finishes the tip
   on its own.
2. Push the cube onto the chute with that face still on top.
3. Let it slide down by itself, then meet it with the blade near the chute's lower end, from the downhill side, while
   it is still sliding.
4. Bring it to rest in the pocket with the same face on top.

All of it must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **Flip**: the blade touches the cube, then lets go (no contact for more than 20 ms) while the cube is tilted more
  than 2° and less than 44° and still turning (faster than 0.4 rad/s); after that, with no blade contact, the cube's
  tilt passes 45°. The flip is complete when the −x face is on top (within 10°), the cube touches the launch surface
  and it is still: moving slower than 50 mm/s and turning slower than 0.3 rad/s.
- **Still in the pocket**: the cube touches the pocket, its centre within 40 mm of (410, 0) horizontally, the −x face
  on top (within 10°), moving slower than 40 mm/s and turning slower than 0.2 rad/s.

The judges look for these four states, in this order:

| State | Condition |
|---|---|
| 1 | a flip to the −x face, complete and held for 0.5 s |
| 2 | the cube touches the chute with its centre at x > 180 and the −x face on top, parallel to the chute's floor within 20° |
| 3 | the blade touches the cube while the cube's centre is at x > 320, the cube touches the chute, the blade's centre is farther down the chute than the cube's centre, the cube has slid at least 120 mm down the chute since state 2 (or since the blade last touched it), and it slides down the chute at 0.33 m/s or faster just before the touch |
| 4 | the cube still in the pocket for 0.5 s |

The task succeeds when state 4 is complete within 30 s of the first motion. What the robot does after that is not
judged.

- **Failure**:
  - after a let-go that counts (the flip's tilt and turning conditions above), the blade touches the cube again before
    its tilt passes 45°;
  - the cube falls off the launch surface anywhere but onto the chute, falls out of the chute or the pocket, or lands on
    the table;
  - any part of the robot touches anything other than the cube (the blade may touch only the cube): the launch
    surface, the chute, the pocket, the table;
  - a state is missing or out of order, or state 4 is not complete within 30 s of the first motion;
  - your motion triggers a protective stop.
  In state 3, a blade touch that does not meet all its conditions is not a failure; it restarts the 120 mm count.

Rules:
- Real time: the world does not wait between your calls; a sliding cube keeps sliding while you think. Run the whole
  sequence from one program, without long pauses between calls. A step takes at least one control period of real time,
  often a little more (the robot service also records every step), so time the 30 s with a clock, not by counting
  steps, and keep a margin.
- Resets: each episode's 30 s start at its own first motion. On `/reset` the robot moves to its start pose with all
  joints together, on a straight line in joint space at half the speed limits, with no regard for obstacles; if the
  safe area stops that move, the whole trial is void. Before you call it, bring the blade back level, near its start
  position, above the launch surface and clear of the cube.

## Robot Interface
The hand ({{ robot.gripper }}) holds the pusher's grip block: the gripper stays closed on it for the whole trial and is
not part of your action (6 joint targets).
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x to the robot's left, down the chute; y towards the
robot; z up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (−80, 330, 0) on the table top, facing −y (towards the route). At the start the blade is level,
  its centre at (−30, 0, 160), its pushing faces normal to x, and the gripper points straight down; the TCP (between the
  fingertips) is at (−150, 130, 200).
- **Pusher**: a blue blade, 8 mm thick (along the blade frame's x) × 50 mm wide (y) × 12 mm tall (z), centred at the
  blade frame's origin; its pushing faces are normal to the blade frame's x axis. A dark-grey side adapter joins it to
  the hand: a 12 mm square bar at blade-frame z = 35 from the grip block (x = −120, y = 130) along x to x = 0, then
  along y to y = 19, and a 12 mm square post at (0, 19) down to the blade's mid-height; the post meets the blade's +y
  end and stands 2 mm proud of each pushing face. About {{ tool.mass_g }} g. The blade's frame is fixed to the hand:
  origin = TCP position + R · (0.12, 0.13, 0.04) m, where R is the rotation of the TCP quaternion; the blade's x axis is
  the TCP's x axis, its y and z axes are opposite to the TCP's.
- **Cube**: orange, {{ cube.size_mm }} mm, about {{ cube.mass_g }} g, rigid, with a black dot in the middle of its −x
  face. At the start it stands on the launch surface, its centre at (35, −2, 137), its faces square to the world axes.
- **Launch surface**: orange, x −120 to 160, y −90 to 90, top at z = 115, with a grippy rubber top (the cube tips on
  it rather than sliding).
- **Chute**: grey, inside 100 mm wide, walls 8 mm thick and 22 mm high above its floor, open at both ends; its floor's
  centre line runs straight down from (160, 0, 113), 2 mm below the launch surface's +x edge, to (360, 0, 10): 27.25°.
  Its surface holds a cube set down on it at rest (or nearly), but a sliding cube keeps sliding and speeds up, to about
  0.4 m/s at the low end. Ticks on the walls mark every 20 mm along the slope.
- **Pocket**: a blue tray at the chute's low end, inside 120 × 120 mm around (410, 0), floor top at z = 10 (flush with
  the chute's end), walls 5 mm thick and 12 mm high, open on its −x side towards the chute.
- **Safe area**: the robot service does not run a row that would put the TCP outside x −350 to 450, y −200 to 450,
  z 40 to 450; that row and the rest of the call are dropped (`meta.stopped` says why).
