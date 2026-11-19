"""Scripted test agent: runs in the AI container as Harbor's oracle (scripts/run_trial.py with the agent `oracle`), on
the testbed or for a dry run on a real robot (it lifts the left hand 5 cm and back and opens the left gripper; clear
the table first).

It does what an AI's program would do through the documented API only: read /spec, look through every camera, move
the first kinematics link up and back with /kinematics + /submit (when the robot offers fk and ik), check a clipped
value and a refused fast move, then /finish. It does not try to solve the task. Everything it sees is saved under
/app/output ($RW_OUT) for the record."""
import json, os
import numpy as np
from PIL import Image
from rw_client import Robot, EpisodeOver

OUT = os.environ.get("RW_OUT", "/app/output"); os.makedirs(OUT, exist_ok=True); log = {}
r = Robot(); s = r.spec(); hz = s["control_hz"]; cam = s["default_cameras"][0]
log["robot"] = s["robot"]; log["endpoints"] = s["endpoints"]; log["cameras"] = list(s["cameras"])
o = r.observe(list(s["cameras"]), seconds=0)
for c, img in o["frames"][-1]["images"].items():
    Image.fromarray(img).save(f"{OUT}/start_{c}.png")
a0, n = s["state"]["groups"]["joint_pos"][:2]; q = np.array(o["state"][a0:a0 + n]); log["q0"] = q.round(3).tolist()
log["episode0"] = o["episode"]

# up 5 cm and back with the left arm, through /kinematics
links = s.get("kinematics_links") or []
if "/kinematics" in s["endpoints"] and links:
    link = links[0]; p = r.fk(q)[link]; up = list(p); up[2] += 0.05
    try:
        q_up = r.ik(link, up, seed=q)
    except ValueError as e:                 # 400: this robot's /kinematics has fk only
        q_up = None; log["ik"] = str(e)
    if q_up is not None:
        res = r.submit([q + (q_up - q) * k / 10 for k in range(1, 11)], dt=0.2, cameras=[cam], fps=2)
        log["up"] = {"stopped": res["stopped"], "steps": res["episode"]["steps_used"], "frames": len(res["frames"])}
        res = r.submit([q_up + (q - q_up) * k / 10 for k in range(1, 11)], dt=0.2, cameras=[cam], fps=2)
        log["down"] = {"stopped": res["stopped"], "steps": res["episode"]["steps_used"]}
# a value over the limit is clipped; a jump faster than the limit is refused
cur = np.array(r.observe([cam])["state"][a0:a0 + n]); over = cur.copy(); over[n // 2 - 1] = s["action"]["hi"][n // 2 - 1] + 0.5
res = r.submit([over], dt=0.4, cameras=[]); log["clip"] = res["clipped"]
fast = np.array(res["state"][a0:a0 + n]); fast[0] += 1.0
res = r.submit([fast], dt=1.0 / hz, cameras=[]); log["fast"] = res["stopped"]
w = r.observe([cam], seconds=1.0, fps=5); log["watch_frames"] = len(w["frames"])
log["finish"] = r.finish()["episode"]
try:
    r.submit([cur]); log["after_finish"] = "accepted (bad)"
except EpisodeOver as e:
    log["after_finish"] = f"refused ({e})"
open(f"{OUT}/gen.py", "w").write(open(__file__).read())
json.dump(log, open(f"{OUT}/test_agent.json", "w"), indent=1); print(json.dumps(log, indent=1))
