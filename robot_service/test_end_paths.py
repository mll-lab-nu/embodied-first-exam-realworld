#!/usr/bin/env python3
"""The service's episode paths with the fake robot, in this process, on 127.0.0.1 (scripts/check_repo.sh runs it):
the 503 before Reset done; /reset with its 503 window and the switch to the new episode; every end (finish,
step_limit inside a chunk and by a hold chunk, the time limit during a chunk and while idle, session_end, a fault,
a driver error, the operator's Fail and Void, a Void and the time limit during a reset), each with its final.json;
a robot slower than the task's record_fps; /message after /finish; the 413 closing its connection.
No hardware, no network.

  python3 robot_service/test_end_paths.py [--task TASK ...] [--data DIR]

--task: also run the /reset flow with that task's service.json (it needs a reset budget), the fake robot serving its
cameras. Prints PASS/FAIL per check; exit code 0 when all pass."""
import argparse, json, os, socket, sys, tempfile, threading, time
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

    def __init__(self, data, task=None, start=True, driver=None, **over):
        Run.n += 1
        task = {**(task or BASE), **over}
        self.d = driver or FakeArm(cameras=task.get("cameras") or ("cam_head", "cam_left_wrist", "cam_right_wrist"))
        self.T = S.Trial(self.d, task, os.path.join(data, f"T-{Run.n:02d}"), f"T-{Run.n:02d}")
        S.Recorder(self.T, float(self.T.record_fps)); S.start_heartbeat(self.T, self.d)
        self.api = ThreadingHTTPServer(("127.0.0.1", 0), S.make_api(self.T))
        threading.Thread(target=self.api.serve_forever, daemon=True).start()
        self.port = self.api.server_address[1]; self.url = f"http://127.0.0.1:{self.port}"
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
                try:
                    return json.load(open(p))
                except ValueError:
                    pass
            time.sleep(0.05)
        return None

    def ended(self, name, reason, ended_by):
        """The end checks every path shares: /status, final.json, then /submit and /finish 409."""
        st = self.status(); f = self.final()
        check(f"{name}: /status done, reason {reason}", st.get("done") is True and st.get("reason") == reason,
              {k: st.get(k) for k in ("done", "reason")})
        check(f"{name}: final.json ended_by {ended_by}", f is not None and f.get("ended_by") == ended_by
              and f.get("reason") == reason, f and {k: f.get(k) for k in ("reason", "ended_by")})
        check(f"{name}: then /submit 409", self.post("/submit", {"interpolate": "hold", "seconds": 0.1})[0] == 409)
        check(f"{name}: then /finish 409", self.post("/finish")[0] == 409)
        if reason != "finished":
            check(f"{name}: then /observe 200", self.post("/observe")[0] == 200)
        self.api.shutdown()


def wait(cond, timeout=5.0):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if cond():
            return True
        time.sleep(0.02)
    return False


def in_thread(f):
    out = {}
    th = threading.Thread(target=lambda: out.update(r=f())); th.start()
    return th, out


def test_before_reset_done(data):
    print("\n-- before the operator's Reset done")
    t = Run(data, start=False)
    check("GET /status 200, scene not ready", t.status().get("scene_ready") is False)
    for p, b in (("/observe", {}), ("/submit", {"interpolate": "hold", "seconds": 0.1}), ("/finish", {})):
        check(f"{p} 503", t.post(p, b)[0] == 503)
    t.T.operator("reset_done")
    check("after Reset done: /observe 200", t.post("/observe")[0] == 200)
    code, _ = t.post("/finish")
    check("/finish 200", code == 200)
    t.ended("finish", "finished", "finish")


