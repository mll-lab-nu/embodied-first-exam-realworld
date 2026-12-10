#!/usr/bin/env python3
"""Make a runnable real-robot task from three layers (docs/protocol/tasks.md):

  task    tasks/<b>/<task>/template/{task.md,SOP.md}   goal, success, procedure
  values  tasks/<b>/<task>/sites/reference.md          the scene's numbers, checked against site_schema.json
  robot   the robot service's /spec                    joints, cameras, API (automatic)

Every lab runs the same task: one SOP, the same values. A lab never runs this; scripts/run_trial.py does, and the
task's author after editing a template or the values.

  make_task.py TASK --spec-url URL --out DIR [--test-agent]   a Harbor task for one robot: instruction.md from the
                                                              robot's /spec, the robot PC in the allowlist, /spec
                                                              recorded; --test-agent adds the scripted test agent as
                                                              solution/ (harbor run -a oracle: a dry run without a model)
  make_task.py TASK --spec SPEC --in-place | --check          the task folder's own SOP.md, instruction.md and MCP
                                                              tool list (environment/efe_mcp/manifest.json), from a
                                                              reference /spec (the task's sites/reference_spec.json,
                                                              else testbed/spec.json); and instruction.with_sim.md for a
                                                              task with a realtime_sim twin
  --practice-url URL                                          with --out: a trial with simulator access; the AI gets the
                                                              with-sim prompt and the practice service's address

Templates: {{ expr }} where expr reads the values, e.g. {{ blocks.spacing_mm / 10 }}. Standard library only.
"""
import argparse, hashlib, json, os, re, shutil, sys, tomllib, urllib.parse, urllib.request


# ---------------------------------------------------------------- site layer: JSON Schema subset + cross-field checks
class NS(dict):
    __getattr__ = dict.get                                  # an empty optional slot reads as None


def ns(v):
    return NS({k: ns(x) for k, x in v.items()}) if isinstance(v, dict) else [ns(x) for x in v] if isinstance(v, list) else v


def ev(expr, site):
    return eval(expr, {"__builtins__": {}, "abs": abs, "min": min, "max": max, "round": round, "len": len}, ns(site))


def validate(v, sch, path="site"):
    errs, t = [], sch.get("type")
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool, "number": (int, float), "integer": int}
    if t and (not isinstance(v, kinds[t]) or (t in ("number", "integer") and isinstance(v, bool))):
        return [f"{path}: should be {t}"]
    if "enum" in sch and v not in sch["enum"]:
        errs.append(f"{path}: {v!r} is not one of {sch['enum']}")
    if "minimum" in sch and v < sch["minimum"]:
        errs.append(f"{path}: {v} < minimum {sch['minimum']}")
    if "maximum" in sch and v > sch["maximum"]:
        errs.append(f"{path}: {v} > maximum {sch['maximum']}")
    if t == "string" and len(v) > sch.get("maxLength", 10 ** 9):
        errs.append(f"{path}: longer than {sch['maxLength']} characters")
    if t == "array":
        if not sch.get("minItems", 0) <= len(v) <= sch.get("maxItems", 10 ** 9):
            errs.append(f"{path}: needs {sch.get('minItems')}..{sch.get('maxItems')} items")
        for i, x in enumerate(v):
            errs += validate(x, sch.get("items", {}), f"{path}[{i}]")
    if t == "object":
        props = sch.get("properties", {})
        errs += [f"{path}.{k}: missing" for k in sch.get("required", []) if k not in v]
        if sch.get("additionalProperties") is False:
            errs += [f"{path}.{k}: not a slot of this task" for k in v if k not in props and k != "$schema"]
        for k, x in v.items():
            if k in props:
                errs += validate(x, props[k], f"{path}.{k}")
    return errs


def check_site(task, site, sch):
    errs = validate(site, sch)
    if not errs:
        for c in sch.get("x-checks", []):
            if not ev(c["expr"], site):
                errs.append(f"{c['message']}  ({c['expr']})")
    return errs


def leaves(sch, path=""):
    """(dotted key, schema) of every slot, in schema order."""
    for k, v in sch.get("properties", {}).items():
        key = f"{path}.{k}" if path else k
        yield from (leaves(v, key) if v.get("type") == "object" else [(key, v)])


