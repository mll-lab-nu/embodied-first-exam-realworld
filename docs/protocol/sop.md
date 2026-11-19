# Real-robot trials: standard operating procedure (all tasks)

This applies to every task. Each task's own scene, robot, objects and success criteria are in the task's `SOP.md`.

Two roles; the same people may hold both:
- **Lab**: has the robot. It writes the robot's driver, runs the robot service on the robot PC, builds the scene per the
  task SOP and has an operator present at every trial ([lab guide](../lab_guide.md)).
- **Evaluator**: everything else. It makes the lab's site table and SOP, runs the AI with Harbor, gives out trial ids,
  keeps the trial sheet and organizes the judging ([maintainers.md](../maintainers.md)).

## 1. System

```
                     Cloud models (Anthropic / OpenAI)
                               ↑ internet
┌──────────────────────────────── lab site ──────────────────────────────────────┐
│  AI host (Linux + Docker, runs Harbor)                                         │
│    AI container (agent under test) ──── LAN :8000 ────┐                        │
│    live board :8090 (watch the trial, chat)           │                        │
│                                                       ▼                        │
│  Robot PC: robot service :8000 (for the AI), operator console :8080, records   │
│      ↕ every control period: joint targets / measured joints, images           │
│  Arms and cameras (fixed, calibrated)   Judges' cameras (never shown to the AI)│
└────────────────────────────────────────────────────────────────────────────────┘
```

| Device | Runs | Network |
|---|---|---|
| AI host | Harbor (the AI container) and the [live board](../live_board.md). Linux x86_64 + Docker, no GPU needed; best kept separate from the robot PC | internet (model APIs, package registries) and port 8000 of the robot PC |
| Robot PC | the robot service: port 8000 for the AI, port 8080 for the operator console | same LAN as the AI host, no internet needed. 8000 open to the AI host only; 8080 to the lab's LAN only ([firewall example](robot_api.md#network)) |
| Arms and cameras | execute joint targets, capture images | wired to the robot PC |
| Judges' cameras | record the whole trial; never shown to the AI | connected to the robot PC |

- The AI container calls the robot PC directly at `$ROBOT_URL`, set from `RW_ROBOT_URL` when Harbor starts. Nothing
  sits in between.
