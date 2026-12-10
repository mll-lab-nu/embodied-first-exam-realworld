# Spring gate switchyard (real robot)

| | |
|---|---|
| Task ID | `pandadyn-d07-spring-gate-switchyard-real` |
| Benchmark | [Panda Dynamic Scenes](https://www.embodied-first-exam.ai/suite/pandadyn/) (Wang et al., 2026), upstream `mll-lab-nu/embodied-first-exam@b2280d8` |
| Robot | Two I2RT YAM arms on the table facing each other: the left one works a spring gate with its linear gripper, the right one holds a 3D-printed paddle clamped in its gripper; or any two YAM arms that meet SOP §2 |
| Mode | real |
| Instance | `d07_spring_gate_switchyard`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms face each other across a table. A small yard on the table is fenced by low rails on
three sides; inside it a spring gate swings on an upright hinge, and it springs back shut whenever it is let go. The
left arm has no tool: its gripper works the gate by the handle on the gate's free end. The right arm holds a flat
paddle, and a puck lies in front of it. Working together, in this order:
1. With the left gripper, take the gate by its handle and swing it open towards the right arm; keep holding the handle
   from then on.
2. Hit the puck with the right paddle so that it runs past the gate's hinge, deep into the yard towards the far rail.
3. While the puck runs round, swing the gate over the other way, towards the left arm, so that it stands open that way
   when the puck hits the side rail on the left arm's left.
4. Intercept the returning puck with the right paddle.
5. Send it across the goal line in front of the middle of the backstop, beyond the yard's open end.

All of it must be done within **30 s of the robots' first motion**.

## Success criteria
Two judges check five states in the recordings and in the robots' own record, in this order. The gate's angle is 0
when it is shut (its free end towards −y) and positive towards the right arm; it is read from the top camera against
angle marks on the table and, while the left hand holds the handle, from the hand's angle about the hinge, which
`files/tools/d07_record_check.py` computes from the left TCP (it also gives the paddle's centre, fixed to the right TCP
at (0.12, 0, 0.04) m in the TCP's frame). The gate is held when both left fingertips press on its handle, not merely on
its leaf; it must be held at each moment named below.

1. The gate is held, open towards the right arm by more than 29° (0.5 rad).
2. The paddle hits the puck while the gate is held open by more than 17° (0.3 rad) either way; later the puck's
   centre, free of the paddle, crosses the line x = −50 mm (deep in the yard) while the gate is held open by more than
   17°.
3. The puck hits the upper rail (along y = 230 mm) while the gate is held open towards the left arm by more than 20°
   (0.35 rad).
4. The paddle touches the puck while the gate is held open by more than 17°.
5. The puck crosses the goal line (x = 430 mm, y 95 to 205 mm) towards +x, not touching the paddle, while the gate is
   held open by more than 17°.

The task succeeds when state 5 is complete within 30 s of the robots' first motion in the judged episode; what the
robots do after that is not judged.

Failure: the puck leaving the table or flipping over; the arms touching each other, the left fingers touching anything
but the puck and the gate's leaf and handle, the paddle touching anything but the puck, or any other robot part
touching anything; a state missing or out of order, or state 5 not complete within the 30 s. A protective stop caused
by the AI's motion fails the trial.

With resets (up to 3), only the last episode is judged, from the operator's "Reset done" on; its 30 s start at its
own first motion. The episode ends at the AI's `POST /finish`, at the step limit (15000 control steps in all, resets
included) or when the time limit is up; the states are judged as they happened up to then. An operator pause between
the judged episode's first motion and state 5 (the puck keeps sliding and the gate springs back if let go), a robot,
camera or network fault, or a scene set up wrong voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two I2RT YAM arms (6 joints, linear gripper) that meet SOP §2, speed limits at most half the maker's, current
  limits and collision detection on; the left gripper controlled by the AI; the driver reports the proprio group
  `tcp_pose` for both TCPs (the service refuses to start without it) and the grippers' openings, and keeps each TCP in
  its box.
- Cameras: `overview` and `closeup` for the AI (Intel RealSense D435, 640 × 480, calibrated); the judges' two cameras
  of SOP §4 (≥ 1920 × 1080, 60 fps).
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial next
  to the e-stop; a smooth, hard, level table top; the paddle, the puck with its three ball transfer units, the spring
  gate on its hinge post, the rails and the backstop of SOP §3 (3D prints and bought parts; `files/BUILD.md`).

## Others
The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
reference `/spec` that the repository's `instruction.md` is rendered from is
[sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their sources,
are listed in [files/README.md](files/README.md).

Not yet tried on hardware, and so uncertain:
- The gate: the simulation's gate turns on a frictionless hinge with a very weak spring (0.015 N·m per rad) and
  strong damping, so it returns shut without swinging through. Here a printed leaf turns on a steel post with damping
  grease and a light torsion spring; the acceptance check tunes its return, but its friction and the grip on the
  printed handle may differ from the simulation's. The hub (22 mm across), the spring and collar on top of the post
  and the thin washer under it are additions the simulation does not have (its hinge has nothing above the table but
  the leaf); the AI is told about them.
- Judging the hold: the simulation counts a hold from contact forces on the handle at each step; here the judges see
  the fingertips on the handle in the side views and check that the fingers are closed (the record's gripper
  opening), at the moments named in the states.
- The puck: the simulation's puck slides with a friction of 0.01 and weighs 35 g. A puck on three miniature ball
  transfer units should roll about as freely on a smooth, hard table (the acceptance check measures it, and the AI is
  told the measured glide), but its rolling resistance, its bounce off the rails and its spin may differ.
- The paddle mount: in the simulation the paddle is fixed rigidly to the hand. To come close to that, the paddle is held
  by a form fit (fingertips in recesses of the grip block) and a saddle tied to the gripper housing rather than by
  finger friction alone, so that it sits at the same place in every trial and does not shift when hits, catches or brisk
  swings load it (I2RT publishes no rated gripping force; its SDK limits the squeeze to 50 N by default). The housing's
  shape has to be measured on the lab's gripper before the saddle is printed; if the paddle moves when pushed (BUILD.md
  section 5), the mount must be made stiffer before any trial.
- The deadline: the simulation's episode lasts 35 s of simulated time; here the judges allow 30 s of real time from the
  first motion, the common rule of this suite's real tasks. Whether the whole sequence fits is untested.

## License
The task follows Panda Dynamic Scenes D07, an original suite of Embodied First Exam (MIT License). Everything in this
folder is under this repository's MIT licence; the simulation image in `files/images/` shows the I2RT YAM model
(MIT License) ([files/README.md](files/README.md)).
