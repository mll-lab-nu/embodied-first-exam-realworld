# Running a task on your robot

We provide the tasks, their SOPs and everything that runs the AI. You write one file, your robot's driver. Our robot
service runs around it (the AI's API, the safety checks, the recording, the operator console), the same in every lab.

**What you need**
- a **robot PC** with Python 3.11+: clone this repository and run `pip install -r requirements.txt`. Run every command
  from the repository root;
- an **AI computer** on the same network, where we run the AI: Linux x86_64 with Docker, internet access, and a login
  for us. It must reach the robot PC's ports 8000 (the AI's API) and 8080 (the console);
- an **operator** at every trial, and your task's folder, `tasks/<benchmark>/<task>` ([list](../README.md#tasks)).

## 1. Write

Fill in every `TODO` of [robot_service/my_robot.py](../robot_service/my_robot.py): read the joints, send joint
targets, grab camera images. Each docstring gives the units and frames; [fake_driver.py](../robot_service/fake_driver.py)
is a working example. Your controller keeps its own safety: joint limits, collision detection, a watchdog, an e-stop
within the operator's reach.

## 2. Check

With the robot at its start pose and people out of its reach:

```bash
python3 robot_service/service.py --check --task tasks/<benchmark>/<task>
```

It checks your driver without moving the robot, then (after you press Enter) while the robot holds still, then the
API (`eai-standard/3.0`, the protocol of the simulated tasks). Fix every FAIL line and run it again. `--driver fake` shows a passing run.

## 3. Run a trial

```bash
python3 robot_service/service.py --task tasks/<benchmark>/<task> --trial <trial id from us>
```

It checks the driver again and refuses to start on a failure, then prints the console's link (send it to us once; it
stays the same). Open it, set the scene per the task's `SOP.md`, and press **Reset done**. We start the AI; the trial
ends by itself and we collect its recordings. Pause holds the robot; for any danger, the e-stop. Stop the service
(Ctrl-C) before the next trial. Details for the operator: [protocol/sop.md](protocol/sop.md).

---

If your robot or scene cannot match something in the SOP, tell us before the first trial. Your own implementation of
the API instead of our service is fine: it must pass `python3 robot_service/service.py --check --url http://<robot PC>:8000`
([robot_api.md](protocol/robot_api.md)).
