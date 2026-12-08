# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to make the cup, the channel with its side adapter, the basin and its stand, how to set the riser, how to mount each tool on its YAM gripper, and the operator's acceptance checks | made for this task |
| `tools/d05_record_check.py` | judging tool: the cup's centre, the channel's frame and its outlet end computed from the two arms' recorded TCP poses (positions, speeds, tilts at the moments the judges give, and how far the channel turned between two moments), the first motion and the deadline as video frames | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases (the right one on its riser), cup with the ball and channel at the start, basin, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task (Panda Dynamic Scenes D05) on two YAM arms |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D05, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model from
  [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License).
