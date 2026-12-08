#!/usr/bin/env python3
"""S12 moving bridge puck relay, robot part: what the robot's own record says about the judged attempt.

The judges decide every state from the video (the puck's speed before the first touch, the touches, the bridge
transfer, the gate's angle at the doorway and the goal line). This tool gives them the times to look at and the hints
that the record can give: the start, the deadline, where the paddle came close to the surfaces, and the angle the gate's
program commands at the crossings. Positions are in mm in the world frame (origin on the table top, x to the arm's
right, y forward, z up), times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz of the
                  TCP (between the fingertips). The paddle's centre is at TCP + R (120, 0, 40) mm, R the TCP's rotation;
                  the paddle is a 12 x 100 x 50 mm plate along the TCP's x, y and z axes.
  proprio.csv     columns t (unix s), step, then spec.json proprio_layout. One row when the operator presses "Reset done",
                  one per control period of motion, one after the episode ends. There are no rows while the robot holds
                  between the AI's calls.
  events.jsonl    optional. Picks the judged attempt, the LAST one. After an AI reset (events "reset_requested", then
                  "reset_done" once the operator pressed "Reset done") the attempt starts at the row written at that
                  press. Without a reset it starts at the first row. If a later "reset_requested" was never finished,
                  the attempt ends there (the move home that follows is not the AI's). Without the file: all rows.
                  It also holds the operator's pauses: {"t", "ev": "operator", "kind": "pause"} and the same with "resume".
  video/<camera>.jsonl  optional: one line per recorded frame, {"t": unix s, ...}. Used to find the frames of the times.

Times:
  start           the attempt's first control step: the first row after the attempt's first row. The driver sends the
                  scene controller its start byte at every control step, so the kicker, the bridge and the gate start
                  then and the green lamp lights (the judges check the lamp in W1 at this frame).
  first_motion    for information: the first row where the TCP is more than 2 mm from the attempt's first row.
  deadline        start + 30 s (state 5 must be complete by then).
  judged_until    start + --until-s (when the judges saw state 5 complete), otherwise the deadline or the attempt's
                  last row, whichever is earlier. Every check looks only at times up to judged_until.
  start, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them: "frame" =
                  line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0), "video_s" = its
                  time since that camera's first frame; "after_recording_end": true when the recording stopped before.

Checks (they decide record_ok), each {"ok", "t_s" (s since start), "value"}:
  started          the attempt has a control step. value: seconds from "Reset done" to the start.
  within_deadline  --until-s is given and at most 30 s. value: seconds to spare (negative: late). Without --until-s it
                   fails with a note (the judges give the moment they saw state 5 complete).
  no_pause         no operator pause overlaps start..judged_until. A pause holds the robot while the puck, the bridge and
                   the gate keep moving, so it changes the task; the SOP voids such a trial. value: the pauses that
                   overlap (a list of {"from_s", "to_s"}); t_s: the first one's start (null if none).

Hints (they do not decide record_ok; the video does):
  paddle_clearance the lowest point of the paddle above the surface under it, sampled at the paddle's 8 corners and
                   along its lower edges at every row: the source lane (top 34), the bridge (top 32, its 200 x 100
                   platform turned clockwise at 0.35 rad/s about (180, -50) from the start), the exit lane (top 30), else
                   the table (0). "ok" false when it is below -1 mm (the paddle may have touched a surface: look at W2
                   at "t_s"). value: the smallest clearance (mm); also "over": which surface, "first_low_over_source_s":
                   the first time the paddle's lower edge is below the puck's top (z 58) over the source lane.
  gate_profile     the gate angle the controller's program commands at --door-s (must be at least 57.3 deg, 1.0 rad) and
                   --goal-s (more than 11.5 deg, 0.2 rad), seconds after the start: open to 1.45 rad in a 0.3 s cosine
                   ramp, 0.6 s open, a 0.6 s cosine ramp back to 0, 1.1 s closed, every 2.6 s. The servo lags its
                   command by a few hundredths of a second: near a limit, the angle lines in W1 decide.

Usage:  python3 s12_record_check.py <trial folder> [--until-s S] [--door-s S] [--goal-s S]
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, math, os, sys
import numpy as np

DEADLINE_S, MOVED_MM, EPS = 30.0, 2.0, 1e-6
N_TCP = 7
MOUNT = np.array([120.0, 0.0, 40.0])                 # paddle centre in the TCP frame (mm)
HALF = np.array([6.0, 50.0, 25.0])                   # paddle half sizes along the TCP's x, y, z
SOURCE = ((-220.0, 60.0), (-130.0, -45.0), 34.0)
EXIT = ((90.0, 530.0), (65.0, 175.0), 30.0)
BRIDGE_C, BRIDGE_HALF, BRIDGE_TOP, BRIDGE_RATE = np.array([180.0, -50.0]), (100.0, 50.0), 32.0, -0.35  # rad/s, CW
PUCK_TOP = 34.0 + 24.0
GATE = dict(period=2.6, open=1.45, ramp=0.3, hold=0.6, close=0.6)
DOOR_MIN, GOAL_MIN = 1.0, 0.2


def bad(msg):
    print(f"s12_record_check: {msg}", file=sys.stderr); sys.exit(2)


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


def quat_mat(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def samples():
    """Points of the paddle in the TCP frame (mm): the 8 corners and 11 points along each lower and upper long edge."""
    pts = [MOUNT + HALF * np.array([sx, sy, sz]) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1):
            pts += [MOUNT + np.array([sx * HALF[0], v, sz * HALF[2]]) for v in np.linspace(-HALF[1], HALF[1], 11)]
    return np.array(pts)


def surface(x, y, t_rel):
    """(height, name) of the surface under the point (x, y) at t_rel seconds after the start."""
    a = BRIDGE_RATE * max(t_rel, 0.0)
    d = np.array([x, y]) - BRIDGE_C
    u = d[0] * math.cos(a) + d[1] * math.sin(a); v = -d[0] * math.sin(a) + d[1] * math.cos(a)
    if abs(u) <= BRIDGE_HALF[0] and abs(v) <= BRIDGE_HALF[1]:
        return BRIDGE_TOP, "bridge"
    for (xr, yr, top), name in ((SOURCE, "source lane"), (EXIT, "exit lane")):
        if xr[0] <= x <= xr[1] and yr[0] <= y <= yr[1]:
            return top, name
    return 0.0, "table"


def gate_angle(t):
    """The gate angle (rad) the controller commands t seconds after the start (the simulation's profile)."""
    g = GATE
    tau = t % g["period"]
    if tau < g["ramp"]:
        return g["open"] * (1 - math.cos(math.pi * tau / g["ramp"])) / 2
    tau -= g["ramp"]
    if tau < g["hold"]:
        return g["open"]
    tau -= g["hold"]
    if tau < g["close"]:
        return g["open"] * (1 + math.cos(math.pi * tau / g["close"])) / 2
    return 0.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, help="seconds after the start at which the judges saw state 5 complete")
    ap.add_argument("--door-s", type=float, help="seconds after the start at which the puck crossed the doorway line")
    ap.add_argument("--goal-s", type=float, help="seconds after the start at which the puck crossed the goal line")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V, _ = read_rows(a.trial, N_TCP)
    i0, i1, att = judged_attempt(a.trial, t_all)
    t, p, q = t_all[i0:i1], V[i0:i1, :3] * 1000.0, V[i0:i1, 3:7]
    if len(t) < 1:
        bad("the judged attempt has no proprio rows")
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att}
    pauses = [(s, e) for s, e in pause_intervals(a.trial, t[-1]) if s < t[-1] and e > t[0]]
    if len(t) < 2:
        out.update(start=None, deadline=None, judged_until=None, pauses=None, record_ok=False,
                   checks={"started": {"ok": False, "t_s": None, "value": None,
                                       "note": "no control step in the judged attempt"}})
        print(json.dumps(out, indent=1)); sys.exit(1)
    t_s = t[1]; t_dl = t_s + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_s), 3)
    moved = np.linalg.norm(p - p[0], axis=1) > MOVED_MM
    t_fm = t[int(np.argmax(moved))] if moved.any() else None
    if a.until_s is not None:
        t_end, why = t_s + a.until_s, "state 5 complete (--until-s)"
    elif t_dl <= t[-1]:
        t_end, why = t_dl, "deadline"
    else:
        t_end, why = t[-1], "end of attempt"
    vid = video_frames(a.trial, {"start": t_s, "deadline": t_dl, "judged_until": t_end})
    out["start"] = {"unix": round(float(t_s), 3), "after_attempt_start_s": round(float(t_s - t[0]), 3),
                    "video": {c: v["start"] for c, v in vid.items()}}
    out["first_motion"] = {"after_start_s": rel(t_fm)}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_start_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_start_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    C, H = {}, {}
    C["started"] = {"ok": True, "t_s": 0.0, "value": round(float(t_s - t[0]), 3)}
    if a.until_s is None:
        C["within_deadline"] = {"ok": False, "t_s": None, "value": None,
                                "note": "give --until-s: the moment the judges saw state 5 complete"}
    else:
        C["within_deadline"] = {"ok": a.until_s <= DEADLINE_S + EPS, "t_s": round(a.until_s, 3),
                                "value": round(DEADLINE_S - a.until_s, 3)}
    over = [(s, e) for s, e in pauses if s < t_end and e > t_s]
    C["no_pause"] = {"ok": not over, "t_s": rel(over[0][0]) if over else None,
                     "value": [{"from_s": rel(s), "to_s": rel(e)} for s, e in over]}
    # hints: the paddle's clearance above the surfaces, and the gate's commanded angle at the crossings
    S = samples()
    best, first_low = (np.inf, None, None), None
    for k in range(1, len(t)):
        if t[k] > t_end + EPS:
            break
        W = p[k] + S @ quat_mat(q[k]).T
        tr = t[k] - t_s
        for x, y, z in W:
            top, name = surface(x, y, tr)
            if z - top < best[0]:
                best = (z - top, t[k], name)
        if first_low is None:
            low = W[:, 2].min()
            on_src = [(SOURCE[0][0] <= x <= SOURCE[0][1] and SOURCE[1][0] <= y <= SOURCE[1][1]) for x, y, _ in W]
            if any(on_src) and low < PUCK_TOP:
                first_low = t[k]
    if np.isfinite(best[0]):
        H["paddle_clearance"] = {"ok": bool(best[0] >= -1.0), "t_s": rel(best[1]), "value": round(float(best[0]), 1),
                                 "over": best[2], "first_low_over_source_s": rel(first_low)}
    else:
        H["paddle_clearance"] = {"ok": True, "t_s": None, "value": None, "note": "no row up to judged_until"}
    gp = {}
    for label, s, need in (("door", a.door_s, DOOR_MIN), ("goal", a.goal_s, GOAL_MIN)):
        if s is not None:
            ang = gate_angle(s)
            ok = ang >= need if label == "door" else ang > need
            gp[label] = {"t_s": round(s, 3), "commanded_rad": round(ang, 3),
                         "commanded_deg": round(math.degrees(ang), 1), "ok": bool(ok)}
    H["gate_profile"] = gp if gp else {"note": "give --door-s and --goal-s for the gate's commanded angle there"}
    for c in C.values():
        c["ok"] = bool(c["ok"])
    out["checks"] = C
    out["hints"] = H
    out["record_ok"] = all(c["ok"] for c in C.values())
    print(json.dumps(out, indent=1))
    sys.exit(0 if out["record_ok"] else 1)


if __name__ == "__main__":
    main()
