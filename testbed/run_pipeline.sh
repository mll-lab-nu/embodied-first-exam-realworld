#!/bin/bash
# Pipeline test: the real task folder, run by Harbor exactly as on a real robot, against the fake robot PC.
#   1. start the fake robot PC (robot_pc.sh) — the AI container reaches it at 172.17.0.1:18000, nothing in between;
#   2. make the lab's task with scripts/make_task.py (site file + the robot's /spec; the robot PC goes in the allowlist),
#      and for the oracle add the scripted test agent as solution/ (Harbor's oracle agent runs it in the AI container);
#   3. harbor run; then show what the robot PC recorded.
# Usage: testbed/run_pipeline.sh [trial id]
#   RW_AGENT=oracle (default: the scripted test agent) | codex | claude-code;  RW_MODEL=<model>;  RW_HARBOR_ARGS="--ak ..."
set -eu
R=$(cd "$(dirname "$0")/.." && pwd); TRIAL=${1:-T-PIPE-$(date +%H%M%S)}
W=${RW_WORK:-$R/testbed/runs/$TRIAL}; rm -rf "$W"; mkdir -p "$W"
TOKEN=$(head -c 9 /dev/urandom | base64 | tr -d '/+='); export RW_CONSOLE_TOKEN=$TOKEN
if [ "${RW_AGENT:-oracle}" != oracle ]; then   # the console's view of the AI container: agent_watch reads Harbor's agent log
  python3 "$R/agent_side/agent_watch.py" --log "$W/jobs/*/*/agent/*.txt" --token "$TOKEN" --bind 127.0.0.1 --port 18798 \
    > "$W/agent_watch.log" 2>&1 &
  WATCH_PID=$!; trap 'kill $WATCH_PID 2>/dev/null' EXIT
  export RW_AGENT_WATCH="http://127.0.0.1:18798/?token=$TOKEN"
fi
"$R/testbed/robot_pc.sh" "$TRIAL"
for i in $(seq 120); do curl -sf http://172.17.0.1:18000/spec >/dev/null && break; sleep 1; done
curl -sf -X POST -H "X-Token: $TOKEN" -d '{"kind": "reset_done"}' http://127.0.0.1:18080/api/button >/dev/null   # the operator's button
T=$R/tasks/robodojo/robodojo-cover-blocks-real   # the lab's deployment of the task: site file + this robot's /spec
python3 "$R/scripts/make_task.py" "$T" --site "${RW_SITE:-$T/sites/reference.md}" --spec-url http://172.17.0.1:18000/spec --out "$W/task"
if [ "${RW_AGENT:-oracle}" = oracle ]; then
  mkdir -p "$W/task/solution"; cp "$R/testbed/test_agent.py" "$W/task/solution/"
  printf '#!/bin/bash\npython3 /solution/test_agent.py\n' > "$W/task/solution/solve.sh"; chmod +x "$W/task/solution/solve.sh"
fi
RW_ROBOT_URL=http://172.17.0.1:18000 harbor run -p "$W/task" -a "${RW_AGENT:-oracle}" ${RW_MODEL:+-m "$RW_MODEL"} ${RW_HARBOR_ARGS:-} -o "$W/jobs" -n 1 \
  2>&1 | tail -20
echo "---- robot PC trial folder"; ls "$R/testbed/trials/$TRIAL" "$R/testbed/trials/$TRIAL/video"
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print({k: d[k] for k in ('reason','steps','agent_time_s','calls','assisted','checker')})" "$R/testbed/trials/$TRIAL/final.json"
echo "---- agent output"; find "$W/jobs" -name test_agent.json -exec cat {} \; 2>/dev/null | head -40
