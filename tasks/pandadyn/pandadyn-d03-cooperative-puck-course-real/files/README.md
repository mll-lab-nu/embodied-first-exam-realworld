# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to make the paddles, the puck on its ball units, the posts, the rail and the backstop, how to mount each paddle on its YAM gripper, and the operator's acceptance checks | made for this task |
| `tools/d03_record_check.py` | judging tool: the paddles' centres, speeds and tilts computed from the two arms' recorded TCP poses at the moments the judges give, the first motion and the deadline as video frames | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, paddles and puck at the start, posts and their gaps, side rail, backstop, goal line, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task (Panda Dynamic Scenes D03) on two YAM arms |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D03, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model from
  [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License).
