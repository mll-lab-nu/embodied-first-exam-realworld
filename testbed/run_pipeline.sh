#!/bin/bash
# The whole pipeline against the stand-in robot PC, exactly as on a real robot:
#   the operator's part: start the robot service with a trial id (robot_pc.sh), press Reset done;
#   ours: scripts/run_trial.py (builds the task from /spec, runs Harbor, collects the trial folder), live board on :18090.
# Usage: testbed/run_pipeline.sh [trial id]
#   RW_AGENT=oracle (default: the scripted test agent) | codex | claude-code;  RW_MODEL=<model>;  RW_HARBOR_ARGS="--ak ..."
set -eu
R=$(cd "$(dirname "$0")/.." && pwd); TRIAL=${1:-T-PIPE-$(date +%H%M%S)}
"$R/testbed/robot_pc.sh" "$TRIAL"
export RW_CONSOLE_TOKEN=${RW_CONSOLE_TOKEN:-$(cat "${RW_TESTBED_DATA:-$R/testbed/trials}/.console_token")}
curl -sf -X POST -H "X-Token: $RW_CONSOLE_TOKEN" -d '{"kind": "reset_done"}' http://127.0.0.1:18080/api/button >/dev/null
export RW_RUNS=${RW_RUNS:-$R/testbed/runs}
RW_ROBOT_URL=http://172.17.0.1:18000 RW_CONSOLE_URL=http://127.0.0.1:18080 RW_BOARD_PORT=${RW_BOARD_PORT:-18090} \
  python3 "$R/scripts/run_trial.py" "$R/tasks/robodojo/robodojo-cover-blocks-real" 172.17.0.1 "${RW_AGENT:-oracle}" ${RW_MODEL:-}
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print({k: d[k] for k in ('reason','steps','agent_time_s','calls','assisted','checker')})" \
  "$RW_RUNS/$TRIAL/trial/final.json"
