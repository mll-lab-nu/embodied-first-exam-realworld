"""Scripted test agent: runs in the AI container as Harbor's oracle (scripts/run_trial.py with the agent `oracle`), on
the testbed or for a dry run on a real robot (it lifts the left hand 5 cm and back and opens the left gripper; clear
the table first).

It does what an AI's program would do through the documented API only: read /spec, look through every camera, move
the first kinematics link up and back with /kinematics + /submit (when the robot offers fk and ik), check a clipped
value and a refused fast move, hold still for a second, then /finish. It does not try to solve the task. Everything it
sees is saved under /app/output ($RW_OUT) for the record."""
import json, os
import numpy as np
from PIL import Image
from rw_client import Robot, EpisodeOver

OUT = os.environ.get("RW_OUT", "/app/output"); os.makedirs(OUT, exist_ok=True); log = {}
r = Robot(); s = r.spec(); hz = s["control_hz"]; cam = s["default_cameras"][0]; typ = "joint_position"
log["robot"] = s["robot"]; log["protocol"] = s["protocol"]; log["cameras"] = list(s["cameras"])
o = r.get_obs(list(s["cameras"]))
for c, img in o.last.items():
    Image.fromarray(img).save(f"{OUT}/start_{c}.png")
a0, n = s["proprio_groups"]["joint_pos"][:2]; q = np.array(o.meta["proprio"]["now"][a0:a0 + n]); log["q0"] = q.round(3).tolist()
log["status0"] = r.status()

# up 5 cm and back with the left arm, through /kinematics
targets = (s.get("kinematics") or {}).get("ik_targets") or []
if targets:
    link = targets[0]; p = r.fk(q)["poses"][link]; up = list(p); up[2] += 0.05
    sol = r.ik({link: up}, seed=q)
    q_up = np.asarray(sol["q"]) if sol["ok"] else None; log["ik"] = {"ok": sol["ok"], "error": sol.get("error")}
    if q_up is not None:
        res = r.submit(typ, [q + (q_up - q) * k / 10 for k in range(1, 11)], dt=0.2, cameras=[cam], video_fps=2)
        log["up"] = {"stopped": res.stopped, "steps_left": res.meta["steps_left"], "frames": len(res.frames)}
        res = r.submit(typ, [q_up + (q - q_up) * k / 10 for k in range(1, 11)], dt=0.2, cameras=[cam], video_fps=2)
        log["down"] = {"stopped": res.stopped, "steps_left": res.meta["steps_left"]}
# a value over the limit is clipped; a jump faster than the limit is refused
lim = s["action_types"][typ]["limits"]; names = s["action_types"][typ]["layout"]
cur = np.array(r.get_obs([cam]).meta["proprio"]["now"][a0:a0 + n]); over = cur.copy(); over[n // 2 - 1] = lim[names[n // 2 - 1]][1] + 0.5
res = r.submit(typ, [over], dt=0.4, cameras=[]); log["clip"] = res.meta["clipped"]
fast = np.array(res.meta["proprio"]["now"][a0:a0 + n]); fast[0] += 1.0
res = r.submit(typ, [fast], dt=1.0 / hz, cameras=[]); log["fast"] = res.stopped
w = r.hold(1.0, cameras=[cam], video_fps=5); log["hold_frames"] = len(w.frames)
log["recent_frames"] = len(r.get_obs([cam], last_s=1.0).frames)
log["finish"] = r.finish()
try:
    r.submit(typ, [cur]); log["after_finish"] = "accepted (bad)"
except EpisodeOver as e:
    log["after_finish"] = f"refused ({e})"
json.dump(log, open(f"{OUT}/test_agent.json", "w"), indent=1); print(json.dumps(log, indent=1))