def read_site(path, sch):
    """The table of sites/reference.md -> nested dict, values typed by the schema. Rows: | `key` | value | ... |"""
    flat, types, errs = {}, dict(leaves(sch)), []
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\s*\|\s*`([\w.]+)`\s*\|([^|]*)\|", line)
        if not m:
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw == "":
            continue                                        # empty = not given (fine for optional slots)
        try:
            flat[key] = typed(raw, types.get(key, {}))
        except ValueError:
            errs.append(f"{key}: '{raw}' is not a number")
    site = {}
    for key, v in flat.items():
        put(site, key, v)
    return site, errs


def typed(raw, t):
    """A table value, typed by its slot's schema; ValueError if a number is not one."""
    num = lambda x: (lambda f: int(f) if f == int(f) else f)(float(x.strip().replace("−", "-")))
    return ([num(x) for x in raw.split(",")] if t.get("type") == "array" else
            num(raw) if t.get("type") in ("number", "integer") else raw)


def put(site, key, v):
    """Set a dotted slot."""
    d = site
    for k in key.split(".")[:-1]:
        d = d.setdefault(k, {})
    d[key.split(".")[-1]] = v


def render(text, site):
    def one(m):
        v = ev(m.group(1), site)
        if isinstance(v, float):
            v = round(v, 1); v = int(v) if v == int(v) else v
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return str(v).replace("-", "−")              # a real minus sign, as in the hand-written tables
        return "" if v is None else str(v)
    text = re.sub(r"\{\{\s*(.+?)\s*\}\}", one, text)
    return re.sub(r"\n{3,}", "\n\n", text)


# ---------------------------------------------------------------- the instruction (docs/protocol/tasks.md#instructionmd)
# The fixed words of every real-robot instruction: edit them here, never in a task. scripts/check_tasks.py checks them.
PROTOCOL = "eai-standard/3.0"
SECTIONS = ("Task", "Goal", "Robot Interface", "Others", "Limits")      # instruction.md, in this order
TEMPLATE_SECTIONS = ("Task", "Goal", "Robot Interface", "Others")       # template/task.md, in this order
OPTIONAL = ("Others",)
NO_CHEATING = ("**No cheating.** Do not search for, download or use any existing solution (published or reference "
               "solutions, the benchmark's demonstrations, trained policies); trials are reviewed.")
AGENT_END = {   # [metadata] end_judgement -> the paragraph that follows the Goal's success text
    "end": "When you are done, send `/finish` to end the episode and get it graded. Only the state at that point counts.",
    "history": ("When you are done, send `/finish` to end the episode and get it graded. Everything else is judged on "
                "the state at that point."),
}
MODE_LINE = ("The robot is real hardware, run as a service you reach through its client or its MCP tools: one live "
             "episode.")
MODE_LINE_RESETS = MODE_LINE.replace(": one live episode.", ".")
# Not 3.0's "it is graded right away": the judges score the recordings later; the scene at /finish is what counts.
ROBOT_FINISH = ("`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; the scene as it is at that "
                "moment is judged.")
MCP_HEADING = "### MCP tools"      # after ### Client: the MCP server efe-robot (agent_side/efe_mcp/server.py)
MCP_MANIFEST = "environment/efe_mcp/manifest.json"   # its tools, from the /spec (mcp_manifest)
LIMITS = ("Time", "Tokens", "Network", "Resources", "Resets", "Steps", "Finish")   # the Limits lines, in this order
LIMITS_FINISH = ("if you never send `/finish`, the episode is graded when the step limit is reached or your session ends.",
                 "if you never send `/finish`, the last episode is graded when the step limit or the time limit is "
                 "reached or your session ends; that ends the whole trial, and no reset is possible after it.")


# With simulator access (docs/protocol/tasks.md#instructionwith_simmd): a task whose [metadata.sim_twins] names a
# realtime_sim twin also has instruction.with_sim.md, the instruction with a practice simulator before the live episode,
# as the twin's -realtime-sim mode in Embodied First Exam (its scripts/realtime_sim_twin.py, practice_section()).
WITH_SIM = "instruction.with_sim.md"
PRACTICE_HEADING = "### Practice simulator"          # in Robot Interface, just before ### Client
PRACTICE = ("Before the live episode you may practise on a simulated copy of this task, `{twin}` of Embodied First "
            "Exam. It is perturbed and it is a simulation, so it does not match this scene exactly. It is pausable: "
            "time passes only inside `submit` and `hold`, which answer when their rows have run, and `reset` starts a "
            "new practice episode as often as you like. It never shows whether you succeeded and is never graded. Reach "
            "it with the same client at `$PRACTICE_URL`: `Robot(os.environ[\"PRACTICE_URL\"])`; its `/spec` is its "
            "own. It closes when the live episode's clock starts (your first request to `$ROBOT_URL`). Practising "
            "counts against your time limit; your practice time and your live time are recorded apart.")
