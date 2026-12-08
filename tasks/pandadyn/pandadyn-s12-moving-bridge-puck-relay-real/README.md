# Moving bridge puck relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s12-moving-bridge-puck-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM arm with a 3D-printed paddle clamped to its gripper, or any YAM that meets SOP §2 |
| Mode | real |
| Instance | `s12_moving_bridge_puck_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm stands at a table, with a paddle fixed to its gripper. When the robot starts, a kicker
sends a puck sliding along a short lane towards the paddle; beside the lane a bridge keeps turning, and a gate across a
second lane, the exit lane, keeps opening and closing. In this order:
1. Strike the incoming puck with the paddle while it still slides fast, back towards the turning bridge.
2. Let the puck slide onto the bridge and from the bridge onto the exit lane.
3. Touch the puck with the paddle on the exit lane.
4. Let the paddle come away from the puck, then strike it again.
5. Send the puck through the gate's doorway while the gate is wide open, without touching the gate, and on across the
   goal line in front of the backstop, not touching the paddle and with the gate still open.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order, helped by `files/tools/s12_record_check.py`, which reads
the robot's own record of its TCP. The scene starts at the robot's first control step: a scene controller then kicks
the puck, starts the bridge and the gate, and lights a green lamp; the 30 s count from then.

1. The paddle's first touch on the puck, while the puck slides at 0.25 m/s or faster (measured on the top camera
   over the 0.1 s before the touch).
2. After touching the bridge, the puck is on the exit lane and no longer touches the bridge.
3. The paddle touches the puck.
4. After a gap between the paddle and the puck (at least one video frame), the paddle touches the puck again.
5. The puck's centre crosses the doorway line (x = 370 mm) heading +x with the gate open at least 57° (1.0 rad); then
   it crosses the goal line (x = 480 mm) heading +x within 45 mm of the lane's centre line, not touching the paddle,
   with the gate open more than 11° (0.2 rad). Lines drawn on the lane mark both gate angles.

The task succeeds when state 5 is complete within 30 s of the start in the judged episode; what the robot does after
that is not judged.

Failure: the paddle's first touch coming when the puck slides slower than 0.25 m/s; the puck touching the gate,
crossing the doorway line with the gate open less than 57°, or crossing the goal line touching the paddle or with the
gate open 11° or less; the puck falling off the table; any part of the robot other than the paddle touching anything,
or the paddle touching anything but the puck; a state missing or out of order, or state 5 not complete within the
30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first control step. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all,
resets included) or when the time limit is up; the states are judged as they happened up to then. An operator pause
inside the judged part (the puck, the bridge and the gate keep moving), a device that misses its start or stalls, a
robot, camera or network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: one I2RT YAM that meets SOP §2, speed limits at most half the maker's, collision detection on, the paddle
  clamped to the gripper housing with the fingers held open; the driver reports the proprio group `tcp_pose` (the
  service refuses to start without it) and writes the start byte to the scene controller at every control step.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps).
- Lab: a robot PC with Python 3.11+ and a free USB port for the scene controller, an AI computer with Docker on the
  same network, an operator at every trial next to the e-stop; the paddle, puck, lanes, kicker, bridge, gate,
  backstop, scene controller and layout sheet of SOP §3 (3D prints, an Arduino, a geared stepper and two micro servos,
  `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Uncertain points, to be settled at the first build:
- The paddle is clamped around the YAM's gripper housing; we have not checked the housing's shape for a clamp on a real
  YAM. If a collar does not hold, a plate bolted to the housing's own screw holes, or to the flange between the wrist
  and the gripper, does the same job; the paddle's position relative to the TCP must stay as stated.
- The kicked puck's speed and sliding distance depend on the PTFE surfaces and the servo's sweep; check (d) of
  `files/BUILD.md` sets them. A lab whose values stay outside the ranges of `sites/reference.md` cannot run the task.
- The first strike must come within about 0.4 s of the start, with the arm at no more than half its maker's speed
  limits. In the simulation the reference motion reaches it with joint speeds up to about 2.7 rad/s, just below the
  2.75 rad/s allowed here; whether a real YAM tracks that motion closely enough is not yet tried.
- A micro servo lags the gate's 0.3 s opening by a few hundredths of a second; the judges decide the gate's angle from
  the angle lines on the lane, not from the program.

## License
The task follows Panda Dynamic Scenes S12, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model (I2RT
Robotics, MIT License) ([files/README.md](files/README.md)).
