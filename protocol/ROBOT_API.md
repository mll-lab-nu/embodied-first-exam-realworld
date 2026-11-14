# 机器人服务接口（efe-robot/1）

实验方在机器人电脑上跑一个 HTTP 服务，端口 8000。AI 容器直接访问它，中间没有别的程序。

接口只有 4 个必需的：

| 接口 | 必需 | 作用 |
|---|---|---|
| `GET /spec` | 是 | 机器人说明 |
| `POST /observe` | 是 | 取图像和机器人状态 |
| `POST /submit` | 是 | 执行一段关节目标 |
| `POST /finish` | 是 | AI 宣布结束 |
| `POST /reset` | 允许重试的任务 | 重新开始 |
| `GET /message`、`POST /message` | 辅助实验 | 和操作员对话 |
| `POST /kinematics` | 可选 | 正逆运动学 |

两种部署方式，任选其一：
- **A. 用我们的现成服务**（推荐）：`robot_service/service.py`。实验方只写一个驱动类（`robot_service/driver.py`），提供读关节、发关节目标、取图像三件事。下面的规则、记录和操作员控制台都已经实现。
- **B. 自己实现**：照本文写，最后用 `robot_service/conformance.py` 测试，全部通过即合格。

所有请求和返回都是 JSON。图像是 base64 编码的 JPEG。长度单位米，角度单位弧度，四元数顺序 `[w, x, y, z]`。

## 1. 接口

### `GET /spec`

返回机器人说明，内容在一次实验中不变。AI 读它来知道怎么控制机器人，`instruction.md` 也由它生成（第 4 节）。

```json
{
  "api": "efe-robot/1",
  "robot": "arx-x5-bimanual",
  "control_hz": 25,
  "execution": "wait",
  "action": {"type": "joint_position",
             "names": ["left_joint1", "...", "left_gripper", "right_joint1", "...", "right_gripper"],
             "lo": [-3.1, "..."], "hi": [3.1, "..."], "vmax": [2.0, "..."],
             "units": "rad; gripper 1 = open .. 0 = closed"},
  "state": {"names": ["left_joint1", "...", "left_link6_x", "..."],
            "groups": {"joint_pos": [0, 14], "tcp_pose": [14, 14]}},
  "cameras": {"cam_head": {"width": 640, "height": 480, "intrinsics": [[288.1, 0, 320], [0, 288.1, 240], [0, 0, 1]],
                           "mount": {"type": "static", "world_to_camera": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]]}},
              "cam_left_wrist": {"...": "...", "mount": {"type": "link", "link": "left_link6", "link_to_camera": [["..."]]}}},
  "world": "x right (from the left arm to the right arm), y forward, z up; table top z = 0.765 m; ...",
  "limits": {"time_s": 3600, "steps": 800, "max_chunk_s": 10, "max_images_per_call": 600},
  "resets": 0,
  "endpoints": ["/spec", "/observe", "/submit", "/finish", "/kinematics"]
}
```

- `execution`：`wait` 表示 `/submit` 执行完才返回，两次请求之间机器人停在最后的目标；`realtime` 表示立即返回（只用于动态任务）。
- `state.groups`：每组 `[起始列, 列数]`，可加第三项写单位。
- `world_to_camera` 是 3×4 矩阵，OpenCV 相机坐标系。腕部相机的位姿随手臂变化，每帧单独给出。

### `POST /observe`

```json
请求  {"cameras": ["cam_head"], "seconds": 0, "fps": 10}
返回  {"frames": [{"t": 12.3, "step": 40, "state": [...], "images": {"cam_head": "<base64 jpeg>"},
                   "camera_poses": {"cam_left_wrist": [[...3x4 world_to_camera...]]}}],
       "state": [...], "episode": {...}}
```

- `seconds = 0`：只取当前一帧，不消耗步数。
- `seconds > 0`：机器人保持不动，按 `fps` 录这段时间，消耗 `seconds × control_hz` 步。

### `POST /submit`

```json
请求  {"actions": [[...14 values...], ...], "dt": 0.04, "cameras": ["cam_head"], "fps": 10}
返回  {"executed_rows": 25, "clipped": [[row, column], ...], "stopped": null, "frames": [...], "state": [...], "episode": {...}}
```

- 每行是一组关节目标，行与行间隔 `dt` 秒。`dt` 须是控制周期的整数倍；服务在相邻两行之间按控制周期线性插值。
- 第一行从当前目标出发。
- 超出 `lo`/`hi` 的值截断到限位后执行，在 `clipped` 里列出。
- 某一步会超速或离开安全区时，从那一步起不再执行：`stopped` 写明原因，前面的照常执行。
- `frames` 是执行过程中按 `fps` 录的帧。

### `POST /finish`

`{}` → `{"ok": true, "episode": {...}}`。实验到此结束，以当前状态评分；之后所有 `/submit`、`/finish`、`/reset` 返回 409。

