# Testbed: a stand-in robot PC

A MuJoCo cover-blocks scene that poses as a robot PC, to run the whole pipeline without a real robot.

- It runs the **same** `robot_service/service.py`; only the driver is simulated (`mujoco_cover_blocks/driver.py`).
- The AI container, the Harbor task and the prompt are exactly those of a real trial; the AI cannot tell the difference.
- On a real robot, replace this driver with the lab's own; nothing else changes.

| File | Content |
|---|---|
| `mujoco_cover_blocks/` | the scene (two arms, three blocks, three cups, three cameras + two judges' cameras) and the driver |
| `robot_pc.sh` | starts the stand-in robot PC: AI API `172.17.0.1:18000`, console `127.0.0.1:18080` |
| `test_agent.py` | a scripted test agent: looks, moves and finishes through the public API only; does not solve the task |
| `spec.json` | the testbed's `/spec`, used to generate the repository's `instruction.md` |
| `run_pipeline.sh` | one command: start the robot PC → press "Reset done" → build the lab's task with `make_task.py` (reference site by default, `RW_SITE=` for another) → Harbor run → show the records |

## Usage

```bash
docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks   # local only, never pushed
testbed/run_pipeline.sh                                              # scripted test agent (Harbor oracle)
RW_AGENT=claude-code RW_MODEL=<model> testbed/run_pipeline.sh         # a real AI
```

- Console: `ssh -L 18080:127.0.0.1:18080 <host>`, then open `http://127.0.0.1:18080/?token=<token>`; the token is in
  `testbed/trials/.console_token`.
- Trial records go to `testbed/trials/<trial id>/`, Harbor results to `testbed/runs/<trial id>/jobs/`; neither is committed.
- API only: `robot_service/conformance.py --url http://172.17.0.1:18000`.
- Before it applies the network allowlist, Harbor runs a 30 s kernel probe; on a busy host it can time out and report
  "allowlist is not supported". Run again.
