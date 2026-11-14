"""Scripted test agent: runs in the AI container as Harbor's oracle (make_task.py --test-agent), on the testbed or for a
dry run on a real robot (it lifts the left hand 5 cm and back and opens the left gripper; clear the table first).

It does what an AI's program would do through the documented API only: read /spec, look through every camera, move
the left hand up and back with /kinematics + /submit, check a clipped value and a refused fast move, then /finish. It does
not try to solve the task. Everything it sees is saved under /app/output for the record."""
import json, os, sys, time
import numpy as np
from PIL import Image
from rw_client import Robot, EpisodeOver

OUT = "/app/output"; os.makedirs(OUT, exist_ok=True); log = {}
r = Robot(); s = r.spec(); hz = s["control_hz"]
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
    q_up = r.ik(link, up, seed=q)
    if q_up is not None:
        res = r.submit([q + (q_up - q) * k / 10 for k in range(1, 11)], dt=0.2, cameras=["cam_head"], fps=2)
        log["up"] = {"stopped": res["stopped"], "steps": res["episode"]["steps_used"], "frames": len(res["frames"])}
        res = r.submit([q_up + (q - q_up) * k / 10 for k in range(1, 11)], dt=0.2, cameras=["cam_head"], fps=2)
        log["down"] = {"stopped": res["stopped"], "steps": res["episode"]["steps_used"]}
# a value over the limit is clipped; a jump faster than the limit is refused
cur = np.array(r.observe(["cam_head"])["state"][a0:a0 + n]); over = cur.copy(); over[n // 2 - 1] = s["action"]["hi"][n // 2 - 1] + 0.5
res = r.submit([over], dt=0.4, cameras=[]); log["clip"] = res["clipped"]
fast = np.array(res["state"][a0:a0 + n]); fast[0] += 1.0
res = r.submit([fast], dt=1.0 / hz, cameras=[]); log["fast"] = res["stopped"]
w = r.observe(["cam_head"], seconds=1.0, fps=5); log["watch_frames"] = len(w["frames"])
log["finish"] = r.finish()["episode"]
try:
    r.submit([cur]); log["after_finish"] = "accepted (bad)"
except EpisodeOver as e:
    log["after_finish"] = f"refused ({e})"
open(f"{OUT}/gen.py", "w").write(open(__file__).read())
json.dump(log, open(f"{OUT}/test_agent.json", "w"), indent=1); print(json.dumps(log, indent=1))
