# Reciprocal sliding transfer (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d12-reciprocal-sliding-transfer-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms facing each other, each carrying a 3D-printed scoop fixed to its gripper's housing, or any two 6-joint arms that meet SOP §2 |
| Mode | real |
| Instance | `d12_reciprocal_sliding_transfer`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table, each holding a flat scoop open towards the other; a
cube lies on the left scoop. Without tilting the scoops, in this order:
1. Let the cube slide along the left scoop towards its open edge.
2. Slide it onto the right scoop, which must be moving along with the left one when the cube arrives, then stop the
   right scoop with the cube resting on it.
3. Carry the cube on the right scoop to a new place.
4. Slide it back the same way onto the left scoop, which must be moving along with the right one when the cube
   arrives, then stop the left scoop with the cube resting on it.
5. Set the cube down on the output platform and leave it there at rest, clear of both scoops.

All five must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record of their TCPs, in this order. Each
scoop's centre (the centre of its floor's top surface) is fixed to its hand at (0.12, 0, 0.04) m in the TCP's frame;
`files/tools/d12_record_check.py` computes the scoops' paths, velocities and tilts from the record. An arrival is the
moment the cube first touches the receiving scoop (timed on the video): then the receiving scoop moves horizontally at
0.2 m/s or faster and the two scoops' horizontal velocities differ by at most 0.05 m/s. Braked: within 1.5 s of the
arrival the receiving scoop slows below 0.02 m/s and stays below it.

1. The cube on the left scoop has slid more than 28 mm towards the scoop's open edge from its start.
2. An arrival on the right scoop; then, braked, the cube on the right scoop only, within 65 mm of its centre along both
   scoop axes, at rest on it, for 0.5 s.
3. The cube on the right scoop, and the right scoop's centre more than 60 mm from where it was at the end of state 2.
4. An arrival on the left scoop; then, braked, the cube on the left scoop only, within 65 mm of its centre, at rest on
   it, for 0.5 s.
5. The cube on the output platform, touching neither scoop, its centre within 65 mm of (180, −220) mm horizontally, at
   rest, for 1 s.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: before state 4 is complete, a scoop tilted more than 2.1° from level, or the cube touching neither scoop for
more than 0.1 s; the cube falling off the scoops or landing anywhere but on the platform; the arms or scoops touching
each other, any robot part other than the scoops touching the cube, or a robot part or scoop touching the platform or
the table; a state missing or out of order, or state 5 not complete within the 30 s. A protective stop caused by the
AI's motion fails the trial.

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

- Robot: two 6-joint arms with parallel grippers that meet SOP §2, each carrying its printed scoop fixed to the
  gripper's housing, speed limits at most half the maker's; the driver reports the proprio group `tcp_pose` for both
  TCPs (the service refuses to start without it), keeps each TCP in its box and stops both arms if the TCPs come closer
  than 400 mm.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; the scoops, clamp brackets, cube, PTFE film and output platform of SOP §3 (3D prints,
  `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Open points a lab must check on its own robot:
- The clamp brackets that fix the scoops to the YAM grippers' housings are specified by what they must do, not drawn
  (`files/BUILD.md`): their fit to the housing, that a scoop stays level within a fraction of a degree, and that it does
  not shift on a quick stop, must be checked on the lab's gripper before the trials.
- The task depends on a very slippery cube (simulation: friction 0.05). PTFE film on both surfaces is the closest
  common pair, but its friction varies with the film, dust and wear (static about 0.05–0.1); the acceptance check in
  `files/BUILD.md` measures it by the sliding angle. With more friction the cube needs harder accelerations to slide,
  which the half-speed limits may not allow.
- The 2.1° tilt limit is checked from the arms' own record of their hands, which assumes each scoop is mounted level
  on its hand (`files/BUILD.md` asks for ±0.3°); a scoop mounted off level tilts by that much more than the record
  shows.

## License
The task follows Panda Dynamic Scenes D12, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM arm model
(I2RT's URDF and meshes, MIT) rendered with ManiSkill 3 (Apache License 2.0) ([files/README.md](files/README.md)).
