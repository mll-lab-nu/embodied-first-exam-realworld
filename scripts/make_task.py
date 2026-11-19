#!/usr/bin/env python3
"""Make a runnable real-robot task from three layers (docs/protocol/task_template.md):

  task   tasks/<b>/<task>/template/{task.md,SOP.md}   the same for every lab: goal, success, procedure
  site   tasks/<b>/<task>/sites/<lab>.md               one lab's scene: a table of the slots of site_schema.json
  robot  the robot service's /spec                     joints, cameras, API (automatic)

A lab never runs this: the evaluator does (docs/maintainers.md).

  make_task.py TASK --new-site sites/<lab>.md [--changes F]   a lab's site table: the reference values, plus the lab's
                                                              reported differences F (one `slot: value` per line);
                                                              checked, and written with the lab's SOP, sites/<lab>.SOP.md
  make_task.py TASK --site S --changes F                      the same for an existing site table
  make_task.py TASK --site S [--sop]                          check the site file only [and rewrite its SOP]
  make_task.py TASK --site S --spec SPEC|--spec-url URL --out DIR
                                                              a Harbor task for that lab: instruction.md, SOP.md, the
                                                              robot PC in the allowlist, the site and /spec recorded
  make_task.py ... --out DIR --test-agent                     the same, plus the scripted test agent as solution/, for
                                                              a dry run without a model: harbor run -p DIR -a oracle
  make_task.py TASK --site sites/reference.md --spec testbed/spec.json --in-place | --check
                                                              the task folder's own SOP.md and instruction.md

Templates: {{ expr }} where expr reads the site file, e.g. {{ blocks.spacing_mm / 10 }}. Standard library only.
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


def show(v):
    if isinstance(v, list):
        return ", ".join(show(x) for x in v)
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v).replace("-", "−") if isinstance(v, (int, float)) else str(v)


def read_site(path, sch):
    """The table of sites/<lab>.md -> nested dict, values typed by the schema. Rows: | `key` | value | ... |"""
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
    """A table or form value, typed by its slot's schema; ValueError if a number is not one."""
    num = lambda x: (lambda f: int(f) if f == int(f) else f)(float(x.strip().replace("−", "-")))
    return ([num(x) for x in raw.split(",")] if t.get("type") == "array" else
            num(raw) if t.get("type") in ("number", "integer") else raw)


def put(site, key, v):
    """Set a dotted slot; None empties it (an optional slot left out)."""
    d = site
    for k in key.split(".")[:-1]:
        d = d.setdefault(k, {})
    if v is None:
        d.pop(key.split(".")[-1], None)
    else:
        d[key.split(".")[-1]] = v


def read_changes(path, sch, task):
    """A lab's reported differences from the reference site: one `slot: value` per line; # starts a comment line.
    An optional `task: <name>` line must name this task."""
    types, out, errs = dict(leaves(sch)), {}, []
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        key, sep, raw = line.partition(":")
        key, raw = key.strip().strip("`"), raw.strip()
        if key == "task" and sep:
            if raw != os.path.basename(os.path.normpath(task)):
                errs.append(f"line {n}: the form is for task {raw!r}, not {os.path.basename(os.path.normpath(task))!r}")
        elif not sep or key not in types:
            errs.append(f"line {n}: {key!r} is not a slot of this task (the slots: sites/reference.md)")
        else:
            try:
                out[key] = typed(raw, types[key]) if raw else None
            except ValueError:
                errs.append(f"line {n}: {key}: '{raw}' is not a number")
    return out, errs


