# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to make the paddles, the puck on its ball units, the posts, the rail, the backstop and the bank board with its belt drive, how to mount each paddle on its YAM gripper, and the operator's acceptance checks | made for this task |
| `tools/d06_bank_drive.ino` | Arduino sketch for the bank board's drive: homes, then runs the board's sine motion while its switch is on | made for this task |
| `tools/d06_record_check.py` | judging tool: the paddles' centres, speeds and turns computed from the two arms' recorded TCP poses at the moments the judges give, the first motion and the deadline as video frames | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, paddles and puck at the start, post wall and its gaps, side rail, backstop, goal line, the bank board's stroke and its drive, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task (Panda Dynamic Scenes D06) on two YAM arms |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D06, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model from
  [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License).
