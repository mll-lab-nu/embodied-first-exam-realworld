#!/usr/bin/env python3
"""Hook for assisted trials: puts the human operator's new messages into the model's context after every tool call.

Install it in the AI image (e.g. /opt/tools/operator_messages.py) and register it as a PostToolUse hook of the agent.
Claude Code: claude_settings.json shows the entry. It prints
  {"hookSpecificOutput": {"hookEventName": "PostToolUse", "additionalContext": "..."}}
which Claude Code adds to the next model request. Other agents: any hook that runs after each tool call and passes the
script's output to the model works the same way; check that your agent version runs hooks in non-interactive mode.

It asks the robot service at $ROBOT_URL (the same address as the client), waits at most 2 s, and prints nothing when
there is no new message or the service is busy. It never fails the tool call. Reading messages does not start the
episode clock."""
import json, os, sys, urllib.request

BASE = os.environ.get("ROBOT_URL", "").rstrip("/")
STATE = os.environ.get("RW_HOOK_STATE", "/tmp/.operator_messages_since")
EVENT = os.environ.get("RW_HOOK_EVENT", "PostToolUse")


def main():
    try:
        sys.stdin.read()                     # the hook's input (unused)
    except Exception:  # noqa: BLE001
        pass
    if not BASE:
        return
    try:
        since = int(open(STATE).read())
    except (OSError, ValueError):
        since = 0
    try:
        with urllib.request.urlopen(f"{BASE}/message?since={since}", timeout=2) as r:
            msgs = json.load(r).get("messages", [])
    except Exception:  # noqa: BLE001        # busy (a call in progress), not up yet, or no such route: try next time
        return
    if not msgs:
        return
    open(STATE, "w").write(str(max(m["id"] for m in msgs)))
    text = "\n".join(f"- {m['text']}" for m in msgs)
    print(json.dumps({"hookSpecificOutput": {"hookEventName": EVENT, "additionalContext":
                      "Message(s) from the human operator watching the robot (reply with r.say(...) if useful):\n" + text}}))


if __name__ == "__main__":
    main()
