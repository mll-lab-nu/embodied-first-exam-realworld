#!/bin/bash
# Verifier: no network. The judges score real-robot trials from the recordings (protocol/SOP.md §5), so this only
# records that the episode was collected; the verdict is entered later from the judge sheets.
rm -rf /logs/verifier/*; mkdir -p /logs/verifier
f=/data/records/final.json
if [ -f "$f" ]; then
  python3 -c "import json,sys; d=json.load(open('$f')); json.dump({'reward': 0, 'collected': 1, 'verdict': 'pending_judges', 'ended_by': d.get('ended_by')}, sys.stdout)" > /logs/verifier/reward.json
else
  echo '{"reward": 0, "collected": 0, "verdict": "void_no_records"}' > /logs/verifier/reward.json
fi
cat /logs/verifier/reward.json
