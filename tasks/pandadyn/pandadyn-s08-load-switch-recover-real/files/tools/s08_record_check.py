#!/usr/bin/env python3
"""S08 load, switch and recover, robot part: what the robot's own record says about the judged attempt.

The record holds the TCP (between the fingertips) and the gripper opening, not the part, the cart or the switch. This
tool finds the robot's first motion and the 30 s deadline (as frames of each recording, for the judges), and the
three grips and releases of the sequence: where the fingers closed on the part on the conveyor, where they opened over
the cart's lane, and where they closed again over the near lane. The judges decide every state from the video; this
tool only times them and flags a record that cannot fit. Positions are in mm in the world frame (origin on the table
top, x forward, y left, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz. The
                  state column "gripper" (the gripper opening, m) is required.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion (or of watching), one after the episode ends. There are no rows while
                  the robot holds between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
                  It also holds the operator's pauses: {"t", "ev": "operator", "kind": "pause"} and the same with "resume".
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times:
  first_motion    the first row where the TCP is more than 2 mm from the attempt's first row, or the gripper opening
                  differs by more than 1 mm from its value there. The belts start at this moment (the trigger sensor).
  deadline        first_motion + 30 s (state 5 must be complete by then)
  judged_until    the earliest of: first_motion + S (--until-s S: the time at which the judges saw state 5 complete on
                  the video), the deadline, the attempt's last row; "why": "--until-s", "deadline" or "end of attempt".
                  Every check looks only at times up to judged_until. Without --until-s the record is judged up to the
                  deadline: run it again with --until-s once the judges have found state 5 on video.
  first_motion, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them:
                  "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0),
                  "video_s" = its time since that camera's first frame; "after_recording_end": true when the recording
                  stopped before that time.
  pauses          each operator "pause" to the next "resume" (to the attempt's last row if there is none), as
                  {"from_s", "to_s"} (s since first_motion).

Closed on the part = gripper opening at most --part-mm + 4 (40 for the 36 mm cube); open = more than --part-mm + 8.
Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until (nothing later counts):
  pickup_grip     the first closing on the part (open, then closed) with the TCP over the conveyor (|x + 160| <= 45,
                  -270 <= y <= 10, 100 <= z <= 200), no later than the part's centre reaches the conveyor's end:
                  175 / --part-speed s after first_motion (2.2 s at 80 mm/s; the belts start at first_motion).
                  value: the TCP at the closing {"x", "y", "z"} and "opening_mm"; t_s: the closing.
  release_in_lane after pickup_grip, the first opening with the TCP over the cart's entry lane (|x| <= 75,
                  -500 <= y <= 105). value: the TCP there; t_s: when.
  recover_grip    after release_in_lane, the first closing on the part with the TCP over the near lane
                  (-170 <= x <= -6, 150 <= y <= 450). value: the TCP and "opening_mm"; t_s: when.
  hold_after      after recover_grip, the gripper stays closed on the part for at least 1 s (state 5's hold).
                  value: how long it stayed closed (s, up to judged_until); t_s: recover_grip.
  within_deadline recover_grip + 1 s is no later than the deadline (state 5 needs the 1 s hold after it).
                  value: seconds to spare (negative: late); t_s: recover_grip + 1 s.
  no_pause        no pause overlaps first_motion..judged_until. A pause holds the robot while the belts keep running,
                  so it changes the task; the SOP voids such a trial. value: the pauses that overlap; t_s: the first
                  one's start (null if none).

Usage:  python3 s08_record_check.py <trial folder> [--until-s S] [--part-mm 36] [--part-speed 80]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

CONVEYOR = ((-205.0, -115.0), (-270.0, 10.0), (100.0, 200.0))   # x, y, z ranges of the TCP over the conveyor
ENTRY_LANE = ((-75.0, 75.0), (-500.0, 105.0))                    # x, y ranges over the cart's entry lane
NEAR_LANE = ((-170.0, -6.0), (150.0, 450.0))                     # x, y ranges over the near lane
PART_RUN_MM = 175.0                     # the part's centre from its start (y = -180) to the conveyor's end (y = -5)
CLOSED_MARGIN, OPEN_MARGIN = 4.0, 8.0   # mm over the part's size
HOLD_S = 1.0
MOVED_MM, GRIP_MOVED_MM, DEADLINE_S = 2.0, 1.0, 30.0
EPS = 1e-6
N_TCP = 7


def bad(msg):
    print(f"s08_record_check: {msg}", file=sys.stderr); sys.exit(2)


def read_rows(trial, n):
    """(t unix s, tcp_pose values rows x n, the "gripper" column or None) of every row of proprio.csv."""
    try:
        spec = json.load(open(os.path.join(trial, "spec.json")))
        names, groups = spec["proprio_layout"], spec["proprio_groups"]
    except (OSError, ValueError, KeyError, TypeError) as e:
        bad(f"cannot read the proprio layout from spec.json: {e!r}")
    g = groups.get("tcp_pose") if isinstance(groups, dict) else None
    if not isinstance(g, list) or len(g) < 2 or not all(isinstance(x, int) for x in g[:2]) or g[1] != n \
            or not 0 <= g[0] <= len(names) - n:
        bad(f"spec.json has no {n}-value proprio group `tcp_pose`: this task needs it (see the task README)")
    jg = names.index("gripper") if "gripper" in names else None
    try:
        with open(os.path.join(trial, "proprio.csv"), newline="") as f:
            rows = [r for r in csv.reader(f) if r]
    except (OSError, csv.Error) as e:
        bad(f"cannot read proprio.csv: {e!r}")
    c0 = 2 + g[0]
    if not rows or rows[0][:2] != ["t", "step"] or rows[0][c0:c0 + n] != names[g[0]:g[0] + n] \
            or (jg is not None and rows[0][2 + jg:3 + jg] != ["gripper"]):
        bad("proprio.csv's header does not match spec.json (expected t, step, then proprio_layout)")
    cols = list(range(c0, c0 + n)) + ([2 + jg] if jg is not None else [])
    body = rows[1:]
    if body and len(body[-1]) != len(rows[0]):
        body = body[:-1]                             # a last line cut short (the service was killed while writing)
    short = [i for i, row in enumerate(body) if len(row) != len(rows[0])]
    if short:
        bad(f"proprio.csv row {short[0] + 2} has {len(body[short[0]])} values, the header {len(rows[0])}")
    if not body:
        bad("proprio.csv has no rows")
    try:
        X = np.array([[float(r[0])] + [float(r[c]) for c in cols] for r in body], float).reshape(-1, len(cols) + 1)
    except ValueError:
        bad("proprio.csv has a row that is not numbers")
    if not np.all(np.isfinite(X)):
        bad("proprio.csv has NaN or inf values")
    if np.any(np.diff(X[:, 0]) < 0):
        bad(f"proprio.csv's times go backwards at row {int(np.argmax(np.diff(X[:, 0]) < 0)) + 2}")
    keep = np.append(X[1:, 0] > X[:-1, 0], True)    # equal times: keep the later row
    return X[keep, 0], X[keep, 1:n + 1], (X[keep, n + 1] if jg is not None else None)


def judged_attempt(trial, t):
    """[i0, i1) of the judged (last) attempt in the rows, and a description of it."""
    evs = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line); evs.append((float(e["t"]), e.get("ev"), e.get("kind")))
                except (ValueError, KeyError, TypeError):
                    pass
    except OSError:
        return 0, len(t), {"attempts": None, "start": "first row (no events.jsonl)"}
    done = [et for et, ev, _ in evs if ev == "reset_done"]       # an AI reset the operator finished: a new attempt
    if done:          # the attempt's first row is the one written at the "Reset done" press, the last one before this event
        i0 = int(np.searchsorted(t, done[-1] + 0.0005, side="right")) - 1
        how = f"the row at the operator's \"Reset done\" press that finished reset {len(done)}"
    else:
        press = [et for et, ev, k in evs if ev == "operator" and k == "reset_done"]
        i0 = int(np.searchsorted(t, press[0] - 0.001)) if press else 0
        how = "the row at the first \"Reset done\" press" if press else "first row (no \"Reset done\" event)"
    if not 0 <= i0 < len(t):
        bad("no proprio row at the start of the last attempt")
    req = [et for et, ev, _ in evs if ev == "reset_requested" and et > t[i0]]
    i1 = int(np.searchsorted(t, req[0], side="right")) if req else len(t)
    info = {"attempts": len(done) + 1, "start": how}
    if req:
        info["end"] = "a reset requested at the end was never finished: cut there"
    return i0, i1, info


def pause_intervals(trial, t_last):
    """[(from, to)] unix s of the operator's pauses: each "pause" to the next "resume" (to t_last if there is none)."""
    evs = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line)
                    if e.get("ev") == "operator" and e.get("kind") in ("pause", "resume"):
                        evs.append((float(e["t"]), e["kind"]))
                except (ValueError, KeyError, TypeError, AttributeError):
                    pass
    except OSError:
        return []
    out, start = [], None
    for et, kind in sorted(evs, key=lambda x: x[0]):
        if kind == "pause" and start is None:
            start = et
        elif kind == "resume" and start is not None:
            out.append((start, et)); start = None
    if start is not None:
        out.append((start, max(start, t_last)))
    return out


