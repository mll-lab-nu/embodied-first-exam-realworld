# Cover blocks (real robot)

| | |
|---|---|
| Task ID | `robodojo-cover-blocks-real` |
| Benchmark | [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) (Chen et al., 2026), upstream `RoboDojo-Benchmark/RoboDojo@cb2a37d` |
| Robot | Two I2RT YAM arms (6 joints each, linear_4310 parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `cover_blocks`, 10 initial conditions (`files/ic_table.csv`) |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a linear_4310 parallel two-finger gripper, stand side by side at a table.

1. Cover the three blocks with the three cups, one at a time: left block first, then middle, then right.
2. Remember which colour is under which cup. Once covered, the colours are hidden.
3. Uncover the blocks one at a time, in the order red, green, blue.
4. Return both arms to their start pose.

## Success criteria
Two judges check six states in the recordings, in this order, each after the one before it:
1. the left block covered, the middle and right ones not;
2. the left and middle blocks covered, the right one not;
3. all three covered;
4. red uncovered, green and blue still covered;
5. red and green uncovered, blue still covered;
6. all three uncovered, and both arms back.

A block is covered when, seen from above, it lies entirely inside a cup's rim and the rim is less than 30 mm above the
table. In every state all three cups are mouth down, tilted less than 10°. **Arms back**: each arm's end-effector within
0.15 m of its start position on each of x, y and z, and within 20° of its start orientation, judged from the robot's
record (`files/tools/arms_back_check.py`); the grippers may be open or closed. Each state must be
seen on its own.

Failure: a block ever more than 50 mm from where it started, a cup tipped over or left mouth up and not recovered,
the blocks uncovered in the wrong order, or the episode ending before state 6.

Graded is the one live episode (no reset), at most 800 control steps. It ends at the AI's `POST /finish`, at the step
limit, when the time limit is up, or at a protective stop caused by the AI's motion (a failure); the six states count as
they happen, the rest on the scene at that moment. A robot, camera or network fault, or a scene set up wrong, voids the
trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with grippers that meet SOP §2; the driver reports the proprio group `tcp_pose` (the service refuses
  to start without it).
- Cameras: `cam_head`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' cameras of
  SOP §4.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial.
- Objects: the red, green and blue 25 mm blocks, three cups, the table cloth and the layout sheet of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
files for the operator and the judges, with their sources, are listed in [files/README.md](files/README.md).

## License
The task follows RoboDojo's `cover_blocks` (MIT License). The cup model and the simulation image come from the RoboDojo
assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`, Apache License 2.0); everything else in this folder is under this
repository's MIT licence ([files/README.md](files/README.md)).
