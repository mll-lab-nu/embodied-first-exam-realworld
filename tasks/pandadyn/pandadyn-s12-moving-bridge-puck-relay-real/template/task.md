# Moving bridge puck relay (real robot)

## Task
One real {{ robot.model }} arm stands at a table, with a paddle fixed to its gripper. When the robot starts, a kicker
sends a puck sliding along a short lane towards the paddle; beside the lane a bridge keeps turning, and a gate across a
second lane, the exit lane, keeps opening and closing. In this order:
1. Strike the incoming puck with the paddle while it still slides fast, back towards the turning bridge.
2. Let the puck slide onto the bridge and from the bridge onto the exit lane.
3. Touch the puck with the paddle on the exit lane.
4. Let the paddle come away from the puck, then strike it again.
5. Send the puck through the gate's doorway while the gate is wide open, without touching the gate, and on across the
   goal line in front of the backstop, not touching the paddle and with the gate still open.

All five must be done within **30 s of the robot's first motion**.

## Goal
The judges decide from recordings of the scene (your two cameras and two more that you never see) and from the robot's
own record of its TCP (the `tcp_pose` state).
- **The start**: the scene starts moving at your first control step (the first row of your first `/submit`, even a row
  that holds still): the kicker kicks the puck, the bridge starts turning and the gate starts its cycle, and a green
  lamp lights. This is the robot's first motion; the 30 s count from it.
- **Touch**: the paddle touching the puck. Only the paddle may touch anything, and only the puck.
- **Gate angle**: 0° closed (the leaf across the exit lane), 83° fully open. Two lines drawn on the exit lane from the
  hinge mark 57° (1.0 rad) and 11° (0.2 rad).

The judges look for these five states, in this order:

| State | Condition |
|---|---|
| 1 | the paddle's first touch on the puck, while the puck slides at 0.25 m/s or faster (over the 0.1 s before the touch) |
| 2 | after touching the bridge, the puck is on the exit lane and no longer touches the bridge |
| 3 | the paddle touches the puck |
| 4 | after a gap between the paddle and the puck (at least one video frame in which they do not touch), the paddle touches the puck again |
| 5 | the puck's centre crosses the doorway line x = 370 heading +x, within 55 mm of y = 120, with the gate open at least 57°; after that its centre crosses the goal line x = 480 heading +x, within 45 mm of y = 120, not touching the paddle, with the gate open more than 11° |

The task succeeds when state 5 is complete within 30 s of the start. What the robot does after that is not judged.

- **Failure**:
  - the paddle's first touch on the puck comes when the puck slides slower than 0.25 m/s (or has stopped);
  - the puck touches the gate; its centre crosses the doorway line (within 55 mm of y = 120) while the gate is open
    less than 57°; it crosses the goal line touching the paddle or with the gate open 11° or less;
  - the puck falls off the table;
  - any part of the robot other than the paddle touches anything, or the paddle touches anything but the puck (the
    lanes, the bridge, the kicker, the gate, the backstop, the table);
  - a state is missing or out of order, or state 5 is not complete within 30 s of the start;
  - your motion triggers a protective stop.

Rules:
- Real time: the world does not wait between your calls; the puck, the bridge and the gate keep moving while you
  think. Run the whole sequence from one program, without long pauses between calls. A step takes at least one control
  period of real time, often a little more (the robot service also records every step), so time the 30 s with a clock,
  not by counting steps, and keep a margin.
- Resets: each episode starts at its own first control step, and its 30 s count from then. On `/reset` the robot moves
  to its start pose with all joints together, on a straight line in joint space at half the speed limits, with no
  regard for obstacles; if the safe area stops that move, the whole trial is void. Before you call it, lift the paddle
  clear of the lanes, the gate and the backstop (TCP at z = 200 or higher).

## Robot Interface
{{ robot.notes }}

Positions are in mm, in the world frame (`### Observations`: x to the arm's right, y forward (away from the arm), z
up; z = 0 at the table top). `/spec` and the state use metres.
- **Robot**: base at (100, −300, 0), facing +y. The TCP (`tcp_pose`: the point between the fingertips, 130 mm beyond
  the flange) starts at (−10, −78, 140), the gripper pointing straight down. The gripper stays open and is not part of
  the action.
- **Paddle**: {{ robot.tool }}, about {{ paddle.mass_g }} g with its holder: a flat matte black plate 100 mm wide,
  50 mm tall and 12 mm thick. Its centre is at TCP + R · (120, 0, 40), where R is the rotation of the TCP quaternion;
  its faces are normal to the TCP's x axis and its width runs along the TCP's y axis. A grey holder runs from the back
  of the paddle, between the open fingers, to the gripper. At the start the paddle is upright, its faces normal to x,
  its centre at (−130, −78, 100), its lower edge at z = 75, above the puck's path; the holder trails on its +x side.
- **Source lane**: a white low-friction lane, x −220 to 60, y −130 to −45, top at z = 34.
- **Puck**: an orange square block, 44 × 44 mm and 24 mm tall, about {{ puck.mass_g }} g, starting at rest on the
  source lane with its centre at (35, −78), its +x face 3 mm from the lane's end. A grey kicker arm stands just
  behind it (+x side), on a pivot at (70, −150). At the start the kicker swings a quarter turn and kicks the puck
  along −x at about {{ kicker.speed_mm_s }} mm/s; it then lies beside the source lane (along y = −150, from x −50 to 70), out of the
  puck's way. Left alone, the puck slows down and stops after about {{ round(puck.slide_mm) }} mm; it slides at
  0.25 m/s or faster only for its first {{ round(puck.slide_mm * (1 - (250 / kicker.speed_mm_s) ** 2)) }} mm (about
  {{ (kicker.speed_mm_s - 250) * 2 * puck.slide_mm / kicker.speed_mm_s ** 2 }} s).
- **Bridge**: a blue platform 200 × 100 mm, top at z = 32, turning about a vertical axis at (180, −50), clockwise
  seen from above, at 0.35 rad/s (a quarter turn in 4.5 s) from the start. At the start its long side lies along x
  (x 80 to 280, y −100 to 0), in line with the source lane; after a quarter turn its end near the source lane has
  swung round to the exit lane.
- **Exit lane**: a white low-friction lane, x 90 to 530, y 65 to 175, top at z = 30; its centre line is y = 120. The
  surfaces step down 2 mm at each hand-off: source lane 34, bridge 32, exit lane 30.
- **Gate**: a yellow leaf, 120 mm long, 55 mm tall and 12 mm thick, with a small red block on top of its free end, on a
  vertical hinge at (370, 180) on the exit lane's +y edge; its lower edge clears the lane by 1.5 mm. Closed, it lies
  across the lane on the doorway line x = 370; it opens by turning its free end towards +x. From the start it repeats
  a 2.6 s cycle: it opens to 83° (1.45 rad) in 0.3 s, stays open 0.6 s, closes in 0.6 s and stays closed 1.1 s.
- **Goal line**: x = 480, drawn across the exit lane. A dark grey backstop, x 530 to 550, y 50 to 190, 80 mm tall,
  closes the lane's end.
- **Lamp**: the green start lamp stands on the table at (−200, 150).
- **Safe area**: the robot service does not run a row that would put the TCP outside x −330 to 580, y −230 to 260,
  z 90 to 400; that row and the rest of the call are dropped (`meta.stopped` says why). With the paddle upright its
  lower edge is 65 mm below the TCP.
