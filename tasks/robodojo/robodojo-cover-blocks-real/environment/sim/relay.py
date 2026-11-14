#!/usr/bin/env python3
"""Relay container (Harbor service `sim`) for real-robot tasks.

  python3 relay.py serve   listen on :8000 and forward every request unchanged to the robot service ($RW_ROBOT_URL);
                           /admin/* is never forwarded (the admin token stays in this container)
  python3 relay.py end     collect hook: POST /admin/end, then GET /admin/records (a tar.gz) and unpack it into $RW_DATA

Env: RW_ROBOT_URL (e.g. http://192.168.1.20:8000), RW_ADMIN_TOKEN (from the runner's environment), RW_DATA (/data).
"""
import http.client, http.server, io, json, os, sys, tarfile, time, urllib.parse, urllib.request

ROBOT = os.environ.get("RW_ROBOT_URL", "http://robot:8000").rstrip("/")
TOKEN = os.environ.get("RW_ADMIN_TOKEN", "")
DATA = os.environ.get("RW_DATA", "/data")
HOP = {"connection", "keep-alive", "transfer-encoding", "te", "upgrade", "proxy-connection", "host", "content-length"}


class Relay(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _forward(self):
        if self.path.startswith("/admin"):
            return self._reply(404, b'{"error": "not found"}')
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else None
        u = urllib.parse.urlsplit(ROBOT)
        try:
            c = http.client.HTTPConnection(u.hostname, u.port or 80, timeout=3600)
            c.request(self.command, self.path, body, {k: v for k, v in self.headers.items() if k.lower() not in HOP})
            r = c.getresponse()
            data = r.read()
        except OSError as e:
            return self._reply(502, json.dumps({"error": f"robot service unreachable: {e}"}).encode())
        self._log(r.status, len(body or b""), len(data))
        self._reply(r.status, data, [(k, v) for k, v in r.getheaders() if k.lower() not in HOP])

    def _reply(self, code, data, headers=(("Content-Type", "application/json"),)):
        self.send_response(code)
        for k, v in headers:
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _log(self, code, n_in, n_out):
        with open(os.path.join(DATA, "relay_calls.jsonl"), "a") as f:
            f.write(json.dumps({"t": time.time(), "method": self.command, "path": self.path, "status": code,
                                "bytes_in": n_in, "bytes_out": n_out}) + "\n")

    do_GET = do_POST = do_PUT = do_DELETE = _forward

    def log_message(self, *a):
        pass


def admin(method, path):
    req = urllib.request.Request(ROBOT + path, method=method, headers={"Authorization": "Bearer " + TOKEN},
                                 data=b"{}" if method == "POST" else None)
    with urllib.request.urlopen(req, timeout=900) as r:
        return r.read()


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    if sys.argv[1:] == ["serve"]:
        http.server.ThreadingHTTPServer(("0.0.0.0", int(os.environ.get("RW_PORT", "8000"))), Relay).serve_forever()
    elif sys.argv[1:] == ["end"]:
        admin("POST", "/admin/end")                       # the robot service stops the robot and closes its records
        with tarfile.open(fileobj=io.BytesIO(admin("GET", "/admin/records")), mode="r:gz") as t:
            t.extractall(os.path.join(DATA, "records"), filter="data")
        print("records:", sorted(os.listdir(os.path.join(DATA, "records"))))
    else:
        sys.exit(__doc__)
