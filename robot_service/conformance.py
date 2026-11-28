#!/usr/bin/env python3
"""Conformance test for a robot service (eai-standard/3.0, docs/protocol/robot_api.md).

`python3 robot_service/service.py --check` runs it by itself, against the lab's driver in the same process. Run it on
its own against a service that is already up: a lab's own implementation of the API, or the robot PC seen from the AI
host. The service must be freshly started (the operator has pressed "Reset done"), the robot at its start pose and
people out of reach:

  python3 robot_service/conformance.py --url http://<robot-pc>:8000 [--finish]

It moves the robot only by holding it in place (a zero-motion chunk and a hold chunk), so it is safe at the start
pose. --finish also ends the episode at the end (use a test trial id). Prints PASS/FAIL per check; exit code 0 when
all pass, 1 when a check fails, 2 when the service is not ready (no "reset done" yet) or the trial has already ended.
"""
import argparse, base64, io, json, sys
import requests

PROTOCOL = "eai-standard/3.0"
R = []


def check(name, ok, detail=""):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail != "" and not ok else ""), flush=True)


def js(r):
    """The JSON object of a response, or {} (the checks then fail on the missing keys)."""
    try:
        d = r.json()
    except ValueError:
        return {}
    return d if isinstance(d, dict) else {}


class block:
    """Runs a group of checks; a malformed response (missing key, wrong type) is one FAIL, not a crash."""
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        return self

    def __exit__(self, ty, e, tb):
        if ty in (KeyError, IndexError, TypeError, ValueError, AttributeError, OSError):
            what = f"missing key {e}" if ty is KeyError else f"{ty.__name__}: {e}"
            check(f"{self.name}: well-formed response", False, what); return True
        return False


