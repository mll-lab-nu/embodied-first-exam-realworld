#!/usr/bin/env python3
"""Conformance test for a robot service (docs/protocol/robot_api.md). Run it from the AI host against a freshly started
service (operator has pressed "reset done"), with the robot at its start pose and people out of reach:

  python3 robot_service/conformance.py --url http://<robot-pc>:8000 [--finish]

It moves the robot only by holding it in place (a zero-motion chunk), so it is safe at the start pose. --finish also
ends the episode at the end (use a test trial id). Prints PASS/FAIL per check; exit code 0 when all pass.
"""
import argparse, base64, io, json, sys
import requests

R = []


def check(name, ok, detail=""):
    R.append(ok); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail and not ok else ""), flush=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--url", required=True); ap.add_argument("--finish", action="store_true")
    a = ap.parse_args(); U = a.url.rstrip("/")
    post = lambda p, b: requests.post(U + p, json=b, timeout=120)

    s = requests.get(U + "/spec", timeout=10); check("GET /spec answers 200", s.status_code == 200, s.status_code)
    s = s.json()
    for k in ("api", "robot", "control_hz", "execution", "action", "state", "cameras", "default_cameras", "limits", "resets", "endpoints"):
        check(f"/spec has {k}", k in s)
    act = s["action"]; D = len(act["names"])
    check("action has names, lo, hi, vmax of equal length", all(len(act[k]) == D for k in ("lo", "hi", "vmax")))
    for c, ci in s["cameras"].items():
        check(f"camera {c} has width, height, intrinsics 3x3, mount",
              all(k in ci for k in ("width", "height", "intrinsics", "mount")) and len(ci["intrinsics"]) == 3)
    for k in ("time_s", "steps", "max_chunk_s", "max_images_per_call"):
        check(f"limits.{k}", k in s["limits"])
    text = json.dumps(s).lower()
    check("/spec names no object pose or success field", not any(w in text for w in ("object_pose", "success", "\"seed\"", "goal_pos")))

    cam = s["default_cameras"][0]
    o = post("/observe", {"cameras": [cam], "seconds": 0})
    check("POST /observe 200", o.status_code == 200, o.text[:200]); o = o.json()
    fr = o["frames"][-1]
    from PIL import Image
    img = Image.open(io.BytesIO(base64.b64decode(fr["images"][cam])))
    check("observe returns a JPEG of the declared size", img.size == (s["cameras"][cam]["width"], s["cameras"][cam]["height"]), img.size)
    check("frame state has len(state.names) values", len(fr["state"]) == len(s["state"]["names"]))
    ep = o["episode"]; check("episode has steps_used, steps_left, time_left_s, done, reason",
                             all(k in ep for k in ("steps_used", "steps_left", "time_left_s", "done", "reason")))
    o2 = post("/observe", {"cameras": [cam], "seconds": 0}).json()
    check("observe(seconds=0) uses no step", o2["episode"]["steps_used"] == ep["steps_used"])
    q = None
    if "groups" in s["state"] and "joint_pos" in s["state"]["groups"]:
        a0, n = s["state"]["groups"]["joint_pos"][:2]; q = fr["state"][a0:a0 + n]
    steps0 = ep["steps_used"]
    if q is not None and len(q) == D:
        dt = 1.0 / s["control_hz"]; r = post("/submit", {"actions": [q, q], "dt": dt * 2, "cameras": [cam], "fps": 5})
        check("POST /submit (hold in place) 200", r.status_code == 200, r.text[:200]); r = r.json()
        check("submit counts 4 steps for 2 rows at dt = 2 periods", r["episode"]["steps_used"] - steps0 == 4, r["episode"]["steps_used"] - steps0)
        for k in ("executed_rows", "clipped", "stopped", "frames", "state"):
            check(f"submit returns {k}", k in r)
    else:
        check("state.groups.joint_pos gives the joint values (needed for a hold-in-place test)", False)
    n0 = post("/observe", {"cameras": [cam]}).json()["episode"]["steps_used"]
    for name, body in (("wrong row length", {"actions": [[0.0] * (D + 1)], "dt": 1.0 / s["control_hz"]}),
                       ("NaN", {"actions": [[float("nan")] * D], "dt": 1.0 / s["control_hz"]}),
                       ("dt not a multiple of the control period", {"actions": [q or [0.0] * D], "dt": 1.37 / s["control_hz"]})):
        r = requests.post(U + "/submit", data=json.dumps(body, allow_nan=True), headers={"Content-Type": "application/json"}, timeout=60)
        check(f"malformed submit ({name}) -> 400", r.status_code == 400, r.status_code)
    n1 = post("/observe", {"cameras": [cam]}).json()["episode"]["steps_used"]
    check("malformed requests execute nothing", n1 == n0, n1 - n0)
    for p in ("/state", "/success", "/objects"):
        check(f"GET {p} -> 404 (no privileged state)", requests.get(U + p, timeout=10).status_code == 404)
    if "/kinematics" in s["endpoints"] and q is not None:
        r = post("/kinematics", {"fk": q}); check("POST /kinematics fk 200", r.status_code == 200, r.status_code)
    if a.finish:
        r = post("/finish", {}); check("POST /finish 200", r.status_code == 200, r.status_code)
        check("after /finish, /submit -> 409", post("/submit", {"actions": [q or [0.0] * D]}).status_code == 409)
        check("after /finish, /finish -> 409", post("/finish", {}).status_code == 409)
    print(f"\n{sum(R)}/{len(R)} checks passed"); sys.exit(0 if all(R) else 1)


if __name__ == "__main__":
    main()
