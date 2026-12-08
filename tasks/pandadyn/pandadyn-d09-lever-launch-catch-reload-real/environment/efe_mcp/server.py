#!/usr/bin/env python3
"""The robot's MCP tools: the MCP server `efe-robot` of eai-standard/3.0 ("MCP tools"), for the real-robot service.
MCP over stdio (newline-delimited JSON-RPC 2.0). Installed in the AI container at /opt/tools/efe_mcp/server.py; Harbor
starts it for the agent's harness ([[environment.mcp_servers]] in task.toml).

    python3 /opt/tools/efe_mcp/server.py [--manifest PATH] [--max-block-s 45]

One tool per agent-facing endpoint (docs/protocol/robot_api.md): spec, observe, submit, finish, and where the task's
/spec has them reset and kinematics (the manifest, written by scripts/make_task.py from the /spec, lists them; the
tool list is answered without contacting the robot). A tool sends its endpoint's request through rw_client.py, the
same client the AI may use directly, and returns the reply's `meta` unchanged; images and arrays are written as files
under /app/obs (`.png`, `.npy`) and the result lists them. Both reach the one episode, call by call.

A call answers within --max-block-s of its arrival (Codex's MCP calls time out at 60 s), any wait for an earlier call
included: a call still running then returns {"pending": true, "operation": id}, and observe(operation=id) waits for
it. A call that arrives while an earlier one is still running at that deadline is not sent ({"sent": false}).

The robot's address: $ROBOT_URL, else the container's own (/proc/1/environ: a harness may start MCP servers with a
reduced environment). Standard library + numpy + requests + pillow, as rw_client.py. Call log: one line per tool
call in $EFE_MCP_LOG (default /logs/agent/efe-mcp.jsonl, when that directory exists)."""
import argparse, base64, io, json, os, pathlib, re, sys, threading, time, traceback, uuid
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))                     # rw_client.py: /opt/tools (in the repository: agent_side/)
sys.dont_write_bytecode = True

SERVER_NAME, SERVER_VERSION = "efe-robot", "1.0.0"
PROTOCOLS = ("2025-06-18", "2025-03-26", "2024-11-05")
WORK = pathlib.Path(os.environ.get("EFE_MCP_WORKSPACE", "/app")) / "obs"
MAX_FILES, THUMB_PX, SPEC_INLINE = 300, 256, 24000
OBJ = lambda props, req=(): {"type": "object", "properties": props, "additionalProperties": False,
                             **({"required": list(req)} if req else {})}
CAMS = {"type": "array", "items": {"type": "string"}, "description": "camera names (default: the spec's default_cameras)"}
INLINE = {"type": "array", "items": {"type": "string"},
          "description": "cameras whose newest image also comes back in the result, small"}
FIELDS = {"type": "object", "description": "any other request field of this service, sent as given"}
TOOLS = {
    "spec": ("GET /spec: the robot's facts (action types with layouts, limits and speed limits, cameras, proprioception "
             "layout, budgets, timing). Saved whole as a JSON file (`spec_file`), also inline when small.", OBJ({})),
    "observe": ("POST /observe: what the cameras and the robot's sensors show, at once: the frame of now (`last_s` 0) "
                "or also the frames the recorder kept of the last `last_s` seconds. It only reads: nothing moves and "
                "no step is used. With `operation`: wait for a pending call and return its result (nothing is sent).",
                OBJ({"cameras": CAMS, "last_s": {"type": "number", "minimum": 0}, "video_fps": {"type": "number", "minimum": 1},
                     "fields": FIELDS, "inline_cameras": INLINE,
                     "operation": {"type": "string", "description": "id of a pending call to wait for"}})),
    "submit": ("POST /submit: rows of absolute joint targets (`spec` action_types), `dt` seconds apart; answers when "
               "the motion is done, with frames of it at `video_fps`. A hold chunk (interpolate \"hold\", `seconds`, "
               "no rows) lets that much time pass with the robot holding its last target. Rows inline (`actions`) "
               "or as a file under /app (`actions_file`: .npy, .csv or .json).",
               OBJ({"type": {"type": "string", "description": "the action type"},
                    "actions": {"type": "array", "items": {"type": "array", "items": {"type": "number"}}},
                    "actions_file": {"type": "string"}, "dt": {"type": "number", "exclusiveMinimum": 0},
                    "interpolate": {"type": "string", "enum": ["linear", "hold"]},
                    "seconds": {"type": "number", "exclusiveMinimum": 0}, "cameras": CAMS,
                    "video_fps": {"type": "number", "minimum": 1}, "note": {"type": "string", "maxLength": 2000},
                    "fields": FIELDS, "inline_cameras": INLINE}, ("type",))),
    "finish": ("POST /finish: end the episode now; the scene as it is at that moment is judged. After it every action "
               "is refused.", OBJ({})),
    "reset": ("POST /reset: the robot goes to its start pose, a person rebuilds the scene, and the new episode's first "
              "frame comes back; it uses one reset of the budget and your clock keeps running.",
              OBJ({"cameras": CAMS, "inline_cameras": INLINE})),
    "kinematics": ("POST /kinematics with this JSON body: forward or inverse kinematics on the robot's model (`spec` "
                   "kinematics), e.g. {\"op\": \"fk\", \"q\": [...]} or {\"op\": \"ik\", \"targets\": {link: pose}, "
                   "\"seed\": [...]}. Never moves the robot.", OBJ({"body": {"type": "object"}}, ("body",))),
}
ALWAYS = ("spec", "observe", "submit", "finish")


