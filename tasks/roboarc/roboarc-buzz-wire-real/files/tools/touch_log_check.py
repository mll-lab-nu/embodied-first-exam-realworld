#!/usr/bin/env python3
"""buzz wire, condition 1: did the ring touch the wire during the last attempt?

The touch detector (SOP section 3) logs one row per touch into the trial folder, `touch_log.csv`, with the columns
`t` (Unix time in seconds, the robot PC's clock) and `board_us` (the detector board's timestamp). The robot service
writes `events.jsonl` with the same clock.

- The last attempt runs from the last press of "Reset done" (an `operator` event of kind `reset_done`) before the end
  of the episode to the `episode_end` event. Rows outside it (the operator's hands while setting the scene, touches in
  earlier attempts, anything after the end) are not touches of the last attempt.
- If the AI called `/reset` (a `reset_requested` event) after that press and the episode ended before the next
  "Reset done", the episode ended during a reset: there is no last attempt, and the trial fails.
- The detector's test touches prove that it worked: at least one row while the scene was set for the last attempt
  (after the previous `reset_requested`, or from the start of the trial, up to the last "Reset done"), and at least
  one row after the end. Without either, a log with no touch in the last attempt proves nothing and the trial is
  void; a touch that was logged still fails.

Usage:  python3 touch_log_check.py <trial folder>
Prints JSON with a "verdict": no_touch (exit 0), touch or ended_during_reset (exit 1), void (exit 2).
"""
import argparse, csv, json, os, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial"); a = ap.parse_args()

    def done(res, code):
        print(json.dumps(res, indent=1)); sys.exit(code)

    events = [json.loads(line) for line in open(os.path.join(a.trial, "events.jsonl")) if line.strip()]
    ends = [e["t"] for e in events if e.get("ev") == "episode_end"]
    if not ends:
        done({"verdict": "void", "reason": "events.jsonl has no episode_end: the trial has not ended"}, 2)
    t1 = ends[0]
    presses = [e["t"] for e in events if e.get("ev") == "operator" and e.get("kind") == "reset_done" and e["t"] <= t1]
    if not presses:
        done({"verdict": "void", "reason": "events.jsonl has no 'Reset done' before the end"}, 2)
    t0 = presses[-1]
    requests = [e["t"] for e in events if e.get("ev") == "reset_requested" and e["t"] <= t1]
    res = {"attempt_start_t": t0, "episode_end_t": t1, "reset_done_presses": len(presses), "resets_requested": len(requests)}
    if any(t > t0 for t in requests):
        done({**res, "verdict": "ended_during_reset",
              "reason": "the AI called /reset and the episode ended before the next 'Reset done': no last attempt"}, 1)

    path = os.path.join(a.trial, "touch_log.csv")
    if not os.path.exists(path):
        done({**res, "verdict": "void", "reason": "touch_log.csv is missing: without the detector's log the trial cannot be judged"}, 2)
    log = sorted((float(r["t"]), r.get("board_us")) for r in csv.DictReader(open(path)) if (r.get("t") or "").strip())
    ts = [t for t, _ in log]
    t_prev = max([t for t in requests if t < t0], default=float("-inf"))
    test_before = [t for t in ts if t_prev < t < t0]
    test_after = [t for t in ts if t > t1]
    touches = [{"t": t, "board_us": us, "s_into_attempt": round(t - t0, 3)} for t, us in log if t0 <= t <= t1]
    res.update(rows_in_log=len(ts), test_rows_before_attempt=len(test_before), test_rows_after_end=len(test_after),
               touches_in_last_attempt=touches)
    missing = [what for what, found in (("before the last attempt", test_before), ("after the end", test_after)) if not found]
    if missing and not touches:                       # a logged touch fails the attempt whatever the tests show
        done({**res, "verdict": "void",
              "reason": "no detector test touch " + " and ".join(missing) + " (SOP section 3): the log does not prove the detector worked"}, 2)
    done({**res, "verdict": "touch" if touches else "no_touch", "no_touch": not touches}, 1 if touches else 0)


if __name__ == "__main__":
    main()
