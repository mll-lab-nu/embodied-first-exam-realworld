#!/usr/bin/env python3
"""Live board: a web page that shows a running trial live, and lets people talk to the AI in assisted trials.

It runs on the AI computer, next to Harbor, and shows on one page:
  - what the AI sees: the images the robot returned to its last /observe and /submit calls, and every image file the
    agent opened (Claude Code);
  - what the AI thinks and does: its reasoning, messages, commands and their output, read from Harbor's agent log;
  - the robot: live cameras (the judges' cameras included), time and steps left, the AI's API calls;
  - chat: messages to the AI and its replies (assisted trials only: "assistance": "chat" in service.json).

Sources: the robot service's operator console (--console, with its token) and Harbor's jobs folder (--jobs). The board
is the only client of the console, however many people watch it.

Usage:
  python3 live_board/live_board.py --console http://<robot PC>:8080 --jobs <harbor jobs folder> [--port 8090]
                                   [--bind 127.0.0.1] [--token T] [--view-token V]
  The console token comes from $RW_CONSOLE_TOKEN. Open http://<this host>:8090/?token=<token>.
  --token: full access (watch and chat; default: random, printed). --view-token: watch only.

Standard library only; Python 3.11+. Details: docs/maintainers.md#the-live-board.
"""
from __future__ import annotations
import argparse, base64, collections, glob, json, os, re, secrets, subprocess, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
LOG_NAMES = ("claude-code.txt", "codex.txt")           # Harbor's agent logs: Claude Code stream-json, Codex exec --json
MAX_TEXT = 20000                                       # characters kept per transcript item
MAX_IMAGE = 3 << 20                                    # bytes of one image the agent opened
FEED_MAX = 5000                                        # items kept per feed


def clip(v, n=MAX_TEXT):
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f" …(+{len(s) - n} characters)"


# ------------------------------------------------------------------ Harbor's agent log -> transcript items
def parse(line):
    """One log line -> a list of {kind, text[, image]}; kind: thinking | assistant | tool | result | image | log."""
    try:
        d = json.loads(line)
    except ValueError:
        return [{"kind": "log", "text": clip(line.rstrip(), 2000)}] if line.strip() else []
    if not isinstance(d, dict):
        return []
    out = []
    ty = d.get("type")
    if ty in ("assistant", "user") and isinstance(d.get("message"), dict):          # Claude Code stream-json
        for c in d["message"].get("content") or []:
            if not isinstance(c, dict):
                continue
            k = c.get("type")
            if k == "text" and c.get("text", "").strip():
                out.append({"kind": "assistant" if ty == "assistant" else "log", "text": clip(c["text"])})
            elif k == "thinking" and c.get("thinking", "").strip():
                out.append({"kind": "thinking", "text": clip(c["thinking"])})
            elif k == "redacted_thinking":
                out.append({"kind": "thinking", "text": "(reasoning not shown by the model provider)"})
            elif k == "tool_use":
                inp = c.get("input") or {}
                arg = inp.get("command") or inp.get("file_path") or inp.get("pattern") or inp
                out.append({"kind": "tool", "name": c.get("name", "tool"), "text": clip(arg, 6000)})
            elif k == "tool_result":
                cont = c.get("content")
                parts = cont if isinstance(cont, list) else [{"type": "text", "text": cont or ""}]
                text = " ".join(x.get("text", "") for x in parts if isinstance(x, dict) and x.get("type") == "text")
                if text.strip() or not any(isinstance(x, dict) and x.get("type") == "image" for x in parts):
                    out.append({"kind": "result", "text": clip(text, 6000), "error": bool(c.get("is_error"))})
                for x in parts:
                    src = x.get("source") if isinstance(x, dict) and x.get("type") == "image" else None
                    if isinstance(src, dict) and src.get("type") == "base64" and len(src.get("data", "")) <= MAX_IMAGE * 4 // 3:
                        out.append({"kind": "image", "text": "an image the agent opened",
                                    "media_type": src.get("media_type", "image/png"), "data": src["data"]})
    elif ty in ("item.completed", "item.started") and isinstance(d.get("item"), dict):  # Codex exec --json
        it = d["item"]; k = it.get("type") or it.get("item_type")
        if k in ("agent_message", "assistant_message") and ty == "item.completed":
            out.append({"kind": "assistant", "text": clip(it.get("text", ""))})
        elif k == "reasoning" and ty == "item.completed":
            out.append({"kind": "thinking", "text": clip(it.get("text", ""))})
        elif k == "command_execution":
            if ty == "item.started":
                out.append({"kind": "tool", "name": "shell", "text": clip(it.get("command", ""), 6000)})
            else:
                out.append({"kind": "result", "text": clip(it.get("aggregated_output", ""), 6000),
                            "error": it.get("exit_code") not in (0, None), "exit": it.get("exit_code")})
        elif k == "file_change" and ty == "item.completed":
            ch = it.get("changes") or []
            out.append({"kind": "tool", "name": "edit", "text": clip(", ".join(
                f"{x.get('kind', '')} {x.get('path', '')}" for x in ch if isinstance(x, dict)) or ch, 2000)})
        elif k in ("mcp_tool_call", "web_search") and ty == "item.started":
            out.append({"kind": "tool", "name": k, "text": clip(it.get("query") or it.get("tool") or it, 2000)})
        elif k == "error":
            out.append({"kind": "log", "text": "error: " + clip(it.get("message", ""), 2000)})
    elif ty == "turn.failed" or ty == "error":
        out.append({"kind": "log", "text": "error: " + clip(d.get("error") or d.get("message") or d, 2000)})
    elif ty == "result":                                                             # Claude Code, end of session
        out.append({"kind": "log", "text": "session ended: " + clip(d.get("subtype") or "", 200)})
    return out