def site_form(sch, site, name):
    """sites/<lab>.md: one row per slot; the lab edits the value column only."""
    rows = []
    for key, t in leaves(sch):
        v = ns(site)
        for k in key.split("."):
            v = (v or {}).get(k)
        unit = t.get("x-unit", "")
        sp = "" if unit in ("", "°") else " "
        rng = (f"{show(t['minimum'])} ~ {show(t['maximum'])}{sp}{unit}" if "minimum" in t else
               f"{t['minItems']} numbers, {unit}" if t.get("type") == "array" else
               f"text, ≤ {t['maxLength']} characters" if "maxLength" in t else "")
        need = "" if key.split(".")[-1] in leaf_required(sch, key) else " (may be empty)"
        rows.append(f"| `{key}` | {'' if v is None else show(v)} | {'★ ' if t.get('x-prompt') else ''}{t.get('description', '')}{need} | {rng} |")
    checks = "\n".join(f"- {c['message']}" for c in sch.get("x-checks", []))
    return f"""# Site: {name}

Edit only the "value" column. Slots marked ★ go into the AI's prompt. Units are in the "allowed" column; the
coordinate frame is in section 1 of the task SOP.
Check: `python3 scripts/make_task.py <task folder> --site <this file>`

| slot | value | description | allowed |
|---|---|---|---|
{chr(10).join(rows)}

Also required:
{checks}
"""


def leaf_required(sch, key):
    for k in key.split(".")[:-1]:
        sch = sch["properties"][k]
    return sch.get("required", [])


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


# ---------------------------------------------------------------- robot layer: sections built from /spec
def world(w):
    if not isinstance(w, dict):
        return w
    u = ", ".join(f"{k} in {v}" for k, v in (w.get("units") or {}).items())
    return "; ".join(x for x in (w.get("frame"), u, w.get("quaternion_order") and f"quaternions {w['quaternion_order']}") if x) + "."


def rules_section(s):
    L = s["limits"]; dt = 1 / s["control_hz"]; n = s["resets"]
    reset = ("none; a dropped or knocked-over object stays where it is." if not n else
             f"You may call `/reset` {n} time(s): a person rebuilds the scene while your clock keeps running.")
    return f"""## Rules
- **Episode end**: you call `/finish`, {L['steps']} steps are used, the time limit is reached, or your motion triggers a
  protective stop. The scene at that moment is judged.
- **Steps**: one step is one control period ({dt:g} s) of motion or watching. A single look (`seconds = 0`) is free.
- **Real time**: the robot holds its last target between your calls; the clock keeps running while you think.
- **What you get**: the cameras and the robot's own state. No object poses, no success signal.
- **Reset**: {reset}
- **Safety**: targets are clipped to the joint limits; a row faster than a joint's speed limit or outside the safe area is
  refused. A collision that triggers the protective stop ends the episode as a failure.
- **Output**: save your final program as `/app/output/gen.py`. Nothing else is handed in.
"""


