#!/usr/bin/env python3
"""agent_watch: runs on the AI host (outside Harbor), read-only. Shows the operator console what the AI is doing:

  /api/transcript?off=N   the agent's log as Harbor writes it (<trial>/agent/*.txt: Claude Code stream-json, Codex --json,
                          or plain text), parsed into {t, kind: assistant|thinking|tool|result|log, text}
  /api/procs              the AI container's processes (docker top)
  /api/files              the files the AI wrote under /app (ls, via docker exec; nothing else is ever run there)

Usage: python3 agent_watch.py --log '<jobs dir>/<trial>/agent/*.txt' --container <main container> --token T [--port 8798]
                             [--bind 127.0.0.1]
The console's browser reads it (CORS): --bind the AI host's lab-LAN address (or 0.0.0.0 behind a firewall) to reach it.
"""
import argparse, glob, json, os, subprocess, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


WINDOW = 2_000_000                                  # bytes of the log read per request


def short(v, n=600):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f" …(+{len(s) - n})"


def parse(line):
    """One log line -> list of items."""
    try:
        d = json.loads(line)
    except ValueError:
        return [{"kind": "log", "text": short(line.rstrip())}] if line.strip() else []
    out = []
    ty = d.get("type")
    if ty in ("assistant", "user") and isinstance(d.get("message"), dict):          # Claude Code stream-json
        for c in d["message"].get("content") or []:
            if not isinstance(c, dict):
                continue
            if c.get("type") == "text":
                out.append({"kind": "assistant", "text": short(c.get("text", ""), 2000)})
            elif c.get("type") == "thinking":
                out.append({"kind": "thinking", "text": short(c.get("thinking", ""), 1200)})
            elif c.get("type") == "tool_use":
                inp = c.get("input") or {}
                out.append({"kind": "tool", "text": f"{c.get('name')}: " + short(inp.get("command") or inp.get("file_path") or inp, 1200)})
            elif c.get("type") == "tool_result":
                cont = c.get("content")
                if isinstance(cont, list):
                    cont = " ".join(x.get("text", "") for x in cont if isinstance(x, dict))
                out.append({"kind": "result", "text": short(cont or "", 800)})
    elif ty in ("item.completed", "item.started") and isinstance(d.get("item"), dict):  # Codex exec --json
        it = d["item"]; k = it.get("type") or it.get("item_type")
        if k in ("agent_message", "assistant_message"):
            out.append({"kind": "assistant", "text": short(it.get("text", ""), 2000)})
        elif k == "reasoning":
            out.append({"kind": "thinking", "text": short(it.get("text", ""), 1200)})
        elif k == "command_execution":
            if ty == "item.started":
                out.append({"kind": "tool", "text": "shell: " + short(it.get("command", ""), 1200)})
            else:
                out.append({"kind": "result", "text": f"exit {it.get('exit_code')}: " + short(it.get("aggregated_output", ""), 800)})
        elif k == "file_change":
            out.append({"kind": "tool", "text": "edit: " + short(it.get("changes", ""), 600)})
    elif ty == "result":
        out.append({"kind": "log", "text": "session result: " + short(d.get("result") or d.get("subtype") or "", 600)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True); ap.add_argument("--container", default="")
    ap.add_argument("--token", required=True); ap.add_argument("--port", type=int, default=8798); ap.add_argument("--bind", default="127.0.0.1")
    a = ap.parse_args()

    def files():
        paths = sorted(glob.glob(a.log))
        return paths[-1] if paths else None

    def docker(*cmd):
        if not a.container:
            return "(no --container)"
        try:
            return subprocess.run(["docker", *cmd], capture_output=True, text=True, timeout=10).stdout[-20000:]
        except Exception as e:  # noqa: BLE001
            return repr(e)

    class H(BaseHTTPRequestHandler):
        def log_message(self, *x):
            pass

        def js(self, code, obj):
            b = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Length", str(len(b))); self.end_headers()
            self.wfile.write(b)

        def do_GET(self):
            u = urlsplit(self.path); q = parse_qs(u.query)
            if (q.get("token") or [""])[0] != a.token:
                return self.js(401, {"error": "token"})
            if u.path == "/api/transcript":
                try:
                    off = max(0, int((q.get("off") or ["0"])[0]))
                except ValueError:
                    return self.js(400, {"error": "off must be an integer"})
                p = files(); items = []
                if p:
                    with open(p, "rb") as f:
                        f.seek(off); chunk = f.read(WINDOW)
                        cut = chunk.rfind(b"\n") + 1                # whole lines only
                        for line in chunk[:cut].decode(errors="replace").splitlines():
                            for it in parse(line):
                                items.append({"t": time.time(), **it})
                        off += cut
                        if not cut and len(chunk) == WINDOW:         # one line longer than the window: skip it
                            n = WINDOW
                            while True:
                                more = f.read(WINDOW); i = more.find(b"\n")
                                if i >= 0 or not more:
                                    n += (i + 1) if i >= 0 else 0; break
                                n += len(more)
                            off += n
                            items.append({"t": time.time(), "kind": "log", "text": f"(skipped a log line of {n} bytes)"})
                return self.js(200, {"off": off, "items": items[-400:], "file": os.path.basename(p or "")})
            if u.path == "/api/procs":
                return self.js(200, {"text": docker("top", a.container, "-eo", "pid,etime,pcpu,rss,args")})
            if u.path == "/api/files":
                return self.js(200, {"text": docker("exec", a.container, "sh", "-c",
                                                    "find /app -maxdepth 3 -newer /proc/1 -type f -printf '%TT %8s %p\\n' 2>/dev/null | sort | tail -200")})
            return self.js(404, {"error": "no"})

    print(f"agent_watch on {a.bind}:{a.port}", flush=True)
    ThreadingHTTPServer((a.bind, a.port), H).serve_forever()


if __name__ == "__main__":
    main()
