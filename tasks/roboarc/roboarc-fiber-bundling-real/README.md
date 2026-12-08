# Fiber bundling (real robot)

| | |
|---|---|
| Task ID | `roboarc-fiber-bundling-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 |
| Mode | real |
| Instance | `fiber_bundling`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
A thick black cable comes out of a fixed box, hangs in a loop and lies in a cradle. Two fine red fibers stick out of
its front end, which points at a fixed copper ring standing on a post.
1. Feed both fibers, tip first, and then the front end of the cable through the ring.
2. Touch only the thick black cable with the grippers, never a fiber.
3. Leave the cable's rear end anchored in its box.

## Success criteria
Two judges check the last episode on two recordings of their own (a side view along the ring's plane and a top view),
the AI's wrist-camera recordings and two final photos. During the episode:
1. no part of a gripper (fingers, gripper body, wrist camera) ever touches a fiber, however lightly; a fiber that bends
   or moves while a gripper part is at it, or with no gap visible between them in any recording, counts as touched.
   The arms' other links may touch the fibers;
2. each fiber goes through the ring's opening tip first, never around the outside of the rim.

At the end:
3. both fibers lie entirely beyond the ring's middle plane, each through the opening, none folded back or kinked;
4. the cable's front end is through: the middle of the white band 12 mm behind its front face is past the rim's far
   side (the front face at least 16 mm past the ring's middle plane);
5. the rear end is still anchored: the cable not pulled out of the box's gland by more than 5 mm, and the box, the
   cradle and the ring mount within 3 mm of their marks;
6. no visible motion of the cable or a fiber for at least 3 s in the 10 s recorded after the end. A gripper may still
   hold the cable.

A condition that cannot be seen in the photos or the recordings is not met. Failure: a gripper touching a fiber; a
fiber passing around the outside of the ring; the cable pulled out of the gland, or a fixed part pushed off its marks;
the cable or a fiber damaged by the robot; the episode ending during a reset; a protective stop caused by the AI's
motion. Touching the cable, the ring, the cradle or the box with any part of the robot is allowed.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. It ends at the AI's
`POST /finish`, at the step limit (16200 control steps in all, resets included) or when the time limit is up; the
touches and the passage through the ring count as they happen, everything else on the state at that point. A robot,
camera or network fault, or a scene set up wrong, voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers that can grip a 24 mm tube and push it along the cradle, reaching 240 mm
  above the table on the left half of the table, and meet SOP §2.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' side and top
  cameras of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; the
  cable (a 24 mm black hose with a printed front plug and two 2.4 mm nylon fibers), the printed ring, ring mount and
  cradle, the ballasted box with its gland, the table template, mounting tape, a ruler and calipers of SOP §3.

## Others
- The operator's procedure is [SOP.md](SOP.md); the scene's values are in [sites/reference.md](sites/reference.md); the
  reference `/spec` that the repository's `instruction.md` is rendered from is
  [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges, with their
  sources, are listed in [files/README.md](files/README.md).
- Not yet tested on a real robot. Uncertain:
  - The fibers: 2.4 mm nylon trimmer line is about three times stiffer in bending than the simulated fibers, and its
    pre-bent shape may relax over many trials (hence the spare plugs and the tip-spacing check at every reset).
  - The cable: a real 24 mm hose weighs about half as much as the simulated cable (about 330 g against 750 g) and its
    bending stiffness is not matched; the loop's shape is set by hand to ±30 mm and depends on the hose. A hose whose
    loop pushes its front end along the cradle by itself is not usable (SOP §1 setup step 5).
  - Friction: the hose sliding in a printed channel and through a printed ring may stick more than in the simulation;
    the ring's rim must be sanded smooth.
  - Touch judging: the simulation counts every contact, even one without force; the judges see a touch only when a
    gripper part visibly reaches a fiber or the fiber moves. The rule "no gap visible in any recording counts as a
    touch" errs towards failure.
  - The passage tip first is judged from the recordings; the simulation tracks 11 points along each fiber.
  - The box, the ring mount and the cradle are fixed in the simulation; here they are taped down and ballasted, and
    a strong push can still move them (a failure).

## License
The task follows RoboARC's `fiber_bundling` (MIT License). Everything in this folder is under this repository's MIT
licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
([files/README.md](files/README.md)).
