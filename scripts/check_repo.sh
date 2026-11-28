#!/bin/bash
# The repository's checks, before merging a change to the service, the tools or a task (docs/maintainers.md;
# each rule and its check: docs/protocol/tasks.md, "Checks"):
#   1. one protocol id, eai-standard/3.0, in every tracked file, and /spec.timing.deviations as robot_api.md lists them;
#   2. every task's structure (scripts/check_tasks.py);
#   3. every task's generated SOP.md and instruction.md are up to date (make_task.py --check, with its reference /spec);
#   4. the robot service's self-check and conformance test pass with the fake robot, alone and for every task it fits.
# The whole pipeline with Harbor and the MuJoCo robot: testbed/run_pipeline.sh.
set -u
R=$(cd "$(dirname "$0")/.." && pwd); cd "$R"; fail=0
DATA=$(mktemp -d); trap 'rm -rf "$DATA"' EXIT
echo "== one protocol id"
if git grep -nIP 'efe-robot/\d|eai-standard/(?!3\.0\b)\d' -- . ':!scripts/check_repo.sh' ':!scripts/check_tasks.py'; then
  echo "FAIL  another protocol id than eai-standard/3.0 (above)"; fail=1
else echo "ok    eai-standard/3.0 only"; fi
echo "== /spec.timing.deviations: every row of docs/protocol/robot_api.md section 6, in every reference /spec"
if python3 - <<'PY'
import glob, json, re, sys
sys.path.insert(0, "robot_service"); import service
doc = open("docs/protocol/robot_api.md").read().split("## 6.", 1)[1].split("\n## ", 1)[0]
rows = [ln for ln in doc.splitlines() if ln.startswith("| ") and not ln.startswith(("| eai-standard", "|---"))]
bad = [] if len(rows) == len(service.DEVIATIONS) else [f"robot_api.md section 6 has {len(rows)} rows, DEVIATIONS {len(service.DEVIATIONS)}"]
bad += [f for f in ["testbed/spec.json"] + glob.glob("tasks/*/*/sites/reference_spec.json")
        if json.load(open(f))["timing"]["deviations"] != service.DEVIATIONS]
bad and print("\n".join(bad)); sys.exit(1 if bad else 0)
PY
then echo "ok    the same differences in the docs, the service and the reference specs"
else echo "FAIL  (above)"; fail=1; fi
echo "== task structure"
python3 scripts/check_tasks.py --summary || fail=1
echo "== generated files"
for t in tasks/*/*/; do
  t=${t%/}; spec=testbed/spec.json
  [ -f "$t/sites/reference_spec.json" ] && spec=$t/sites/reference_spec.json
  if python3 scripts/make_task.py "$t" --spec "$spec" --check; then echo "ok    $t"
  else echo "STALE $t"; fail=1; fi
done
echo "== the robot service with the fake robot"
for t in "" tasks/robodojo/*/; do
  t=${t%/}
  if python3 robot_service/service.py --driver fake --check ${t:+--task "$t"} --data "$DATA" > "$DATA/log" 2>&1; then
    echo "ok    ${t:-(no task)}: $(grep '^\[check\] [0-9]' "$DATA/log" | cut -d';' -f1)"
  else echo "FAIL  ${t:-(no task)}"; grep -E "^(FAIL|\[check\]|\[robot\] refusing)" "$DATA/log"; fail=1; fi
done
exit $fail