# ------------------------------------------------------------------ the hub: polls the sources once, serves many viewers
class Hub:
    def __init__(self, a):
        self.a = a
        self.cond = threading.Condition()
        self.config, self.state, self.error = {}, {}, ""
        self.feeds = {k: [] for k in ("transcript", "calls", "events", "messages")}
        self.base = {k: 0 for k in self.feeds}         # index of feeds[k][0] (old items are dropped past FEED_MAX)
        self.offs = {"calls": 0, "events": 0, "messages": 0}
        self.views = collections.OrderedDict(); self.view_last = 0; self.view_seq = 0   # view ids: the board's own
        self.images = collections.OrderedDict(); self.image_seq = 0                      # images the agent opened
        self.snap = {}; self.snap_seen = 0.0           # latest camera frames, while someone watches
        self.trial_dir = None; self.log_path = None; self.log_off = 0; self.agent = {}
        self.cache = {}
        for f in (self.poll_console, self.poll_transcript, self.poll_cameras):
            threading.Thread(target=self.forever, args=(f,), daemon=True).start()

    def forever(self, f):
        while True:
            try:
                wait = f()
            except Exception as e:  # noqa: BLE001
                self.error = f"{f.__name__}: {e!r}"[:300]; wait = 2.0
            time.sleep(wait)

    def push(self, feed, items):
        if not items:
            return
        with self.cond:
            self.feeds[feed].extend(items)
            extra = len(self.feeds[feed]) - FEED_MAX
            if extra > 0:
                del self.feeds[feed][:extra]; self.base[feed] += extra
            self.cond.notify_all()

    def clear(self, *feeds):
        """Drop a feed's items (a new trial or a new agent log); indices keep counting up."""
        with self.cond:
            for k in feeds:
                self.base[k] += len(self.feeds[k]); self.feeds[k] = []

    def since(self, feed, i):
        with self.cond:
            b = self.base[feed]; items = self.feeds[feed][max(0, i - b):]
            return {"next": b + len(self.feeds[feed]), "items": items[-1500:]}

    # ---- robot console
    def get(self, path, raw=False, timeout=5):
        req = urllib.request.Request(self.a.console.rstrip("/") + path, headers={"X-Token": self.a.console_token})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
        return body if raw else json.loads(body)

    def poll_console(self):
        cfg = self.get("/api/config")
        if cfg.get("trial") != self.config.get("trial"):          # the robot service started a new trial
            self.clear("calls", "events", "messages")
            with self.cond:
                self.views.clear()
            self.offs = {k: 0 for k in self.offs}; self.view_last = 0
        self.config = cfg
        st = self.get("/api/state"); self.error = ""
        log = self.get("/api/log?" + "&".join(f"{k}={v}" for k, v in self.offs.items()))
        for k in self.offs:
            self.offs[k] = log[k]["off"]; self.push(k, log[k]["lines"])
        new = self.get(f"/api/views?since={self.view_last}")["views"]
        for w in new:
            w["jpeg"] = {c: self.get(f"/api/view/{w['id']}/{quote(c)}.jpg", raw=True) for c in w["cameras"]}
            with self.cond:
                self.view_last = w["id"]; self.view_seq += 1; w["id"] = self.view_seq; self.views[w["id"]] = w
                while len(self.views) > 60:
                    self.views.popitem(last=False)
        with self.cond:
            self.state = st; self.cond.notify_all()
        return 0.7

    def poll_cameras(self):
        if time.time() - self.snap_seen > 10 or not self.config:     # nobody watching the live cameras
            return 0.5
        for c in self.config.get("cameras", []):
            try:
                j = self.get(f"/api/snapshot/{quote(c)}.jpg", raw=True, timeout=3)
            except OSError:
                continue
            with self.cond:
                self.snap[c] = j; self.cond.notify_all()
        return 1.0 / max(0.5, min(10.0, float(self.config.get("record_fps", 5))))

    # ---- Harbor's agent log
    def find_log(self):
        if self.a.log:
            paths = sorted(glob.glob(self.a.log), key=os.path.getmtime)
            return (os.path.dirname(os.path.dirname(paths[-1])), paths[-1]) if paths else (None, None)
        best = None
        for d in glob.glob(os.path.join(self.a.jobs, "*", "*", "agent")):   # <jobs>/<job>/<trial>/agent/
            known = [os.path.join(d, n) for n in LOG_NAMES if os.path.exists(os.path.join(d, n))]
            for p in known or glob.glob(os.path.join(d, "*.txt")):            # other agents: their newest .txt log
                if best is None or os.path.getmtime(p) > os.path.getmtime(best):
                    best = p
        return (os.path.dirname(os.path.dirname(best)), best) if best else (None, None)

    def poll_transcript(self):
        trial, path = self.find_log()
        if path and path != self.log_path:
            self.clear("transcript")
            self.log_path, self.trial_dir, self.log_off = path, trial, 0
            self.agent = self.read_agent(trial)
        if not self.log_path:
            return 2.0
        if not self.agent.get("name"):
            self.agent = self.read_agent(self.trial_dir)
        with open(self.log_path, "rb") as f:
            f.seek(self.log_off); chunk = f.read(8 << 20)
        cut = chunk.rfind(b"\n") + 1
        if not cut and len(chunk) == 8 << 20:              # one line longer than 8 MB: skip it
            nl = -1; skip = len(chunk)
            with open(self.log_path, "rb") as f:
                f.seek(self.log_off + skip)
                while nl < 0:
                    more = f.read(1 << 20)
                    if not more:
                        return 1.0                         # the line is still being written
                    nl = more.find(b"\n"); skip += (nl + 1) if nl >= 0 else len(more)
            self.log_off += skip
            self.push("transcript", [{"t": time.time(), "kind": "log", "text": f"(skipped a log line of {skip} bytes)"}])
            return 0.2
        items = []
        for line in chunk[:cut].decode(errors="replace").splitlines():
            for it in parse(line):
                if it["kind"] == "image":                  # served by URL, not inside the feed
                    with self.cond:
                        self.image_seq += 1; n = self.image_seq
                        self.images[n] = (it.pop("media_type"), base64.b64decode(it.pop("data")))
                        while len(self.images) > 200:
                            self.images.popitem(last=False)
                    it["image"] = f"/api/image/{n}"
                items.append({"t": time.time(), **it})
        self.log_off += cut; self.push("transcript", items)
        return 1.0

    @staticmethod
    def read_agent(trial):
        """The agent and model, from the trial's lock.json (Harbor 0.23) or config.json."""
        for n in ("lock.json", "config.json"):
            try:
                ag = json.load(open(os.path.join(trial, n))).get("agent") or {}
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(ag, dict) and ag.get("name"):
                return {"name": ag["name"], "model": ag.get("model_name") or "", "trial": os.path.basename(trial)}
        return {"trial": os.path.basename(trial or "")}

    # ---- the AI container (read-only)
    def container(self):
        if self.a.container:
            return self.a.container
        if not self.trial_dir:
            return ""
        proj = re.sub(r"[^a-z0-9._-]", "-", (os.path.basename(self.trial_dir) + "__env").lower())
        out = self.docker("ps", "--filter", f"label=com.docker.compose.project={proj}",
                          "--filter", "label=com.docker.compose.service=main", "--format", "{{.Names}}")
        return out.strip().splitlines()[0] if out.strip() else ""

    def docker(self, *cmd):
        try:
            return subprocess.run(["docker", *cmd], capture_output=True, text=True, timeout=10).stdout[-20000:]
        except Exception as e:  # noqa: BLE001
            return repr(e)

    def cached(self, key, f, ttl=3.0):
        v = self.cache.get(key)
        if v and time.time() - v[0] < ttl:
            return v[1]
        r = f(); self.cache[key] = (time.time(), r); return r

    def procs(self):
        c = self.container()
        return self.docker("top", c, "-eo", "pid,etime,pcpu,rss,args") if c else "(the AI container is not running)"

    def files(self):
        c = self.container()
        return self.docker("exec", c, "sh", "-c", "find /app -maxdepth 3 -newer /proc/1 -type f -printf '%TT %8s %p\\n' "
                           "2>/dev/null | sort | tail -200") if c else "(the AI container is not running)"

    def say(self, text):
        body = json.dumps({"kind": "message", "text": text}).encode()
        req = urllib.request.Request(self.a.console.rstrip("/") + "/api/button", data=body, method="POST",
                                     headers={"X-Token": self.a.console_token, "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read())


def make_handler(hub: Hub, a):
    page = open(os.path.join(HERE, "board.html"), encoding="utf-8").read()

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *x):
            pass

        def role(self):
            q = parse_qs(urlsplit(self.path).query)
            t = (q.get("token") or [""])[0] or self.headers.get("X-Token", "")
            if t and secrets.compare_digest(t, a.token):
                return "chat"
            if t and a.view_token and secrets.compare_digest(t, a.view_token):
                return "view"
            return None

        def send(self, code, ctype, body, extra=()):
            try:
                self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store"); self.send_header("Access-Control-Allow-Origin", "*")
                for k, v in extra:
                    self.send_header(k, v)
                self.end_headers(); self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def js(self, obj, code=200):
            self.send(code, "application/json; charset=utf-8", json.dumps(obj, ensure_ascii=False).encode())

        def do_GET(self):
            role = self.role()
            if not role:
                return self.send(401, "text/plain; charset=utf-8", b"token required: open /?token=...")
            u = urlsplit(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}

            def num(k):
                try:
                    return max(0, int(q.get(k, 0)))
                except ValueError:
                    return 0
            if u.path == "/":
                return self.send(200, "text/html; charset=utf-8", page.encode())
            if u.path == "/api/feed":                       # everything new since the viewer's last call
                with hub.cond:
                    views = [{k: v for k, v in w.items() if k != "jpeg"} for i, w in hub.views.items() if i > num("views")]
                    st, cfg = hub.state, hub.config
                return self.js({"role": role, "config": cfg, "state": st, "agent": hub.agent, "error": hub.error,
                                "chat": role == "chat" and cfg.get("assistance", "none") != "none", "views": views,
                                **{k: hub.since(k, num(k)) for k in hub.feeds}})
            if u.path == "/api/transcript":                 # for the operator console's AI-container panel
                return self.js(hub.since("transcript", num("since")))
            m = re.fullmatch(r"/api/view/(\d+)/([\w.-]+)\.jpg", u.path)
            if m:
                with hub.cond:
                    j = (hub.views.get(int(m[1])) or {}).get("jpeg", {}).get(m[2])
                return self.send(200, "image/jpeg", j, [("Cache-Control", "max-age=3600")]) if j else self.send(404, "text/plain", b"no")
            m = re.fullmatch(r"/api/image/(\d+)", u.path)
            if m:
                with hub.cond:
                    im = hub.images.get(int(m[1]))
                return self.send(200, im[0], im[1], [("Cache-Control", "max-age=3600")]) if im else self.send(404, "text/plain", b"no")
            m = re.fullmatch(r"/stream/([\w.-]+)\.mjpg", u.path)
            if m:
                return self.stream(m[1])
            if u.path == "/api/procs":
                return self.js({"text": hub.cached("procs", hub.procs)})
            if u.path == "/api/files":
                return self.js({"text": hub.cached("files", hub.files)})
            return self.send(404, "text/plain", b"no")

        def stream(self, cam):
            hub.snap_seen = time.time()
            self.close_connection = True
            try:
                self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=f")
                self.send_header("Cache-Control", "no-store"); self.end_headers()
                last = None
                while True:
                    with hub.cond:
                        hub.cond.wait(timeout=5); j = hub.snap.get(cam)
                    hub.snap_seen = time.time()
                    if j and j is not last:
                        self.wfile.write(b"--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(j) + j + b"\r\n")
                        last = j
            except (BrokenPipeError, ConnectionResetError, OSError):
                return

        def do_POST(self):
            role = self.role()
            if urlsplit(self.path).path != "/api/message":
                return self.send(404, "text/plain", b"no")
            if role != "chat":
                return self.js({"ok": False, "error": "this link is watch-only"}, 403)
            if hub.config.get("assistance", "none") == "none":
                return self.js({"ok": False, "error": "official trial: chat is off"}, 403)
            try:
                n = int(self.headers.get("Content-Length") or 0)
                b = json.loads(self.rfile.read(min(n, 65536)) or b"{}")
                text = str(b.get("text", "")).strip(); who = str(b.get("from", "")).strip()[:40]
            except (ValueError, AttributeError):
                return self.js({"ok": False, "error": "bad request"}, 400)
            if not text:
                return self.js({"ok": False, "error": "empty message"}, 400)
            try:
                return self.js(hub.say(f"{who}: {text}" if who else text))
            except OSError as e:
                return self.js({"ok": False, "error": f"robot console unreachable: {e}"}, 502)

        def do_OPTIONS(self):
            self.send(204, "text/plain", b"", [("Access-Control-Allow-Headers", "Content-Type, X-Token"),
                                               ("Access-Control-Allow-Methods", "GET, POST")])
    return H


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--console", required=True, help="the robot service's operator console, e.g. http://192.168.1.20:8080")
    ap.add_argument("--console-token", default=os.environ.get("RW_CONSOLE_TOKEN", ""), help="default: $RW_CONSOLE_TOKEN")
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--jobs", help="Harbor's jobs folder (harbor run -o): the newest agent log in it is shown")
    src.add_argument("--log", help="or a glob of the agent log, e.g. 'runs/x/jobs/*/*/agent/codex.txt'")
    ap.add_argument("--container", default="", help="the AI container (default: found from the trial's name)")
    ap.add_argument("--port", type=int, default=8090); ap.add_argument("--bind", default="127.0.0.1")
    ap.add_argument("--token", default=os.environ.get("RW_BOARD_TOKEN", ""), help="watch and chat (default: random)")
    ap.add_argument("--view-token", default=os.environ.get("RW_BOARD_VIEW_TOKEN", ""), help="watch only (optional)")
    a = ap.parse_args()
    if not a.console_token:
        ap.error("no console token: pass --console-token or set RW_CONSOLE_TOKEN")
    a.token = a.token or secrets.token_hex(8)
    hub = Hub(a)
    srv = ThreadingHTTPServer((a.bind, a.port), make_handler(hub, a))
    srv.daemon_threads = True
    host = "127.0.0.1" if a.bind in ("0.0.0.0", "127.0.0.1") else a.bind
    print(f"live board: http://{host}:{a.port}/?token={a.token}" + (f"   (watch only: ?token={a.view_token})" if a.view_token else ""),
          flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