LIMITS_WITH_SIM = {   # Limits line -> (words, the with-sim words)
    "Time": (("Everything counts, including waiting", "Everything counts, including the practice simulator and waiting"),
             ("starts only at your first request, so it can show a little more time than you have.",
              "starts only at your first request to it, so it does not count your practice time.")),
    "Network": ((" and the robot service only.", ", the robot service and the practice simulator only."),)}
SOP_WITH_SIM = "5. With simulator access"            # the SOP section of a task with a realtime_sim twin, before Others


def realtime_sim_twin(md):
    """The directory name of the realtime_sim twin in [metadata.sim_twins] (a task.toml's [metadata]), or None."""
    tw = (md or {}).get("sim_twins")
    v = tw.get("realtime_sim") if isinstance(tw, dict) else None
    return v.strip().split("/")[-1] if isinstance(v, str) and v.strip() else None


def with_sim(ins, twin):
    """instruction.with_sim.md from an instruction.md: ### Practice simulator before ### Client, and the Time and
    Network lines of Limits that name the practice simulator. Everything else is the instruction's."""
    head, sep, rest = ins.partition("\n### Client\n")
    if not sep:
        sys.exit("the instruction has no ### Client")
    out = f"{head}\n{PRACTICE_HEADING}\n{wrap(PRACTICE.format(twin=twin), rest='')}\n{sep}{rest}"
    top, sep, lim = out.partition("\n## Limits\n")
    items = re.split(r"\n(?=- )", lim.rstrip("\n"))
    for i, it in enumerate(items):
        k = it[2:].split(":", 1)[0]
        if k in LIMITS_WITH_SIM:
            text = " ".join(it[2:].split())
            for old, new in LIMITS_WITH_SIM[k]:
                if old not in text:
                    sys.exit(f"the Limits {k} line lacks {old!r} (make_task.py LIMITS_WITH_SIM)")
                text = text.replace(old, new)
            items[i] = wrap(text, "- ")
    return f"{top}{sep}" + "\n".join(items) + "\n"


def sop_with_sim(twin):
    steps = [f"Start the practice service of the twin `{twin}` (Embodied First Exam), where the AI container can reach "
             "it, and give its address to the trial: `RW_PRACTICE_URL` for `scripts/run_trial.py`.",
             "The AI gets `instruction.with_sim.md` as its prompt instead of `instruction.md` (`run_trial.py` does this "
             "when `RW_PRACTICE_URL` is set). It may practise on the twin for as long as it likes, within its time limit.",
             "Then the real clock: set the scene and press \"Reset done\" as in every trial; the live clock starts at "
             "the AI's first request to the robot service. Once it has started, stop the practice service.",
             "After the trial, record its two times apart in the trial sheet's notes: `prep_s`, from the AI's first "
             "practice request to its first request to the robot service (the `first_request` event), and `live_s`, "
             "the trial's `agent_time_s`."]
    return (f"## {SOP_WITH_SIM}\n\n" + wrap("Only in a trial with simulator access, where the AI first practises on a "
            "simulated copy of this task. Everything else is as in every trial.", rest="") + "\n\n"
            + "\n".join(wrap(x, f"{i}. ", "   ") for i, x in enumerate(steps, 1)) + "\n")


def wrap(text, first="", rest="  ", width=120):
    """One paragraph wrapped at `width`, with the given prefixes (Markdown list items: "- " and "  ")."""
    out, line = [], first
    for w in text.split():
        if len(line) + len(w) + (line.strip() != "") > width and line.strip():
            out.append(line.rstrip()); line = rest
        line += ("" if line in (first, rest) else " ") + w
    return "\n".join(out + [line.rstrip()])


def sections(text, where):
    """A Markdown file -> (its H1 line, {section: body}) of its `## ` sections, in order; a SystemExit on anything else."""
    lines = text.strip("\n").split("\n")
    if not lines or not lines[0].startswith("# "):
        sys.exit(f"{where}: the first line must be the `# ` title")
    out, cur = {}, None
    for ln in lines[1:]:
        if ln.startswith("## "):
            cur = ln[3:].strip()
            if cur in out:
                sys.exit(f"{where}: section `## {cur}` twice")
            out[cur] = []
        elif cur is None:
            if ln.strip():
                sys.exit(f"{where}: text before the first `## ` section: {ln[:60]!r}")
        else:
            out[cur].append(ln)
    return lines[0], {k: "\n".join(v).strip("\n") for k, v in out.items()}


