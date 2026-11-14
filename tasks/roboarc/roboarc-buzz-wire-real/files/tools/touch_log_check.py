#!/usr/bin/env python3
"""buzz wire, condition 1: did the ring touch the wire during the last attempt?

The touch detector (SOP section 3) logs one row per touch into the trial folder, `touch_log.csv`, with the columns
`t` (Unix time in seconds, the robot PC's clock) and `board_us` (the detector board's timestamp). The robot service
writes `events.jsonl` with the same clock. The last attempt runs from the last press of "Reset done" (an `operator`
event of kind `reset_done`) before the end of the episode to the `episode_end` event; rows outside it (the detector
test while the scene is set, touches in earlier attempts, anything after the end) do not count.

Usage:  python3 touch_log_check.py <trial folder>      prints JSON; exit code 0 when there is no touch
"""
import argparse, csv, json, os, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial"); a = ap.parse_args()
    events = [json.loads(line) for line in open(os.path.join(a.trial, "events.jsonl")) if line.strip()]
    ends = [e["t"] for e in events if e.get("ev") == "episode_end"]
    if not ends:
        sys.exit("events.jsonl has no episode_end: the trial has not ended")
    t1 = ends[0]
    starts = [e["t"] for e in events if e.get("ev") == "operator" and e.get("kind") == "reset_done" and e["t"] <= t1]
    if not starts:
        sys.exit("events.jsonl has no 'Reset done' before the end")
    t0 = starts[-1]
    path = os.path.join(a.trial, "touch_log.csv")
    if not os.path.exists(path):
        sys.exit("touch_log.csv is missing: without the detector's log the trial cannot be judged (void)")
    rows = [r for r in csv.DictReader(open(path)) if r.get("t", "").strip()]
    touches = [{"t": float(r["t"]), "board_us": r.get("board_us"), "s_into_attempt": round(float(r["t"]) - t0, 3)}
               for r in rows if t0 <= float(r["t"]) <= t1]
    res = {"attempt_start_t": t0, "episode_end_t": t1, "reset_done_presses": len(starts), "rows_in_log": len(rows),
           "touches_in_last_attempt": touches, "no_touch": not touches}
    print(json.dumps(res, indent=1))
    sys.exit(0 if res["no_touch"] else 1)


if __name__ == "__main__":
    main()
