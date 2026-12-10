# IKEA 365+ serving stand (real robot)

| | |
|---|---|
| Task ID | `roboarc-ikea365-real` |
| Benchmark | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026), upstream `mll-lab-nu/RoboARC@153eb8c` |
| Robot | Two I2RT YAM arms (6 joints each, parallel two-finger grippers) side by side at a table, or any two-arm robot that meets SOP §2 (one arm is not enough) |
| Mode | real |
| Instance | `ikea_ikea365`, one start state |
| Time limit | 1 h |
| Reference solution | None |

## Task
Two real I2RT YAM arms, each with a parallel two-finger gripper, stand side by side at a table.
On the table lie the parts of an IKEA 365+ serving stand (two wooden members that cross, joined by one screw), a bowl
and a cross-head screwdriver. Rebuild the stand, in this order:
1. Take the screw out of member A by turning it, and set it down on the table by itself, away from both members.
2. Lay member B across member A, down in its notch.
3. Put the screw back and turn it in through member B into member A until its head seats.
4. Lift the stand about a hand's width off the table, turn it upside down in the air and set it down.
5. Put the bowl on the stand.
6. Let go of everything and move both arms clear of the parts.

## Success criteria
Two judges check the last episode on the recordings (a top camera, a camera on the far side at table height, the AI's
three cameras), the final photos and the checks after the end. These steps, in this order (a step counts only once
all the steps above it have counted):
1. the screw comes out of member A by being turned, not pulled or pried out;
2. the screw lies on the table by itself: released, touching neither member, at least 30 mm from its hole;
3. member B lies across member A, down in the notch: at right angles, its hole over member A's, the faces flush;
4. the screw goes back through member B's hole and is turned in until its head sits on member B;
5. the stand is lifted until its lowest point is at least 100 mm above the table, turned upside down in the air and
   set down with its four end blocks pointing up; member B and the screw do not move on member A;
6. the bowl is set on the stand, rim up.

At the end of the episode:
7. the stand stands upside down on the table on its own (it does not rock when each end block is pressed with about
   2 N after the end), member B screwed to member A (after the end: a 0.1 mm paper strip cannot be pushed under the
   screw's head, member B does not shift by hand, the screw turns at most a quarter turn further with two fingers);
   the bowl rests on the stand, rim up, touching nothing but the stand;
8. released and at rest: no part of the robot holds or touches the stand, the screw or the bowl, and no visible motion
   for at least 3 s in the 10 s recorded after the end.

The screwdriver may be touched at any time and may end anywhere on the table. A step or condition that cannot be seen
in the recordings or the photos, or is in doubt, is not met. Failure: a part still held or touched by the robot at the
end; a part or the screwdriver off the table at the end of the last episode; a part damaged by the robot (a member
cracked or split, the screw's thread or the insert stripped, the screw's cross worn so far that it no longer turns,
the bowl broken); the episode ending during a reset; a protective stop caused by the AI's motion. A part that falls
in an earlier episode is put back by the reset.

With resets (up to 2), only the last episode is judged, from the operator's "Reset done" on. The steps count as they
happen during it; the rest is judged on the state when it ends: at the AI's `POST /finish`, at the step limit (27000
control steps in all, resets included) or when the time limit is up. A robot, camera or network fault, or a scene set
up wrong, voids the trial; it is run again with a new trial id.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Disk | GPU |
|---|---|---|---|---|
| `main` (the agent's) | 2 | 8 GiB | 10 GiB | no GPU |
| verifier | no cap | no cap | no cap | no GPU |

- Robot: two arms with parallel grippers (about 95 mm stroke) that meet SOP §2: they pick up an 8 mm screw by its
  head, hold a 22 mm screwdriver handle firmly enough to turn the screw, and turn the wrist by at least ±90°.
- Cameras: `cam_top`, `cam_left_wrist`, `cam_right_wrist` for the AI (640 × 480, calibrated); the judges' top camera
  and far-side camera of SOP §4 (≥ 1920 × 1080, ≥ 25 fps) and a camera for the final photos.
- Lab: a robot PC with Python 3.11+, an AI computer with Docker on the same network, an operator at every trial; of
  SOP §3: two IKEA 365+ serving stands, acacia, 16 × 16 cm (article 206.023.21; one is the spare), a manual
  cross-head screwdriver that fits their screw, an unbreakable bowl about 100 mm across, the table template, a steel
  ruler and a paper strip.

## Others
- The real object is the IKEA 365+ serving stand, acacia, 16 × 16 cm, article 206.023.21 (assembly instructions
  AA-2568481-2): two acacia members that cross at their notches, joined by one cross-head screw that comes turned into
  member A. Some IKEA sites in Asia list a 16 × 16 cm acacia stand as 306.030.42; whether it is the same item has not
  been checked. The task's sizes (160 mm members, 12 mm wide, 40 mm tall; an 8 mm screw head, 19 mm long) are those
  of the simulated stand, a reconstruction from the assembly instructions; measure the real stand and its screw and
  enter them in [sites/reference.md](sites/reference.md) before the first trial. The screw's thread size and cross
  size are not known until a stand is in hand.
- Whether a YAM gripper (up to about 50 N squeeze) grips the screwdriver's handle tightly enough to turn the screw home
  in member A's insert, and picks the small screw up reliably, has not been tried. Both are within the gripper's stroke
  and payload.
- The operator's procedure is [SOP.md](SOP.md); the reference `/spec` that the repository's `instruction.md` is
  rendered from is [sites/reference_spec.json](sites/reference_spec.json); the files for the operator and the judges,
  with their sources, are listed in [files/README.md](files/README.md).

## License
The task follows RoboARC's IKEA 365+ serving stand task (MIT License). Everything in this folder is under this
repository's MIT licence; the render in `files/images/` shows the I2RT YAM model (MuJoCo Menagerie `i2rt_yam`, MIT)
and RoboARC's reconstruction of the stand ([files/README.md](files/README.md)). IKEA and IKEA 365+ are names of Inter
IKEA Systems B.V.; the stand is bought, not copied.
