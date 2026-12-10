# RoboARC (real robot)

## Overview

Thirteen tasks of RoboARC, a benchmark of physical puzzles and dexterous everyday tasks, run on a real robot: two arms
with parallel two-finger grippers side by side at a table (reference: two I2RT YAM arms). They ask for precise guidance
(a buzz wire), taking interlocked or caged parts apart (cast keyhole, hedgehog in a cage, horseshoes and a ring,
interlocked claws, a slotted post and a ring, a cord loop around a post), fitting parts together (cast coil, a lock and
its key, an IKEA serving stand screwed together) and handling limp material (a rope, a blanket, fibers fed through a
ring with a cable). Each task keeps RoboARC's scene, object sizes and success conditions, stated for two judges who
score the trial from its recordings, a final photo and, where a task says so, a measurement after the end. The same
families run in simulation in [Embodied First Exam](https://github.com/mll-lab-nu/embodied-first-exam)
(`tasks/roboarc/`).

| | |
|---|---|
| upstream | [RoboARC](https://github.com/mll-lab-nu/RoboARC) (The RoboARC authors, 2026) at `153eb8c` |
| robot | two arms with parallel grippers that meet each task's SOP §2; reference two I2RT YAM arms, 6 joints and a gripper each; 14-value joint action at 30 Hz |
| mode | `real`: live episodes on the robot, ended by the AI; 2 resets, only the last episode judged |
| instance | one start state per task (SOP §1), the `very easy` level of each family (its base 01; IKEA 365+: its one instance) |
| score | two blind judges, from the recordings, the final photo and any check after the end, by the task's SOP §4 |

## Upstream and license

- Upstream: RoboARC, [mll-lab-nu/RoboARC](https://github.com/mll-lab-nu/RoboARC) at `153eb8c`, MIT License.
- The renders in each task's `files/images/` show two YAM arms, from the I2RT YAM model; the MuJoCo Menagerie version
  of that model (`i2rt_yam`) is under the MIT licence, copyright 2025 i2rt robotics.
- The IKEA 365+ serving stand is IKEA's product, bought as it is; IKEA is not involved in these tasks.
- The cast-keyhole puzzle is modelled after Hanayama's Cast Keyhole (design by Vesa Timonen); make the plates only for
  this task.
- Everything else here (3D-print models, templates, the touch-log check) is made for these tasks and is under this
  repository's MIT licence; each task's `files/README.md` lists the files and their sources.

## Changes from upstream

What every task shares:
- **Robot.** Two I2RT YAM arms. The scene drawings, positions and renders come from the same RoboARC task placed in
  front of two YAM arms; that YAM version is not part of the public release, so the robot-relative positions differ
  from the public simulated tasks', which use one Franka Panda with a Robotiq 2F-85 (buzz wire, fiber bundling,
  hedgehog in a cage, lock picking), two ALOHA 2 (ViperX) arms (blanket flatten, cast coil, cast keyhole, horseshoe
  ring, interlocked claws, knot untying, orbits, slotted post ring) or two Franka Pandas (IKEA 365+).
- **Grasping.** Physical; most simulated rigid-part tasks grasp with an assisted grasp.
- **Resets.** Up to two (`/reset`, three episodes), only the last one judged; the simulated tasks have one episode.
  A person rebuilds the scene while the AI's clock keeps running.
- **Judging.** The judges check RoboARC's conditions on the recordings and a final photo taken straight from above
  after the end (with a gauge or a steel ruler), stated in physical terms that a person can see or measure. A success
  never ends the episode; the AI ends it with `/finish`.
- **Release.** Every task but fiber bundling asks that the grippers have let go and the objects are at rest for at
  least 3 s in the 10 s recorded after the end (the simulation often allows a part to be held at the end).
- **What the AI gets.** The three RGB cameras (`cam_top` and one on each wrist) and the robot's proprioception; no
  depth, no object poses, no success signal.

### `blanket_flatten`

- The blanket is a mid-blue polar fleece, 600 × 480 mm, about 3 mm thick and 86 g, with a 60 mm grid (10 × 8 squares)
  drawn on both faces; the simulation uses a particle cloth with a blue grid texture. The start is the simulation's:
  the front-right corner folded over along a 282 mm crease, laid from the table template's dots.
- Judged by eye on the final photo, in grid squares: coverage of at least 95 % means at most 4 of the 80 squares
  hidden; flat means nothing higher than 30 mm (a bar on 30 mm blocks passed over the blanket after the end); not
  stretched means no square side longer than 69 mm.
- Release: no robot part touches the blanket (simulation: 5 mm bounding-box clearance); at rest for 3 s (simulation:
  3 mm and 30 mm/s over 0.5 s).

### `buzz_wire_3d`

- A touch is judged by an electrical touch detector through the wire and the ring, isolated from the robot, which logs
  every touch; the AI is not told of touches, and a touch does not end the episode (in the simulation the first touch
  ends it as a failure).
- Same as in the simulation: the wire, ring and wand sizes (12.6 mm clearance), the touch rule (metal of the wand on the
  wire; the wooden handle may touch), the finish pose (ring at the finish end, within 5 mm and 10°, either side up) and
  the release with the wand at rest.

### `cast_coil`

- The pieces are printed in PLA from the simulation's collision model: two interleaving combs (gold with three
  fingers, silver with two) that make a 51 mm cube, about 0.3 mm play per side, about 88 and 74 g (the simulation's
  cast-metal pieces weigh about 473 and 402 g).
- Judged by eye on the judges' top and side cameras, plus a caliper check after the end: at most 52.0 mm across the
  cube in each of the three directions (simulation: pose error below 1 mm and 0.02 rad).
- Release: no robot part touches either piece, at rest for 3 s (simulation: 5 mm clearance, 0.5 s). Grasping is
  physical; the simulation uses an assisted grasp.

### `cast_keyhole`

- The separator: in the simulation it is an invisible plane, 5 mm beyond the gold piece's start position, so the gold
  piece need not move. Here it is a blue tape 30 mm from the square (the simulation's minimum distance) that crosses the
  gold plate by about 16 mm, so the gold plate must be moved too, and the AI is told so.
- Release: required here (both plates released and at rest); the simulation allows the silver piece to be held.
- Layout: the square, the puzzle and the arms are placed as in the YAM twin, with the plates as they rest once
  settled. The twin starts the pair leaning at 45° and lets it settle in its first half second of simulated time to
  the tilts of the SOP (gold about 15°, silver about 19°). The twin's square is a dashed outline whose outer edge is
  the middle of the green tape here. The same puzzle also stays a simulated task on two ALOHA 2 arms.
- Material: the plates are Zamak 3 (zinc alloy), the simulation's density of 6.6 g/cm³, so their masses (about 640
  and 426 g) and centres of mass match the simulation's.

### `fiber_bundling`

- The cable is a 24 mm black hose with a printed front plug; the two fibers are 2.4 mm red nylon trimmer line, 80 mm
  long, pre-bent to the simulation's splay. The ring (27 mm opening), its post, the cradle and the anchor box are
  printed or taped and ballasted to the table; in the simulation they are fixed bodies.
- A gripper touching a fiber is judged from the recordings (two judges' cameras and the wrist cameras): a fiber that
  moves at a gripper, or shows no visible gap, counts as touched. The simulation detects every contact.
- Tip-first entry is checked on the recordings (the simulation tracks 11 points per fiber); "front through" means a
  white band 12 mm behind the front face is past the ring's far side; the 60° bend limit becomes "no fiber folded back
  or kinked". Holding at the end is allowed, as in the simulation; the end state must be still for 3 s (0.5 s).

### `hedgehog_in_cage`

- The cage is printed in two halves, pinned and glued, and screwed to a 250 × 250 × 40 mm base fixed to the table, as
  the simulation fixes it. The robot may touch the cage; moving, loosening or damaging it fails.
- No separator: it cannot be crossed when the cage is fixed; the judges check the base on its marks instead. The goal
  square is a 4 mm green tape outside the simulation's 241.6 mm limit.
- The hedgehog is printed solid PLA, about 150 g (simulation about 330 g), the same shape: a 54 mm ball with ten
  11 mm spikes. Release is required here; the simulation allows it to be held at the end.

### `horseshoe_ring`

- The horseshoes are printed in PLA (about 58 g each; 366 g in the simulation); the chain links are 2.8 mm steel rod
  bent into closed ovals through the eyes; the ring is a closed steel craft ring, copper-coloured, 144 mm inside,
  5.6 mm wire, about 90 g.
- The separator, invisible in the simulation, is a 4 mm blue tape whose left edge is on the simulation's plane; the
  goal square is a 4 mm green tape whose inner edge is the simulation's limit (248.5 mm).
- The links are closed, so they cannot come unhooked: the simulation's "unhooked" failure becomes the damage rule.
  Release is required here; the simulation allows the ring to be held at the end.

### `ikea_ikea365`

- The real product: the IKEA 365+ serving stand, acacia, 16 × 16 cm (assembly instructions AA-2568481-2, the ones the
  simulated scene follows), used as delivered with its own cross-head screw. Its parts' sizes are measured and entered
  in `sites/reference.md`; the simulation's nominal sizes stand in until then.
- The screw is turned by a gripper's fingers or with a manual cross-head screwdriver the gripper holds (122 mm, an
  8-sided handle 22 mm across the flats, as in the simulation); no powered tool. The bowl is any unbreakable blue bowl,
  100 mm across, about 150 g.
- The screw starts turned into member A until its head sits on the notch's floor (simulation: at its assembled
  height). Masses: screw about 2 g (simulation 30 g), members about 40 g each (45 g).
