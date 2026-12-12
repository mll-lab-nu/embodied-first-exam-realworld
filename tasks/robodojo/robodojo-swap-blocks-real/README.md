# Swap blocks (real robot)

| | |
|---|---|
| Task ID | `robodojo-swap-blocks-real` |
| Benchmark | [RoboDojo](https://github.com/RoboDojo-Benchmark/RoboDojo) (Chen et al., 2026), upstream `RoboDojo-Benchmark/RoboDojo@cb2a37d` |
| Robot | Two I2RT YAM arms (6 joints each, linear_4310 parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `swap_blocks`, 10 initial conditions (`files/ic_table.csv`) |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a linear_4310 parallel two-finger gripper, stand side by side at a table.

Two identical red blocks stand on two of three mats; the third mat is empty. Swap the two blocks, using the empty mat
as a parking spot, and press the button after each move:
1. Pick up one block and put it on the empty mat. Press the button.
2. Pick up the other block and put it on the mat the first block came from. Press the button.
3. Pick up the first block from the parking mat and put it on the mat the second block came from. Press the button.
4. Return both arms to their start pose.

Either block may go first.

## Success criteria
Two judges check the recordings and the button's switch log, in this order, each item after the one before it:
1. move 1: one block on the empty mat, the other still on its start mat;
2. press 1, after move 1 and before move 2 starts;
3. move 2: the other block on the first block's start mat, the first still on the parking mat;
4. press 2, after move 2 and before move 3 starts;
5. move 3: the first block on the second block's start mat: the blocks are swapped;
6. press 3, after move 3;
7. at the end: the blocks swapped, the button up, both arms back.

**On a mat**: resting on it, its centre within 22 mm of the mat's centre horizontally. **A move**: the block lifted
clear, its bottom at least 30 mm above the mat it leaves, then set down on another mat; a block pushed or slid makes
no move. **A press**: a `down` row in the button's log; every press counts, wherever it happens. **Arms back**: each
arm's end-effector within 0.15 m of its start position on each of x, y and z, and within 20° of its start orientation,
judged from the robot's record (`files/tools/arms_back_check.py`); the grippers may be open or closed.
`files/tools/swap_check.py` lists the moves, the presses and the end state for the judges.

Failure: a fourth press; a press out of order (before its move is done, or two presses between moves); a block falls
off the table, or a mat or the button is torn loose; or item 7 not reached when the episode ends. A trial whose
button log proves nothing (no press logged and the logger's test presses missing) is void.

Graded is the one live episode (no reset), at most 700 control steps. It ends at the AI's `POST /finish`, at the step
limit, when the time limit is up, or at a protective stop caused by the AI's motion (a failure); items 1 to 6 count as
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
- Objects: two 35 mm blocks, three mats, the push button with its logger (`files/tools/press_button/`,
  `files/tools/press_logger.py`) and the layout sheet of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
files for the operator and the judges, with their sources, are listed in [files/README.md](files/README.md).

## License
The task follows RoboDojo's `swap_blocks` (MIT License). The layouts, the object sizes and the simulation image come
from the RoboDojo assets (Hugging Face `RoboDojo-Benchmark/RoboDojo`, Apache License 2.0); everything else in this
folder is under this repository's MIT licence ([files/README.md](files/README.md)).
