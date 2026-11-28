# Real-robot trials: the procedure for every task

Each task's scene, robot, objects and success criteria are in its own `SOP.md`. This page is the rest, the same for
every task. Three roles: the lab's **operator** runs the trials on the robot ([lab guide](../lab_guide.md)); **we**, the
evaluator, run the AI from the lab's AI computer ([maintainers.md](../maintainers.md)); two **judges** score the
recordings.

## 1. Before the first trial

- The lab: `python3 robot_service/service.py --check --task <task>` passes; the scene is built per the task SOP, the
  cameras calibrated in its coordinate frame; joint limits and collision protection are set, the e-stop is within the
  operator's reach.
- With us, once: a dry run with the scripted test agent, one AI run, and three practice resets, each restoring the
  reference-photo state within 3 minutes.

## 2. The robot service

`python3 robot_service/service.py --task <task> --trial <id>`: one start per trial, with a new trial id from us. It
checks the driver and refuses to start on a failure, then prints the console's link. The API, `eai-standard/3.0`:
[robot_api.md](robot_api.md).

## 3. Operator console

It shows every camera (the judges' cameras included), the robot's joints, the time and steps left, and the AI's calls.

| Button | When |
|---|---|
| Reset done | the scene is set and matches the reference photo. The AI can move the robot only after this |
| Pause / Resume | to check something safely: the robot holds still, the clock keeps running; not an intervention |
| Fail | something unrecoverable: an object dropped, a part broken, or a failure the task SOP lists (in tasks with `/reset`, a drop the AI can still reset is not a reason) |
| Void | a problem not caused by the AI: a robot or camera fault, network loss, the scene set up wrong |
| E-stop (hardware) | any danger, at once; then "Fail" (the AI's motion caused it) or "Void" (it did not), with the reason |

"Fail" and "Void" also work after the end; the verdict goes into `final.json`.

**Assisted trials** only (`"assistance": "chat"` in the task's `service.json`; official trials have none): the console
also has a chat with the AI. Every message is logged; a trial with any message counts as a failure in the official
scores and is reported in a separate table.

## 4. Every trial

1. Start the robot service with the next trial id of our trial sheet ([template](trial_sheet.csv)); in tasks with
   initial conditions (ICs), the sheet also names the trial's IC. Open the console.
2. Set the scene per the task SOP's section 1, check it against the reference photo, and press "Reset done". We start
   the AI then.
3. Do not touch the scene. If the AI asks for a reset (only in tasks that allow it), the console says so: wait for the
   robot to reach its start pose, set the scene again, press "Reset done".
4. The trial ends, and the robot stops and holds, when the AI calls `/finish`, the time or the steps run out, the
   controller reports a fault, the AI's session ends, or the operator presses "Fail" or "Void" (the reasons:
   [robot_api.md](robot_api.md#episode-end)). A success never ends it: only the AI decides when it is done. The
   service records 10 s more; we collect the trial folder.
5. Do what the task SOP asks after the end, if anything (e.g. a final photo, a note for the trial sheet), and send it
   to us with the trial id. Stop the service (Ctrl-C).

## 5. Judging

**What the judges get**: each trial's folder, named by trial id only, and the task SOP's section 4 (Success). The
folder holds every camera's recording (the judges' cameras included), the joint trajectory, the AI's calls, the events
and `final.json` (why the trial ended, any "Fail" or "Void"). Judges do not know which AI ran.

**How they score**: two judges who were not at the trial judge independently; a third person settles any
disagreement. They check the task SOP's Success items in order: the states the task counts as they happen, on the
recordings up to the end of the episode, and everything else on the state at its end. In tasks with `/reset`, only
the last episode is judged: from the last "Reset done" to the end.

| Situation | Verdict |
|---|---|
| The AI's motion causes a collision, a drop or a protective stop | fail |
| The AI runs out of time before finishing, or its program stops | judged on the state at the end |
| A robot, camera or network fault, or the scene was set up wrong | void; redone with a new trial id |

A task SOP may state exceptions explicitly: e.g. the robot may touch a fixed part of the scene, or, in tasks with
`/reset`, a drop in an earlier attempt is not a failure. Scores are reported per task and robot, never merged with
simulation scores; assisted trials go in a separate table.

## 6. Hand-in

Nothing per trial: we collect each trial folder from the robot PC. Send us only what a task SOP asks you to add after
the end, with the trial id. Once, before the official trials: your `robot_service/my_robot.py` and photos of your scene.