class ToolError(Exception):
    pass


def robot_url():
    url = os.environ.get("ROBOT_URL")
    if not url:
        try:
            env = pathlib.Path("/proc/1/environ").read_bytes().split(b"\0")
            url = next((e[10:].decode() for e in env if e.startswith(b"ROBOT_URL=")), None)
        except OSError:
            pass
    if not url:
        raise ToolError("no robot service address: ROBOT_URL is not set in this container")
    return url


def check_args(schema, args, path="arguments"):
    """The subset of JSON Schema the tools use: a malformed call is refused before anything is sent."""
    t = schema.get("type")
    kinds = {"object": dict, "array": list, "string": str, "boolean": bool, "number": (int, float), "integer": int}
    if t and (not isinstance(args, kinds[t]) or (t in ("number", "integer") and isinstance(args, bool))):
        raise ToolError(f"{path}: a {t} expected")
    if "enum" in schema and args not in schema["enum"]:
        raise ToolError(f"{path}: one of {schema['enum']}")
    if "minimum" in schema and args < schema["minimum"] or "exclusiveMinimum" in schema and args <= schema["exclusiveMinimum"]:
        raise ToolError(f"{path}: too small")
    if t == "string" and len(args) > schema.get("maxLength", 10 ** 9):
        raise ToolError(f"{path}: at most {schema['maxLength']} characters")
    if t == "array":
        for i, x in enumerate(args):
            check_args(schema.get("items", {}), x, f"{path}[{i}]")
    if t == "object":
        props = schema.get("properties", {})
        miss = [k for k in schema.get("required", []) if k not in args]
        extra = [k for k in args if k not in props] if schema.get("additionalProperties") is False else []
        if miss or extra:
            raise ToolError(f"{path}: " + "; ".join(([f"missing {miss}"] if miss else [])
                                                     + ([f"unknown {extra}; allowed: {sorted(props)}"] if extra else [])))
        for k, v in args.items():
            if k in props:
                check_args(props[k], v, f"{path}.{k}")


class Files:
    """One call's files under /app/obs: <n>_<name>.<ext>; the folder keeps the newest MAX_FILES files."""
    lock, last = threading.Lock(), [0]

    def __init__(self):
        WORK.mkdir(parents=True, exist_ok=True)
        with Files.lock:
            seen = [int(m.group(1)) for f in os.listdir(WORK) if (m := re.match(r"(\d+)_", f))]
            Files.last[0] = max([Files.last[0], *seen]) + 1
            self.n = Files.last[0]

    def path(self, name, ext):
        return WORK / f"{self.n:05d}_{re.sub(r'[^A-Za-z0-9_.-]+', '_', name)[:80]}.{ext}"

    def png(self, name, img):
        from PIL import Image
        p = self.path(name, "png"); Image.fromarray(np.ascontiguousarray(img)).save(p); return str(p)

    def npy(self, name, a):
        p = self.path(name, "npy"); np.save(p, np.asarray(a), allow_pickle=False); return str(p)

    @staticmethod
    def prune():
        files = sorted(f for f in os.listdir(WORK) if re.match(r"\d+_", f))
        for f in files[:max(0, len(files) - MAX_FILES)]:
            try:
                os.unlink(WORK / f)
            except OSError:
                pass


