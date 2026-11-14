# Embodied First Exam · 真机实验（私有）

在真实机器人上评测 AI 编程助手（Claude Code、Codex 等）：AI 在规定时间内自己写程序，通过机器人服务控制机器人完成任务。
接口、工具和任务说明与 EFE 仿真的标准模式一致，只是把模拟器换成真机。

- [protocol/SOP.md](protocol/SOP.md)：通用操作流程，所有任务共用。
- [protocol/TASK_TEMPLATE.md](protocol/TASK_TEMPLATE.md)：任务 README 的标准格式。
- `tasks/<benchmark>/<任务>/`：一个文件夹是一个真机实验。
  - `README.md`：这个任务的 SOP，给现场人员看。
  - `instruction.md`：AI 收到的任务说明。
  - 其余文件：Harbor 运行配置和附件。
- `reference/`：机器人服务和转发容器的参考实现。

| 任务 | 机器人 | 状态 |
|---|---|---|
| [robodojo-cover-blocks-real](tasks/robodojo/robodojo-cover-blocks-real/README.md) | 双臂 ARX X5 | 示例，草稿 |

本仓库不公开。模型密钥、口令不得写进仓库或任何上传的记录。