def test_reset(data, task=None, name="/reset"):
    print(f"\n-- {name}: the 503 window, the operator's Reset done, the switch to the new episode")
    t = Run(data, task, **({} if task else {"resets": 1}), record_after_end_s=0)
    code, d = t.post("/submit", {"actions": [t.q()] * 10, "dt": t.P})
    check("before the reset: a 10-row chunk 200", code == 200, code)
    th, out = in_thread(lambda: t.post("/reset", {"cameras": []}, timeout=120))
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
                race.update(code=code, meta=d.get("meta", {})); return
    hm = threading.Thread(target=hammer); hm.start()
    time.sleep(0.3)
    t.T.operator("reset_done")
    th.join(30); hm.join(30); race["stop"] = True
    code, d = out.get("r", (None, {}))
    m = d.get("meta", {})
    check("/reset 200 after Reset done", code == 200, code)
    check("/reset answers episode 2, control_steps 0", m.get("episode") == 2 and m.get("control_steps") == 0,
          {k: m.get(k) for k in ("episode", "control_steps")})
    rm = race.get("meta", {})
    check("a call waiting on the 503 runs only in the new episode (meta.episode 2)", race.get("code") == 200 and rm.get("episode") == 2,
          {"code": race.get("code"), "episode": rm.get("episode")})
    check("its steps count in the new episode only (control_steps = its 0.5 s)",
          rm.get("control_steps") == max(1, int(round(0.5 * t.T.hz))), rm.get("control_steps"))
    st = t.status()
    check("after the reset: /status episode 2, scene ready", st.get("episode") == 2 and st.get("scene_ready") is True, st)
    if t.T.n_resets == 1:
        code, d = t.post("/reset")
        check("a second /reset -> 409 reset budget exhausted, the episode goes on",
              code == 409 and "exhausted" in d.get("error", "") and t.status()["done"] is False, (code, d))
    code, d = t.post("/finish")
    f = t.final()
    check("/finish after the reset: final.json episode 2", code == 200 and f and f["episode"] == 2, f and f.get("episode"))
    t.ended("/finish after the reset", "finished", "finish")


def test_reset_ends(data):
    print("\n-- an end while the operator rebuilds the scene")
    t = Run(data, resets=1)
    th, out = in_thread(lambda: t.post("/reset", {"cameras": []}, timeout=120))
    wait(lambda: t.T.waiting_reset)
    t.T.operator("void", "test: the scene cannot be rebuilt")
    th.join(30)
    check("Void during a reset: /reset answers 409", out.get("r", (None,))[0] == 409, out.get("r"))
    t.ended("Void during a reset", "void", "void")
    t = Run(data, resets=1, time_limit_s=1.5)
    t.post("/observe")                                       # starts the clock
    th, out = in_thread(lambda: t.post("/reset", {"cameras": []}, timeout=120))
    th.join(30)
    check("the time limit during a reset: /reset answers 409", out.get("r", (None,))[0] == 409, out.get("r"))
    t.ended("the time limit during a reset", "timeout", "time_limit")


def test_limits(data):
    print("\n-- the step limit and the time limit")
    t = Run(data, step_limit=30)
    code, d = t.post("/submit", {"actions": [t.q()] * 50, "dt": t.P, "cameras": []}); m = d.get("meta", {})
    check("50 rows with step_limit 30: 200, 30 steps run, done, reason step_limit",
          code == 200 and m.get("control_steps_chunk") == 30 and m.get("done") is True and m.get("reason") == "step_limit",
          (code, {k: m.get(k) for k in ("control_steps_chunk", "done", "reason")}))
    check("meta.stopped says the episode ended (step_limit)", m.get("stopped") == "episode ended (step_limit)", m.get("stopped"))
    t.ended("step limit inside a chunk", "step_limit", "step_limit")
    t = Run(data, step_limit=25)
    code, d = t.post("/submit", {"interpolate": "hold", "seconds": 25 * t.P, "cameras": []}); m = d.get("meta", {})
    check("a hold chunk that reaches the step limit exactly: done, reason step_limit",
          code == 200 and m.get("control_steps_chunk") == 25 and m.get("reason") == "step_limit", (code, m.get("reason")))
    t.ended("a hold chunk at the step limit", "step_limit", "step_limit")
    t = Run(data, time_limit_s=1.0)
    t0 = time.time(); code, d = t.post("/submit", {"interpolate": "hold", "seconds": 3, "cameras": []}); m = d.get("meta", {})
    check("a 3 s hold chunk with 1 s left: cut, reason timeout",
          code == 200 and m.get("reason") == "timeout" and time.time() - t0 < 2.5, (code, m.get("reason"), round(time.time() - t0, 1)))
    t.ended("the time limit during a chunk", "timeout", "time_limit")
    t = Run(data, time_limit_s=0.5)
    t.post("/observe")
    check("idle past the time limit: the heartbeat ends the episode", wait(lambda: t.status()["done"]))
    t.ended("the time limit while idle", "timeout", "time_limit")


