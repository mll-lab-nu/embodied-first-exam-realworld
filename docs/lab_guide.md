# Running a task on your robot: the lab's guide

We provide the tasks, their operator SOPs, the robot service and everything on the AI side. A lab has one job: **write
the service for its robot**. In practice that is one file, `robot_service/my_robot.py`, the robot-specific part. Our
`robot_service/service.py` runs around it: it serves the AI's API, enforces the safety limits, records the trial and
runs the operator console. That part is the same in every lab, so results compare across labs.

**Before you start**: a robot PC with Python 3.11 or newer. Clone this repository and run
`pip install -r requirements.txt`. Run every command from the repository root. Your task is one folder,
`tasks/<benchmark>/<task>` (see the [list](../README.md#tasks)); the examples below use
`tasks/robodojo/robodojo-cover-blocks-real`.

## 1. What you write

Fill in every `TODO` of [robot_service/my_robot.py](../robot_service/my_robot.py). Each method's docstring gives exact
units and frames. [robot_service/fake_driver.py](../robot_service/fake_driver.py) is a working example laid out the same
way.

| Method | What it does | Units, frame |
|---|---|---|
| `info()` | describes the robot, read once: joints with their limits and speeds, start pose, control rate, the cameras the AI sees with their calibration, the judges' cameras, the state layout, the watchdog time | rad, rad/s, Hz; intrinsics in pixels; extrinsics 3×4, OpenCV axes, metres, in the task SOP's world frame |
| `read()` | the measured joints and state now, and any fault (protective stop, e-stop) | rad (grippers 0 = closed .. 1 = open); poses `[x, y, z, qw, qx, qy, qz]`, m |
| `command(q)` | sends joint targets and returns at once; called every control period | as `read()` |
| `hold()` | stops and holds the current position | |
| `heartbeat()` | called at 10 Hz: feeds your controller's watchdog, so that the robot stops if the service dies | |
| `images(names)` | the latest frame of each camera | uint8 RGB, (height, width, 3) |
| `link_pose(link)` | a link's measured pose, for the wrist cameras and the hands' poses | m, quaternion wxyz, world frame |
| `fk(q)`, `ik(...)` | optional: forward and inverse kinematics for the AI, and a safe-area box | m, quaternion wxyz, world frame |

- The task's `service.json` names the cameras the AI sees and any state it needs (e.g. `tcp_pose`, each hand's pose).
  The check below tells you what is missing.
- Your controller keeps its own safety: joint limits, collision detection (reported by `read()` as `fault`), the
  watchdog and an e-stop within the operator's reach.
- The service calls the methods from several threads at once: `read()` and `command()` must never wait for a camera.

## 2. Check it

With the robot at its start pose and people out of reach:

```bash
python3 robot_service/service.py --check --task tasks/robodojo/robodojo-cover-blocks-real
```

- It checks your driver against the contract and the task without moving anything. Then it asks you to press Enter
  and checks `hold()` and `command()` while the robot holds still. Last, it runs the API's conformance test against
  the service.
- Each line is PASS, WARN or FAIL. Fix the FAIL lines and run it again.
- To see a passing run, try the fake robot first: add `--driver fake`.

Every start of a trial repeats the read-only checks, and the service refuses to start on a failure.

## 3. Run a trial

Follow the task's operator SOP, `tasks/<benchmark>/<task>/SOP.md` (scene, robot, objects, success), and the procedure
shared by all tasks, [protocol/sop.md](protocol/sop.md) (console buttons, what ends a trial).

1. **Once**: build the scene as the SOP says. If your lab cannot match some of its numbers (another arm or camera, a
   dimension), send us the differences before the first trial (form below). We send back your lab's own SOP,
   `sites/<your lab>.SOP.md`.
2. **Each trial**, with a new trial id from us:

   ```bash
   python3 robot_service/service.py --task tasks/robodojo/robodojo-cover-blocks-real --trial T-0001
   ```

   It checks the driver, then prints the operator console's link. Set the scene per the SOP, check it against the
   reference photo, and press **Reset done** in the console.
3. We start the AI from our AI host. Nobody touches the scene. The trial ends by itself: the AI finishes, time or steps
   run out, or the robot reports a fault. The operator can also end it with a console button: Fail, Void or
   End (AI stopped) ([when](protocol/sop.md#3-operator-console)).
4. Send us the trial folder, `~/trials/<trial id>/`, and the operator's note.

The first session is a rehearsal. We run a scripted test agent, which lifts one hand 5 cm and back and opens a gripper;
then one AI. The operator practises the reset three times.

**The form**: one `slot: value` line per number that differs from the reference. The slots and their allowed ranges
are in the task's `sites/reference.md`.

```
task: robodojo-cover-blocks-real
site.name: mylab-ur5e-1
robot.model: UR5e
robot.base_spacing_mm: 620
head_camera.pitch_deg: 55
```

**Network**: our AI host must reach the robot PC on port 8000; keep that port closed to everyone else
([firewall example](protocol/robot_api.md#network)). The console (port 8080) is for the operator, on the robot PC
itself; add `--console-bind 0.0.0.0` to open it to your LAN.

Everything else is ours: the AI host, the AI's prompt built from your site and your robot, the dry runs, the judging
([maintainers.md](maintainers.md)).