def api_section(s):
    a = s["action"]; L = s["limits"]; hz = s["control_hz"]; D = len(a["names"]); cam0 = next(iter(s["cameras"]))
    eps = s["endpoints"]
    rows = [
        ("`GET /spec`", "—", "this robot's description (`## This robot`) as JSON"),
        ("`POST /observe`", '`cameras`, `seconds`, `fps`', "`frames` [{`t`, `step`, `state`, `images`, `camera_poses`}], `state`"),
        ("`POST /submit`", f'`actions` (T × {D}), `dt`, `cameras`, `fps`', "`executed_rows`, `clipped`, `stopped`, `frames`, `state`"),
        ("`POST /finish`", "`{}`", "ends the episode"),
    ]
    if "/kinematics" in eps:
        links = ", ".join(f"`{k}`" for k in s.get("kinematics_links", []))
        rows.append(("`POST /kinematics`", '`{"fk": q}` or `{"ik": {"link", "pose", "seed"}}`', f"link poses, or `ok`, `q` (links: {links})"))
    if "/reset" in eps:
        rows.append(("`POST /reset`", "`{}`", "robot goes home, a person rebuilds the scene, new start frames"))
    if "/message" in eps:
        rows.append(("`GET/POST /message`", "`since` / `text`", "a human operator watching this trial; their messages also arrive as `operator_messages`"))
    table = "\n".join(f"| {e} | {q} | {r} |" for e, q, r in rows)
    py = [("r = Robot()", "connects to $ROBOT_URL"), ("spec = r.spec()", ""),
          (f'obs = r.observe(["{cam0}"], seconds=0)', f'obs["frames"][-1]["images"]["{cam0}"]: (H, W, 3) uint8'),
          (f"res = r.submit(A, dt={1 / hz:g})", f"A: (T, {D}) joint targets"),
          ("r.finish()", "done: the scene now is judged")]
    if "/kinematics" in eps:
        py.append(("r.fk(q); r.ik(link, pose, seed)", "pose: x, y, z, qw, qx, qy, qz"))
    if "/message" in eps:
        py.append(("r.say(text); r.messages()", "talk with the operator"))
    w = max(len(c) for c, _ in py) + 2
    py = [(c.ljust(w) + "# " + m) if m else c for c, m in py]
    return f"""## Robot API
The robot service is at `$ROBOT_URL`: HTTP, JSON in and out, images as base64 JPEG.

| Endpoint | Request | Response |
|---|---|---|
{table}

- **`/observe`**: `seconds = 0` returns one frame now; `seconds > 0` holds the robot and records ({hz:g} steps per second).
- **`/submit`**: rows are absolute joint targets, `dt` apart (a multiple of {1 / hz:g} s; at most {L['max_chunk_s']:g} s per call).
  The service interpolates from the current target at {hz:g} Hz and returns when the motion is done.
  - Values outside the limits are clipped and listed in `clipped`.
  - A row that breaks a speed limit or leaves the safe area is not run, nor any row after it; `stopped` says why.
- **Every successful response** except `/spec` has `episode`: `steps_used`, `steps_left`, `time_left_s`, `done`, `reason`.
- **Errors**: 400 malformed request (nothing ran; see `error`), 409 episode over, 503 scene not ready yet (retry).
- **Images**: at most {L['max_images_per_call']} per call (cameras × frames).

Python client `/opt/tools/rw_client.py`:

```python
from rw_client import Robot
{chr(10).join(py)}
```
"""


def robot_section(s):
    a = s["action"]; hz = s["control_hz"]
    joints = "\n".join(f"| {i} | `{n}` | {lo:.3g} | {hi:.3g} | {v:.3g} |" for i, (n, lo, hi, v)
                        in enumerate(zip(a["names"], a["lo"], a["hi"], a["vmax"])))
    groups = "\n".join(f"| `{g}` | {v[0]}–{v[0] + v[1] - 1} | {v[2] if len(v) > 2 else ''} |"
                        for g, v in s["state"].get("groups", {}).items())
    cams = []
    for c, ci in s["cameras"].items():
        m = ci["mount"]
        where = "fixed; pose `world_to_camera` in /spec" if m["type"] == "static" else f"on `{m['link']}`; pose per frame in `camera_poses`"
        cams.append(f"| `{c}` | {ci['width']} × {ci['height']} RGB | {where} |")
    return f"""## This robot
`{s['robot']}`, controlled at {hz:g} Hz.

**Joints** (the action vector, in this order; {a['units']}):

| # | Name | Min | Max | Max speed /s |
|---|---|---|---|---|
{joints}

**State** (`state`, {len(s['state']['names'])} values; names in `spec["state"]["names"]`):

| Group | Columns | Unit |
|---|---|---|
{groups}

**Cameras** (intrinsics in /spec):

| Name | Image | Mount |
|---|---|---|
{chr(10).join(cams)}

**World frame**: {world(s.get('world'))}
"""