def run(url, finish=False):
    """Every check against the service at url. Returns the exit code; R holds one bool per check."""
    R.clear(); U = url.rstrip("/")
    post = lambda p, b: requests.post(U + p, json=b, timeout=120)
    meta = lambda r: js(r).get("meta", {})
    done = lambda: js(requests.get(U + "/status", timeout=10)).get("done")

    # ---- is the trial ready?
    try:
        r = post("/observe", {})
    except requests.RequestException as e:
        print(f"cannot reach the service at {U}: {e}"); return 2
    if r.status_code == 503:
        print("press Reset done in the console first"); return 2
    if r.status_code == 409 or meta(r).get("done") is True:
        print("this trial already ended: start the service with a new trial id"); return 2

    s = {}; D = 0; cam = None; q = None; hz = 1.0; typ = "joint_position"
    with block("/spec"):
        r = requests.get(U + "/spec", timeout=10); check("GET /spec answers 200", r.status_code == 200, r.status_code)
        s = js(r)
        check(f"/spec protocol is {PROTOCOL}", s.get("protocol") == PROTOCOL, s.get("protocol"))
        for k in ("robot", "control_hz", "max_chunk_s", "max_video_fps", "max_frames_per_call", "max_control_steps",
                  "cameras", "default_cameras", "action_types", "proprio_layout", "proprio_groups", "budget", "timing",
                  "success_signal", "on_service_error"):
            check(f"/spec has {k}", k in s)
        typ = next(iter(s["action_types"])); act = s["action_types"][typ]; D = int(act["dim"]); hz = float(s["control_hz"])
        check(f"action_types.{typ} has dim, layout, limits of equal length",
              len(act["layout"]) == D and len(act["limits"]) == D and all(len(act["limits"][n]) == 2 for n in act["layout"]))
        for c, ci in s["cameras"].items():
            check(f"camera {c} has resolution, intrinsic_cv 3x3, mount",
                  all(k in ci for k in ("resolution", "intrinsic_cv", "mount")) and len(ci["intrinsic_cv"]) == 3)
        b = s["budget"]
        check("budget has reset, steps, wall_clock_s, clock", all(k in b for k in ("reset", "steps", "wall_clock_s", "clock")))
        check("max_control_steps equals budget.steps", s["max_control_steps"] == b["steps"])
        check("timing.realtime is false (/submit returns when the motion is done)", s["timing"].get("realtime") is False)
        check("timing.recorder has cameras, fps, buffer_s", all(k in s["timing"].get("recorder", {}) for k in ("cameras", "fps", "buffer_s")))
        check("success_signal says the success is hidden", str(s["success_signal"]).startswith("hidden"))
        check("proprio_groups are [first column, count, meaning] within proprio_layout",
              all(g[0] + g[1] <= len(s["proprio_layout"]) for g in s["proprio_groups"].values()))
        text = json.dumps({k: v for k, v in s.items() if k not in ("success_signal", "timing")}).lower()
        check("/spec names no object pose or success field", not any(w in text for w in ("object_pose", "success", "\"seed\"", "goal_pos")))
        cam = s["default_cameras"][0]
    if cam is None or not D:
        print(f"\n{sum(R)}/{len(R)} checks passed (stopped: /spec is unusable)"); return 1

    with block("/status"):
        r = requests.get(U + "/status", timeout=10); st = js(r)
        check("GET /status 200 with calls, control_steps, done, reason, steps_left, time_left_s",
              r.status_code == 200 and all(k in st for k in ("calls", "control_steps", "done", "reason", "steps_left", "time_left_s")))

    steps0 = None
    with block("/observe"):
        o = post("/observe", {"cameras": [cam]})
        check("POST /observe 200", o.status_code == 200, o.text[:200]); o = js(o); m = o["meta"]
        fr = o["frames"][-1]
        from PIL import Image
        img = Image.open(io.BytesIO(base64.b64decode(fr["images"][cam])))
        check("observe returns a JPEG of the declared resolution", list(img.size) == list(s["cameras"][cam]["resolution"]), img.size)
        check("a frame has frame_step, frame_time_s, proprio of len(proprio_layout), extrinsic_cv",
              all(k in fr for k in ("frame_step", "frame_time_s", "extrinsic_cv")) and len(fr["proprio"]) == len(s["proprio_layout"]))
        check("meta has calls, control_steps, done, reason, steps_left, time_s, time_left_s, proprio",
              all(k in m for k in ("calls", "control_steps", "done", "reason", "steps_left", "time_s", "time_left_s", "proprio")))
        check("meta.proprio has layout and now", m["proprio"]["layout"] == s["proprio_layout"] and len(m["proprio"]["now"]) == len(s["proprio_layout"]))
        check("meta.cameras has intrinsic_cv, extrinsic_cv, cam2world_gl", all(k in m["cameras"][cam] for k in ("intrinsic_cv", "extrinsic_cv", "cam2world_gl")))
        m2 = meta(post("/observe", {"cameras": [cam]}))
        check("observe uses no step", m2["control_steps"] == m["control_steps"] and m2["steps_left"] == m["steps_left"])
        r = post("/observe", {"cameras": [cam], "last_s": 1.0})
        check("observe last_s = 1 answers 200 with frames", r.status_code == 200 and len(js(r).get("frames", [])) >= 1, r.status_code)
        if "joint_pos" in s["proprio_groups"]:
            a0, n = s["proprio_groups"]["joint_pos"][:2]; q = m["proprio"]["now"][a0:a0 + n]
        steps0 = m["steps_left"]

    with block("/submit"):
        if q is not None and len(q) == D:
            dt = 1.0 / hz; r = post("/submit", {"type": typ, "actions": [q, q], "dt": dt * 2, "cameras": [cam], "video_fps": 5})
            check("POST /submit (hold in place) 200", r.status_code == 200, r.text[:200]); m = meta(r)
            check("submit uses 4 steps for 2 rows at dt = 2 periods", steps0 - m["steps_left"] == 4, steps0 - m["steps_left"])
            for k in ("executed_rows", "clipped", "n_clipped", "stopped", "duration_s", "planned_duration_s", "control_steps_chunk"):
                check(f"submit meta has {k}", k in m)
            check("executed_rows is 2 (an integer)", m["executed_rows"] == 2 and isinstance(m["executed_rows"], int), m["executed_rows"])
            check("duration_s is 4 control periods", abs(m["duration_s"] - 4 * dt) < 1e-6, m["duration_s"])
            r = post("/submit", {"type": typ, "interpolate": "hold", "seconds": 2 * dt, "cameras": []})
            m2 = meta(r)
            check("a hold chunk (interpolate hold, seconds, no rows) 200 with hold true, executed_rows 0, 2 steps",
                  r.status_code == 200 and m2.get("hold") is True and m2.get("executed_rows") == 0
                  and m["steps_left"] - m2.get("steps_left", 0) == 2, r.text[:200])
        else:
            check("proprio_groups.joint_pos gives the joint values (needed for a hold-in-place test)", False)

    with block("malformed requests"):
        n0 = js(requests.get(U + "/status", timeout=10))["steps_left"]
        q0 = q or [0.0] * D
        for name, path, body in (("submit: wrong row length", "/submit", {"type": typ, "actions": [[0.0] * (D + 1)], "dt": 1.0 / hz}),
                                 ("submit: NaN", "/submit", {"type": typ, "actions": [[float("nan")] * D], "dt": 1.0 / hz}),
                                 ("submit: dt not a multiple of the control period", "/submit", {"type": typ, "actions": [q0], "dt": 1.37 / hz}),
                                 ("submit: dt a string", "/submit", {"type": typ, "actions": [q0], "dt": "0.1"}),
                                 ("submit: video_fps true", "/submit", {"type": typ, "actions": [q0], "video_fps": True}),
                                 ("submit: an unknown type", "/submit", {"type": "no_such_type", "actions": [q0]}),
                                 ("submit: a hold chunk with rows", "/submit", {"type": typ, "interpolate": "hold", "seconds": 0.1, "actions": [q0]}),
                                 ("submit: no rows and no hold", "/submit", {"type": typ}),
                                 ("observe: seconds > 0 (time passes only through /submit)", "/observe", {"cameras": [cam], "seconds": 1}),
                                 ("observe: last_s a list", "/observe", {"cameras": [cam], "last_s": [1]})):
            r = requests.post(U + path, data=json.dumps(body, allow_nan=True), headers={"Content-Type": "application/json"}, timeout=60)
            check(f"malformed {name} -> 400", r.status_code == 400, r.status_code)
            check(f"after malformed {name}: the episode goes on", done() is False)
        n1 = js(requests.get(U + "/status", timeout=10))["steps_left"]
        check("malformed requests execute nothing", n1 == n0, n0 - n1)

    with block("privileged state and endpoints not served"):
        for p in ("/state", "/success", "/objects"):
            check(f"GET {p} -> 404 (no privileged state)", requests.get(U + p, timeout=10).status_code == 404)
        if not s["budget"]["reset"]:
            check("POST /reset without a reset budget -> 404", post("/reset", {}).status_code == 404)

    with block("/kinematics"):
        if "kinematics" in s and q is not None:
            r = post("/kinematics", {"op": "fk", "q": q}); d = js(r)
            check("POST /kinematics fk 200 with ok, op, frame, poses", r.status_code == 200 and d.get("ok") is True
                  and d.get("op") == "fk" and "frame" in d and all(len(p) == 7 for p in d["poses"].values()), r.text[:200])
            r = post("/kinematics", {"op": "ik", "targets": [0.0] * 7})
            check("POST /kinematics with a malformed ik -> 400", r.status_code == 400, r.status_code)
            if s["kinematics"].get("ik_targets"):
                link = s["kinematics"]["ik_targets"][0]
                r = post("/kinematics", {"op": "ik", "targets": {link: d["poses"][link]}, "seed": q}); d2 = js(r)
                check("POST /kinematics ik of an fk pose: ok, q, error", r.status_code == 200 and d2.get("ok") is True
                      and len(d2.get("q") or []) == D and link in d2.get("error", {}), r.text[:200])
            check("after /kinematics: the episode goes on", done() is False)

    if finish:
        with block("/finish"):
            r = post("/finish", {}); d = js(r)
            check("POST /finish 200 with ok, done, reason finished", r.status_code == 200 and d.get("ok") is True
                  and d.get("done") is True and d.get("reason") == "finished", r.text[:200])
            check("after /finish, GET /status done is true", done() is True)
            check("after /finish, GET /spec -> 200", requests.get(U + "/spec", timeout=10).status_code == 200)
            check("after /finish, /observe -> 409", post("/observe", {}).status_code == 409)
            check("after /finish, /submit -> 409", post("/submit", {"type": typ, "actions": [q or [0.0] * D]}).status_code == 409)
            check("after /finish, /finish -> 409", post("/finish", {}).status_code == 409)
    print(f"\n{sum(R)}/{len(R)} checks passed"); return 0 if all(R) else 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--url", required=True); ap.add_argument("--finish", action="store_true")
    a = ap.parse_args()
    sys.exit(run(a.url, a.finish))


if __name__ == "__main__":
    main()
