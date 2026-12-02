#!/usr/bin/env python3
"""The MCP server efe-robot (agent_side/efe_mcp/server.py) against the robot service with the fake robot, on
127.0.0.1 (scripts/check_repo.sh runs it): the MCP handshake and tool list, every tool (spec, observe with last_s and
an inline image, submit with rows, from a file and as a hold chunk, kinematics, reset, finish), a refused call, a call
answered as pending and collected with observe(operation), and the end of the episode. No hardware, no network.

  python3 agent_side/test_mcp.py [--data DIR]

Prints PASS/FAIL per check; exit code 0 when all pass."""
import argparse, json, os, subprocess, sys, tempfile, threading, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "robot_service"))
from test_end_paths import Run, check, wait, R  # noqa: E402   (the fake robot's trial on a free port)


class Client:
    """The server as a harness starts it: stdio, newline-delimited JSON-RPC."""

    def __init__(self, url, work, manifest, max_block=45):
        env = {**os.environ, "ROBOT_URL": url, "EFE_MCP_WORKSPACE": work, "EFE_MCP_LOG": os.path.join(work, "mcp.jsonl")}
        self.p = subprocess.Popen([sys.executable, os.path.join(HERE, "efe_mcp", "server.py"), "--manifest", manifest,
                                   "--max-block-s", str(max_block)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL, env=env, text=True)
        self.n = 0

    def rpc(self, method, params=None):
        self.n += 1
        self.p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": self.n, "method": method, "params": params or {}}) + "\n")
        self.p.stdin.flush()
        return json.loads(self.p.stdout.readline())

    def tool(self, name, **args):
        res = self.rpc("tools/call", {"name": name, "arguments": args})["result"]
        return json.loads(res["content"][0]["text"]), res

    def close(self):
        self.p.stdin.close(); self.p.wait(10)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", help="where the test trials are written (default: a temporary folder)")
    a = ap.parse_args()
    data = a.data or tempfile.mkdtemp(prefix="mcp-"); os.makedirs(data, exist_ok=True)
    work = os.path.join(data, "app"); os.makedirs(work, exist_ok=True)
    manifest = os.path.join(data, "manifest.json")
    json.dump({"manifest": "efe-mcp-manifest/1", "kind": "rw", "tools": ["spec", "observe", "submit", "finish",
                                                                          "reset", "kinematics"]}, open(manifest, "w"))

    print("\n-- the tools, one by one")
    t = Run(data, resets=1)
    c = Client(t.url, work, manifest)
    init = c.rpc("initialize", {"protocolVersion": "2025-06-18"})["result"]
    check("initialize: server efe-robot", init["serverInfo"]["name"] == "efe-robot", init)
    names = [x["name"] for x in c.rpc("tools/list")["result"]["tools"]]
    check("tools/list: the manifest's tools", names == ["spec", "observe", "submit", "finish", "reset", "kinematics"], names)
    s, _ = c.tool("spec")
    check("spec: inline and as a file", s.get("spec", {}).get("protocol") == "eai-standard/3.0" and os.path.isfile(s["spec_file"]))
    spec = s["spec"]; cam = spec["default_cameras"][0]; D = spec["action_types"]["joint_position"]["dim"]
    o, raw = c.tool("observe", cameras=[cam], inline_cameras=[cam])
    png = o.get("parts", {}).get(f"last/{cam}", {}).get("file", "")
    check("observe: meta, the image as a .png, an inline image", "meta" in o and png.endswith(".png") and os.path.isfile(png)
          and raw["content"][1]["type"] == "image", o)
    q = o["meta"]["proprio"]["now"][:D]
    sub, _ = c.tool("submit", type="joint_position", actions=[q] * 5, cameras=[cam], video_fps=5)
    check("submit rows: executed, frames as .npy", sub["meta"].get("executed_rows") == 5 and "proprio" in sub["parts"], sub.get("meta"))
    np.save(os.path.join(work, "rows.npy"), np.asarray([q] * 3))
    sub, _ = c.tool("submit", type="joint_position", actions_file="rows.npy", cameras=[])
    check("submit actions_file", sub.get("meta", {}).get("executed_rows") == 3, sub)
    h, _ = c.tool("submit", type="joint_position", interpolate="hold", seconds=0.4, cameras=[])
    check("submit hold chunk", h.get("meta", {}).get("hold") is True and h["meta"]["duration_s"] > 0, h)
    o, _ = c.tool("observe", cameras=[cam], last_s=1.0)
    check("observe last_s: several frames", len(o.get("parts", {}).get("frame_step", [])) > 1, o.get("parts", {}).keys())
    bad, raw = c.tool("observe", fields={"seconds": 1})
    check("observe with seconds: refused, names the hold chunk", raw["isError"] and "hold" in bad["error"], bad)
    bad, raw = c.tool("submit", type="joint_position", actions=[[0.0] * (D + 1)])
    check("submit with a wrong row: the service's 400 as an error", raw["isError"], bad)
    k, _ = c.tool("kinematics", body={"op": "fk", "q": q})
    check("kinematics fk", k.get("ok") is True and k.get("poses"), k)
    def operator():                                       # the operator rebuilds the scene and presses Reset done
        wait(lambda: t.status()["scene_ready"] is False, 30); time.sleep(0.3); t.T.operator("reset_done")
    threading.Thread(target=operator, daemon=True).start()
    rs, _ = c.tool("reset", cameras=[cam])
    check("reset: the new episode's first frame", rs.get("meta", {}).get("episode") == 2 and f"last/{cam}" in rs.get("parts", {}), rs)
    f, _ = c.tool("finish")
    check("finish: ok", f.get("ok") is True, f)
    e, raw = c.tool("submit", type="joint_position", interpolate="hold", seconds=0.1)
    check("after finish: episode_over, not an error", e.get("episode_over") is True and not raw["isError"], e)
    log = [json.loads(x) for x in open(os.path.join(work, "mcp.jsonl"))]
    check("call log: one line per tool call", len(log) == 12 and log[0]["tool"] == "spec", len(log))
    c.close(); t.api.shutdown()

    print("\n-- a call still running: pending, then observe(operation)")
    t = Run(data)
    c = Client(t.url, work, manifest, max_block=1)
    c.tool("spec")
    p, _ = c.tool("submit", type="joint_position", interpolate="hold", seconds=3.0, cameras=[])
    check("a 3 s hold with a 1 s block: pending with an operation id", p.get("pending") is True and p.get("operation"), p)
    busy, raw = c.tool("observe", cameras=[])
    check("a call meanwhile: not sent", raw["isError"] and busy.get("sent") is False, busy)
    got = p
    for _ in range(10):
        got, _ = c.tool("observe", operation=p["operation"])
        if not got.get("pending"):
            break
    check("observe(operation): the hold's own answer", got.get("meta", {}).get("hold") is True, got)
    c.close(); t.api.shutdown()

    print(f"\n{sum(R)}/{len(R)} checks passed")
    sys.exit(0 if all(R) else 1)


if __name__ == "__main__":
    main()
