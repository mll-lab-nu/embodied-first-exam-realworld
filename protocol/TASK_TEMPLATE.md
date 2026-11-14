# 任务模板

每个任务一个文件夹：`tasks/<benchmark>/<任务>/`。

## 三层

AI 的 prompt 和现场 SOP 都由三层拼成，每层只有一个来源：

| 层 | 文件 | 内容 | 谁写 | 能改什么 |
|---|---|---|---|---|
| 任务 | `template/task.md`、`template/SOP.md` | 目标、成功判定、现场步骤 | 项目组 | 各实验室相同 |
| 场地 | `sites/<实验室>.json` | 场景尺寸、物体规格、相机安放、机器人补充说明 | 实验方填，项目组审 | 只能填 `site_schema.json` 列出的项，在允许范围内 |
| 机器人 | 机器人服务的 `/spec` | 接口、关节、相机、坐标系 | 自动 | — |

- **`site_schema.json`**（JSON Schema）列出可变的项：类型、单位、范围、说明。标 `(prompt)` 的项会写进 AI 的 prompt。
- **`x-checks`**：项与项之间的约束，比如"杯子要能罩住方块"。
- **模板**：用 `{{ blocks.spacing_mm / 10 }}` 这样的占位符读取场地文件。
- **成绩**：按"任务 × 场地"分开报告。

```bash
# 实验方自查场地文件
python3 tools/make_task.py tasks/<任务> --site tasks/<任务>/sites/<实验室>.json
# 生成该实验室可直接运行的任务：prompt、SOP、白名单里的机器人地址，以及记录下来的场地文件和 /spec
python3 tools/make_task.py tasks/<任务> --site ... --spec-url http://<机器人电脑>:8000/spec --out <目录>
# 仓库里的 SOP.md 和 instruction.md（参考场地 + 测试台的 /spec）
python3 tools/make_task.py tasks/<任务> --site tasks/<任务>/sites/reference.json --spec testbed/spec.json --in-place
```

## 文件夹

| 文件 | 内容 |
|---|---|
| `README.md` | 概览：基本信息、任务、AI 设置、SOP 目录、文件表（手写） |
| `template/task.md` | 给 AI 的任务说明模板（英文），固定 3 节：Task、Scene、Success |
| `template/SOP.md` | 现场 SOP 模板，固定 5 节（见下） |
| `site_schema.json` | 场地文件能填的项 |
| `sites/reference.json` | 参考场地；各实验室的场地文件也放在 `sites/` |
| `SOP.md`、`instruction.md` | 参考场地的生成结果，**不手改** |
| `service.json` | 机器人服务读取的任务参数：时限、步数、重试次数、给 AI 的相机、是否允许对话 |
| `task.toml`、`environment/`、`tests/` | Harbor 配置：只有 AI 容器，用 `SIM_URL` 连机器人电脑；评分步骤只标记"待评分" |
| `files/` | 布置图、打印件、3D 打印模型、评分工具 |

## README.md

```markdown
# <任务名>（真机）

| 项目 | 内容 |
|---|---|
| 仿真任务 | `<EFE 任务名>` |
| 参考机器人 | <型号> |
| 执行方式 | 等待式 / 实时式 |
| 状态 | 草稿 / 试点 / 正式 |

## 任务
AI 要做什么，分步列出。

## AI 设置
| 时限 | 步数上限 | 重试 | 动作 | 给 AI 的相机 | 与操作员对话 |

## 场地
可变的项，以及参考场地的取值。

## 现场操作
SOP.md 的 5 节，各附链接。

## 文件
本文件夹的文件表。
```

## SOP.md 的 5 节

```markdown
# <任务名>（真机）· 现场 SOP

## 1. 场景
布置图；坐标系；每个物体的位置和误差；初始摆法（IC）表。

## 2. 机器人与相机
机械臂型号、安装位置、初始位姿；给 AI 的相机（名称、安装、位置）；裁判相机（位置、拍什么）；灯光。

## 3. 物料
| 物品 | 数量 | 规格 | 怎么做 / 买 |

## 4. 成功判定
按顺序核对的状态表；判失败的情形；评分员看什么（录像或关节轨迹）。

## 5. 复位
每次实验前把场景摆回初始状态的步骤。
```

## instruction.md 的各节

| 节 | 来源 |
|---|---|
| Task、Scene、Success | `template/task.md` + 场地文件 |
| Rules | `/spec`：步数、控制周期、重试 |
| Robot API | `/spec`：可用接口、限制 |
| This robot | `/spec`：关节、状态、相机、坐标系 |
| External material、Resources、Time limit | 固定文字 + `task.toml` 的容器资源 + 时限 |
