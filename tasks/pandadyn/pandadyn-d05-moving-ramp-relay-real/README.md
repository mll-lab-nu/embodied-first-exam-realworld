# Moving ramp relay (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d05-moving-ramp-relay-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other (the right one on an 80 mm riser), the left holding a 3D-printed open cup and the right a 3D-printed channel on a side adapter, each clamped in its linear gripper, or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d05_moving_ramp_relay`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table: the left one holds an open square cup with a ball in
it, the right one a straight open channel. Working together, in this order:
1. Pass the ball from the cup into the inlet half of the channel.
2. Let it run out of the channel's outlet end while the outlet is moving briskly, and catch it again in the cup after
   it has flown free.
3. Do this a second time with the channel held at a clearly different angle from the first time.
4. Put the ball into the raised basin.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check six states in the recordings and in the robots' own record of their TCPs, in this order. The cup's
centre is fixed to the left TCP at (0.12, 0, 0.04) m in the TCP's frame, the channel's frame to the right TCP at
(0.12, 0.20, 0.04) m and its outlet end at (0.26, 0.20, 0.04) m; `files/tools/d05_record_check.py` computes their
positions, speeds and turns from the record. A catch is the ball dropping into the cup from above after flying free
and staying in it.

1. The ball goes from the cup into the channel's inlet half: no longer touching the cup, it touches the channel more
   than 45 mm from the channel's middle towards the inlet end.
2. It leaves by the outlet end while the outlet end moves at 100 mm/s or more.
3. The cup catches it.
4. It goes into the inlet half again, the channel turned by at least 17° (0.3 rad) from its orientation at state 1.
5. It leaves by the outlet end, the outlet moving at 100 mm/s or more.
6. The cup catches it; then the ball lies in the basin, not touching the cup, for 1 s.

The task succeeds when state 6 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the ball leaving the outlet while the outlet moves slower than 100 mm/s, or leaving the channel any other way;
the ball touching the table, the floor or a robot part other than the tools, or coming to rest anywhere but in the
cup, the channel or the basin; the arms touching each other, the tools touching each other or anything but the ball,
or any other robot part touching anything; a state missing or out of order, or state 6 not complete within the 30 s. A
protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 6 (the ball keeps rolling), a robot, camera or network fault, or a scene
set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two I2RT YAM arms (6 joints, linear gripper) that meet SOP §2, the right one on an 80 mm riser, speed limits
  at most half the maker's, current limits and collision detection on; the driver reports the proprio group
  `tcp_pose` for both TCPs (the service refuses to start without it) and keeps each TCP in its box.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the cup, channel, ball, basin with its stand and the riser block of SOP §3 (3D prints;
  `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The channel mount: in the simulation each tool is fixed rigidly to its hand. To come close to that, each tool is held
  by a form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by
  finger friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk
  swings load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The channel
  hangs 200 mm to the side of the hand and swings briskly, so its mount carries a torque of roughly 0.5 N m. The
  housing's shape has to be measured on the lab's gripper before the saddle is printed; if a tool moves when pushed
  (BUILD.md section 3), the mount must be made stiffer before any trial.
- The simulation's channel weighs 350 g; the printed one is lighter (about 190 g), which only eases the arm's load.
- Whether the YAM can swing the channel at 100 mm/s at the outlet and make both catches within 30 s on the real arms is
  untested (the simulation allows 32 s).

## License
The task follows Panda Dynamic Scenes D05, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
