#!/usr/bin/env python3
"""Build a task's instruction.md (the AI's prompt) from the task text and the robot's /spec.

  python3 tools/make_instruction.py --task tasks/<b>/<task>/task.md --spec spec.json [--cpus 2 --memory-gib 8] > instruction.md
  python3 tools/make_instruction.py --task ... --spec-url http://<robot-pc>:8000/spec > instruction.md

The task text says what to do and how success is judged. Everything about the robot and the API comes from /spec, so
the same task runs on any lab's robot that serves protocol/ROBOT_API.md.
"""
import argparse, json, sys, urllib.request


def fmt(v, n=3):
    return "[" + ", ".join(f"{x:.{n}g}" for x in v) + "]"


def world(w):
    if not isinstance(w, dict):
        return w
    u = ", ".join(f"{k} in {v}" for k, v in (w.get("units") or {}).items())
    return "; ".join(x for x in (w.get("frame"), u, w.get("quaternion_order") and f"quaternions {w['quaternion_order']}") if x) + "."


def api_section(s):
    a = s["action"]; L = s["limits"]; hz = s["control_hz"]
    joints = "\n".join(f"  {i:2d}. `{n}`: {lo:.3g} .. {hi:.3g}, at most {v:.3g} /s" for i, (n, lo, hi, v)
                       in enumerate(zip(a["names"], a["lo"], a["hi"], a["vmax"])))
    cams = []
    for c, ci in s["cameras"].items():
        m = ci["mount"]
        where = "fixed (`world_to_camera` in /spec)" if m["type"] == "static" else f"on `{m['link']}` (it moves; each frame has its pose in `camera_poses`)"
        cams.append(f"- `{c}`: {ci['width']}×{ci['height']} RGB, {where}; intrinsics in /spec")
    groups = ", ".join(f"`{g}` columns {v[0]}..{v[0] + v[1] - 1}" for g, v in s["state"].get("groups", {}).items())
    eps = s["endpoints"]
    extra = []
    if "/kinematics" in eps:
        extra.append(f"- `POST /kinematics`: `{{\"fk\": q}}` → link poses; `{{\"ik\": {{\"link\", \"pose\", \"seed\"}}}}` → `{{\"ok\", \"q\"}}` "
                     f"(links: {', '.join('`' + k + '`' for k in s.get('kinematics_links', []))}). Python: `r.fk(q)`, `r.ik(link, pose, seed)`.")
    if "/reset" in eps:
        extra.append(f"- `POST /reset`: start again ({s['resets']} allowed): the robot goes home, a person rebuilds the scene "
                     "(minutes; your clock keeps running), the new start frames come back. Python: `r.reset()`.")
    if "/message" in eps:
        extra.append("- `GET /message?since=<id>` / `POST /message {\"text\"}`: a human operator watches this trial and may write to "
                     "you; their messages also come with any response as `operator_messages` (the client prints them). "
                     "Python: `r.say(text)`, `r.messages()`.")
    return f"""## The robot service ({s['api']})

The robot is a **real {s['robot']}** in a lab. You reach it only through an HTTP service at `$SIM_URL`
(JSON in and out; images are base64 JPEG). The Python client `/opt/tools/rw_client.py` wraps it:

```python
from rw_client import Robot, EpisodeOver
r = Robot()                                     # connects to $SIM_URL
spec = r.spec()                                 # everything below, as JSON
obs = r.observe(cameras=["{next(iter(s['cameras']))}"], seconds=0)   # one frame now; seconds > 0: watch (uses steps)
img = obs["frames"][-1]["images"]["{next(iter(s['cameras']))}"]      # uint8 (H, W, 3)
state = obs["state"]                            # {len(s['state']['names'])} values, names in spec["state"]["names"]
res = r.submit(A, dt={1 / hz:g}, fps=5)            # A: (T, {len(a['names'])}) joint targets, rows dt apart
res["clipped"], res["stopped"], res["frames"], res["episode"]
r.finish()                                      # you are done: the state now is judged
```

- `POST /observe {{"cameras", "seconds", "fps"}}` → `{{"frames": [{{"t", "step", "state", "images", "camera_poses"}}], "state", "episode"}}`.
  `seconds = 0` costs no step; `seconds > 0` holds the robot and records, {hz:g} steps per second.
- `POST /submit {{"actions", "dt", "cameras", "fps"}}` → `{{"executed_rows", "clipped", "stopped", "frames", "state", "episode"}}`.
  Rows are absolute joint targets ({a['units']}), `dt` apart (`dt` a multiple of {1 / hz:g} s, a chunk at most
  {L['max_chunk_s']:g} s); the service interpolates linearly at {hz:g} Hz from the current target and returns when the
  motion is done. Values outside the limits are clipped (listed in `clipped`). A row that would exceed a joint's speed or
  leave the safe area is not executed, nor anything after it: `stopped` says why; the rows before it ran.
- `POST /finish {{}}`: ends the episode. Afterwards every action is refused (409).
{chr(10).join(extra)}
- Every response has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`. 400 = malformed request
  (nothing ran, the reason is in `error`); 409 = the episode is over; 503 = the scene is still being set up (retry).
- One call returns at most {L['max_images_per_call']} images (cameras × frames).

Joints (the action vector, in this order; limits, max speed):
{joints}

State (`state`, every frame): {groups}; names in `spec["state"]["names"]`.

Cameras:
{chr(10).join(cams)}

World frame: {world(s.get('world'))}
"""


def rules_section(s):
    L = s["limits"]; hz = s["control_hz"]
    return f"""## Rules (real robot)
- **Real time.** Between your calls the robot holds its last targets; the clock keeps running while you think.
- **No privileged state.** You get the cameras above and the robot's own state. No object poses, no success signal.
- **{'No reset' if not s['resets'] else str(s['resets']) + ' reset(s)'}.** A dropped or knocked-over object stays where it is.
- **Episode end.** The episode ends at your `POST /finish`, after **{L['steps']} steps** (one step = one {1 / hz:g} s
  control period of motion or watching), at the time limit, on a protective stop or emergency stop caused by your
  motion, or when the lab stops the trial for a fault. The state at the end is judged by people watching the recordings.
- **Safety** is enforced by the robot service: clipping, speed limits and a safe area. A collision that triggers the
  robot's protective stop ends the episode as a failure.
- Nothing is handed in. Leave your script at `/app/output/gen.py` for the record.
"""


def footer(cpus, mem, time_s):
    return f"""## External material
You may install packages you need (pip, apt). Please solve the task yourself: do not search the web for, or download, a
ready-made solution to it. This is an honour rule; trials are reviewed. The network reaches your model's API, the package
registries and the robot service only.

## Resources
Your container: **{cpus} CPUs**, **{mem} GiB of memory**, no GPU. The robot service runs on its own computer.

## Time limit
You have {time_s:g} seconds to complete this task. The time counts from the start of your session (`episode.time_left_s`
counts from your first request to the robot). When it is up you are stopped without warning and the episode is judged as
it stands.
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", required=True); ap.add_argument("--spec"); ap.add_argument("--spec-url")
    ap.add_argument("--cpus", default="2"); ap.add_argument("--memory-gib", default="8")
    a = ap.parse_args()
    s = json.load(urllib.request.urlopen(a.spec_url, timeout=10)) if a.spec_url else json.load(open(a.spec))
    task = open(a.task).read().rstrip() + "\n\n"
    sys.stdout.write(task + rules_section(s) + "\n" + api_section(s) + "\n" + footer(a.cpus, a.memory_gib, s["limits"]["time_s"]))


if __name__ == "__main__":
    main()
