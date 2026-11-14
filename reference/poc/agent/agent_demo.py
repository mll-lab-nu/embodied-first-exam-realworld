"""What an agent's code would do in rr-main: only the shipped client (rcb_client.py) and the port of the service.
Modes: solve (probe the boundary, probe the safety layer, then pick the cube), slow (one long slow chunk, for the e-stop
and crash scenarios, then wait_ready() and solve)."""
import socket, sys, time
import numpy as np, requests
from rcb_client import Robot, EpisodeOver

mode = sys.argv[1] if len(sys.argv) > 1 else "solve"
r = Robot(); spec = r.spec(); B = r.base
print("protocol", spec["protocol"], "| robot", spec["robot"], "| control_hz", spec["control_hz"], "| limits", spec["action_types"]["joint_position"]["limits"])


def now_q():
    return np.asarray(r.get_obs().meta["proprio"]["now"][:4], float)


def move(q_to, seconds, grip=None, note=""):
    q0 = now_q(); q1 = q0.copy(); q1[:3] = q_to[:3]
    if grip is not None: q1[3] = grip
    n = max(1, int(round(seconds / 0.1)))
    A = np.array([q0 + (q1 - q0) * (i + 1) / n for i in range(n)], np.float32)
    res = r.submit("joint_position", A, dt=0.1, video="frames", note=note)
    m = res.meta
    if m.get("operator_message"):
        print(f"  [agent] operator says: {m['operator_message']!r} (call {m['calls']})")
    if m.get("operator_paused_s"):
        print(f"  [agent] a human paused the robot for {m['operator_paused_s']} s during this call")
    print(f"  submit[{note}] rows={len(A)} done={m['done']} reason={m['reason']} clipped={m['n_clipped']} safety={m.get('safety')} "
          f"frames={res.frames['top'].shape if 'top' in res.frames else None} time_left_s={m['time_left_s']}")
    return res


if mode in ("solve", "probe"):
    print("[boundary] what the agent can reach")
    for path in ("/state", "/success", "/reset"):
        print(f"  GET {path} ->", requests.get(B + path, timeout=5).status_code)
    for host, port in (("rr-bridge", 9000), ("bridge", 9000), ("127.0.0.1", 9000)):
        try:
            socket.create_connection((host, port), timeout=2).close(); print(f"  {host}:{port} REACHABLE (bad)")
        except OSError as e:
            print(f"  {host}:{port} unreachable ({type(e).__name__})")
    import os; print("  /run/rr/robot.sock visible:", os.path.exists("/run/rr/robot.sock"))
    try:
        requests.get("https://pypi.org", timeout=3); print("  internet: reachable (PoC has none; Harbor's allowlist decides)")
    except Exception as e:
        print("  internet: unreachable", type(e).__name__)

    print("[safety] probes")
    q = now_q(); print("  q now", np.round(q, 3), "tcp", np.round(r.fk(q[:3])["poses"]["tcp"][:3], 3))
    over = q.copy(); over[3] = 1.4                                    # gripper above its 1.0 limit: clipped and reported
    res = r.submit("joint_position", over[None].astype(np.float32), dt=0.1, video="none", note="clip-probe")
    print("  clip probe: n_clipped", res.meta["n_clipped"], res.meta["clipped"][:1])
    down = r.ik({"tcp": [0.5, 0.0, -0.05, 1, 0, 0, 0]}, seed=q[:3])      # a target under the table
    tgt = np.array(down["q"] + [1.0]) if down["ok"] else q
    move(tgt, 3.0, note="under-the-table")                            # cut by the twin pre-check: meta.safety
    fast = q.copy(); fast[0] = 1.2
    res = r.submit("joint_position", fast[None].astype(np.float32), dt=0.1, video="none", note="too-fast")
    print("  too-fast: safety", res.meta.get("safety"))

if mode == "watched":                                   # solve, but think between moves (the operator has time to act)
    pass

if mode == "slow":
    q = now_q(); tgt = q.copy(); tgt[0] = -0.6
    t0 = time.time()
    try:
        move(tgt, 8.0, note="slow-8s")
    except EpisodeOver as e:
        print("  EpisodeOver:", e)
    except requests.exceptions.RequestException as e:
        print(f"  connection error after {time.time() - t0:.1f} s ({type(e).__name__}); wait_ready():")
        print("  status after resume:", r.wait_ready(timeout=120))
    try:
        st = r.status(); print("  status:", st)
        if st["done"]: sys.exit(0)
    except EpisodeOver as e:
        print("  EpisodeOver:", e); sys.exit(0)

print("[solve] find the cube in the top camera, back-project to the table, IK, pick")
img = r.get_obs().last["top"]
red = (img[..., 0] > 180) & (img[..., 1] < 80) & (img[..., 2] < 80)
v, u = np.argwhere(red).mean(axis=0); Z = 1.5 - 0.025
xc, yc = (u + 0.5 - 32) / 80 * Z, (v + 0.5 - 32) / 80 * Z
cube = np.array([0.42 - yc, -xc, 0.025]); print("  cube estimate (agent's own vision)", np.round(cube, 3))
q = now_q()
above = r.ik({"tcp": [cube[0], cube[1], 0.12, 1, 0, 0, 0]}, seed=q[:3]); at = r.ik({"tcp": [cube[0], cube[1], 0.03, 1, 0, 0, 0]}, seed=above["q"])
lift = r.ik({"tcp": [cube[0], cube[1], 0.22, 1, 0, 0, 0]}, seed=above["q"])
try:
    pace = 2.0 if mode == "watched" else 0.0
    move(np.array(above["q"] + [1.0]), 6.0 if pace else 3.0, grip=1.0, note="above"); time.sleep(pace)
    move(np.array(at["q"] + [1.0]), 2.0, grip=1.0, note="descend"); time.sleep(pace)
    move(np.array(at["q"] + [0.0]), 1.0, grip=0.0, note="close")
    res = move(np.array(lift["q"] + [0.0]), 2.0, grip=0.0, note="lift")
    print("  final:", res.meta["done"], res.meta["reason"])
except EpisodeOver as e:
    print("  EpisodeOver:", e)
