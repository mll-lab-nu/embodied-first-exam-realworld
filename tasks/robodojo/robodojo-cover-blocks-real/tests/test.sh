#!/bin/bash
# Verifier: no network. Real-robot trials are judged by people from the recordings on the robot PC
# (docs/protocol/sop.md §5); the verdict is entered later. Harbor needs a number here, so reward 0 is a placeholder.
rm -rf /logs/verifier/*; mkdir -p /logs/verifier
echo '{"reward": 0}' > /logs/verifier/reward.json
echo 'pending_judges' > /logs/verifier/verdict.txt
cat /logs/verifier/reward.json /logs/verifier/verdict.txt
