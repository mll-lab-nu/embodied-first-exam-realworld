# 测试台：假真机

用 MuJoCo 搭的盖方块场景，冒充一台机器人电脑，用来在没有真机时跑通整条 pipeline。

- 它跑的是**同一个** `robot_service/service.py`，只是驱动换成了仿真（`mujoco_cover_blocks/driver.py`）。
- AI 容器、Harbor 任务、prompt 都和真机实验完全一样，AI 分不出区别。
- 真机部署时把这里的驱动换成实验方自己的驱动即可，其余不变。

| 文件 | 内容 |
|---|---|
| `mujoco_cover_blocks/` | 仿真场景（双臂、三方块、三杯子、三相机 + 两台裁判相机）和驱动 |
| `robot_pc.sh` | 启动假机器人电脑：AI 接口 `172.17.0.1:18000`，控制台 `127.0.0.1:18080` |
| `test_agent.py` | 脚本化的测试 agent：只用公开接口看、动、结束，不解任务 |
| `spec.json` | 测试台的 `/spec`，用来生成仓库里的 `instruction.md` |
| `run_pipeline.sh` | 一键：启动假机器人电脑 → 按"复位完成" → `make_task.py` 生成部署任务（场地文件默认参考场地，`RW_SITE=` 可换）→ Harbor 跑 → 显示记录 |

## 用法

```bash
docker build -t rw-testbed-mujoco:local testbed/mujoco_cover_blocks   # 只在本机，不上传
testbed/run_pipeline.sh                                              # 测试 agent（Harbor oracle）
RW_AGENT=claude-code RW_MODEL=<模型> testbed/run_pipeline.sh          # 换成真的 AI
```

- 控制台：`ssh -L 18080:127.0.0.1:18080 <主机>`，浏览器打开 `http://127.0.0.1:18080/?token=<口令>`，口令在 `testbed/trials/.console_token`。
- 实验记录写在 `testbed/trials/<实验编号>/`，Harbor 结果在 `testbed/runs/<实验编号>/jobs/`，两者都不进仓库。
- 只测接口：`robot_service/conformance.py --url http://172.17.0.1:18000`。
- Harbor 开网络白名单前会跑一次 30 秒的内核探测；主机很忙时探测超时，会报 "allowlist is not supported"，重跑即可。
