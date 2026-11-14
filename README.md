# Embodied First Exam · 真机实验（私有）

在真实机器人上评测 AI 编程助手（Claude Code、Codex 等）：AI 在规定时间内自己写程序，通过 HTTP 接口控制机器人完成任务。

整体只有两件事要定好：
1. **机器人电脑上跑什么服务**：[protocol/ROBOT_API.md](protocol/ROBOT_API.md) 定义的 4 个接口：`/spec`、`/observe`、`/submit`、`/finish`。
2. **AI 怎么知道接口**：`tools/make_instruction.py` 把任务内容和机器人的 `/spec` 拼成 `instruction.md`，作为 AI 的 prompt。

## 目录

| 路径 | 内容 |
|---|---|
| [protocol/SOP.md](protocol/SOP.md) | 通用操作流程：系统组成、控制台、实验步骤、评分 |
| [protocol/ROBOT_API.md](protocol/ROBOT_API.md) | 机器人服务接口规范 |
| [protocol/TASK_TEMPLATE.md](protocol/TASK_TEMPLATE.md) | 任务 README 和任务文件夹的标准格式 |
| `robot_service/` | 现成的机器人服务：<br>• `service.py`：接口 + 操作员控制台<br>• `driver.py`：实验方要实现的驱动类<br>• `conformance.py`：接口合格测试<br>• `fake_driver.py`：最简单的驱动示例 |
| `agent_side/` | AI 主机这一侧：<br>• `rw_client.py`：AI 容器里的客户端<br>• `agent_watch.py`：让控制台看到 AI 容器<br>• `hooks/`：把操作员消息送进模型上下文 |
| `tools/make_instruction.py` | 生成 AI 的 prompt |
| `testbed/` | 测试台：用 MuJoCo 搭的"假真机"，验证整条 pipeline |
| `tasks/<benchmark>/<任务>/` | 一个文件夹是一个真机实验，`README.md` 是给现场人员的 SOP |

| 任务 | 机器人 | 状态 |
|---|---|---|
| [robodojo-cover-blocks-real](tasks/robodojo/robodojo-cover-blocks-real/README.md) | 双臂 ARX X5 | 示例，草稿 |

本仓库不公开。模型密钥、口令不得写进仓库或任何上传的记录。
