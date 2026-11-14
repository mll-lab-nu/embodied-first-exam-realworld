#!/bin/bash
# Start the fake robot PC: the robot service (robot_service/service.py) with the MuJoCo cover_blocks driver, in a container.
#   AI API   172.17.0.1:18000  (the docker host's bridge address: reachable from containers, not from outside)
#   console  127.0.0.1:18080  (open through an SSH tunnel: ssh -L 18080:127.0.0.1:18080 <host>)
# Usage: testbed/robot_pc.sh <trial id> [IC-01] [path of service.json in the repo]
set -eu
R=$(cd "$(dirname "$0")/.." && pwd)
TRIAL=${1:?usage: robot_pc.sh <trial id> [IC] [service.json]}; IC=${2:-IC-01}
CFG=${3:-tasks/robodojo/robodojo-cover-blocks-real/service.json}
DATA=${RW_TESTBED_DATA:-$R/testbed/trials}; mkdir -p "$DATA"
TOKEN=${RW_CONSOLE_TOKEN:-$(head -c 9 /dev/urandom | base64 | tr -d '/+=')}
docker rm -f rw-testbed-robotpc >/dev/null 2>&1 || true
export RW_CONSOLE_TOKEN=$TOKEN; umask 077; echo "$TOKEN" > "$DATA/.console_token"; umask 022
docker run -d --name rw-testbed-robotpc --cpus 6 -m 8g --user "$(id -u):$(id -g)" -e HOME=/tmp \
  -p 172.17.0.1:18000:8000 -p 127.0.0.1:18080:8080 \
  -e MUJOCO_GL=osmesa -e RW_CONSOLE_TOKEN -e RW_AGENT_WATCH -e PYTHONPATH=/opt/rw -v "$R":/opt/rw:ro -v "$DATA":/data/trials \
  rw-testbed-mujoco:local \
  python3 -u /opt/rw/robot_service/service.py \
    --driver testbed.mujoco_cover_blocks.driver:MujocoCoverBlocks --driver-args "{\"ic\": \"$IC\"}" \
    --task "/opt/rw/$CFG" --trial "$TRIAL" --data /data/trials --console-bind 0.0.0.0 \
    >/dev/null
for i in $(seq 120); do curl -sf http://172.17.0.1:18000/spec >/dev/null && break; sleep 1; done
curl -sf http://172.17.0.1:18000/spec >/dev/null || { echo "the robot PC did not start: docker logs rw-testbed-robotpc" >&2; exit 1; }
echo "robot PC up: AI API http://172.17.0.1:18000  console http://127.0.0.1:18080/?token=<$DATA/.console_token>  data $DATA/$TRIAL"