def check_order(found, allowed, where):
    """The sections `found` are `allowed` in order, the optional ones (OPTIONAL) may be left out."""
    want = [s for s in allowed if s in found or s not in OPTIONAL]
    if list(found) != want:
        sys.exit(f"{where}: sections {list(found)}; want {want} (docs/protocol/tasks.md)")


def split_rules(goal):
    """A template's Goal -> (the success text, its own rule bullets): the rules are a `Rules:` line and its list."""
    head, sep, rules = goal.partition("\nRules:\n")
    if not sep and goal.startswith("Rules:\n"):
        head, rules = "", goal[len("Rules:\n"):]
    return head.strip("\n"), rules.strip("\n")


def goal_section(body, spec, judged):
    """The template's success text, the agent-end paragraph, then the rules: No cheating first, the task's own rules,
    then the rules every real-robot task has."""
    text, own = split_rules(body)
    n = spec["budget"]["reset"]
    gen = [("One episode, no reset: what you knock over or drop stays where it is." if not n else
            f"Up to {n} resets (`/reset`): the robot goes back to its start pose and a person rebuilds the scene while "
            "your clock keeps running. Only the last episode is judged."),
           "You get only the cameras and the robot's own sensor readings: no object poses, no success signal.",
           "Safety: targets outside the joint limits are clipped; a row faster than a joint's speed limit or outside the "
           "safe area is not run, nor any row after it. A collision that triggers the robot's protective stop ends the "
           "episode as a failure."]
    rules = wrap(NO_CHEATING, "- ") + "\n" + (own + "\n" if own else "") + "".join(wrap(r, "- ") + "\n" for r in gen)
    return f"## Goal\n{text}\n\n{wrap(AGENT_END[judged], rest="")}\n\nRules:\n{rules}"


def world(w):
    if not isinstance(w, dict):
        return w
    u = ", ".join(f"{k} in {v}" for k, v in (w.get("units") or {}).items())
    return "; ".join(x for x in (w.get("frame"), u, w.get("quaternion_order") and f"quaternions {w['quaternion_order']}") if x) + "."


def mcp_tools(s):
    """The efe-robot tools of a robot with this /spec: one per agent-facing endpoint (robot_api.md)."""
    return ["spec", "observe", "submit", "finish"] + (["kinematics"] if s.get("kinematics") else []) + \
        (["reset"] if s["budget"]["reset"] else [])


def mcp_manifest(task, s):
    """environment/efe_mcp/manifest.json: the tool list the MCP server answers before it contacts the robot."""
    return json.dumps({"manifest": "efe-mcp-manifest/1", "kind": "rw", "task": os.path.basename(os.path.abspath(task)),
                       "protocol": PROTOCOL, "tools": mcp_tools(s)}, indent=1) + "\n"