def test_other_ends(data):
    print("\n-- session_end, a fault, a driver error, the operator's Fail and Void")
    t = Run(data)
    th, out = in_thread(lambda: t.post("/submit", {"interpolate": "hold", "seconds": 3, "cameras": []}))
    time.sleep(0.5); t.T.operator("session_end"); th.join(10)
    code, d = out.get("r", (None, {}))
    check("session_end during a chunk: the chunk stops, reason session_end",
          code == 200 and d.get("meta", {}).get("reason") == "session_end", (code, d.get("meta", {}).get("reason")))
    t.ended("session_end", "session_end", "session_end")
    t = Run(data); t.post("/observe")
    read = t.d.read
    t.d.read = lambda: {**read(), "fault": "test: protective stop"}
    check("a fault between motions: the heartbeat ends the episode", wait(lambda: t.status()["done"]))
    t.d.read = read
    t.ended("a fault", "fault", "failed")
    t = Run(data)

    def broken(q):
        raise RuntimeError("test: the arm's bus is gone")
    t.d.command = broken
    code, d = t.post("/submit", {"actions": [t.q()], "dt": t.P})
    check("a driver error in /submit: 500, reason error", code == 500 and d.get("reason") == "error", (code, d))
    t.ended("a driver error", "error", "error")
    for kind, reason, ended_by in (("fail", "operator_fail", "failed"), ("void", "void", "void")):
        t = Run(data); t.post("/observe"); t.T.operator(kind, "test")
        wait(lambda: t.status()["done"])
        f = t.final()
        check(f"operator {kind}: the verdict is in final.json", f is not None and f.get("operator_verdict") == kind)
        t.ended(f"the operator's {kind.title()}", reason, ended_by)


def test_slow_robot(data):
    print("\n-- a robot whose control_hz (10) is below the task's record_fps (30)")
    t = Run(data, driver=FakeArm(hz=10), record_fps=30)
    check("/spec max_video_fps is 10", t.T.spec["max_video_fps"] == 10, t.T.spec["max_video_fps"])
    code, d = t.post("/observe")
    check("a plain /observe (no video_fps) 200", code == 200, (code, d.get("error")))
    code, d = t.post("/observe", {"last_s": 1.0})
    check("/observe last_s = 1 (no video_fps) 200", code == 200, (code, d.get("error")))
    check("/observe video_fps 30 -> 400", t.post("/observe", {"video_fps": 30})[0] == 400)
    t.post("/finish"); t.api.shutdown()


def test_http(data):
    print("\n-- /message after /finish, a body over 64 MB")
    t = Run(data, assistance="assisted")
    check("assisted: POST /message 200", t.post("/message", {"text": "hello"})[0] == 200)
    t.post("/finish")
    check("after /finish: POST /message 409", t.post("/message", {"text": "hello"})[0] == 409)
    check("after /finish: GET /message 409", requests.get(t.url + "/message", timeout=10).status_code == 409)
    t.api.shutdown()
    t = Run(data)
    with socket.create_connection(("127.0.0.1", t.port), timeout=10) as c:
        c.sendall(b"POST /submit HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nContent-Length: 70000000\r\n\r\n")
        got = b""
        try:
            while True:
                b = c.recv(65536)
                if not b:
                    break
                got += b
        except socket.timeout:
            got += b"<timeout>"
    head = got.split(b"\r\n\r\n", 1)[0].lower()
    check("a body over 64 MB: 413 with Connection: close, then the connection closes",
          head.startswith(b"http/1.1 413") and b"connection: close" in head and not got.endswith(b"<timeout>"), got[:120])
    check("after the 413: the episode goes on", t.status()["done"] is False)
    t.post("/finish"); t.api.shutdown()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", nargs="*", default=[], help="task folders with a reset budget: their /reset flow too")
    ap.add_argument("--data", help="where the test trials are written (default: a temporary folder)")
    a = ap.parse_args()
    data = a.data or tempfile.mkdtemp(prefix="end-paths-")
    os.makedirs(data, exist_ok=True)
    test_before_reset_done(data)
    test_reset(data)
    test_reset_ends(data)
    test_limits(data)
    test_other_ends(data)
    test_slow_robot(data)
    test_http(data)
    for path in a.task:
        task = S.load_task(path)
        if not int(task.get("resets", 0)):
            check(f"{path} has a reset budget", False, "resets 0"); continue
        test_reset(data, task, f"/reset of {os.path.basename(path.rstrip('/'))}")
    print(f"\n{sum(R)}/{len(R)} checks passed; the test trials: {data}")
    sys.exit(0 if all(R) else 1)


if __name__ == "__main__":
    main()
