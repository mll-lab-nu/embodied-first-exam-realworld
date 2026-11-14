# 盖方块（真机）

| 项目 | 内容 |
|---|---|
| 仿真任务 | `robodojo-cover-blocks-i00-standard`（RoboDojo `cover_blocks`） |
| 参考机器人 | 双臂 ARX X5 |
| 执行方式 | 等待式（`/submit` 执行完才返回） |
| 状态 | 草稿 |

## 任务

桌上有红、绿、蓝三个方块排成一排，每个方块前面倒扣一个杯子。AI 要：
1. 从左到右，用杯子依次盖住三个方块；
2. 记住每个杯子下面的颜色（盖上后就看不见了）；
3. 按红、绿、蓝的顺序逐个揭开；
4. 双臂回到初始位置。

## AI 设置

| 项目 | 取值 |
|---|---|
| 时限 | 60 分钟 |
| 步数上限 | 800 步（1 步 = 40 ms，共 32 s 的机器人动作） |
| 重试 | 0 次（不能 `/reset`） |
| 动作 | 14 个关节目标：左臂 6 关节 + 左夹爪 + 右臂 6 关节 + 右夹爪 |
| 给 AI 的相机 | `cam_head`、`cam_left_wrist`、`cam_right_wrist` |
| 与操作员对话 | 不允许（正式实验） |

这些参数在 `service.json` 里，机器人服务启动时读取。

## 场地

实验室能改的项（尺寸、相机、机械臂型号等）、允许范围和参考值见 [sites/reference.md](sites/reference.md)，其余部分各实验室相同。

## 现场操作

见 [SOP.md](SOP.md)：
1. [场景](SOP.md#1-场景)：坐标系、物体位置、10 种初始摆法
2. [机器人与相机](SOP.md#2-机器人与相机)
3. [物料](SOP.md#3-物料)
4. [成功判定](SOP.md#4-成功判定)
5. [复位](SOP.md#5-复位)

## 文件

| 文件 | 内容 |
|---|---|
| `template/task.md`、`template/SOP.md` | 给 AI 的任务说明（英文）和现场 SOP 的模板 |
| `sites/` | 场地表：参考场地 `reference.md`，各实验室一份 |
| `site_schema.json` | 场地表的定义（给工具用） |
| `SOP.md`、`instruction.md` | 参考场地的 SOP 和 AI 的 prompt，**生成，不手改**（用测试台的 `/spec`）。各实验室用 `tools/make_task.py` 生成自己的一份 |
| `service.json` | 机器人服务读取的任务参数 |
| `task.toml`、`environment/`、`tests/` | Harbor 配置：AI 容器用 `SIM_URL` 直连机器人电脑；评分步骤只标记"待评分" |
| `files/` | 布置图、打印件、3D 打印模型、评分工具 |