def video_frames(trial, times):
    """{camera: {label: {"frame", "video_s", "frame_unix"}}}: the last frame at or before each time."""
    out, d = {}, os.path.join(trial, "video")
    for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not fn.endswith(".jsonl"):
            continue
        ft = []
        with open(os.path.join(d, fn)) as f:
            for line in f:
                try:
                    ft.append(float(json.loads(line)["t"]))
                except (ValueError, KeyError, TypeError):
                    ft.append(np.nan)                # keep the frame numbering of the .mjpeg
        ft = np.asarray(ft)
        ok = np.isfinite(ft)
        if not ok.any():
            continue
        idx, tt = np.nonzero(ok)[0], ft[ok]
        cam = {}
        for label, x in times.items():
            k = int(np.searchsorted(tt, x, side="right")) - 1
            if k < 0:
                cam[label] = None
                continue
            cam[label] = {"frame": int(idx[k]), "video_s": round(float(tt[k] - tt[0]), 3), "frame_unix": round(float(tt[k]), 3)}
            if x > tt[-1]:
                cam[label]["after_recording_end"] = True
        out[fn[:-len(".jsonl")]] = cam
    return out


def first_long(holds, s):
    """The first (start, length) of `holds` lasting at least s seconds, or None."""
    return next((h for h in holds if h[1] >= s - 1e-6), None)


