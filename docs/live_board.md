# Live board

A web page that shows a trial live while it runs: what the AI sees, what it thinks and does, the robot's cameras,
and a chat with the AI. It runs on the AI host, next to Harbor, and anyone with the link can watch it.

![The live board during a testbed trial](images/live_board.png)

| Panel | Shows | Source |
|---|---|---|
| **What the AI sees** | the images the robot returned to the AI's last 60 `/observe` and `/submit` calls (the last frame of each call, per camera), with the call, step and age; click a thumbnail to go back | the robot service |
| **Thinking** | the agent's reasoning, its messages, the commands it runs and their output, and the images it opens | Harbor's agent log |
| **Robot calls** | every API call of the AI, refused motions and trial events | the robot service |
| **Processes**, **Files** | the AI container's processes and the files it writes under `/app` (read-only) | `docker top`, `docker exec find` |
| **Robot cameras, live** | every camera, the judges' cameras included (marked: the AI never sees them) | the robot service |
| **Chat with the AI** | messages to the AI and its replies; assisted trials only | the robot service |
| Header | task, trial id, agent and model, state, time left, steps used | both |

## How it works

```mermaid
flowchart LR
  subgraph AIH["AI host"]
    HB["Harbor"] --> AC["AI container"]
    HB -- "agent log" --> LB["live_board.py<br/>:8090"]
  end
  subgraph RPC["Robot PC"]
    SV["service.py<br/>API :8000, console :8080"]
  end
  AC -- "efe-robot/1" --> SV
  LB -- "console API (token): state, calls, images, cameras" --> SV
  LB -- "chat messages" --> SV
  V(["viewers' browsers"]) -- "token" --> LB
  classDef ours fill:#e3e8ef,stroke:#7a8699,color:#000
  class LB,SV,AC ours
```

- It reads the console API of the ready-made robot service (`robot_service/service.py`); a lab's own implementation of
  the API has no live board.
- The board is the only client of the robot PC's console, however many people watch: it polls the console about once
  a second and serves the page to every viewer from memory.
- It never sends anything to the robot except chat messages, and never runs anything in the AI container besides
  `docker top` and a `find` under `/app`.
- The reasoning shown is what the agent's log contains:
  - Claude Code (`claude-code.txt`): its thinking blocks, as the model provider returns them;
  - Codex (`codex.txt`): its reasoning summaries, when Harbor starts it with `--ak reasoning_summary=detailed`;
    without it, only its messages and commands;
  - other agents: their log, line by line.

## Start it

On the AI host, before or during `harbor run`, with the console's token:

```bash
export RW_CONSOLE_TOKEN=...          # the robot PC's console token (testbed: $(cat testbed/trials/.console_token))
python3 live_board/live_board.py --console http://$ROBOT_PC:8080 --jobs runs/my-lab/jobs
# prints: live board: http://127.0.0.1:8090/?token=...
```

It shows the newest agent log under `--jobs` (the folder given to `harbor run -o`) and switches to the next run by
itself. It needs only the Python standard library; Docker is used for the Processes and Files tabs.

| Option | Default | Meaning |
|---|---|---|
| `--console URL` | required | the robot service's console, e.g. `http://192.168.1.20:8080` |
| `--console-token` | `$RW_CONSOLE_TOKEN` | the console's token |
| `--jobs DIR` or `--log GLOB` | one is required | Harbor's jobs folder, or the agent log itself |
| `--container NAME` | found from the trial's name | the AI container, for Processes and Files |
| `--port`, `--bind` | `8090`, `127.0.0.1` | the page's address |
| `--token` | `$RW_BOARD_TOKEN`, else random (printed) | full access: watch and chat |
| `--view-token` | `$RW_BOARD_VIEW_TOKEN`, none | watch only: give this one to an audience |

**Opening it from another computer**: through an SSH tunnel (`ssh -L 8090:127.0.0.1:8090 <AI host>`, then the
printed link), or with `--bind 0.0.0.0` on a network you trust. The robot PC's console must be reachable from the AI
host: with the [firewall example](protocol/robot_api.md#network), the AI host is on the lab's LAN.

**In the operator console too**: start the robot service with `--live-board "http://<AI host>:8090/?token=<token>"`
(the operator's browser must reach that address). The console's "AI container" panel then shows the same transcript,
processes and files.

## Chat

Chat works only in assisted trials (`"assistance": "chat"` in `service.json`); in official trials the board is
watch-only. Every message is logged in the trial folder (`messages.jsonl`), and a trial with any message is scored
separately ([sop.md](protocol/sop.md#3-operator-console)).

- **To the AI**: type a message, with your name if you like ("Ana: try the left arm"). It reaches the AI with the
  response to its next robot call: `rw_client.py` prints it in the AI's command output as `[operator] ...`; with the
  [hook](../agent_side/hooks/operator_messages.py), Claude Code also gets it in its context at its next step.
- **From the AI**: the AI calls `r.say("...")` (`POST /message`); its message appears at once.

## Try it on the testbed

With the [README quick start](../README.md#quick-start-the-whole-pipeline-without-a-robot)'s robot PC up and "Reset
done" pressed, in a second terminal:

```bash
RW_CONSOLE_TOKEN=$(cat testbed/trials/.console_token) python3 live_board/live_board.py --console http://127.0.0.1:18080 --jobs runs/testbed/jobs
```

Open the printed link, then start `harbor run` as in the quick start. With an AI, e.g. Codex with its reasoning shown:

```bash
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p runs/testbed/task -a codex -m openai/gpt-6-astra --ak reasoning_summary=detailed -o runs/testbed/jobs -n 1
```

 To try the chat, start the robot PC with a
`service.json` that has `"assistance": "chat"`: `testbed/robot_pc.sh T-0002 IC-01 <that file>` (the file must be inside
the repository).