def footer(cpus, mem, time_s):
    return f"""## External material
You may install packages (pip, apt). Solve the task yourself: do not search for or download a ready-made solution. This
is an honour rule; trials are reviewed. The network reaches your model's API, the package registries and the robot only.

## Resources
Your container: {cpus} CPUs, {mem} GiB of memory, no GPU.

## Time limit
You have {time_s:g} seconds, counted from the start of your session. When it is up you are stopped without warning and
the scene is judged as it stands. `episode.time_left_s` counts from your first request to the robot, so it can show a
little more time than you really have.
"""


def instruction(task, site, spec):
    env = tomllib.load(open(os.path.join(task, "task.toml"), "rb"))["environment"]
    text = render(open(os.path.join(task, "template", "task.md")).read(), site).rstrip() + "\n\n"
    return text + "\n".join([rules_section(spec), api_section(spec), robot_section(spec),
                              footer(env["cpus"], round(env["memory_mb"] / 1024), spec["limits"]["time_s"])])


def sop(task, site, site_path, where=None):
    """The operator SOP for a site; where: the folder it is written to, when not the task folder (links are rebased)."""
    head = (f"<!-- Generated by scripts/make_task.py from template/SOP.md and {os.path.relpath(site_path, task)}. "
            "Edit those, not this file. -->\n")
    text = head + render(open(os.path.join(task, "template", "SOP.md")).read(), site)
    rel = os.path.relpath(task, where) if where else "."
    return text if rel == "." else text.replace("](files/", f"]({rel}/files/")


def write_lab_site(task, sch, path, site):
    """A lab's site table and, next to it, its SOP (sites/<lab>.SOP.md), after checking the table."""
    errs = check_site(task, site, sch)
    if errs:
        sys.exit("site rejected:\n  " + "\n  ".join(errs))
    open(path, "w", encoding="utf-8").write(site_form(sch, site, site["site"]["name"]))
    print(f"wrote {path} (site {site['site']['name']})")
    lab_sop(task, sch, path)


def lab_sop(task, sch, path):
    site, errs = read_site(path, sch)
    errs += check_site(task, site, sch)
    if errs:
        sys.exit(f"{path} rejected:\n  " + "\n  ".join(errs))
    out = os.path.splitext(path)[0] + ".SOP.md"
    open(out, "w", encoding="utf-8").write(sop(task, site, path, where=os.path.dirname(os.path.abspath(out))))
    print(f"wrote {out}: the operator SOP of site {site['site']['name']}")


def sha(b):
    return hashlib.sha256(b).hexdigest()[:16]


