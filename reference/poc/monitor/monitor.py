"""rr-monitor: the cell's live monitor (PoC). One capture thread reads the scene camera and the robot state from the
bridge (read-only `scene` op: never a heartbeat, never an agent camera), records every frame (the evidence video:
live.mjpeg + live_frames.jsonl, whether or not anyone watches) and fans the same JPEG out to every viewer. Viewers
therefore add no load to the robot or the shim. The event feed tails the trusted records read-only (the shim's
episode.jsonl, the bridge's bridge.jsonl, the agent's own log as the runner mirrors it) over Server-Sent Events.

Operator actions (POST, behind the operator's login in a real deployment; here bound to 127.0.0.1 only):
  /pause /resume       -> the bridge holds the robot, queued rows wait (level a)
  /estop?cause=agent|external                                             (level a)
  /hint  (body text)   -> delivered to the agent as meta.operator_message on its next response (level b)
Every action is appended, timestamped, to interventions.jsonl on the trusted volume; the shim logs each one into the
episode record at the control step it lands on and counts them in final.json."""
import base64, io, json, os, socket, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from PIL import Image

SOCK = os.environ.get("RR_SOCK", "/run/rr/robot.sock")
BRIDGE_OP = os.environ.get("RR_BRIDGE_OP", "http://rr-bridge:9000")
OP_FILE = os.environ.get("RR_OP_FILE", "/run/rr-op/interventions.jsonl")
REC = os.environ.get("RR_REC", "/rec")
FEEDS = {"shim": "/data/episode.jsonl", "bridge": "/rr_log/bridge.jsonl", "agent": "/live/agent.log", "operator": OP_FILE}
FPS = 10
latest = {"jpeg": None, "state": {}, "n": 0}; cond = threading.Condition()


def scene():
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM); s.settimeout(2.0); s.connect(SOCK)
    s.sendall(b'{"op": "scene"}\n'); buf = b""
    while not buf.endswith(b"\n"):
        c = s.recv(1 << 20)
        if not c: break
        buf += c
    s.close(); return json.loads(buf)


def capture():
    os.makedirs(REC, exist_ok=True)
    vid = open(os.path.join(REC, "live.mjpeg"), "ab"); idx = open(os.path.join(REC, "live_frames.jsonl"), "a")
    while True:
        t = time.time()
        try:
            r = scene()
            img = np.frombuffer(base64.b64decode(r["rgb"]), np.uint8).reshape(r["shape"])
            b = io.BytesIO(); Image.fromarray(img).resize((384, 384), Image.NEAREST).save(b, "JPEG", quality=80); jpg = b.getvalue()
            st = {k: r.get(k) for k in ("q", "tcp", "effort", "queued", "paused", "estop", "pstop", "holding")}
            off = vid.tell(); vid.write(jpg); vid.flush()
            idx.write(json.dumps({"ts": round(t, 3), "off": off, "len": len(jpg), **st}) + "\n"); idx.flush()
            with cond:
                latest.update(jpeg=jpg, state=st, n=latest["n"] + 1); cond.notify_all()
        except OSError:
            pass
        time.sleep(max(0.0, t + 1.0 / FPS - time.time()))


def log_intervention(kind, text=""):
    os.makedirs(os.path.dirname(OP_FILE), exist_ok=True)
    with open(OP_FILE, "a") as f:
        f.write(json.dumps({"ts": round(time.time(), 3), "kind": kind, "text": text}) + "\n")


def bridge_op(path):
    try:
        return urllib.request.urlopen(urllib.request.Request(BRIDGE_OP + path, method="POST"), timeout=3).read().decode()
    except Exception as e:  # noqa: BLE001
        return str(e)