- The simulation's seven ordered operations become six steps the judges check in order on the recordings (screw
  turned out, parked, member B crossed on A, screw turned in until seated, stand lifted and turned over, bowl set on
  it); its tight gates and support probe become hand checks after the end (no rocking under about 2 N, a 0.1 mm strip
  cannot go under the screw head, member B does not shift, the screw turns at most a quarter turn further).

### `interlocked_claws`

- In the simulation each gripper starts closed on one claw's grip block, the pair held about 285 mm above the table.
  Here the hooked pair lies on the table at the same place seen from above, and the robot starts at its start pose
  with both grippers open (a reset opens them).
- Two identical PLA prints of the simulated claw, one brown and one blue, about 30 g each (simulation 26.5 g).
- The separator (an invisible plane 5 mm right of the blue claw in the simulation) is a 4 mm red tape whose left edge
  is on that plane; red, because one claw is blue. The goal square is a 4 mm green tape with its inner edge on the
  simulation's limit (205.4 mm).
- Both claws must be released and at rest for 3 s; the simulation allows holding. A cracked or broken claw fails.

### `knot_untying`

- The start shape is the simulated task's on two YAM arms: both ends on the far side, the loop near the arms.
- Judged by eye: the simulation measures what the judges check here. No crossing, and parts of the rope at least 16 mm
  apart along it lie at least one diameter apart (side by side and touching is the limit); flat means at most one
  diameter plus 3 mm high; released means no moving robot part within 1 mm of the rope.