def with_task_settings(spec, task):
    """The limits, resets, endpoints and cameras the robot service derives from service.json (robot_service/service.py)."""
    s = json.loads(json.dumps(spec))
    lim = s.setdefault("limits", {})
    lim["time_s"] = float(task["time_limit_s"]); lim["steps"] = int(task["step_limit"])
    lim["max_chunk_s"] = float(task.get("max_chunk_s", 10)); lim["max_images_per_call"] = int(task.get("max_images_per_call", 600))
    s["resets"] = int(task.get("resets", 0))
    if task.get("cameras"):
        s["cameras"] = {c: v for c, v in s.get("cameras", {}).items() if c in task["cameras"]}
        s["default_cameras"] = [c for c in task["cameras"] if c in s["cameras"]][:1]
    eps = [e for e in s.get("endpoints", ["/spec", "/observe", "/submit", "/finish"]) if e not in ("/reset", "/message")]
    eps[4:4] = (["/reset"] if s["resets"] else []) + (["/message"] if task.get("assistance", "none") != "none" else [])
    s["endpoints"] = eps
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("task"); ap.add_argument("--site"); ap.add_argument("--new-site")
    ap.add_argument("--spec"); ap.add_argument("--spec-url")
    g = ap.add_mutually_exclusive_group(); g.add_argument("--out"); g.add_argument("--in-place", action="store_true")
    g.add_argument("--check", action="store_true")
    ap.add_argument("--test-agent", action="store_true",
                    help="with --out: add agent_side/test_agent.py as solution/, for a dry run with `harbor run -a oracle`")
    ap.add_argument("--changes", help="a lab's reported differences from the reference site: one `slot: value` per line")
    ap.add_argument("--sop", action="store_true", help="with --site: also write the site's SOP next to it (<site>.SOP.md)")
    a = ap.parse_args()
    sch = json.load(open(os.path.join(a.task, "site_schema.json")))
    changes = {}
    if a.changes:
        changes, errs = read_changes(a.changes, sch, a.task)
        if errs:
            sys.exit(f"{a.changes} rejected:\n  " + "\n  ".join(errs))
    if a.new_site:
        if os.path.exists(a.new_site):
            sys.exit(f"{a.new_site} exists: choose another file name, or update it with --site {a.new_site} --changes ...")
        ref, _ = read_site(os.path.join(a.task, "sites", "reference.md"), sch)
        ref["site"]["name"] = os.path.splitext(os.path.basename(a.new_site))[0]
        for k, v in changes.items():
            put(ref, k, v)
        return write_lab_site(a.task, sch, a.new_site, ref)
    if not a.site:
        sys.exit("--site or --new-site is needed")
    site_raw = open(a.site, "rb").read(); site, errs = read_site(a.site, sch)
    if a.changes:
        for k, v in changes.items():
            put(site, k, v)
        return write_lab_site(a.task, sch, a.site, site)
    errs += check_site(a.task, site, sch)
    if errs:
        sys.exit("site file rejected:\n  " + "\n  ".join(errs))
    if a.sop:
        return lab_sop(a.task, sch, a.site)
    if not (a.out or a.in_place or a.check):
        return print(f"{a.site}: ok")
    if not (a.spec or a.spec_url):
        sys.exit("--spec or --spec-url is needed")
    try:
        spec_raw = urllib.request.urlopen(a.spec_url, timeout=10).read() if a.spec_url else open(a.spec, "rb").read()
    except OSError as e:
        sys.exit(f"cannot read the robot's /spec from {a.spec_url or a.spec}: {e}\n"
                 "is the robot service running, and is the address reachable from this machine?")
    spec = json.loads(spec_raw)
    if a.spec:                                   # an example /spec file: apply this task's service.json, as the service would
        spec = with_task_settings(spec, json.load(open(os.path.join(a.task, "service.json"))))
    files = {"instruction.md": instruction(a.task, site, spec), "SOP.md": sop(a.task, site, a.site)}
    if a.check:
        stale = [f for f, t in files.items() if open(os.path.join(a.task, f)).read() != t]
        sys.exit(f"stale, rerun with --in-place: {', '.join(stale)}" if stale else 0)
    if a.in_place:
        for f, t in files.items():
            open(os.path.join(a.task, f), "w").write(t)
        return print(f"wrote {', '.join(files)} in {a.task}")
    # a deployment: the task folder for one lab, ready for `harbor run -p`
    if os.path.exists(a.out):
        sys.exit(f"{a.out} exists: choose a new --out, or remove it")
    top = os.path.abspath(a.task)                # the task's own README.md stays out; files/README.md (sources, licences) goes in
    shutil.copytree(a.task, a.out, ignore=lambda d, names: [n for n in names if n in ("template", "sites", "site_schema.json", "judges",
                    "__pycache__") or (n == "README.md" and os.path.abspath(d) == top)])
    for f, t in files.items():
        open(os.path.join(a.out, f), "w").write(t)
    os.makedirs(os.path.join(a.out, "deployment"))
    open(os.path.join(a.out, "deployment", "site.md"), "wb").write(site_raw)
    open(os.path.join(a.out, "deployment", "spec.json"), "wb").write(spec_raw)
    toml = open(os.path.join(a.out, "task.toml")).read()
    host = urllib.parse.urlsplit(a.spec_url).hostname if a.spec_url else None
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
          + ("" if host else "; put the robot PC's address in task.toml [agent] allowed_hosts"))


if __name__ == "__main__":
    main()
