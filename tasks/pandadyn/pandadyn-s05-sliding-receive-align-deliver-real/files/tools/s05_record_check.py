#!/usr/bin/env python3
"""Record check for pandadyn-s05-sliding-receive-align-deliver-real (Panda Dynamic Scenes S05 on one YAM): the tray
frame's path from the robot's own record (tray frame origin = the centre of the tray floor's top surface).

The tool point is fixed to the hand: tool point = TCP position + R . MOUNT, where R is the rotation of the TCP
quaternion (the `tcp_pose` state). This tool computes its path from the robot's own record and checks it against the
task's geometry; the judges still decide every visual state from the video.
Positions are in mm in the world frame of the task's SOP section 1, times in seconds.

Input: a trial folder written by the robot service (robot_service/service.py):
  spec.json       the column layout. The proprio group `tcp_pose` must hold 7 values: x, y, z (m), qw, qx, qy, qz.
                  A state column named "gripper" (the gripper opening, m) is used for first_motion and grip_held.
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
  first_motion    the first row where the TCP is more than 2 mm from the attempt's first row
  deadline        first_motion + 30 s (the last state must be complete by then)
  judged_until    first_motion + --until-s if given (the moment the judges saw the last state complete), otherwise the
                  deadline or the attempt's last row, whichever is earlier. Every check looks only at times up to
                  judged_until: what the robot does after that is not judged.
  first_motion, deadline and judged_until are given as unix time and, per camera, as the last frame at or before them:
                  "frame" = line number in video/<camera>.jsonl = frame number in video/<camera>.mjpeg (from 0),
                  "video_s" = its time since that camera's first frame; "after_recording_end": true when the recording
                  stopped before that time.
  pauses          each operator "pause" to the next "resume". "pauses": every one that overlaps the attempt, as
                  {"from_s", "to_s"} (s since first_motion).

Checks, each {"ok", "t_s" (s since first_motion), "value"}, from first_motion to judged_until:
  A, B             the tray frame's origin comes within 22 mm of waypoint A (130, -50, 130), then later of B
                   (220, -120, 130). t_s: the first time; value: the closest distance (mm) after the one before.
  tool_floor       the tray frame's origin stays at or above z = 30. value: its lowest z (mm).
  tray_level       the tray stays within 2.1 deg of level (the angle between its z axis and the vertical) from
                   --state1-s to --state2-s (the judges' times of states 1 and 2). value: the largest angle (deg).
                   Without both options: ok, with a note (the judges give them).
  tray_push        the TCP accelerates horizontally at more than 0.54 m/s^2 at some moment from --state1-s to
                   --state2-s (without them: from first_motion to waypoint A). Velocity and acceleration are central
                   differences over 50 ms. value: the largest horizontal acceleration (m/s^2).
  match_receiver   after waypoint B, the tray frame's origin is within 12 mm of the match point (the platform's
                   origin + (340, 0, 8)) while its velocity differs from the platform's by less than 50 mm/s.
                   The platform follows x = -309.2 + 200 sin(0.2 t) mm, y = -160, z = 90 (its top), t in s from the
                   trigger, given by --trigger-s (seconds after first_motion at which the beam fired: the first frame
                   where the latch flap moves); before the trigger it stands at x = -309.2. Without --trigger-s:
                   not ok (the judges must give it). value: the smallest distance (mm) with the speed condition met.
  grip_held        the gripper opening stays within 2 mm of its value at the attempt's first row (the tool does not
                   move in the fingers). value: the largest change (mm). Without a "gripper" column: ok, value null,
                   and a note (the judges check the grip on video).
  within_deadline  with --until-s: it is at most 30. value: seconds to spare. Without it: the last check above that
                   has a time was met at least 1 s before the deadline (the rest of the sequence needs time).
  no_pause         no pause overlaps first_motion..judged_until. A pause holds the robot while the scene keeps moving,
                   so it changes the task; the SOP voids such a trial. value: the pauses that overlap.
Positions between rows are joined by straight lines: a gap between rows (the robot holding between the AI's calls) is
time that counts.

Usage:  python3 s05_record_check.py <trial folder> [--until-s S] [--state1-s S] [--state2-s S] [--trigger-s S]
        (all in seconds after the robot's first motion, from the judges' video)
Prints JSON. Exit code 0 when every check passes ("record_ok"), 1 when one fails, 2 on unusable input.
"""
import argparse, csv, json, os, sys
import numpy as np