def interface_section(body, s):
    """The template's scene text, then the mode line, the Finish line, ### Client, ### Endpoints, ### Actions and
    ### Observations, from the robot's /spec."""
    typ = next(iter(s["action_types"])); a = s["action_types"][typ]; D = a["dim"]; hz = s["control_hz"]; P = 1 / hz
    cam0 = s["default_cameras"][0]; w, h = s["cameras"][cam0]["resolution"]; rec = s["timing"]["recorder"]
    n = s["budget"]["reset"]; kin = s.get("kinematics"); chat = "assistance" in s
    rows = [("`GET /spec`", "—", "this robot's description as JSON"),
            ("`GET /status`", "—", "the episode's counters, no images"),
            ("`POST /observe`", "`cameras`, `last_s`, `video_fps`", "`meta`, `frames`"),
            ("`POST /submit`", f"`type`, `actions` (T × {D}), `dt`, `interpolate`, `cameras`, `video_fps`; a hold "
             "chunk: `type`, `interpolate: \"hold\"`, `seconds`", "`meta`, `frames`"),
            ("`POST /finish`", "`{}`", "ends the episode")]
    if kin:
        links = ", ".join(f"`{k}`" for k in kin["links"])
        rows.append(("`POST /kinematics`", '`{"op": "fk", "q"}` or `{"op": "ik", "targets": {link: pose}, "seed"}`',
                     f"link poses, or `ok`, `q`, `error` (links: {links})"))
    if n:
        rows.append(("`POST /reset`", "`cameras`", "the robot goes home, a person rebuilds the scene; the new start frame"))
    if chat:
        rows.append(("`GET /message`, `POST /message`", "`since` / `text`",
                     "a person watching this trial; their messages also arrive as `operator_messages`"))
    table = "\n".join(f"| {e} | {q} | {r} |" for e, q, r in rows)
    py = [("r = Robot()", "connects to $ROBOT_URL; waits until the service answers"),
          ("spec = r.spec()", "action types and limits, cameras, proprio layout, budgets"),
          (f'obs = r.get_obs(["{cam0}"])', f'the frame of now: obs.last["{cam0}"] -> uint8 ({h}, {w}, 3)'),
          ('obs.meta["proprio"]["now"]', 'the robot\'s state now (columns: spec["proprio_layout"])'),
          ("obs = r.get_obs(last_s=1.0)", "the frames recorded over the last 1 s (reading moves nothing)"),
          (f'res = r.submit("{typ}", A, dt={P:g})', f"A: (T, {D}) joint targets; returns when the motion is done"),
          ('res.meta["clipped"], res.stopped, res.meta["steps_left"], res.frames', ""),
          ("res = r.hold(2.0)", "2 s pass with the robot holding its last target"),
          ("r.finish()", "done: the state now is judged")]
    if kin:
        py.append(("r.fk(q); r.ik({link: pose}, seed=q)", "pose: x, y, z, qw, qx, qy, qz"))
    if n:
        py.append(("r.reset()", "a new episode from the start state"))
    if chat:
        py.append(("r.say(text); r.messages()", "talk with the person watching"))
    wd = max(len(c) for c, m in py if m) + 2
    py = [(c.ljust(wd) + "# " + m) if m else c for c, m in py]
    meta = ("`calls`, `control_steps`, `steps_left`, `time_s`, `time_left_s`, `done`, `reason`, `proprio` (`layout`, "
            "`now`), `cameras` (per camera `intrinsic_cv`, `extrinsic_cv`, `cam2world_gl`)"
            + (", `episode`, `resets_left`" if n else ""))
    bullets = [
        "**HTTP, JSON** in and out at `$ROBOT_URL`; images are base64 JPEG (the client decodes them). A frame has "
        "`frame_step`, `frame_time_s`, `proprio` and per camera `images` and `extrinsic_cv` (world → camera, OpenCV axes).",
        f"**`/observe`** only reads: the frame of now, or with `last_s` > 0 also the frames the recorder kept of the last "
        f"`last_s` seconds (at most {rec['buffer_s']:g} s, {rec['fps']:g} per second). Nothing moves and no step is used.",
        f"**`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of {P:g} s; at most {s['max_chunk_s']:g} s "
        f"per call), streamed at {hz:g} Hz from the target in force, `linear` (default) or `hold` between rows. It "
        "returns when the motion is done. Between calls the robot holds its last target while real time passes. A "
        "hold chunk lets `seconds` pass with the target held.",
        "Values outside the limits are clipped and listed in `meta.clipped`.",
        "A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `meta.stopped` says why.",
        f"**`meta`** in every answer: {meta}.",
        "**Errors**: 400 a malformed request (nothing ran; see `error`), 404 an endpoint this robot does not serve, 409 "
        "the episode is over, 503 the scene is not ready yet (the client waits and retries).",
        f"**Images**: at most {s['max_frames_per_call']} per call (cameras × frames).",
    ]
    blist = "\n".join(wrap(b, "  - ", "    ") if b.startswith(("Values", "A row")) else wrap(b, "- ") for b in bullets)
    lim = a["limits"]; vel = a.get("velocity_limits") or {}
    joints = "\n".join(f"| {i} | `{j}` | {lim[j][0]:.3g} | {lim[j][1]:.3g} | {vel.get(j, float('nan')):.3g} |"
                       for i, j in enumerate(a["layout"]))
    groups = "\n".join(f"| `{g}` | {v[0]}–{v[0] + v[1] - 1} | {v[2] if len(v) > 2 else ''} |"
                       for g, v in s.get("proprio_groups", {}).items())
    cams = []
    for c, ci in s["cameras"].items():
        m = ci["mount"]; cw, ch = ci["resolution"]
        where = ("fixed; its `extrinsic_cv` is in /spec" if m["type"] == "static" else
                 f"on `{m['parent_link']}`; its pose comes with every frame (`extrinsic_cv`)")
        cams.append(f"| `{c}` | {cw} × {ch} RGB | {where} |")
    tools = ", ".join(f"`{t}`" for t in mcp_tools(s))
    mcp = [f"The same service is also an MCP server, `efe-robot` (in your tool list), with one tool per endpoint: {tools}. "
           "A tool takes its endpoint's request fields (any other field in `fields`) and returns the service's reply "
           "`meta` unchanged; images and arrays are written as files under `/app/obs/` (`.png`, `.npy`) and the result "
           "lists them. Long action chunks can be passed as a file (`actions_file`).",
           "`observe` returns at once: the frame of now, or the frames of the last `last_s` seconds; nothing moves. "
           "`submit` answers when its rows have run; a `submit` with `interpolate` \"hold\", `seconds` and no rows lets "
           "time pass with the robot holding still.",
           "A call still running after 45 s returns `pending` with an `operation` id; `observe(operation=id)` collects "
           "its reply.",
           "The client and the tools drive the same robot in the same episode; use either, or both."]
    mcp = "\n".join(wrap(b, "- ") for b in mcp)
    head = (body.strip("\n") + "\n\n") if body.strip() else ""
    return f"""## Robot Interface
{head}{wrap(MODE_LINE_RESETS if n else MODE_LINE, rest="")}

{ROBOT_FINISH}

### Client
`/opt/tools/rw_client.py` (protocol `{PROTOCOL}`):
```python
from rw_client import Robot
{chr(10).join(py)}
```

{MCP_HEADING}
{mcp}

### Endpoints
| Endpoint | Request | Response |
|---|---|---|
{table}

{blist}

### Actions
{wrap(f"`{typ}` ({D}): `{s['robot']}`'s joints in this order; {a.get('units', 'rad')}; controlled at {hz:g} Hz.", rest="")}

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
{joints}

### Observations
**State** (`meta.proprio.now` and each frame's `proprio`, {len(s['proprio_layout'])} values; names in
`spec["proprio_layout"]`):

| Group | Columns | Unit |
|---|---|---|
{groups}

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
{chr(10).join(cams)}

{wrap("**World frame**: " + str(world(s.get('world'))), rest="")}
"""


