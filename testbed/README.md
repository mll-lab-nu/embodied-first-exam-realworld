# Testbed: a stand-in robot PC

A MuJoCo cover-blocks scene that poses as a robot PC, to run the whole pipeline without a real robot.

- It runs the **same** `robot_service/service.py`; only the driver is simulated (`mujoco_cover_blocks/driver.py`).
- The AI container, the Harbor task and the prompt are exactly those of a real trial; the AI cannot tell the difference.
- On a real robot, replace this driver with the lab's own; nothing else changes.
- Its world frame is the simulation's: x and y as in the task SOP, but z = 0 at the floor (the table top is at
  z = 0.765). A real robot uses the SOP's frame, with z = 0 at the table top. The AI reads the frame from `/spec`.

| File | Content |
|---|---|
| `mujoco_cover_blocks/` | the scene (two arms, three blocks, three cups, three cameras + two judges' cameras) and the driver |
| `robot_pc.sh` | starts the stand-in robot PC and waits until it answers: AI API `172.17.0.1:18000`, console `127.0.0.1:18080` |
| `test_agent.py` | a scripted test agent: looks, moves and finishes through the public API only; does not solve the task |
| `spec.json` | the testbed's `/spec`, used to generate the repository's `instruction.md` |
| `run_pipeline.sh` | regression test of the whole pipeline: the steps of the [README quick start](../README.md#quick-start-the-whole-pipeline-without-a-robot) in one script, with the test agent and the live board on 127.0.0.1:18090 (`RW_AGENT=codex RW_MODEL=...` for a real AI) |

## Usage

The steps are in the [README quick start](../README.md#quick-start-the-whole-pipeline-without-a-robot): build the
image, `robot_pc.sh <trial id>`, press "Reset done", `make_task.py ... --out`, `harbor run`.

- Console: on another computer, `ssh -L 18080:127.0.0.1:18080 <host>`; then open
  `http://127.0.0.1:18080/?token=<token>`, the token being in `testbed/trials/.console_token`.
- Trial records go to `testbed/trials/<trial id>/`; neither they nor `runs/` are committed.
- The API alone: start a new trial (`robot_pc.sh T-API-1`), press "Reset done", then
  `python3 robot_service/conformance.py --url http://172.17.0.1:18000 --finish`.
- Before it applies the network allowlist, Harbor runs a 30 s kernel probe; on a busy host it can time out and report
  "allowlist is not supported". Run again.
- `docker run --rm -v $PWD/out:/out rw-testbed-mujoco:local` runs the scene's self-test and writes images to `out/`.
