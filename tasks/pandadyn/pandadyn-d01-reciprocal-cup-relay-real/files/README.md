# Files for the operator and the judges

| File | Content | Source |
|---|---|---|
| `BUILD.md` | how to make the cups, the release holder and its start button, the cart and its drive, how to mount each cup on its YAM gripper, and the operator's acceptance checks | made for this task |
| `tools/d01_release_box.ino` | Arduino sketch of the release box: drops the ball 0.30 s after the start button is pressed, once per arming | made for this task |
| `tools/d01_cart_drive.ino` | Arduino sketch of the cart drive: homes the cart, then moves it x = −150 + 100 · sin(2π t / 15.7 s) mm while switched on | made for this task |
| `tools/d01_record_check.py` | judging tool: the cups' centres, speeds and tilts computed from the two arms' recorded TCP poses, the first motion and the deadline as video frames, the right cup's closest approach to the second transfer point | made for this task |
| `images/layout_top_view.png` | the layout seen from above: arm bases on their risers, cups at the start, release holder and beam, start button, cart and its stroke, second transfer point, the AI's cameras | made for this task |
| `images/scene_simulation.jpg` | the scene in simulation at its start | rendered from the simulated task (Panda Dynamic Scenes D01) on two YAM arms |

**Sources and licences**
- Files marked "made for this task" are under this repository's MIT licence. Their positions and sizes follow the
  simulation task, Panda Dynamic Scenes D01, a suite of the Embodied First Exam (MIT licence).
- `images/scene_simulation.jpg` is rendered from that simulation task. It shows the I2RT YAM arm model from
  [i2rt](https://github.com/i2rt-robotics/i2rt) (MIT License).
