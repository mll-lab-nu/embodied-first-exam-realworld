# Testbed: a stand-in robot PC

A MuJoCo cover-blocks scene that poses as a robot PC, to run the whole pipeline without a real robot. It is for our own
development; labs do not need it.

- It runs the **same** `robot_service/service.py`; only the driver is simulated (`mujoco_cover_blocks/driver.py`).
- The Harbor task, the AI container and the prompt are those of a real trial; the AI cannot tell the difference.
- Its world frame is the simulation's: x and y as in the task SOP, but z = 0 at the floor (the table top is at
  z = 0.765). A real robot uses the SOP's frame, with z = 0 at the table top. The AI reads the frame from `/spec`.

**Host**: Linux x86_64 with Docker usable without `sudo` (default bridge network at `172.17.0.1`), ports 18000, 18080
and 18090 free, no GPU; Python 3.11+ with `pip install -r requirements.txt`; Harbor 0.23.0.

```bash
docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks    # once
testbed/run_pipeline.sh                                                # one trial with the scripted test agent, about 1 minute
RW_AGENT=codex RW_MODEL=openai/gpt-6-astra testbed/run_pipeline.sh     # an AI instead (OPENAI_API_KEY set), up to 60 minutes
```

`run_pipeline.sh` does what the operator and we do on a real robot: `robot_pc.sh <trial id>` starts the stand-in robot
PC (AI API `172.17.0.1:18000`, console `127.0.0.1:18080`, token in `testbed/trials/.console_token`), it presses
"Reset done", then runs `scripts/run_trial.py` with the live board on `127.0.0.1:18090`. The trial's files go to
`testbed/runs/<trial id>/`; the testbed's own check of the scene is `checker` in the trial's `final.json`.

| File | Content |
|---|---|
| `mujoco_cover_blocks/` | the scene (two arms, three blocks, three cups, three cameras + two judges' cameras) and the driver |
| `robot_pc.sh` | starts the stand-in robot PC with a trial id (and an IC, and a `service.json` inside the repository) |
| `run_pipeline.sh` | one trial end to end, as above |
| `spec.json` | the testbed's `/spec`, used to generate the RoboDojo tasks' `instruction.md` |

- The driver and the API alone, without Harbor:
  `docker run --rm -v $PWD:/opt/rw:ro -e PYTHONPATH=/opt/rw rw-testbed-mujoco:local python3 /opt/rw/robot_service/service.py --driver testbed.mujoco_cover_blocks.driver:MujocoCoverBlocks --check --task /opt/rw/tasks/robodojo/robodojo-cover-blocks-real --data /tmp/trials`.
- `docker run --rm -v $PWD/out:/out rw-testbed-mujoco:local` runs the scene's self-test and writes images to `out/`.
- Before it applies the network allowlist, Harbor runs a 30 s kernel probe; on a busy host it can time out and report
  "allowlist is not supported". Run again.