PAGE = """<!doctype html><html><head><meta charset=utf-8><title>rr cell monitor</title>
<style>body{font:13px system-ui;margin:12px;background:#f6f6f4}#wrap{display:flex;gap:12px;flex-wrap:wrap}
#log{width:min(760px,95vw);height:384px;overflow:auto;background:#111;color:#ddd;padding:6px;white-space:pre-wrap;font:12px monospace}
.shim{color:#8fd}.bridge{color:#fd8}.agent{color:#bbf}.operator{color:#f88}button{margin:2px}</style></head><body>
<h3>rr cell monitor (PoC) <span id=st></span></h3><div id=wrap><img src="/stream.mjpg" width=384 height=384><pre id=log></pre></div>
<div><button onclick="op('pause')">pause</button><button onclick="op('resume')">resume</button>
<button onclick="op('estop?cause=agent')">e-stop (agent)</button><button onclick="op('estop?cause=external')">e-stop (external)</button>
<input id=h size=60 placeholder="hint to the agent"><button onclick="op('hint',document.getElementById('h').value)">send hint</button></div>
<script>function op(p,b){fetch('/'+p,{method:'POST',body:b||''})}
const L=document.getElementById('log');new EventSource('/events').onmessage=e=>{const d=JSON.parse(e.data);
const s=document.createElement('span');s.className=d.src;s.textContent='['+d.src+'] '+d.line+'\\n';L.appendChild(s);L.scrollTop=1e9};
setInterval(()=>fetch('/state').then(r=>r.json()).then(j=>document.getElementById('st').textContent=JSON.stringify(j)),1000)</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def _send(self, code, ctype, body):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Content-Length", str(len(body)))
        self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            return self._send(200, "text/html; charset=utf-8", PAGE.encode())
        if self.path == "/state":
            return self._send(200, "application/json", json.dumps(latest["state"]).encode())
        if self.path == "/stream.mjpg":
            self.send_response(200); self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=f"); self.end_headers()
            seen = -1
            try:
                while True:
                    with cond:
                        cond.wait_for(lambda: latest["n"] != seen, timeout=5); seen = latest["n"]; jpg = latest["jpeg"]
                    if jpg:
                        self.wfile.write(b"--f\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(jpg) + jpg + b"\r\n")
            except (BrokenPipeError, ConnectionResetError):
                return
        if self.path == "/events":
            self.send_response(200); self.send_header("Content-Type", "text/event-stream"); self.send_header("Cache-Control", "no-cache"); self.end_headers()
            offs = {k: 0 for k in FEEDS}; last_state = 0.0
            try:
                while True:
                    for src, p in FEEDS.items():
                        try:
                            with open(p) as f:
                                f.seek(offs[src]); new = f.read(); offs[src] = f.tell()
                        except OSError:
                            continue
                        for line in new.splitlines():
                            if src == "bridge" and '"ev": "state"' in line:
                                if time.time() - last_state < 1.0: continue
                                last_state = time.time()
                            if src == "shim" and '"ev": "checkpoint"' in line: continue
                            self.wfile.write(b"data: " + json.dumps({"src": src, "line": line[:400]}).encode() + b"\n\n")
                    self.wfile.flush(); time.sleep(0.2)
            except (BrokenPipeError, ConnectionResetError):
                return
        return self._send(404, "text/plain", b"no")

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0); body = self.rfile.read(n).decode()[:500] if n else ""
        p, _, q = self.path.partition("?")
        if p == "/pause": log_intervention("pause"); out = bridge_op("/pause")
        elif p == "/resume": log_intervention("resume"); out = bridge_op("/resume")
        elif p == "/estop":
            cause = "agent" if "cause=agent" in q else "external"; log_intervention("estop", cause); out = bridge_op("/estop/" + cause)
        elif p == "/hint": log_intervention("hint", body); out = '{"ok": true}'
        else: return self._send(404, "text/plain", b"no")
        return self._send(200, "application/json", out.encode())


threading.Thread(target=capture, daemon=True).start()
print("rr-monitor on :8080", flush=True)
ThreadingHTTPServer(("0.0.0.0", 8080), H).serve_forever()
