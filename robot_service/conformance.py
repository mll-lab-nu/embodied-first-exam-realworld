#!/usr/bin/env python3
"""Conformance test for a robot service (docs/protocol/robot_api.md).

`python3 robot_service/service.py --check` runs it by itself, against the lab's driver in the same process. Run it on
its own against a service that is already up: a lab's own implementation of the API, or the robot PC seen from the AI
host. The service must be freshly started (the operator has pressed "Reset done"), the robot at its start pose and
people out of reach:

  python3 robot_service/conformance.py --url http://<robot-pc>:8000 [--finish]

It moves the robot only by holding it in place (a zero-motion chunk), so it is safe at the start pose. --finish also
ends the episode at the end (use a test trial id). Prints PASS/FAIL per check; exit code 0 when all pass, 1 when a
check fails, 2 when the service is not ready (no "reset done" yet) or the trial has already ended.
"""
import argparse, base64, io, json, sys
import requests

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
    done = lambda: js(post("/observe", {"seconds": 0})).get("episode", {}).get("done")

    # ---- is the trial ready?
    try:
        r = post("/observe", {"seconds": 0})
    except requests.RequestException as e:
        print(f"cannot reach the service at {U}: {e}"); return 2
    if r.status_code == 503:
        print("press Reset done in the console first"); return 2
    if r.status_code == 409 or js(r).get("episode", {}).get("done") is True:
        print("this trial already ended: start the service with a new trial id"); return 2

    s = {}; D = 0; cam = None; q = None; hz = 1.0
    with block("/spec"):
        r = requests.get(U + "/spec", timeout=10); check("GET /spec answers 200", r.status_code == 200, r.status_code)
        s = js(r)
        for k in ("api", "robot", "control_hz", "execution", "action", "state", "cameras", "default_cameras", "limits", "resets", "endpoints"):
            check(f"/spec has {k}", k in s)
        act = s["action"]; D = len(act["names"]); hz = float(s["control_hz"])
        check("action has names, lo, hi, vmax of equal length", all(len(act[k]) == D for k in ("lo", "hi", "vmax")))
        for c, ci in s["cameras"].items():
            check(f"camera {c} has width, height, intrinsics 3x3, mount",
                  all(k in ci for k in ("width", "height", "intrinsics", "mount")) and len(ci["intrinsics"]) == 3)
        for k in ("time_s", "steps", "max_chunk_s", "max_images_per_call"):
            check(f"limits.{k}", k in s["limits"])
        text = json.dumps(s).lower()
        check("/spec names no object pose or success field", not any(w in text for w in ("object_pose", "success", "\"seed\"", "goal_pos")))
        cam = s["default_cameras"][0]
    if cam is None or not D:
        print(f"\n{sum(R)}/{len(R)} checks passed (stopped: /spec is unusable)"); return 1

    steps0 = None
    with block("/observe"):
        o = post("/observe", {"cameras": [cam], "seconds": 0})
        check("POST /observe 200", o.status_code == 200, o.text[:200]); o = js(o)
        fr = o["frames"][-1]
        from PIL import Image
        img = Image.open(io.BytesIO(base64.b64decode(fr["images"][cam])))
        check("observe returns a JPEG of the declared size", img.size == (s["cameras"][cam]["width"], s["cameras"][cam]["height"]), img.size)
        check("frame state has len(state.names) values", len(fr["state"]) == len(s["state"]["names"]))
        ep = o["episode"]; check("episode has steps_used, steps_left, time_left_s, done, reason",
                                 all(k in ep for k in ("steps_used", "steps_left", "time_left_s", "done", "reason")))
        o2 = js(post("/observe", {"cameras": [cam], "seconds": 0}))
        check("observe(seconds=0) uses no step", o2["episode"]["steps_used"] == ep["steps_used"])
        if "joint_pos" in (s["state"].get("groups") or {}):
            a0, n = s["state"]["groups"]["joint_pos"][:2]; q = fr["state"][a0:a0 + n]
        steps0 = ep["steps_used"]

    with block("/submit"):
        if q is not None and len(q) == D:
            dt = 1.0 / hz; r = post("/submit", {"actions": [q, q], "dt": dt * 2, "cameras": [cam], "fps": 5})
            check("POST /submit (hold in place) 200", r.status_code == 200, r.text[:200]); r = js(r)
            check("submit counts 4 steps for 2 rows at dt = 2 periods", r["episode"]["steps_used"] - steps0 == 4, r["episode"]["steps_used"] - steps0)
            for k in ("executed_rows", "clipped", "stopped", "frames", "state"):
                check(f"submit returns {k}", k in r)
            check("executed_rows is 2 (an integer)", r["executed_rows"] == 2 and isinstance(r["executed_rows"], int), r["executed_rows"])
        else:
            check("state.groups.joint_pos gives the joint values (needed for a hold-in-place test)", False)

    with block("malformed requests"):
        n0 = js(post("/observe", {"cameras": [cam]}))["episode"]["steps_used"]
        q0 = q or [0.0] * D
        for name, path, body in (("submit: wrong row length", "/submit", {"actions": [[0.0] * (D + 1)], "dt": 1.0 / hz}),
                                 ("submit: NaN", "/submit", {"actions": [[float("nan")] * D], "dt": 1.0 / hz}),
                                 ("submit: dt not a multiple of the control period", "/submit", {"actions": [q0], "dt": 1.37 / hz}),
                                 ("submit: dt null", "/submit", {"actions": [q0], "dt": None}),
                                 ("submit: fps null", "/submit", {"actions": [q0], "fps": None}),
                                 ("observe: fps null", "/observe", {"cameras": [cam], "fps": None}),
                                 ("observe: seconds a list", "/observe", {"cameras": [cam], "seconds": [1]})):
            r = requests.post(U + path, data=json.dumps(body, allow_nan=True), headers={"Content-Type": "application/json"}, timeout=60)
            check(f"malformed {name} -> 400", r.status_code == 400, r.status_code)
            check(f"after malformed {name}: episode.done still false", done() is False)
        n1 = js(post("/observe", {"cameras": [cam]}))["episode"]["steps_used"]
        check("malformed requests execute nothing", n1 == n0, n1 - n0)

    with block("privileged state"):
        for p in ("/state", "/success", "/objects"):
            check(f"GET {p} -> 404 (no privileged state)", requests.get(U + p, timeout=10).status_code == 404)

    with block("/kinematics"):
        if "/kinematics" in s["endpoints"] and q is not None:
            r = post("/kinematics", {"fk": q}); check("POST /kinematics fk 200", r.status_code == 200, r.status_code)
            r = post("/kinematics", {"ik": [0.0] * 7}); check("POST /kinematics with a malformed ik -> 400", r.status_code == 400, r.status_code)
            check("after a malformed /kinematics: episode.done still false", done() is False)

    if finish:
        with block("/finish"):
            r = post("/finish", {}); check("POST /finish 200", r.status_code == 200, r.status_code)
            check("after /finish, episode.done is true", done() is True)
            check("after /finish, /submit -> 409", post("/submit", {"actions": [q or [0.0] * D]}).status_code == 409)
            check("after /finish, /finish -> 409", post("/finish", {}).status_code == 409)
    print(f"\n{sum(R)}/{len(R)} checks passed"); return 0 if all(R) else 1


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--url", required=True); ap.add_argument("--finish", action="store_true")
    a = ap.parse_args()
    sys.exit(run(a.url, a.finish))


if __name__ == "__main__":
    main()