- Same as in the simulation: the rope (8 mm thick, 989 mm long), physical grasping, the release and the rope at rest.

### `lock_picking`

- The lock is 3D-printed on a 735 × 210 × 28 mm board: two rotor discs (purple and blue) turning in printed rings, a
  green END plate on a post, and the key in one piece (about 90 g; simulation 120 g). Plate spacing, axis height,
  bores, keyways, tabs, start angles and stops are the simulation's.
- The rotor stops are physical (a steel dowel in an arc slot), and a felt pad holds each rotor where it is set; in the
  simulation going past a stop ends the episode. Only damage fails a trial.
- The judges check that the shaft is seen on both sides of every plate, that the long tab is at least 1 mm past END
  (a 1.0 mm feeler gauge slides between them) and that the key is released and at rest; the simulation measures
  offsets, tilt and clearances and lets the key stay held.

### `orbits`

- One piece of 4 mm yellow cord with both ends glued into a beech handle, 819 mm of free loop (simulation: 878 mm, two
  halves joined at a tie that can break). Here a cord torn or pulled out of the handle is the failure.
- The board, post and 40 mm wooden ball are fixed to the table; with no separator line, the judges check the board on
  its marks and nothing damaged.
- The cord and handle must be released and still for 3 s (the simulation allows holding); the goal square is a 4 mm
  tape whose inner edge is the limit, 1 mm stricter per side. Grasping is physical.

### `slotted_post_ring`

- Two hardwood uprights with a 28 mm slot on a board fixed to the table; the ring is printed in PLA as two halves glued
  together, 148 / 108 mm, 20 mm round section, about 76 g as in the simulation (a metal ring of this size would be too
  heavy for the YAM); a 7 mm hemp cord, 917 mm between the ties, with two wooden beads and two plywood discs.
- The separator (an invisible plane in the simulation) is a blue tape at the same place, and the AI is told about it.
  The goal square is a 4 mm green tape centred on the simulated border.
- Release is required here: the ring released and at rest for 3 s.

## Interface

The AI reaches the robot service on the robot PC through `/opt/tools/rw_client.py` over HTTP, or through the MCP
tools `efe-robot` ([docs/protocol/robot_api.md](../../docs/protocol/robot_api.md)).
- Actions: `joint_position`, 14 values (each arm's 6 joints and its gripper, 0 closed to 1 open), rows `dt` apart (a
  multiple of 1/30 s), at most 10 s per call. Targets outside the joint limits are clipped; a row faster than a joint's
  speed limit or outside the safe area is not run, nor any row after it.
