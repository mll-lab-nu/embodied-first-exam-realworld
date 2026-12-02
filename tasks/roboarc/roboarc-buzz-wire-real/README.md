# Buzz wire (real robot)

| | |
|---|---|
| Task ID | `roboarc-buzz-wire-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers with insulated finger pads) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `buzz_wire_3d`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A bent metal wire stands on a wooden deck. A wand with a metal ring lies on the deck, its ring around the wire's start
end. This is the classic buzz-wire game:
1. Pick up the wand.
2. Guide the ring along the whole wire, from the start end to the finish end, without the ring or its stem ever
   touching the wire.
3. Lay the wand down on the deck at the finish end, its ring around the finish block, and let go of it.

## Success criteria
A touch is any contact of the wand's metal (the ring and its stem) with the wire; an electrical touch detector,
isolated from the robot, logs every touch (`touch_log.csv`, read by `files/tools/touch_log_check.py`). The AI is not
told of touches, and a touch does not stop the robot. The wooden handle, the fingers or any other part of the robot
touching the wire is not a touch.

Two judges check the last episode, from the operator's "Reset done" to its end:
1. no touch during the episode (the touch log);
2. the wand on the deck at the finish block: the ring around the block, its centre within 5 mm of the block's axis,
   and the handle pointing back towards the arms, about 11° left of straight back, within ±10°; either side up (the
   final photo, with the finish gauge);
3. the wand released (neither gripper holds or touches it) and at rest for at least 3 s in the 10 s recorded after the
   end.

Failure: a touch during the last episode; the wand still held at the end; the wire bent by more than 1 mm at the end
(measured after the trial), or another part damaged by the robot; a gripper still holding the wand when the AI calls
`/reset`; the episode ending during a reset; a protective stop caused by the AI's motion.

With resets (up to 2), only the last episode is judged. The episode ends at the AI's `POST /finish`, at the step limit
(27000 control steps in all, resets included) or when the time limit is up. A touch log without the detector's test
touches (one before the last episode, one after the end), a robot, camera or network fault, or a scene set up wrong
voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers that meet SOP §2, each finger's contact face covered with polyimide tape, the
  arms' collision detection on.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' side camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Touch detector: an Arduino Nano (or similar) behind a USB isolator, logging every touch into the trial folder
  (SOP §3).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  deck, end blocks, brass wire, wand, templates and finish gauge of SOP §3.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

## License
The task follows RoboARC's `buzz_wire_3d` (MIT License). Everything in this folder is under this repository's MIT
licence; the renders in `files/images/` show the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
