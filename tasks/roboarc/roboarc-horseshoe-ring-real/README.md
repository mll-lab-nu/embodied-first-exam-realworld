# Horseshoe ring (real robot)

| | |
|---|---|
| Task ID | `roboarc-horseshoe-ring-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 (one arm is not enough in practice) |
| Mode | real |
| Instance | `horseshoe_ring`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A puzzle lies on the table: two flat horseshoes joined by two chain links, and a copper ring caught around one of the
horseshoes.
1. Take the ring off the puzzle and lay all of it inside the green square taped on the table.
2. Leave the horseshoes and the chain links left of the blue line taped on the table, every chain link still hooked in
   its horseshoes.
3. Let go of everything.

## Success criteria
Two judges check the end of the last episode, seen from straight above (the judges' top camera and the final photos),
with the judges' side camera for the links:
1. the whole ring lies inside the green square: it covers no part of the green tape; touching the tape's inner edge is
   allowed;
2. the horseshoes and the chain links lie entirely left of the blue line: no part of them touches or covers the blue
   tape, overhanging parts included;
3. every chain link still passes through the two eyes it started in, and no horseshoe, eye or link is cracked, broken
   or bent open;
4. everything released (no part of the robot touches the ring, a horseshoe or a link) and at rest: no visible sliding,
   rocking or settling for at least 3 s in the 10 s recorded after the end.

A condition that cannot be seen in the photos or the recordings is not met. Failure: a piece still held or touched by
the robot at the end; a piece off the table (more than 100 mm below the table top) at the end of the last episode; a
piece cracked, broken or bent open by the robot; the episode ending during a reset; a protective stop caused by the
AI's motion. A piece that falls in an earlier episode is put back by the reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (21600 control steps in all, resets included) or when the time limit is up; only the
state at that point counts. A robot, camera or network fault, or a scene set up wrong, voids the trial; it is run
again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers that can hold an 8 mm plastic band and a 5.6 mm metal wire and meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top and side
  cameras of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  two printed horseshoes, two steel chain links, the copper-coloured ring, the green and blue tapes, the table template
  and a steel ruler of SOP §3.

## Others
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
  reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).
- Not yet tried on real hardware. The pieces keep the simulation's shapes and sizes, but the printed horseshoes weigh
  about 58 g each where the simulation's cast-metal ones weigh about 366 g; light plastic horseshoes slide and tip more
  easily, and the ring's friction on PLA differs from the simulation's.
- The closed steel links cannot come off their eyes without breaking something, so the simulation's "unhooked" failure
  becomes the damage rule here.
- The reset (SOP §1, step 3) puts the ring back on by reversing a way off; it has not been timed with real parts, and
  the operator should practise it until it takes under 3 minutes.
- The ring is a bought or bent steel ring; craft rings of about 6 inches vary in inside diameter, so one must be
  measured (144 ± 1 mm) and tried over a horseshoe before use.
- The right edge of the green square is 303 mm right of the middle, about in front of the right arm's base; laying the
  ring near that edge may need the gripper tilted.

## License
The task follows RoboARC's `horseshoe_ring` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT). The puzzle is
modelled after Hanayama's Cast Horseshoe; print the horseshoes only for this task ([files/README.md](files/README.md)).