def r(x, n=1):
    return None if x is None else round(float(x), n)


def inside(p, box):
    return all(lo <= p[k] <= hi for k, (lo, hi) in enumerate(box))


def closings(G, closed, opened):
    """Row indices where the gripper becomes closed (after having been open) and where it becomes open again."""
    state, c, o = ("closed" if G[0] <= closed else "open"), [], []
    for i in range(1, len(G)):
        if state == "open" and G[i] <= closed:
            state = "closed"; c.append(i)
        elif state == "closed" and G[i] > opened:
            state = "open"; o.append(i)
    return c, o


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None, help="s after first motion when the judges saw state 5 complete")
    ap.add_argument("--part-mm", type=float, default=36.0, help="the cube's edge (default 36)")
    ap.add_argument("--part-speed", type=float, default=80.0, help="the conveyor's speed in mm/s (default 80)")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V, G_all = read_rows(a.trial, N_TCP)
    if G_all is None:
        bad("spec.json has no state column \"gripper\": this task needs the gripper opening (see the task README)")
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, p, grip = t_all[i0:i1], V[i0:i1, :3] * 1000.0, G_all[i0:i1] * 1000.0
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    closed, opened = a.part_mm + CLOSED_MARGIN, a.part_mm + OPEN_MARGIN
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att,
           "params": {"part_mm": a.part_mm, "part_speed_mm_s": a.part_speed, "closed_mm": closed, "open_mm": opened,
                      "until_s": a.until_s}}
    moved = (np.linalg.norm(p - p[0], axis=1) > MOVED_MM) | (np.abs(grip - grip[0]) > GRIP_MOVED_MM)
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    names = ("pickup_grip", "release_in_lane", "recover_grip", "hold_after", "within_deadline", "no_pause")
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the robot never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    cands = [(t_dl, "deadline"), (t[-1], "end of attempt")]
    if a.until_s is not None:
        cands.append((t_fm + a.until_s, "--until-s"))
    t_end, why = min(cands, key=lambda c: c[0])
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    w = (t >= t_fm - EPS) & (t <= t_end + EPS)
    T, P, Gw = t[w], p[w], grip[w]
    cl, op = closings(Gw, closed, opened)
    pos = lambda k: {"x": r(P[k, 0]), "y": r(P[k, 1]), "z": r(P[k, 2])}
    C = {}
    t_part_end = t_fm + PART_RUN_MM / a.part_speed
    k1 = next((k for k in cl if inside(P[k], CONVEYOR)), None)
    if k1 is None:
        C["pickup_grip"] = {"ok": False, "t_s": None, "value": None, "note": "no closing on the part over the conveyor"}
    else:
        C["pickup_grip"] = {"ok": bool(T[k1] <= t_part_end + EPS), "t_s": rel(T[k1]),
                            "value": dict(pos(k1), opening_mm=r(Gw[k1])), "conveyor_end_s": rel(t_part_end)}
    k2 = None if k1 is None else next((k for k in op if k > k1 and inside(P[k], ENTRY_LANE)), None)
    C["release_in_lane"] = ({"ok": False, "t_s": None, "value": None, "note": "no opening over the entry lane after pickup_grip"}
                            if k2 is None else {"ok": True, "t_s": rel(T[k2]), "value": pos(k2)})
    k3 = None if k2 is None else next((k for k in cl if k > k2 and inside(P[k], NEAR_LANE)), None)
    C["recover_grip"] = ({"ok": False, "t_s": None, "value": None, "note": "no closing over the near lane after release_in_lane"}
                         if k3 is None else {"ok": True, "t_s": rel(T[k3]), "value": dict(pos(k3), opening_mm=r(Gw[k3]))})
    if k3 is None:
        C["hold_after"] = {"ok": False, "t_s": None, "value": None, "note": "no recover_grip"}
        C["within_deadline"] = {"ok": False, "t_s": None, "value": None, "note": "no recover_grip"}
    else:
        later = [k for k in op if k > k3]
        t_open = T[later[0]] if later else T[-1]
        if not later and T[-1] < t_end - EPS:
            t_open = t_end                       # closed to the end of the judged part (no rows while holding)
        held = t_open - T[k3]
        C["hold_after"] = {"ok": bool(held >= HOLD_S - EPS), "t_s": rel(T[k3]), "value": r(held, 3)}
        C["within_deadline"] = {"ok": bool(T[k3] + HOLD_S <= t_dl + EPS), "t_s": rel(T[k3] + HOLD_S),
                                "value": round(float(t_dl - T[k3] - HOLD_S), 3)}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_fm]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    for c in C.values():
        c["ok"] = bool(c["ok"])
    out["checks"] = C
    out["record_ok"] = all(c["ok"] for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