- The AI container reaches only the model APIs, the package registries and the robot PC (Harbor's network allowlist).
- Model keys stay on the AI host, for Harbor.

## 2. Robot service

API and rules: [robot_api.md](robot_api.md). Only four endpoints are required: `/spec`, `/observe`, `/submit`, `/finish`.

The lab fills in one driver class, `robot_service/my_robot.py` (read joints, send joint targets, grab images), and runs
the ready-made `robot_service/service.py` with it. `service.py --check` checks the driver and runs the conformance
test; every start of a trial repeats the read-only checks. A lab's own implementation of the API needs the
evaluator's agreement and must pass `robot_service/conformance.py`.

The evaluator generates the AI's prompt and the lab's task SOP with `scripts/make_task.py` from three layers: the task
template, the lab's site table and the robot's `/spec` ([task_template.md](task_template.md)).

## 3. Operator console

Open the link `service.py` prints at start, `http://<robot PC>:8080/?token=<token>` (the token is `--console-token`
or `$RW_CONSOLE_TOKEN` when given, else a new random one).

**What it shows**
- **Scene**: every camera (judges' cameras included), joint angles, time and steps left.
- **AI calls**: every API call of the AI, refused motions (`stopped`) and events.
- **AI container** (optional):
  - the agent's live transcript: what it says, the commands it runs and their output;
  - its running processes;
  - the files it writes.

  This comes from the [live board](../live_board.md) on the AI host, which reads Harbor's agent log (read-only).
  Pass its address to the service with `--live-board`.

**Talking with the AI** (assisted trials only: `"assistance": "chat"` in `service.json`)
- **Operator → AI**: type in the console (or in the [live board](../live_board.md)). The message arrives with the response to
  the AI's next API call; with the hook in `agent_side/hooks/`, it enters the model's context at its next step.
- **AI → operator**: the AI calls `POST /message`; the message shows on the console at once.
- Every message is time-stamped. A trial with any operator message is an "assisted trial": in the official scores it
  counts as a failure, and it is reported in a separate assisted table with the number of messages. Official trials
  have no chat. A pause is not an intervention (section "Buttons").

**Buttons**

| Button | When |
|---|---|
| Reset done | the scene is set and matches the reference photo. The AI can move the robot only after this |
| Pause / Resume | any trial, e.g. to check something safely; the robot holds still, the clock keeps running; not an intervention |
| End (AI stopped) | the AI's program has stopped (its session ended or it crashed) without calling `/finish`; the trial is judged on the scene as it stands |
| Fail | something unrecoverable: an object dropped, a part broken, or a failure listed in the task SOP (in tasks with `/reset`, a drop the AI can still reset is not a reason) |
| Void | a problem not caused by the AI: robot or camera fault, network loss, scene set up wrong |
| E-stop (hardware) | any danger, at once; afterwards press "Fail" (the AI's motion caused it) or "Void" (it did not), with the reason |

"Fail" and "Void" also work after the episode has ended; the verdict and reason are added to `final.json`.

## 4. Procedure

**Before the official trials (once per task)**

The lab:
- [ ] `python3 robot_service/service.py --check --task <task>` passes: the driver, holding still, the API.
- [ ] Set up the scene per the task SOP; take reference photos. If the site cannot match some reference numbers, send
      the evaluator the differences ([form](../lab_guide.md#3-run-a-trial)) and use the lab's SOP it sends back.
- [ ] Calibrate the cameras in the task SOP's coordinate frame (the driver's `info()`).
- [ ] Set joint limits and collision protection; put the e-stop within the operator's reach.
- [ ] Open the robot PC's port 8000 to the evaluator's AI host only.

The evaluator ([maintainers.md](../maintainers.md)):
- [ ] The lab's site table `sites/<lab>.md` and SOP from its form (`make_task.py <task> --new-site ... --changes ...`),
      reviewed and added to this repository; or the reference site.
- [ ] Generate the lab's task from the site table and `/spec` (`make_task.py ... --out`): the AI's prompt.
- [ ] From the AI host, `conformance.py --url` passes on a test trial.
- [ ] Dry runs: once with the scripted test agent (`agent_side/test_agent.py` as Harbor's oracle), once with an AI.
- [ ] With the lab's operator: practise the reset 3 times; each must restore the reference-photo state within 3 minutes.

**Every trial** (one operator present throughout)
1. Get a new trial id from the evaluator and start the robot service with it:
   `python3 robot_service/service.py --task <task> --trial <id>`. It checks the driver and prints the console's link.
2. Set the scene per the task SOP's section 1 ("Setting the scene before every trial"), check it against the reference photo, take a start photo, press
   "Reset done".
3. Tell the evaluator to start; they start Harbor on the AI host.
4. Do not touch the scene during the trial. If the AI asks for a reset (only in tasks that allow it), the console says so:
   1. wait for the robot to return to its start pose;
   2. set up the scene again;
   3. press "Reset done".
5. The trial ends, and the robot stops and holds, when:
   - the AI calls `/finish`;
   - the time limit is reached, or the steps run out;
   - the controller reports a fault (protective stop, e-stop);
   - the operator presses "End (AI stopped)", "Fail" or "Void".

   The service records 10 more seconds.
6. Give the trial folder (`<data>/<trial id>/`) to the evaluator and fill in the trial's row of the trial sheet.

**Trial sheet**: one row per trial, kept by the evaluator; template: [trial_sheet.csv](trial_sheet.csv). The judges
never see the columns that name the AI.

## 5. Judging

- Two judges who were not at the trial watch the recordings and judge independently; a third person settles any
  disagreement.
- Blind: recordings are named by trial id only; judges do not know which AI ran.
- Check the task SOP's "Success" items in order, on the state at the end of the trial. In tasks with `/reset`, only
  the last attempt is judged: from the last "Reset done" to the end.

| Situation | Verdict |
|---|---|
| The AI's motion causes a collision, a drop or a protective stop | fail |
| The AI runs out of time before finishing, or its program crashes | judged on the state at the end |
| Robot, camera or network fault, or the scene was set up wrong | void; redo with a new trial id |

These rules apply unless the task SOP says otherwise, which it states explicitly: e.g. a task may allow the robot to
touch a fixed part of the scene, and in tasks with `/reset` a drop in an earlier attempt is not a failure.

Scores are reported per task, robot and lab, never merged with simulation scores. Assisted trials go in a separate table.

## 6. What the lab hands in

- the driver code (`robot_service/my_robot.py`) and the output of `service.py --check`;
- calibration files, reference photos, the objects list, `/spec`;
- every trial folder: request log, joint trajectory, robot state, all camera recordings, event and message logs,
  `final.json`, start photo, and any file the task SOP adds to it (e.g. a sensor log or an end-of-trial photo);
- the trial sheet.