def thumbnail(img):
    from PIL import Image
    im = Image.fromarray(np.ascontiguousarray(img)); im.thumbnail((THUMB_PX, THUMB_PX)); b = io.BytesIO()
    im.save(b, format="JPEG", quality=75)
    return {"type": "image", "data": base64.b64encode(b.getvalue()).decode(), "mimeType": "image/jpeg"}


class Tools:
    """The tools, each through rw_client.Robot: (result, extra MCP content)."""

    def __init__(self):
        self.r = None

    def robot(self):
        if self.r is None:
            from rw_client import Robot
            self.r = Robot(robot_url())
        return self.r

    @staticmethod
    def reply(res, inline):
        """An answer with frames -> {"meta", "parts"}: per camera the newest image (.png) and, when there are several
        frames, all of them (N, H, W, 3) .npy; per frame its step, time, proprio and camera extrinsics."""
        if "meta" not in res:
            return res, []
        frames, w, parts, extra = res.frames, Files(), {}, []
        cams = list(dict.fromkeys(c for fr in frames for c in fr["images"]))
        for c in cams:
            imgs = [fr["images"][c] for fr in frames if c in fr["images"]]
            parts[f"last/{c}"] = {"shape": list(imgs[-1].shape), "file": w.png(f"last_{c}", imgs[-1])}
            if len(imgs) > 1:
                parts[f"frames/{c}"] = {"shape": [len(imgs), *imgs[-1].shape], "file": w.npy(f"frames_{c}", np.stack(imgs))}
            ext = [fr.get("extrinsic_cv", {}).get(c) for fr in frames if c in fr["images"]]
            if all(e is not None for e in ext) and ext:
                parts[f"extrinsic_cv/{c}"] = {"shape": [len(ext), 3, 4], "file": w.npy(f"extrinsic_cv_{c}", np.asarray(ext, float))}
            if c in (inline or []):
                extra.append(thumbnail(imgs[-1]))
        if frames:
            parts["frame_step"] = [fr.get("frame_step") for fr in frames]
            parts["frame_time_s"] = [fr.get("frame_time_s") for fr in frames]
            if all(fr.get("proprio") is not None for fr in frames):
                P = np.asarray([fr["proprio"] for fr in frames], float)
                parts["proprio"] = {"shape": list(P.shape), "file": w.npy("proprio", P)}
        Files.prune()
        out = {"meta": res["meta"], "parts": parts}
        if res.get("operator_messages"):
            out["operator_messages"] = res["operator_messages"]
        return out, extra

    def spec(self):
        s = self.robot().spec(); w = Files(); p = w.path("spec", "json"); p.write_text(json.dumps(s, indent=1))
        txt = json.dumps(s)
        return ({"spec_file": str(p), "spec": s} if len(txt) <= SPEC_INLINE else
                {"spec_file": str(p), "keys": sorted(s), "note": f"{len(txt)} characters: read spec_file"}), []

    def observe(self, cameras=None, last_s=0.0, video_fps=None, fields=None, inline_cameras=None):
        if (fields or {}).get("seconds"):
            raise ToolError("observe only reads: to let time pass, submit a hold chunk (interpolate \"hold\", seconds)")
        r = self.robot()
        body = {"cameras": r._cams(cameras), "last_s": float(last_s), **({} if video_fps is None else {"video_fps": video_fps}),
                **(fields or {})}
        return self.reply(r._post("/observe", body), inline_cameras)

    def submit(self, type, actions=None, actions_file=None, dt=None, interpolate=None, seconds=None, cameras=None,   # noqa: A002
               video_fps=None, note="", fields=None, inline_cameras=None):
        r = self.robot()
        body = {"type": type, "cameras": r._cams(cameras), "note": note, **({} if video_fps is None else {"video_fps": video_fps})}
        if seconds is not None:
            if actions is not None or actions_file or interpolate != "hold":
                raise ToolError("`seconds` makes a hold chunk: interpolate \"hold\" and no rows")
            body.update(interpolate="hold", seconds=float(seconds))
        else:
            if (actions is None) == (actions_file is None):
                raise ToolError("give the rows as `actions` or as `actions_file`, one of them (or a hold chunk: "
                                "interpolate \"hold\" and `seconds`)")
            if actions_file:
                p = pathlib.Path(actions_file); p = p if p.is_absolute() else WORK.parent / p
                if not p.is_file():
                    raise ToolError(f"actions_file: no file {p}")
                A = (np.load(p, allow_pickle=False) if p.suffix == ".npy" else np.loadtxt(p, delimiter=",", ndmin=2)
                     if p.suffix == ".csv" else np.asarray(json.loads(p.read_text()), float) if p.suffix == ".json" else None)
                if A is None:
                    raise ToolError("actions_file: .npy, .csv or .json")
            else:
                A = np.asarray(actions, float)
            A = A[None] if A.ndim == 1 else A
            body.update(actions=A.tolist(), dt=float(dt or 1.0 / r.spec()["control_hz"]), interpolate=interpolate or "linear")
        body.update(fields or {})
        return self.reply(r._post("/submit", body), inline_cameras)

    def finish(self):
        return self.robot().finish(), []

    def reset(self, cameras=None, inline_cameras=None):
        return self.reply(self.robot().reset(cameras), inline_cameras)

    def kinematics(self, body):
        return self.robot().kinematics(body), []


