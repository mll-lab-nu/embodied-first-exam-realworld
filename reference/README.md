# 参考实现

| 目录 | 内容 | 状态 |
|---|---|---|
| `relay/relay.py` | 转发容器（Harbor 服务 `sim`）：把 8000 端口的请求原样转给机器人电脑，不转发 `/admin/*`；`relay.py end` 结束实验并取回记录 | 可用，已用假机器人服务测过 |
| `poc/` | 机器人一侧的原型，单机 CPU 可跑（`./run_poc.sh`）：<br>• `sim/server.py`：机器人服务，内含安全预检、开局核验、急停归因<br>• `bridge/bridge.py`：桩机器人，带限位、看门狗、急停锁存<br>• `monitor/monitor.py`：操作员控制台原型，有画面、事件、暂停、急停和消息<br>• `agent/agent_demo.py`：一个会解题的 agent | 原型 |

还没做：
- 机器人服务的 `/message`、`/admin/end`、`/admin/records`；
- 客户端的 `r.say()` 和 `r.messages()`；
- 控制台里的 AI 容器监看：读取 Harbor agent 日志；
- 把操作员消息送进模型上下文的 hook；
- 接口测试脚本。