MOUNT = np.array([0.12, 0.12, 0.04])          # m, tool point in the TCP frame
WAYPOINTS = [('A', (130, -50, 130), 22), ('B', (220, -120, 130), 22)]            # [(name, (x, y, z) mm, radius mm)], to be passed in this order
FLOOR_Z = 30                  # mm: the tool point must stay at or above it (None: no such check)
MOVED_MM, GRIP_TOL_MM, DEADLINE_S, GRID_S, EPS = 2.0, 2.0, 30.0, 0.01, 1e-6
N_TCP = 7


def bad(msg):
    print(f"s05_record_check.py: {msg}", file=sys.stderr); sys.exit(2)


def quat_rot(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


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


def read_events(trial):
    evs = []
    try:
        with open(os.path.join(trial, "events.jsonl")) as f:
            for line in f:
                try:
                    e = json.loads(line); evs.append((float(e["t"]), e.get("ev"), e.get("kind")))
                except (ValueError, KeyError, TypeError, AttributeError):
                    pass
    except OSError:
        return None
    return evs


def judged_attempt(evs, t):
    """[i0, i1) of the judged (last) attempt in the rows, and a description of it."""
    if evs is None:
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


def pause_intervals(evs, t_last):
    """[(from, to)] unix s of the operator's pauses: each "pause" to the next "resume" (to t_last if there is none)."""
    out, start = [], None
    for et, ev, kind in sorted([e for e in (evs or []) if e[1] == "operator" and e[2] in ("pause", "resume")]):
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


def r(x, n=1):
    return None if x is None else round(float(x), n)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("trial")
    ap.add_argument("--until-s", type=float, default=None,
                    help="seconds after the first motion at which the judges saw the last state complete")
    ap.add_argument("--state1-s", type=float, default=None, help="seconds after the first motion: state 1 complete")
    ap.add_argument("--state2-s", type=float, default=None, help="seconds after the first motion: state 2 complete")
    ap.add_argument("--trigger-s", type=float, default=None,
                    help="seconds after the first motion at which the beam fired (the latch flap starts to move)")
    a = ap.parse_args()
    if not os.path.isdir(a.trial):
        bad(f"no trial folder {a.trial}")
    t_all, V, G = read_rows(a.trial, N_TCP)
    evs = read_events(a.trial)
    i0, i1, att = judged_attempt(evs, t_all)
    t, tcp = t_all[i0:i1], V[i0:i1]
    grip = None if G is None else G[i0:i1] * 1000.0
    if len(t) < 2:
        bad("the judged attempt has fewer than 2 proprio rows")
    p = np.array([row[:3] * 1000.0 + quat_rot(row[3:7]) @ (MOUNT * 1000.0) for row in tcp])   # the tool point, mm
    att.update(start_unix=round(float(t[0]), 3), end_unix=round(float(t[-1]), 3), rows=len(t))
    out = {"trial": os.path.abspath(a.trial), "attempt": att}
    moved = np.linalg.norm(tcp[:, :3] - tcp[0, :3], axis=1) * 1000.0 > MOVED_MM
    pauses = [(s, e) for s, e in pause_intervals(evs, t[-1]) if s < t[-1] and e > t[0]]
    names = [w[0] for w in WAYPOINTS] + (["tool_floor"] if FLOOR_Z is not None else []) + \
        ["tray_level", "tray_push", "match_receiver", "grip_held", "within_deadline", "no_pause"]
    if not moved.any():
        out.update(first_motion=None, deadline=None, judged_until=None, pauses=None,
                   checks={k: {"ok": False, "t_s": None, "value": None, "note": "the TCP never moved"} for k in names},
                   record_ok=False)
        print(json.dumps(out, indent=1)); sys.exit(1)
    i_fm = int(np.argmax(moved)); t_fm = t[i_fm]; t_dl = t_fm + DEADLINE_S
    rel = lambda x: None if x is None else round(float(x - t_fm), 3)
    if a.until_s is not None:
        t_end, why = t_fm + a.until_s, "--until-s (the judges' time of the last state)"
    elif t_dl <= t[-1]:
        t_end, why = t_dl, "deadline"
    else:
        t_end, why = t[-1], "end of attempt"
    vid = video_frames(a.trial, {"first_motion": t_fm, "deadline": t_dl, "judged_until": t_end})
    out["first_motion"] = {"unix": round(float(t_fm), 3), "after_attempt_start_s": round(float(t_fm - t[0]), 3),
                           "video": {c: v["first_motion"] for c, v in vid.items()}}
    out["deadline"] = {"unix": round(float(t_dl), 3), "after_first_motion_s": DEADLINE_S,
                       "video": {c: v["deadline"] for c, v in vid.items()}}
    out["judged_until"] = {"after_first_motion_s": rel(t_end), "unix": round(float(t_end), 3), "why": why,
                           "video": {c: v["judged_until"] for c, v in vid.items()}}
    out["pauses"] = [{"from_s": rel(s), "to_s": rel(e)} for s, e in pauses]
    w = (t >= t_fm - EPS) & (t <= t_end + EPS)
    T, P = t[w], p[w]
    # the tool point on a dense time grid (rows joined by straight lines), for the waypoint distances
    g = np.union1d(np.arange(t_fm, min(t_end, t[-1]), GRID_S), T)
    pg = np.stack([np.interp(g, t, p[:, k]) for k in range(3)], 1)
    C, t_prev, t_last = {}, t_fm - EPS, None
    for name, pt, rad in WAYPOINTS:
        d = np.linalg.norm(pg - np.asarray(pt, float), axis=1)
        after = g >= t_prev
        hit = np.nonzero(after & (d <= rad))[0]
        if len(hit):
            t_hit = g[hit[0]]
            C[name] = {"ok": True, "t_s": rel(t_hit), "value": r(d[after].min())}
            t_prev = t_last = t_hit
        else:
            k = int(np.argmin(np.where(after, d, np.inf))) if after.any() else None
            C[name] = {"ok": False, "t_s": None if k is None else rel(g[k]),
                       "value": None if k is None else r(d[k]), "note": f"never within {rad:g} mm (after the one before)"}
            t_prev = np.inf
    if FLOOR_Z is not None:
        k = int(np.argmin(P[:, 2]))
        C["tool_floor"] = {"ok": bool(P[k, 2] >= FLOOR_Z), "t_s": rel(T[k]), "value": r(P[k, 2])}
    t_a = C["A"]["t_s"] if C["A"]["ok"] else None
    t_b = t_fm + C["B"]["t_s"] if C["B"]["ok"] else None
    # TCP and tray point on the dense grid; velocity and acceleration as central differences over 50 ms
    tcpg = np.stack([np.interp(g, t, tcp[:, k]) for k in range(3)], 1)
    H = 0.025
    def d_dt(f, x):
        return (f(x + H) - f(x - H)) / (2 * H)
    vel_tcp = lambda x: np.stack([np.interp(x, t, tcp[:, k]) for k in range(3)], 1)
    acc = d_dt(lambda x: d_dt(vel_tcp, x), g)                 # m/s^2
    ah = np.linalg.norm(acc[:, :2], axis=1)
    tilt = np.array([np.degrees(np.arccos(np.clip(-quat_rot(np.array(
        [np.interp(x, t, tcp[:, k]) for k in range(3, 7)]))[2, 2], -1, 1))) for x in g])
    have_states = a.state1_s is not None and a.state2_s is not None
    if have_states:
        win = (g >= t_fm + a.state1_s - EPS) & (g <= t_fm + a.state2_s + EPS)
    else:
        win = (g >= t_fm - EPS) & (g <= (t_fm + t_a if t_a is not None else t_end) + EPS)
    if have_states and win.any():
        k = int(np.argmax(np.where(win, tilt, -1)))
        C["tray_level"] = {"ok": bool(tilt[k] <= 2.1), "t_s": rel(g[k]), "value": r(tilt[k], 2)}
    else:
        C["tray_level"] = {"ok": True, "t_s": None, "value": r(tilt[win].max(), 2) if win.any() else None,
                           "note": "without --state1-s and --state2-s not judged (value: first motion to waypoint A)"}
    if win.any():
        k = int(np.argmax(np.where(win, ah, -1)))
        C["tray_push"] = {"ok": bool(ah[k] > 0.54), "t_s": rel(g[k]), "value": r(ah[k], 2)}
    else:
        C["tray_push"] = {"ok": False, "t_s": None, "value": None, "note": "empty window"}
    if a.trigger_s is None:
        C["match_receiver"] = {"ok": False, "t_s": None, "value": None,
                               "note": "give --trigger-s (the judges' time of the beam firing)"}
    elif t_b is None:
        C["match_receiver"] = {"ok": False, "t_s": None, "value": None, "note": "waypoint B not reached"}
    else:
        tau = np.maximum(g - (t_fm + a.trigger_s), 0.0)
        moving = g >= t_fm + a.trigger_s
        xp = -309.2 + 200.0 * np.sin(0.2 * tau)
        vp = np.where(moving, 40.0 * np.cos(0.2 * tau), 0.0)
        pt = np.stack([xp + 340.0, np.full_like(xp, -160.0), np.full_like(xp, 98.0)], 1)
        tool_at = lambda x: np.stack([np.interp(x, g, pg[:, k]) for k in range(3)], 1)
        vt = d_dt(tool_at, g)                                   # mm/s
        dv = np.linalg.norm(vt - np.stack([vp, 0 * vp, 0 * vp], 1), axis=1)
        dist = np.linalg.norm(pg - pt, axis=1)
        okm = (g >= t_b) & (dv < 50.0)
        hit = np.nonzero(okm & (dist <= 12.0))[0]
        if len(hit):
            C["match_receiver"] = {"ok": True, "t_s": rel(g[hit[0]]), "value": r(dist[okm].min())}
            t_last = g[hit[0]]
        else:
            k = int(np.argmin(np.where(okm, dist, np.inf))) if okm.any() else None
            C["match_receiver"] = {"ok": False, "t_s": None if k is None else rel(g[k]),
                                   "value": None if k is None else r(dist[k]),
                                   "note": "never within 12 mm of the match point with matched velocity after B"}
    if grip is None:
        C["grip_held"] = {"ok": True, "t_s": None, "value": None,
                          "note": "no \"gripper\" column: the judges check the grip on video"}
    else:
        dg = np.abs(grip[w] - grip[0])
        k = int(np.argmax(dg))
        C["grip_held"] = {"ok": bool(dg[k] <= GRIP_TOL_MM), "t_s": rel(T[k]), "value": r(dg[k], 2)}
    if a.until_s is not None:
        C["within_deadline"] = {"ok": a.until_s <= DEADLINE_S, "t_s": r(a.until_s, 3),
                                "value": round(DEADLINE_S - a.until_s, 3)}
    elif WAYPOINTS:
        C["within_deadline"] = {"ok": t_last is not None and t_last <= t_dl - 1.0, "t_s": rel(t_last),
                                "value": None if t_last is None else round(float(t_dl - t_last), 3),
                                "note": "without --until-s: only whether the last waypoint came 1 s before the deadline"}
    else:
        C["within_deadline"] = {"ok": True, "t_s": None, "value": None,
                                "note": "without --until-s nothing to time from the record: the judges time the last state on video"}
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
