#!/usr/bin/env python3
"""One trial, run from the AI computer: the evaluator's only command (docs/maintainers.md).

  python3 scripts/run_trial.py TASK ROBOT_PC AGENT [MODEL]
  e.g.    python3 scripts/run_trial.py tasks/robodojo/robodojo-cover-blocks-real 192.168.1.20 codex openai/gpt-6-astra
  AGENT oracle: a dry run with the scripted test agent (agent_side/test_agent.py) instead of a model.

  1. finds the trial the operator started on the robot PC, and checks that it runs TASK;
  2. builds the task from the robot's /spec (scripts/make_task.py): runs/<trial id>/task;
  3. waits for the operator's Reset done, then runs the AI with Harbor: runs/<trial id>/jobs;
  4. if the AI's session ends without /finish, ends the trial (reason "session_end");
  5. collects the trial folder from the robot PC, runs/<trial id>/trial, and adds a row to runs/trial_sheet.csv.

Environment:
  RW_CONSOLE_TOKEN  required: the token in the operator console's link (the lab sends the link once)
  RW_ROBOT_URL      the AI's API, default http://ROBOT_PC:8000;  RW_CONSOLE_URL  the console, default http://ROBOT_PC:8080
  RW_RUNS           default runs;  RW_HARBOR_ARGS  more `harbor run` arguments, e.g. "--ak reasoning_summary=detailed"
  RW_BOARD_PORT     also start the live board (live_board/live_board.py) on this port, e.g. 8090
  RW_PRACTICE_URL   a trial with simulator access: the twin's practice service (the task SOP's section "With simulator
                    access"); the AI gets instruction.with_sim.md and this address as PRACTICE_URL
Standard library only.
"""
import argparse, csv, json, os, secrets, shlex, shutil, subprocess, sys, tarfile, threading, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Console:
    def __init__(self, url, token):
        self.url, self.token, self.lock = url.rstrip("/"), token, threading.Lock()

    def open(self, path, data=None, timeout=10):
        req = urllib.request.Request(self.url + path, data=data, headers={"X-Token": self.token})
        return urllib.request.urlopen(req, timeout=timeout)

    def json(self, path, data=None):
        with self.open(path, data) as r:
            return json.load(r)

    def button(self, kind, text=""):
        return self.json("/api/button", json.dumps({"kind": kind, "text": text}).encode())

    def collect(self, dest):
        """The trial folder, once complete, into dest (replaced)."""
        tmp = dest + ".part"
        with self.lock:
            shutil.rmtree(tmp, ignore_errors=True)
            with self.open("/api/trial.tar", timeout=600) as r, tarfile.open(fileobj=r, mode="r|") as tf:
                tf.extractall(tmp, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
            (top,) = os.listdir(tmp)
            shutil.rmtree(dest, ignore_errors=True)
            os.replace(os.path.join(tmp, top), dest); os.rmdir(tmp)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task"); ap.add_argument("robot_pc"); ap.add_argument("agent"); ap.add_argument("model", nargs="?")
    a = ap.parse_args()
    token = os.environ.get("RW_CONSOLE_TOKEN") or sys.exit("set RW_CONSOLE_TOKEN: the token in the console link the lab sent")
    robot = os.environ.get("RW_ROBOT_URL") or f"http://{a.robot_pc}:8000"
    con = Console(os.environ.get("RW_CONSOLE_URL") or f"http://{a.robot_pc}:8080", token)
    name = json.load(open(os.path.join(a.task, "service.json")))["name"]

    # 1. the trial the operator started
    try:
        cfg, st = con.json("/api/config"), con.json("/api/state")
    except (OSError, ValueError) as e:
        sys.exit(f"cannot reach the robot service's console at {con.url} ({e}).\n"
                 "Has the operator started the trial (service.py --task ... --trial ...)? Is the token right?")
    if cfg["task"] != name:
        sys.exit(f"the robot PC runs task {cfg['task']}, not {name}")
    if st["status"]["done"]:
        sys.exit(f"trial {cfg['trial']} is already over: the operator starts the next one with a new trial id")
    trial = cfg["trial"]; runs = os.path.abspath(os.environ.get("RW_RUNS", "runs")); W = os.path.join(runs, trial)
    if os.path.exists(W):
        sys.exit(f"{W} exists: trial {trial} has run already")
    os.makedirs(W)
    print(f"[trial] {trial}: task {name}, agent {a.agent}{' ' + a.model if a.model else ''}; files in {W}", flush=True)

    # 2. the task, from this robot's /spec
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "make_task.py"), a.task, "--spec-url", robot + "/spec",
                    "--out", os.path.join(W, "task")] + (["--test-agent"] if a.agent == "oracle" else [])
                   + (["--practice-url", os.environ["RW_PRACTICE_URL"]] if os.environ.get("RW_PRACTICE_URL") else []), check=True)

    board = None
    if os.environ.get("RW_BOARD_PORT"):
        port, btok = os.environ["RW_BOARD_PORT"], os.environ.get("RW_BOARD_TOKEN") or secrets.token_urlsafe(9)
        board = subprocess.Popen([sys.executable, os.path.join(ROOT, "live_board", "live_board.py"), "--console", con.url,
                                  "--jobs", os.path.join(W, "jobs"), "--port", port, "--token", btok],
                                 stdout=open(os.path.join(W, "live_board.log"), "w"), stderr=subprocess.STDOUT)
        print(f"[trial] live board: http://127.0.0.1:{port}/?token={btok}  (from another computer: "
              f"ssh -L {port}:127.0.0.1:{port} <this computer>)", flush=True)
    try:
        # 3. the AI, once the scene is set
        if not st["started"]:
            print("[trial] waiting for the operator's Reset done ...", flush=True)
        while not con.json("/api/state")["started"]:
            time.sleep(2)
        t0 = time.localtime()
        got = threading.Event()

        def early():                                  # a first copy as soon as the trial folder is complete
            while not got.is_set():
                try:
                    if con.json("/api/state")["complete"]:
                        con.collect(os.path.join(W, "trial")); got.set(); return
                except (OSError, ValueError, tarfile.TarError):
                    pass
                time.sleep(2)
        threading.Thread(target=early, daemon=True).start()
        cmd = (["harbor", "run", "-p", os.path.join(W, "task"), "-a", a.agent] + (["-m", a.model] if a.model else [])
               + shlex.split(os.environ.get("RW_HARBOR_ARGS", "")) + ["-o", os.path.join(W, "jobs"), "-n", "1"])
        print("[trial] " + " ".join(cmd), flush=True)
        rc = subprocess.run(cmd, env=dict(os.environ, RW_ROBOT_URL=robot)).returncode

        # 4. the AI's session is over
        try:
            if not con.json("/api/state")["status"]["done"]:
                con.button("session_end", "the AI's session ended without /finish (run_trial.py)")
                print("[trial] the AI stopped without /finish: trial ended (session_end)", flush=True)
            # 5. the trial folder: the latest copy (an operator's Fail or Void after the end included)
            for _ in range(180):
                if con.json("/api/state")["complete"]:
                    break
                time.sleep(1)
            got.set(); con.collect(os.path.join(W, "trial"))
        except (OSError, ValueError, tarfile.TarError) as e:
            got.set()
            if not os.path.exists(os.path.join(W, "trial", "final.json")):
                sys.exit(f"[trial] could not collect the trial folder ({e}): ask the lab for <data>/{trial} on the robot PC")
            print(f"[trial] the robot service has stopped ({e}); kept the copy made at the end of the trial", flush=True)
    finally:
        if board:
            board.terminate()

    final = json.load(open(os.path.join(W, "trial", "final.json")))
    sheet = os.path.join(runs, "trial_sheet.csv")
    cols = open(os.path.join(ROOT, "docs", "protocol", "trial_sheet.csv")).readline().strip().split(",")
    row = {"trial_id": trial, "task": name, "date": time.strftime("%Y-%m-%d", t0), "start_time": time.strftime("%H:%M", t0),
           "agent": a.agent, "model": a.model or "", "assistance": final.get("assistance", ""), "end_reason": final.get("reason", ""),
           "operator_verdict": final.get("operator_verdict") or "", "operator_note": final.get("operator_note") or "",
           "notes": "with simulator access" if os.environ.get("RW_PRACTICE_URL") else ""}
    new = not os.path.exists(sheet)
    with open(sheet, "a", newline="") as f:
        w = csv.DictWriter(f, cols, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)
    print(f"[trial] {trial} over: {final.get('reason')}, {final.get('steps')} steps, {final.get('agent_time_s')} s; "
          f"trial folder {os.path.join(W, 'trial')}; a row in {sheet}" + ("" if rc == 0 else f"; harbor exited with {rc}"))


if __name__ == "__main__":
    main()