### `POST /reset`（只用于允许重试的任务，`spec.resets > 0`）

- 机器人回到初始位姿，操作员重新摆放场景并按"复位完成"，然后返回新的初始帧（格式同 `/observe`）。
- 等待期间时间照常计。
- 次数用完时返回 400。

### `GET /message?since=<id>`、`POST /message`（辅助实验）

- `GET`：返回操作员发来、编号大于 `since` 的消息：`{"messages": [{"id", "t", "text"}]}`。
- `POST {"text": "..."}`：AI 给操作员发消息，显示在控制台上。
- 每个接口的返回里都带 `operator_messages`，列出还没送达的操作员消息。

### `POST /kinematics`（可选）

- 正运动学：`{"fk": [q...]}` → `{"poses": {"left_link6": [x, y, z, qw, qx, qy, qz], ...}}`
- 逆运动学：`{"ik": {"link": "left_link6", "pose": [...7...], "seed": [q...]}}` → `{"ok": true, "q": [...]}`

### `episode` 字段（每个返回都带）

```json
{"steps_used": 120, "steps_left": 680, "time_left_s": 3012.5, "done": false, "reason": null, "resets_left": 0}
```

`reason`：`finish`、`time_limit`、`step_limit`、`fault: ...`、`operator_fail`、`void`。

### 错误

| 状态码 | 含义 |
|---|---|
| 400 | 请求格式错误；什么都不执行，`{"error": "..."}` 说明原因 |
| 409 | 实验已结束 |
| 503 | 操作员还没按"复位完成"，请稍后重试 |

## 2. 服务必须做到

1. **不给答案。** 不返回物体位置，不提示是否成功。AI 只拿得到 `/spec` 里列出的相机和机器人自身状态。
2. **安全。** 截断超限的值；拒绝超速、离开安全区的动作；控制器报保护停止或碰撞时，本次实验结束（`fault`）。
3. **计时。**
   - AI 的时间从它第一次请求开始算。
   - 时间到、步数用完或 `/finish` 时实验结束，机器人停下保持。
   - 两次请求之间机器人保持最后的目标。
4. **记录。** 每次实验一个文件夹，内容如下：

   | 文件 | 内容 |
   |---|---|
   | `calls.jsonl` | 每次请求 |
   | `trajectory.csv` | 每个控制周期的目标和实测关节角 |
   | `events.jsonl` | 按钮、消息、故障、开始和结束 |
   | `video/<相机>.mjpeg` | 全部相机全程录像，包括裁判相机 |
   | `final.json` | 结束原因、用掉的步数和时间、干预次数 |

5. **一次实验启动一次服务。** 每次实验用新的实验编号启动服务。服务启动后先等操作员按"复位完成"，在此之前动作接口返回 503。

## 3. 用现成服务部署（方式 A）

```bash
python3 robot_service/service.py \
  --driver my_robot_driver:MyDriver --driver-args '{"ip": "192.168.1.10"}' \
  --task tasks/robodojo/robodojo-cover-blocks-real/service.json \
  --trial T-0001 --data /data/trials \
  --console-token <口令>
```

- 8000 端口：给 AI 的接口。
- 8080 端口：操作员控制台，要口令。只对实验方局域网开放，不对 AI 主机开放。
- 任务参数（时限、步数、重试次数、给 AI 的相机）在任务的 `service.json` 里。

驱动类要实现的方法：

| 方法 | 作用 |
|---|---|
| `info()` | 关节名、限位、最大速度、初始位姿、控制频率、相机内外参、裁判相机名 |
| `read()` | 当前实测关节角和状态，以及控制器报的故障 |
| `command(q)` | 设置这个控制周期的关节目标，不阻塞 |
| `hold()` | 停在当前位置 |
| `images(names)` | 拍一帧 |
| `link_pose(link)` | 腕部相机所在连杆的位姿 |
| `fk(q)`、`ik(...)` | 可选，提供后才有 `/kinematics` 和安全区检查 |

驱动自己要有看门狗：0.5 秒内既没收到 `command()` 也没收到 `heartbeat()`，就让机器人停下。

## 4. AI 的 prompt

AI 收到的 `instruction.md` 由 `tools/make_task.py` 生成，分三层，格式见 [TASK_TEMPLATE.md](TASK_TEMPLATE.md)：
- **任务**：任务目标和成功判定，所有实验室相同；
- **场地**：实验室填的场地文件，只能填任务声明的项；
- **机器人**：本服务的 `/spec`，自动生成接口用法、关节、相机和限位。

```bash
python3 tools/make_task.py tasks/<任务> --site tasks/<任务>/sites/<实验室>.json --spec-url http://<机器人电脑>:8000/spec --out <输出目录>
```

AI 容器里有 `rw_client.py`，几行代码即可调用；不用它也可以直接发 HTTP 请求。任务的 `docker-compose.yaml` 用 `SIM_URL=http://<机器人电脑>:8000` 告诉 AI 地址。
