#!/bin/bash
# The repository's checks, before merging a change to the service, the tools or a task (docs/maintainers.md;
# each rule and its check: docs/protocol/tasks.md, "Checks"):
#   1. one protocol id, eai-standard/3.0, in every tracked file;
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
