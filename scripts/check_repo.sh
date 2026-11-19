#!/bin/bash
# The repository's checks, before merging a change to the service, the tools or a task (docs/maintainers.md):
#   1. every task's generated SOP.md and instruction.md are up to date (make_task.py --check, with its reference /spec);
#   2. the robot service's self-check and conformance test pass with the fake robot, for every task it fits.
# The whole pipeline with Harbor and the MuJoCo robot: testbed/run_pipeline.sh.
set -u
R=$(cd "$(dirname "$0")/.." && pwd); cd "$R"; fail=0
DATA=$(mktemp -d); trap 'rm -rf "$DATA"' EXIT
echo "== generated files"
for t in tasks/*/*/; do
  t=${t%/}; spec=testbed/spec.json
  [ -f "$t/files/spec_reference.json" ] && spec=$t/files/spec_reference.json
  [ -f "$t/sites/reference_spec.json" ] && spec=$t/sites/reference_spec.json
  if python3 scripts/make_task.py "$t" --site "$t/sites/reference.md" --spec "$spec" --check; then echo "ok    $t"
  else echo "STALE $t"; fail=1; fi
done
echo "== the robot service with the fake robot"
for t in tasks/robodojo/*/; do
  t=${t%/}
  if python3 robot_service/service.py --driver fake --check --task "$t" --data "$DATA" > "$DATA/log" 2>&1; then
    echo "ok    $t: $(grep '^\[check\] [0-9]' "$DATA/log" | cut -d';' -f1)"
  else echo "FAIL  $t"; grep -E "^(FAIL|\[check\])" "$DATA/log"; fail=1; fi
done
exit $fail