def limits_section(s, toml):
    env, timeout = toml["environment"], toml["agent"]["timeout_sec"]
    n, steps = s["budget"]["reset"], s["budget"]["steps"]
    lines = {
        "Time": (f"{timeout:g} s of wall-clock time from the start of your session. Everything counts, including "
                 "waiting for the service. At the end you are stopped without warning and the episode is graded as it "
                 "stands. The `time_left_s` in the service's replies starts only at your first request, so it can show "
                 "a little more time than you have. A call into a long-running process can block for its whole wait "
                 "time. Use short waits or one-shot scripts."),
        "Tokens": "no separate limit.",
        "Network": ("your model's API, the package registries (PyPI, Debian archives) and the robot service only. You "
                    "may install packages and read anything in your container."),
        "Resources": (f"{env['cpus']} CPUs, {round(env['memory_mb'] / 1024)} GiB memory, "
                      f"{round(env.get('storage_mb', 0) / 1024)} GiB disk, no GPU; the robot runs on its own computer "
                      "and does not count. Going over a cap can get a process killed (the CPU cap only slows you down)."),
        "Resets": ("none. You get one episode." if not n else
                   f"up to {n} (`POST /reset`, client `r.reset()`). Only the last episode is judged."),
        "Steps": (f"at most {steps} control steps in all{', resets included' if n else ''} (one step = "
                  f"{1 / s['control_hz']:.3g} s of motion or holding), then the "
                  + ("whole trial ends, with no reset after it." if n else "episode ends.")),
        "Finish": LIMITS_FINISH[1 if n else 0],
    }
    return "## Limits\n" + "\n".join(wrap(f"{k}: {lines[k]}", "- ") for k in LIMITS) + "\n"


