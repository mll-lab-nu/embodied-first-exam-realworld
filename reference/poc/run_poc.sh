#!/bin/bash
# Runs the PoC's scenarios as Harbor would run a trial: compose up, the agent's code in rr-main, the collect hooks
# (kill the agent's processes, then SIGUSR1 the shim through rcb_limited.py end), the artifacts copied out, a verifier
# with no network. Usage: ./run_poc.sh [solve|estop_external|estop_agent|crash|mismatch ...]  (default: all)
set -u
cd "$(dirname "$0")"
OUT="$PWD/out"; mkdir -p "$OUT" live
DC="docker compose -p rrpoc"
scen=("$@"); [ ${#scen[@]} -eq 0 ] && scen=(solve estop_external estop_agent crash mismatch monitor)
$DC build -q || exit 1
for s in "${scen[@]}"; do
  echo "================ scenario: $s"
  $DC down -v -t 2 >/dev/null 2>&1
  if [ "$s" = mismatch ]; then
    $DC up -d bridge >/dev/null 2>&1; sleep 1
    # someone left the cube 3 cm off before the trial: scene verification must refuse the episode (infra, rerun)
    for i in $(seq 20); do docker exec rr-bridge python bridge.py op nudge_cube >/dev/null 2>&1 && break; sleep 0.5; done
  fi
  : > live/agent.log
  $DC up -d >/dev/null 2>&1
  for i in $(seq 60); do docker exec rr-main python -c "import requests;requests.get('http://localhost:8000/spec',timeout=2)" >/dev/null 2>&1 && break; sleep 1; done
  case "$s" in
    solve) docker exec rr-main python -u /app/agent_demo.py solve | tee -a live/agent.log ;;
    monitor)
      M=http://127.0.0.1:8799
      ( timeout 14 curl -sN $M/events > "$OUT/.sse.txt" ) &
      ( sleep 1; curl -s $M/ | grep -c "rr cell monitor" | sed 's/^/  [viewer] page served: /'
        timeout 2 curl -s $M/stream.mjpg | grep -ac "Content-Type: image/jpeg" | sed 's/^/  [viewer] MJPEG frames in 2 s: /'
        for v in 1 2 3; do timeout 12 curl -s $M/stream.mjpg >/dev/null & done   # three more viewers watching all along
        sleep 0.5; echo "  [operator] hint"; curl -s -X POST --data "the cube is a little to your left; approach slowly" $M/hint >/dev/null
        sleep 1.5; echo "  [operator] pause"; curl -s -X POST $M/pause >/dev/null
        sleep 2; echo "  [operator] resume"; curl -s -X POST $M/resume >/dev/null ) &
      docker exec rr-main python -u /app/agent_demo.py watched | tee -a live/agent.log; wait ;;
    estop_external|estop_agent)
      cause=${s#estop_}
      ( sleep 3; echo "  [operator] e-stop, cause=$cause"; docker exec rr-bridge python bridge.py op estop "$cause" >/dev/null ) &
      docker exec rr-main python /app/agent_demo.py slow; wait ;;
    crash)
      ( sleep 3; echo "  [infra] kill -9 the shim mid-chunk"; docker exec rr-sim sh -c 'kill -9 $(cat /data/server.pid)' ) &
      docker exec rr-main python /app/agent_demo.py slow; wait ;;
    mismatch) docker exec rr-main python /app/agent_demo.py probe 2>&1 | tail -3 ;;
  esac
  # collect hooks: the agent's processes first, then the episode's end
  docker exec rr-main sh -c 'kill -9 -1 2>/dev/null; exit 0'
  docker exec rr-sim python3 /srv/rcb_limited.py end /data --timeout 60
  rm -rf "$OUT/$s"; mkdir -p "$OUT/$s"
  docker cp rr-sim:/data/. "$OUT/$s/data" >/dev/null; docker cp rr-bridge:/rr_log/. "$OUT/$s/bridge_log" >/dev/null
  docker cp rr-monitor:/rec/. "$OUT/$s/monitor_rec" >/dev/null 2>&1; cp live/agent.log "$OUT/$s/agent.log"
  [ -f "$OUT/.sse.txt" ] && mv "$OUT/.sse.txt" "$OUT/$s/sse.txt"
  python3 -c "import json,sys;L=[json.loads(l) for l in open('$OUT/$s/bridge_log/bridge.jsonl') if '\"state\"' in l];print('  bridge loop: max lateness %.2f ms over %d samples' % (max([x.get('late_ms',0) for x in L] or [0]), len(L)))"
  echo "  bridge events:" $(grep -v '"ev": "state"' "$OUT/$s/bridge_log/bridge.jsonl" | python3 -c "import sys,json;print(', '.join(json.loads(l)['ev']+(':'+str(json.loads(l).get('why') or json.loads(l).get('reason') or json.loads(l).get('arg') or '')) for l in sys.stdin))")
  echo -n "  verifier (network none): "
  docker run --rm --name rr-verifier --network none --cpus 1 -m 512m -v "$OUT/$s/data:/data:ro" -v "$PWD/tests:/tests:ro" python:3.12.14-slim python /tests/grade.py /data | tee "$OUT/$s/reward.json"
done
$DC down -v -t 2 >/dev/null 2>&1