class Ops:
    """One call at a time in a worker thread; a call answers within max_block of its arrival, or as pending."""

    def __init__(self, max_block):
        self.max_block, self.cur, self.done = max_block, None, {}

    def _settle(self, timeout):
        if not self.cur:
            return True
        oid, th, box = self.cur; th.join(max(0.0, timeout))
        if th.is_alive():
            return False
        self.done[oid] = box; self.cur = None
        return True

    def take(self, oid):
        box = self.done.pop(oid)
        if "error" in box:
            raise box["error"]
        return box["result"]

    def run(self, name, fn, kw):
        deadline = time.monotonic() + self.max_block
        if not self._settle(self.max_block):
            return {"error": f"nothing sent: operation {self.cur[0]} ({self.cur[2]['tool']}) is still running; call "
                             f"observe(operation=\"{self.cur[0]}\") for its result, then call again",
                    "sent": False, "operation": self.cur[0]}, [], True
        oid, box = uuid.uuid4().hex[:8], {"tool": name}

        def work():
            try:
                box["result"] = fn(**kw)
            except BaseException as e:  # noqa: BLE001  (reported to the agent)
                box["error"] = e
        th = threading.Thread(target=work, daemon=True); th.start(); self.cur = (oid, th, box)
        if self._settle(deadline - time.monotonic()):
            return (*self.take(oid), False)
        return {"pending": True, "operation": oid, "note": f"{name} is still running after {self.max_block:g} s; call "
                f"observe(operation=\"{oid}\") for its result"}, [], False

    def wait(self, oid):
        if oid in self.done:
            return (*self.take(oid), False)
        if self.cur and self.cur[0] == oid:
            if self._settle(self.max_block):
                return (*self.take(oid), False)
            return {"pending": True, "operation": oid, "note": "still running; call observe(operation) again"}, [], False
        raise ToolError(f"no pending operation {oid!r}")