def instruction(task, site, spec):
    toml = tomllib.load(open(os.path.join(task, "task.toml"), "rb"))
    judged = (toml.get("metadata") or {}).get("end_judgement")
    if judged not in AGENT_END:
        sys.exit(f"{task}/task.toml: [metadata] end_judgement must be one of {list(AGENT_END)} (docs/protocol/tasks.md)")
    if float(toml["agent"]["timeout_sec"]) != float(spec["budget"]["wall_clock_s"]):
        sys.exit(f"{task}: [agent] timeout_sec {toml['agent']['timeout_sec']} differs from the service's time limit "
                 f"{spec['budget']['wall_clock_s']} (service.json time_limit_s)")
    where = os.path.join(task, "template", "task.md")
    title, sec = sections(render(open(where, encoding="utf-8").read(), site), where)
    check_order(sec, TEMPLATE_SECTIONS, where)
    out = [f"{title}\n\n## Task\n{sec['Task']}\n", goal_section(sec["Goal"], spec, judged),
           interface_section(sec["Robot Interface"], spec)]
    if sec.get("Others", "").strip():
        out.append(f"## Others\n{sec['Others']}\n")
    return "\n".join(out + [limits_section(spec, toml)])


def sop(task, site, site_path, twin=None):
    head = (f"<!-- Generated by scripts/make_task.py from template/SOP.md and {os.path.relpath(site_path, task)}. "
            "Edit those, not this file. -->\n")
    text = render(open(os.path.join(task, "template", "SOP.md")).read(), site)
    if twin:                                     # the with-sim section, before ## Others or at the end
        top, sep, others = text.partition("\n## Others\n")
        text = top.rstrip("\n") + "\n\n" + sop_with_sim(twin) + (f"{sep}{others}" if sep else "")
    return head + text


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def with_task_settings(spec, task):
    """A reference /spec with this task's service.json applied, as the robot service would (robot_service/service.py
    build_spec): the limits, the reset budget, the cameras, the recorder and chat."""
    s = json.loads(json.dumps(spec))
    if s.get("protocol") != PROTOCOL:
        sys.exit(f"the reference /spec has protocol {s.get('protocol')!r}, not {PROTOCOL}")
    n = int(task.get("resets", 0))
    s["budget"].update(reset=n, steps=int(task["step_limit"]), wall_clock_s=float(task["time_limit_s"]))
    s["max_control_steps"] = int(task["step_limit"])
    s["max_chunk_s"] = float(task.get("max_chunk_s", 10)); s["max_frames_per_call"] = int(task.get("max_frames_per_call", 600))
    if task.get("cameras"):
        s["cameras"] = {c: v for c, v in s["cameras"].items() if c in task["cameras"]}
        s["default_cameras"] = [c for c in task["cameras"] if c in s["cameras"]][:1]
    s["timing"]["recorder"].update(cameras=list(s["cameras"]), fps=float(task.get("record_fps", 5)),
                                   buffer_s=float(task.get("buffer_s", 3)))
    s.pop("reset", None); s.pop("assistance", None)
    if n:
        s["reset"] = "POST /reset: a new episode from the start state (robot_service/service.py)"
    if task.get("assistance", "none") != "none":
        s["assistance"] = {"mode": task["assistance"], "endpoint": "/message"}
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task"); ap.add_argument("--site", help=argparse.SUPPRESS)   # default: the task's sites/reference.md
    ap.add_argument("--spec"); ap.add_argument("--spec-url")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--out"); g.add_argument("--in-place", action="store_true"); g.add_argument("--check", action="store_true")
    ap.add_argument("--test-agent", action="store_true",
                    help="with --out: add agent_side/test_agent.py as solution/, for a dry run with `harbor run -a oracle`")
    ap.add_argument("--practice-url", help="with --out: a trial with simulator access; the practice service's address")
    a = ap.parse_args()
    a.site = a.site or os.path.join(a.task, "sites", "reference.md")
    sch = json.load(open(os.path.join(a.task, "site_schema.json")))
    site_raw = open(a.site, "rb").read(); site, errs = read_site(a.site, sch)
    errs += check_site(a.task, site, sch)
    if errs:
        sys.exit(f"{a.site} rejected:\n  " + "\n  ".join(errs))
    if not (a.spec or a.spec_url):
        sys.exit("--spec or --spec-url is needed")
    try:
        spec_raw = urllib.request.urlopen(a.spec_url, timeout=10).read() if a.spec_url else open(a.spec, "rb").read()
    except OSError as e:
        sys.exit(f"cannot read the robot's /spec from {a.spec_url or a.spec}: {e}\n"
                 "is the robot service running, and is the address reachable from this machine?")
    spec = json.loads(spec_raw)
    twin = realtime_sim_twin(tomllib.load(open(os.path.join(a.task, "task.toml"), "rb")).get("metadata"))
    if a.practice_url and not (a.out and twin):
        sys.exit("--practice-url goes with --out, for a task with a realtime_sim twin ([metadata.sim_twins])")
    if a.spec:                                   # an example /spec file: apply this task's service.json, as the service would
        spec = with_task_settings(spec, json.load(open(os.path.join(a.task, "service.json"))))
    files = {"instruction.md": instruction(a.task, site, spec), "SOP.md": sop(a.task, site, a.site, twin),
             MCP_MANIFEST: mcp_manifest(a.task, spec)}
    if twin:
        files[WITH_SIM] = with_sim(files["instruction.md"], twin)
    if a.check:
        stale = [f for f, t in files.items() if not os.path.isfile(os.path.join(a.task, f))
                 or open(os.path.join(a.task, f)).read() != t]
        sys.exit(f"stale, rerun with --in-place: {', '.join(stale)}" if stale else 0)
    if a.in_place:
        for f, t in files.items():
            os.makedirs(os.path.dirname(os.path.join(a.task, f)), exist_ok=True)
            open(os.path.join(a.task, f), "w").write(t)
        return print(f"wrote {', '.join(files)} in {a.task}")
    # a deployment: the task folder for one robot, ready for `harbor run -p`
    if os.path.exists(a.out):
        sys.exit(f"{a.out} exists: choose a new --out, or remove it")
    top = os.path.abspath(a.task)                # the task's own README.md stays out; files/README.md (sources, licences) goes in
    shutil.copytree(a.task, a.out, ignore=lambda d, names: [n for n in names if n in ("template", "sites", "site_schema.json", "judges",
                    "__pycache__", WITH_SIM) or (n == "README.md" and os.path.abspath(d) == top)])
    if a.practice_url:                           # with simulator access: the with-sim prompt is the instruction
        files["instruction.md"] = files[WITH_SIM]
        comp = os.path.join(a.out, "environment", "docker-compose.yaml"); y = open(comp).read()
        line = next(ln for ln in y.split("\n") if ln.strip().startswith("ROBOT_URL:"))
        open(comp, "w").write(y.replace(line, f"{line}\n{line.split('ROBOT_URL:')[0]}PRACTICE_URL: {json.dumps(a.practice_url)}", 1))
    files.pop(WITH_SIM, None)
    for f, t in files.items():
        os.makedirs(os.path.dirname(os.path.join(a.out, f)), exist_ok=True)
        open(os.path.join(a.out, f), "w").write(t)
    os.makedirs(os.path.join(a.out, "deployment"))
    open(os.path.join(a.out, "deployment", "site.md"), "wb").write(site_raw)
    open(os.path.join(a.out, "deployment", "spec.json"), "wb").write(spec_raw)
    toml = open(os.path.join(a.out, "task.toml")).read()
    host = urllib.parse.urlsplit(a.spec_url).hostname if a.spec_url else None
    phost = urllib.parse.urlsplit(a.practice_url).hostname if a.practice_url else None
    if phost:
        toml = toml.replace('"<robot-pc-lan-address>"', f'"<robot-pc-lan-address>", {json.dumps(phost)}', 1)
    if host:
        toml = toml.replace("<robot-pc-lan-address>", host)
    toml = toml.replace("[metadata]\n", f'[metadata]\nsite = {json.dumps(site["site"]["name"])}\nsite_sha256 = "{sha(site_raw)}"\n'
                                       f'spec_sha256 = "{sha(spec_raw)}"\n', 1)
    open(os.path.join(a.out, "task.toml"), "w").write(toml)
    if a.test_agent:                                         # Harbor's oracle agent runs solution/solve.sh
        sol = os.path.join(a.out, "solution"); os.makedirs(sol)
        shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "agent_side", "test_agent.py"), sol)
        open(os.path.join(sol, "solve.sh"), "w").write("#!/bin/bash\npython3 /solution/test_agent.py\n")
        os.chmod(os.path.join(sol, "solve.sh"), 0o755)
    print(f"{a.out}: site {site['site']['name']}, robot {spec['robot']}"
          + (f"; with simulator access: {twin} at {a.practice_url}" if a.practice_url else "")
          + ("" if host else "; put the robot PC's address in task.toml [agent] allowed_hosts"))


if __name__ == "__main__":
    main()
