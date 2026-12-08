# Moving fixture unlock (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d11-moving-fixture-unlock-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other, the left one with its bare gripper and the right one, on a 150 mm riser, carrying a 3D-printed square peg fixed to its gripper's housing, or any two 6-joint arms that meet SOP §2 |
| Mode | real |
| Instance | `d11_moving_fixture_unlock`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table. A small fixture with a ball locked inside stands on
a post; the right arm carries a square peg. Working together, in this order:
1. Grip the fixture by its handle with the left gripper and lift it off its stand.
2. While the fixture is still moving, push the peg into the fixture's socket.
3. Press the latch button inside the socket down with the peg until the gate opens.
4. Pull the peg back out, the left hand still holding the fixture.
5. Let the ball run out of the outlet into the top of the chute, down the chute and into the basin at its foot.

All five must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their joints and TCPs, in this
order. The peg's tip is fixed to the right hand at (0.12, 0, 0.09) m in the TCP's frame; while the left gripper holds
the handle, the fixture moves with the left TCP. `files/tools/d11_record_check.py` computes both from the record. The
depth is how far the peg's tip is below the socket's mouth.

1. The fixture gripped by the left fingers, off its stand, its origin more than 18 mm from its start, and moving.
2. The fixture gripped and moving faster than 3 mm/s, the peg's tip within 5 mm of the socket's axis at a depth of 10
   to 35 mm, for 0.3 s.
3. The peg presses the latch button down by more than 17 mm, so that the gate is open.
4. The peg's tip more than 15 mm above the socket's mouth, the peg not touching the latch, the fixture still gripped.
5. The ball has left the fixture through the outlet while the outlet was lined up with the chute (over the first
   60 mm of the chute's floor, within 8 mm of its centre line, at most 70 mm above it, the channel pointing down the
   chute within 15°); after state 4 it touches the chute; then it lies in the basin at rest for 1 s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the ball leaving the fixture any other way (over a wall, over the top, or with the outlet not lined up); the
fixture dropped, or its origin below z = 40 mm at any time; a left finger touching the latch, the peg touching
anything but the fixture, the latch and the ball, any other robot part touching anything (the stand, the chute, the
basin and the table included), or the arms touching each other; a state missing or out of order, or state 5 not
complete within the 30 s. A protective stop caused by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5, a robot, camera or network fault, or a scene set up wrong voids the
trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two 6-joint arms with parallel grippers that meet SOP §2, the right one on a 150 mm riser carrying the printed
  peg fixed to its gripper's housing; speed limits at most half the maker's; the left gripper must hold the fixture by
  its handle without tilting (acceptance check in `files/BUILD.md`). The driver reports the proprio group `tcp_pose`
  for both TCPs (the service refuses to start without it) and the gripper openings, keeps each TCP in its box and stops
  both arms if the TCPs come closer than 150 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080; the top one at 30 fps, the side one at 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the fixture with its spring latch, the ball, stand, chute, basin, peg and its clamp bracket of SOP §3
  (3D prints and small bought parts, `files/BUILD.md`), a 150 mm riser for the right arm.

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Open points a lab must check on its own robot:
- The grip is marginal. The fixture with its ball weighs about 140 g, its centre of mass about 110 mm ahead of the
  16 mm handle, and the YAM's fingers squeeze with only 9–14 N over their last 14 mm or so: the fingers just hold it
  against tilting. The fixture is printed light (about 120 g instead of the simulation's 165 g) and the handle carries
  rubber pads, but a lab must run the grip acceptance check (`files/BUILD.md`) before the trials; if the fixture tilts
  in the fingers, the task cannot be run on that gripper as specified.
- The clamp bracket that fixes the peg to the YAM gripper's housing is specified by what it must do, not drawn
  (`files/BUILD.md`): its fit to the housing, and that the peg does not shift when it presses the latch, must be
  checked on the lab's gripper.
- The latch's springs come from a small-spring assortment; the force to hold the latch open (about 1.2 N, simulation
  at most 0.6 N) is measured and recorded in `sites/reference.md`.
- The record check assumes the handle does not slip in the fingers after the grip; the judges check that on the video.

## License
The task follows Panda Dynamic Scenes D11, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM arm model
(I2RT's URDF and meshes, MIT) rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
