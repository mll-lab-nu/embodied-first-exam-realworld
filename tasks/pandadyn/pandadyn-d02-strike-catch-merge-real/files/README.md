# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to make the paddle, the cup, the lanes with their gates, the release box and start button and the basin, how to mount each tool on its YAM gripper, and the operator's acceptance checks | made for this task |
| `tools/d02_release_box.ino` | Arduino sketch of the release box: opens gate 1 0.25 s and gate 2 3.83 s after the start button is pressed, once per arming | made for this task |
| `tools/d02_record_check.py` | judging tool: the paddle's and the cup's centres, speeds and tilts computed from the two arms' recorded TCP poses, the first motion and the deadline as video frames, how far the cup moved between two moments | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases, paddle and cup at the start, lanes, gates and balls, start button, basin, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task (Panda Dynamic Scenes D02) on two YAM arms |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D02, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model from
  [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License).
