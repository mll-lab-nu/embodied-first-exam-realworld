# Load, switch and recover (real robot)

| | |
|---|---|
| Task ID | `pandadyn-s08-load-switch-recover-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | One I2RT YAM with its stock linear gripper, or any YAM arm that meets SOP §2 |
| Mode | real |
| Instance | `s08_load_switch_recover`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
One real I2RT YAM arm with an I2RT linear gripper (parallel, 94 mm stroke) stands at a table with two belts.
A short conveyor carries a small cube (the part) under the gripper; a wide, slow lane belt carries an open cart
towards a switch, a pivoting blade that sends the cart into one of two lanes. First press the start button with a
fingertip: it starts both belts. Then, in this order:
1. Grip the part with both fingers while it still rides the conveyor, and lift it about a hand's width.
2. Drop it into the moving cart and let go, without stopping the cart.
3. Before the cart reaches the switch, push the switch over with a finger so that it sends the cart into the lane
   nearer to you; it must stay there.
4. Let the switch turn the cart into that lane.
5. Grip the part again, lift it out of the cart and hold it up, clear of the cart, before the cart runs far down the
   lane.

All five must be done within **30 s of the robot's first motion**.

## Success criteria
Two judges check five states in the recordings, in this order, helped by the robot's own record of its TCP and
gripper (`files/tools/s08_record_check.py` times the grips and releases and gives the deadline as video frames). The
cart's centre is the middle of its floor's top surface, read against marks on the near lane's outer guide.

1. The part gripped by both fingers while it still rides the conveyor (its centre not yet past the conveyor's end);
   then, still gripped, its centre above z = 200 mm.
2. The part let go and lying in the cart, while the cart moves with the belt.
3. After state 2, a finger touches the switch's blade or handle; then the blade stands turned by at least 29°
   (0.5 rad) with its tip towards +x, still, while the cart's centre is still before y = 105 mm.
4. The cart has touched the blade and passed it on its −x side into the near lane, its centre past y = 230 mm.
5. After state 4, for 1 s: the part gripped, its centre at least 100 mm above the cart's floor (z ≥ 145 mm), not
   touching the cart, with the cart's centre still before y = 430 mm.

The task succeeds when state 5 is complete within 30 s of the robot's first motion (the arm's or the gripper's) in the
judged episode; what the robot does after that is not judged.

Failure: the cart touching the blade, or its centre passing y = 105 mm, before state 3; the cart stopped (held,
pushed back or blocked) for more than 0.1 s before state 4; the part falling out of the cart after state 2 and before
state 5; the cart's centre passing y = 430 mm before state 5 is complete; any part of the robot touching anything but
the start button's cap, the part, the cart, and the blade with its handle (only the fingers may touch those); a state
missing or out of order, or state 5 not complete within the 30 s. A protective stop caused by the AI's motion fails
the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause inside
the judged part (the belts keep running), a belt that does not start or stalls, a robot, camera or network fault, or a
scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: one I2RT YAM (6 joints) with its stock linear gripper (94 mm stroke) that meets SOP §2, joint position control
  at 100 Hz, speed limits at most half the maker's, the start pose with joint 4 at −1.581 rad allowed; the driver
  reports the proprio group `tcp_pose` at the TCP between the fingertips (the service refuses to start without it) and
  the gripper opening as the `joint_pos` column `gripper`.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' three cameras
  of SOP §4 (≥ 1920 × 1080, 30 fps; two of them level at 200 and 145 mm).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop and the belt controller; the part, cart, part conveyor, lane belt with its guides, switch, start button
  and belt controller of SOP §3 (3D prints, aluminium extrusion, two NEMA 17 steppers, an Arduino; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

The two belts and the switch are built by the lab (`files/BUILD.md`); they have not yet been built and tried with a
YAM. Their acceptance checks (`files/BUILD.md` §6) must pass before the first trial: in particular that the turned
blade sends the cart into the near lane every time and that the belts run at their speeds.

## License
The task follows Panda Dynamic Scenes S08, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model (MIT
License, copyright I2RT Robotics) ([files/README.md](files/README.md)).
