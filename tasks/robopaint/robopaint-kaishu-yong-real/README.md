# Brush calligraphy: 永 (real robot)

| | |
|---|---|
| Simulation task | `robopaint-kaishu-yongzibafa-i00-standard` (RoboPaint 永字八法): this task is its first character, 永, with the same outlines, size, scene and scoring rules; 永 alone is not a released simulation task |
| Reference robot | one Franka Emika Panda (FER), stock Franka Hand clamping a printed brush adapter |
| Execution | wait (`/submit` returns when the motion is done) |
| Status | draft |

## Task

A Chinese brush is held by the arm above a writing board with a main sheet, a practice sheet and an ink dish. The AI
gets the target picture, the character 永 ("eternal") in regular script, 96 mm across with strokes 3–9 mm wide. It must:
1. dip the brush in ink (allowed before every stroke);
2. write the character on the main sheet in at most 5 strokes, each one continuous contact, pressing deeper where the
   stroke is wider (the mark widens with the press, about 4.4 mm at 4 mm and 9 mm at 8 mm);
3. call `/finish`. Ink is permanent; the practice sheet may be used freely.

The main sheet is scanned and scored against the target (overlap, edges, every stroke covered, no stray ink); two
judges count the strokes and check the writing from the recordings.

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
`/app/task/target.png` in its container (`environment/target.png`), with its licence notice.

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
| `files/judges/` | **judges only, never on the AI host**: the scan scorer, the stroke and path-rule tool, the stroke outlines, the reference solution; `make_task.py --out` leaves it out |

## Notes

- The simulated brush never runs dry, re-points its tuft on every dip and has no paper physics (no bleeding); a real
  brush and paper differ. Avoid raw xuan paper (生宣): the ink spreads beyond the simulated mark.
- The reference solution writes at 13–16 mm/s and presses at most 7.9 mm; it has never run on a real arm. Its longest
  stroke takes 7.6 s, within one `/submit` (at most 10 s); a slower stroke takes several calls, and between them the brush
  rests on the paper.
- The scorer has been checked on simulated print-and-scan images only, not yet on a real scan.
