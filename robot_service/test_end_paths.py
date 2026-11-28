#!/usr/bin/env python3
"""The service's episode paths with the fake robot, in this process, on 127.0.0.1 (scripts/check_repo.sh runs it):
/reset with its 503 window and the switch to the new episode, and a robot slower than the task's record_fps. No hardware, no network; about half a minute.

  python3 robot_service/test_end_paths.py [--data DIR]

Prints PASS/FAIL per check; exit code 0 when all pass."""
import argparse, json, os, sys, tempfile, threading, time
from http.server import ThreadingHTTPServer
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import service as S  # noqa: E402
from fake_driver import FakeArm  # noqa: E402

R = []
BASE = {"name": "end-paths", "time_limit_s": 600, "step_limit": 1000, "resets": 0, "max_chunk_s": 10,
        "max_frames_per_call": 600, "assistance": "none", "record_fps": 5, "record_after_end_s": 0}


def check(name, ok, detail=""):
    R.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail != "" and not ok else ""), flush=True)


class Run:
    """One trial: the fake robot, the service's Trial, recorder, heartbeat and API on a free port."""
    n = 0

    def __init__(self, data, start=True, driver=None, **task):
        Run.n += 1
        self.d = driver or FakeArm()
        self.T = S.Trial(self.d, {**BASE, **task}, os.path.join(data, f"T-{Run.n:02d}"), f"T-{Run.n:02d}")
        S.Recorder(self.T, float(self.T.record_fps)); S.start_heartbeat(self.T, self.d)
        self.api = ThreadingHTTPServer(("127.0.0.1", 0), S.make_api(self.T))
        threading.Thread(target=self.api.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.api.server_address[1]}"
        self.P = 1.0 / self.T.hz
        if start:
            self.T.operator("reset_done")

    def post(self, path, body=None, timeout=60):
        r = requests.post(self.url + path, json=body or {}, timeout=timeout)
        try:
            return r.status_code, r.json()
        except ValueError:
            return r.status_code, {}

    def status(self):
        return requests.get(self.url + "/status", timeout=10).json()

    def q(self):
        """The robot's joints now: a row that holds it in place."""
        return [float(v) for v in self.d.read()["q"]]

    def final(self, wait=3.0):
        """final.json of the trial (None if it is not written within `wait` s)."""
        p = os.path.join(self.T.data, "final.json"); t0 = time.time()
        while time.time() - t0 < wait:
            if os.path.exists(p):
                return json.load(open(p))
            time.sleep(0.05)
        return None

    def close(self):
        self.api.shutdown()


def wait(cond, timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_reset(data):
    print("\n-- /reset: the 503 window, the operator's Reset done, the switch to the new episode")
    t = Run(data, resets=1)
    code, d = t.post("/submit", {"actions": [t.q()] * 10, "dt": t.P})
    check("before the reset: a 10-row chunk 200", code == 200, code)
    out = {}
    th = threading.Thread(target=lambda: out.update(reset=t.post("/reset", {"cameras": []}, timeout=120)))
    th.start()
    check("during the reset: GET /status says the scene is not ready", wait(lambda: t.status()["scene_ready"] is False))
    check("during the reset: /observe 503", t.post("/observe")[0] == 503)
    check("during the reset: /submit 503", t.post("/submit", {"interpolate": "hold", "seconds": 0.2})[0] == 503)
    check("during the reset: /finish 503", t.post("/finish")[0] == 503)
    # a second thread of the agent's program keeps sending a hold chunk while the operator presses Reset done:
    # it must not run before the reset's answer, and it must count in the new episode
    race = {}

    def hammer():
        while not race.get("stop"):
            code, d = t.post("/submit", {"interpolate": "hold", "seconds": 0.5, "cameras": []})
            if code != 503:
                race.update(code=code, meta=d.get("meta", {}), t=time.time()); return
    hm = threading.Thread(target=hammer); hm.start()
    time.sleep(0.3)
    t.T.operator("reset_done")
    th.join(30); hm.join(30); race["stop"] = True
    code, d = out.get("reset", (None, {}))
    m = d.get("meta", {})
    check("/reset 200 after Reset done", code == 200, code)
    check("/reset answers episode 2, control_steps 0", m.get("episode") == 2 and m.get("control_steps") == 0,
          {k: m.get(k) for k in ("episode", "control_steps")})
    rm = race.get("meta", {})
    check("a call waiting on the 503 runs only in the new episode (meta.episode 2)", race.get("code") == 200 and rm.get("episode") == 2,
          {"code": race.get("code"), "episode": rm.get("episode")})
    check("its steps count in the new episode only (control_steps = its 0.5 s)",
          rm.get("control_steps") == round(0.5 * t.T.hz), rm.get("control_steps"))
    st = t.status()
    check("after the reset: /status episode 2, resets_left 0, scene ready",
          st.get("episode") == 2 and st.get("resets_left") == 0 and st.get("scene_ready") is True, st)
    code, d = t.post("/reset")
    check("a second /reset -> 409 reset budget exhausted, the episode goes on",
          code == 409 and "exhausted" in d.get("error", "") and t.status()["done"] is False, (code, d))
    code, d = t.post("/finish")
    f = t.final()
    check("/finish after the reset: final.json episode 2, ended_by finish",
          code == 200 and f and f["episode"] == 2 and f["ended_by"] == "finish", f and {k: f[k] for k in ("episode", "ended_by")})
    t.close()


def test_slow_robot(data):
    print("\n-- a robot whose control_hz (10) is below the task's record_fps (30)")
    t = Run(data, driver=FakeArm(hz=10), record_fps=30)
    check("/spec max_video_fps is 10", t.T.spec["max_video_fps"] == 10, t.T.spec["max_video_fps"])
    code, d = t.post("/observe")
    check("a plain /observe (no video_fps) 200", code == 200, (code, d.get("error")))
    code, d = t.post("/observe", {"last_s": 1.0})
    check("/observe last_s = 1 (no video_fps) 200", code == 200, (code, d.get("error")))
    check("/observe video_fps 30 -> 400", t.post("/observe", {"video_fps": 30})[0] == 400)
    t.post("/finish"); t.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="where the test trials are written (default: a temporary folder)")
    a = ap.parse_args()
    data = a.data or tempfile.mkdtemp(prefix="end-paths-")
    os.makedirs(data, exist_ok=True)
    test_reset(data)
    test_slow_robot(data)
    print(f"\n{sum(R)}/{len(R)} checks passed; the test trials: {data}")
    sys.exit(0 if all(R) else 1)


if __name__ == "__main__":
    main()
