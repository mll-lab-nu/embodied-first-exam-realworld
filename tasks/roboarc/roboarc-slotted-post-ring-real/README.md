# Slotted post ring (real robot)

| | |
|---|---|
| Task ID | `roboarc-slotted-post-ring-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `slotted_post_ring`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A wooden post with a slot stands on a base board fixed to the table. A dark brown ring lies around the foot of the
post, and a cord runs through the slot and under the ring; each end of the cord carries a wooden bead and is tied to a
dark brown disc.
1. Take the ring off the post and lay it entirely inside the green square taped on the table, right of the post.
2. Leave the cord, the beads and the discs left of the blue line taped between the post and the square.
3. Let go of the ring.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photo):
1. the ring lies entirely inside the green square: it covers no part of the green tape; touching the tape's inner edge
   is allowed;
2. the cord, both beads and both discs lie entirely left of the blue line: none of them touches or covers the blue
   tape, overhanging parts included;
3. the ring is released (neither gripper holds it) and at rest: no visible sliding, rocking or settling for at least
   3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photo or the recording is not met. Failure: the ring still held at the end; the
ring off the table (more than 100 mm below the table top) at the end of the last episode; the puzzle damaged by the
robot (the base board moved or loosened, an upright cracked or broken, the cord torn from a disc); the episode ending
during a reset; a protective stop caused by the AI's motion. A ring that falls in an earlier episode is put back by the
reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (13500 control steps in all, resets included) or when the time limit is up; only the
state at that point counts. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run
again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers (about 95 mm stroke) that meet SOP §2; one of them reaches over the post's
  top (312 mm) with the ring held above it.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photo.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  wooden post on its base board, the printed ring, the hemp cord with two wooden beads and two end discs, the green and
  blue tapes, the table template and a steel ruler of SOP §3.

## Others
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md);
  the reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).
- Not yet built or tried on a real robot. Uncertain: whether a real hemp cord, stiffer and rougher than the simulated
  one, lets the ring come off as it does in the simulation; whether 30 % infill gives the ring the simulated mass (about
  76 g) on every printer (weigh it; 65–90 g is accepted); whether 40 mm craft beads match the simulated 17 g (beech
  beads weigh about 20–25 g; 12–28 g is accepted); whether double-sided carpet tape holds the base board on every
  table top (screw it down where possible).

## License
The task follows RoboARC's `slotted_post_ring` (MIT License). Everything in this folder is under this repository's
MIT licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