- Observations: cameras `cam_top` (fixed) and `cam_left_wrist`, `cam_right_wrist` (on link 6), 640 × 480 RGB,
  calibrated; the proprioception `joint_pos` and `tcp_pose` (link 6 of each arm). `/kinematics` serves fk and ik.
- Not given: object poses, the checks, any success signal. Each instruction gives the directions, the scene's objects
  with their sizes and where they start.

## Grading

Two judges score each trial from its recordings ([docs/protocol/sop.md §5](../../docs/protocol/sop.md#5-judging)), by
the task's SOP §4, and from the final photo and any check the SOP asks for after the end (a caliper, a feeler gauge, a
push); for the buzz wire also from the touch log (`files/tools/touch_log_check.py`). The verifier (`tests/test.sh`, no network) writes `reward.json` `{"reward": 0}` and
`verdict.txt` `pending_judges`, a placeholder Harbor needs; the verdict goes into the trial sheet. `[metadata]
end_judgement` says how the episode is judged when it ends: `end`, the scene at that moment (most tasks); `history`,
some steps count as they happen and the rest on the scene at that moment (buzz wire: a touch; fiber bundling: a gripper
touching a fiber and the fibers' order of entry; IKEA 365+: its steps in order). The last
episode runs from the operator's last "Reset done" to the end; an episode that ends during a reset fails. A robot,
camera or network fault, or a scene set up wrong, voids a trial; it is run again.

## Tasks

| Task | RoboARC family | Goal | Step limit | end_judgement |
|---|---|---|---|---|
| [`roboarc-blanket-flatten-real`](roboarc-blanket-flatten-real/README.md) | `blanket_flatten` | unfold a blanket with one corner folded over, leave it flat, unstretched and still, let go | 16200 | `end` |
| [`roboarc-buzz-wire-real`](roboarc-buzz-wire-real/README.md) | `buzz_wire_3d` | guide a ring along a bent wire without touching it, lay the wand at the finish | 27000 | `history` |
| [`roboarc-cast-coil-real`](roboarc-cast-coil-real/README.md) | `cast_coil` | slide two comb-shaped pieces together into one cube, leave it on the table, let go | 10800 | `end` |
| [`roboarc-cast-keyhole-real`](roboarc-cast-keyhole-real/README.md) | `cast_keyhole` | take two interlocked plates apart: silver in a taped square, gold left of a taped line | 10800 | `end` |
| [`roboarc-fiber-bundling-real`](roboarc-fiber-bundling-real/README.md) | `fiber_bundling` | feed two fine fibers, tip first, and the front of a thick cable through a fixed ring, never touching a fiber with a gripper | 16200 | `history` |
| [`roboarc-hedgehog-in-cage-real`](roboarc-hedgehog-in-cage-real/README.md) | `hedgehog_in_cage` | take a spiky ball out of a fixed cage with three windows, lay all of it inside a taped green square, let go | 10800 | `end` |
| [`roboarc-horseshoe-ring-real`](roboarc-horseshoe-ring-real/README.md) | `horseshoe_ring` | free the copper ring from two linked horseshoes, lay it in a taped green square, horseshoes stay left of a blue line | 21600 | `end` |
| [`roboarc-ikea365-real`](roboarc-ikea365-real/README.md) | `ikea_ikea365` | rebuild the IKEA 365+ serving stand in order: turn its screw out and park it, cross member B on member A, screw them together, turn the stand over in the air, put the bowl on it, let go | 27000 | `history` |
| [`roboarc-interlocked-claws-real`](roboarc-interlocked-claws-real/README.md) | `interlocked_claws` | take a brown claw off a blue one it is hooked into, lay it in a taped green square; the blue claw stays left of a taped red line | 10800 | `end` |
| [`roboarc-knot-untying-real`](roboarc-knot-untying-real/README.md) | `knot_untying` | untangle a rope that crosses itself once, leave it flat and still | 16200 | `end` |
| [`roboarc-lock-picking-real`](roboarc-lock-picking-real/README.md) | `lock_picking` | push a two-tab key through two turning rotor plates and a fixed END plate, its long tab clear past END, and let go | 16200 | `end` |
| [`roboarc-orbits-real`](roboarc-orbits-real/README.md) | `orbits` | take a cord loop with its wooden handle off a post, over the ball on top, into a taped green square, and let go | 16200 | `end` |
| [`roboarc-slotted-post-ring-real`](roboarc-slotted-post-ring-real/README.md) | `slotted_post_ring` | take a ring off a slotted post threaded with a cord, lay it in a taped green square; cord, beads and discs left of a taped blue line | 13500 | `end` |

Every task: 1 h for the AI, up to 2 resets (the step limit counts the whole trial), the three cameras above, one start
state.
