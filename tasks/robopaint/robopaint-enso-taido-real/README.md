# One-stroke ensō (real robot)

| | |
|---|---|
| Simulation task | none released: the ensō was set up and solved in the RoboPaint simulation of Embodied First Exam (same scene, brush and scorer as `robopaint-kaishu-yongzibafa-i00-standard`), but it is not a published task |
| Reference robot | one Franka Emika Panda (FER), stock Franka Hand clamping a printed brush adapter |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

A Chinese brush is held by the arm above a writing board with a main sheet, a practice sheet and an ink dish. The AI
gets the target picture, a Zen brush circle (ensō) after Taidō Sōtō (19th century, public domain): a ring about
165 mm across, 14.3 mm wide at the heavy start and tapering to a 1.3 mm hairline at the end. It must:
1. dip the brush in ink;
2. write the whole ring on the main sheet in **one single stroke**, about 480 mm of brush path in one contact,
   pressing deeper where the ring is wider (the reference presses up to 15 mm, where the mark stops widening);
3. call `/finish`. Ink is permanent; the practice sheet may be used freely.

**Harder than 永** ([robopaint-kaishu-yong-real](../robopaint-kaishu-yong-real/README.md)), same scene, brush, adapter
and scorer:
- one contact only: lifting, pausing to re-dip or adding a stroke fails;
- the press must change continuously around the ring, from about 15 mm down to a 1 mm taper;
- stricter picture rule: overlap ≥ 0.92 (永: 0.80), each of 14 ring sections ≥ 85 % covered. In simulation, writing
  along the ring's centre line with the press set from the width scores 0.79, and the same corrected for the hairs'
  trailing 0.90: both fail.

The main sheet is scanned and scored against the target (overlap, edges, every section covered, no stray ink); two
judges check the single stroke from the recordings.

## AI settings

| | |
|---|---|
| Time limit | 60 minutes |
| Step limit | 72000 steps (1 step = 50 ms): the whole hour, so in practice only the time limit binds |
| Retries | 0 (no `/reset`) |
| Action | 8 values: 7 joint targets + the gripper, which is not executed (it stays closed on the brush) |
| The AI's cameras | `canvas_cam`, `scene_cam`, `side_cam`, `practice_cam` |
| Chat with the operator | no (official trials) |

These settings are in `service.json`, read by the robot service at start. The AI also gets the target picture, at
`/app/task/target.png` in its container (`environment/target.png`).

**Robot requirement**: the driver's state must include the group `tcp_pose` (7 values: the brush tip's pose in the
world frame), and its `fk()` must serve the link `brush_tip` and the flange (both are in the safe area). The judges'
stroke and path-rule tool (`files/judges/path_rules.py`) reads the tip from `proprio.csv`; the service refuses to start
without `tcp_pose`.

## Site

What a lab may change (paper height, ink dish, brush, cameras, ...), the allowed ranges and the reference values:
[sites/reference.md](sites/reference.md). Everything else, the sheet and its place included, is the same in every
lab. `sites/reference_spec.json` is an illustrative `/spec` of the reference robot, used only to generate the
repository's `instruction.md`.

## Operator procedure

[SOP.md](SOP.md):
1. [Scene](SOP.md#1-scene): layout and a simulation view, coordinate frame (origin sheet with an AprilTag), positions, setting the scene
2. [Robot](SOP.md#2-robot): any 7-joint arm that meets the requirements; brush calibration; its cameras
3. [Objects](SOP.md#3-objects): board, printed sheets, ink dish, brushes and adapters
4. [Success](SOP.md#4-success): the judges' cameras, strokes and path rules from the robot's record, scan and scorer, writing, failures

## Files

| File | Content |
|---|---|
| `template/task.md`, `template/SOP.md` | templates of the AI's task text and of the operator SOP |
| `sites/` | site tables: `reference.md`, and one per lab; `reference_spec.json`, the reference robot's `/spec` |
| `site_schema.json` | the site table's definition (for the tools) |
| `SOP.md`, `instruction.md` | the reference site's SOP and the AI's prompt, **generated, never edited by hand** (with `sites/reference_spec.json`); the evaluator generates each lab's with `scripts/make_task.py` |
| `service.json` | task settings read by the robot service |
| `task.toml`, `environment/`, `tests/` | Harbor configuration: the AI container (with `target.png`) reaches the robot PC through `ROBOT_URL`; the verifier only marks the trial "pending judges" |
| `files/` | print files, the brush adapter, layout and simulation images ([files/README.md](files/README.md)) |
| `files/judges/` | **judges only, never on the AI host**: the scan scorer, the stroke and path-rule tool, the ring-section outlines, the reference solution; `make_task.py --out` leaves it out |

## Notes

- The simulated brush never runs dry, re-points its tuft on every dip and has no paper physics (no bleeding); a real
  brush and paper differ. Avoid raw xuan paper (生宣): the ink spreads beyond the simulated mark.
- One dip must carry ink for the whole ring: check it in the brush calibration (SOP section 2).
- The ring takes about 48 s on the paper, so at least 5 `/submit` calls (at most 10 s each); between calls the brush
  rests on the paper and the ink spreads, which the simulation does not model. The AI's prompt says so.
- The reference solution writes at 10 mm/s and presses up to 15.0 mm; it has never run on a real arm.
- The scorer has been checked on simulated print-and-scan images only, not yet on a real scan.