class Server:
    def __init__(self, manifest, max_block):
        m = json.loads(pathlib.Path(manifest).read_text()) if manifest and os.path.isfile(manifest) else {}
        names = [n for n in TOOLS if n in (m.get("tools") or ALWAYS)]
        self.tools = [{"name": n, "description": TOOLS[n][0], "inputSchema": TOOLS[n][1]} for n in names]
        self.impl, self.ops, self.out, self.wlock, self.log = Tools(), Ops(max_block), sys.stdout, threading.Lock(), None

    def send(self, msg):
        with self.wlock:
            self.out.write(json.dumps(msg, separators=(",", ":")) + "\n"); self.out.flush()

    def write_log(self, rec):
        try:
            if self.log is None:
                p = pathlib.Path(os.environ.get("EFE_MCP_LOG") or "/logs/agent/efe-mcp.jsonl")
                self.log = open(p, "a", buffering=1) if p.parent.is_dir() else False
            if self.log:
                self.log.write(json.dumps(rec, default=str) + "\n")
        except Exception:  # noqa: BLE001  (the log never breaks a call)
            self.log = False

    def call(self, name, args):
        t0 = time.time()
        try:
            if name not in {t["name"] for t in self.tools}:
                raise ToolError(f"unknown tool {name!r}")
            check_args(TOOLS[name][1], args)
            if name == "observe" and args.get("operation"):
                res, extra, err = self.ops.wait(args["operation"])
            else:
                res, extra, err = self.ops.run(name, getattr(self.impl, name), args)
            if isinstance(res, dict):
                res = {**res, "tool_s": round(time.time() - t0, 3)}
            out = {"content": [{"type": "text", "text": json.dumps(res, separators=(",", ":"), default=float)}] + extra,
                   "isError": err}
        except Exception as e:  # noqa: BLE001
            kind = type(e).__name__
            if kind == "EpisodeOver":                        # the episode has ended: an answer, not an error
                out = {"content": [{"type": "text", "text": json.dumps({"episode_over": True, "reason": str(e)})}], "isError": False}
            else:
                if kind not in ("ToolError", "ValueError"):
                    print(traceback.format_exc(), file=sys.stderr, flush=True)
                msg = str(e) if kind in ("ToolError", "ValueError") else f"{kind}: {e}"
                if kind in ("ConnectionError", "ReadTimeout", "ConnectTimeout"):
                    msg += " (the robot holds its last target: check where things stand with observe before going on)"
                out = {"content": [{"type": "text", "text": json.dumps({"error": msg})}], "isError": True}
        small = {k: (f"<{len(v)} rows>" if k == "actions" and isinstance(v, list) else v) for k, v in args.items()}
        self.write_log({"ts": round(t0, 3), "dur_s": round(time.time() - t0, 3), "tool": name, "args": small,
                        "error": out["isError"], "pid": os.getpid()})
        return out

    def handle(self, req):
        method, rid = req.get("method"), req.get("id")
        if rid is None:
            return None
        if method == "initialize":
            want = (req.get("params") or {}).get("protocolVersion")
            return {"protocolVersion": want if want in PROTOCOLS else PROTOCOLS[0], "capabilities": {"tools": {}},
                    "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
                    "instructions": "The real robot's service endpoints as tools (spec, observe, submit, finish; reset "
                                    "and kinematics where the task has them). Call spec first. Images are files under "
                                    "/app/obs: open them with your file-reading tool."}
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": self.tools}
        if method == "tools/call":
            p = req.get("params") or {}
            return self.call(p.get("name"), p.get("arguments") or {})
        if method in ("resources/list", "prompts/list"):
            return {method.split("/")[0]: []}
        raise LookupError(method)

    def serve(self):
        self.out, sys.stdout = sys.stdout, sys.stderr       # nothing printed by the client may reach the protocol stream
        for line in sys.stdin:
            if not line.strip():
                continue
            try:
                req = json.loads(line)
            except ValueError:
                self.send({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "parse error"}}); continue
            for r in req if isinstance(req, list) else [req]:
                try:
                    res = self.handle(r)
                    if res is not None:
                        self.send({"jsonrpc": "2.0", "id": r.get("id"), "result": res})
                except LookupError as e:
                    self.send({"jsonrpc": "2.0", "id": r.get("id"), "error": {"code": -32601, "message": f"method not found: {e}"}})
                except Exception as e:  # noqa: BLE001
                    self.send({"jsonrpc": "2.0", "id": r.get("id"), "error": {"code": -32603, "message": str(e)}})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default=os.environ.get("EFE_MCP_MANIFEST") or str(HERE / "manifest.json"))
    ap.add_argument("--max-block-s", type=float, default=float(os.environ.get("EFE_MCP_MAX_BLOCK_S", "45")))
    a = ap.parse_args(argv)
    Server(a.manifest, a.max_block_s).serve()


if __name__ == "__main__":
    main()
