#!/bin/sh
cd "$(dirname "$0")/.."; L=results/run_h6.log
echo "start $(date)" > $L
BLOCK=4b python3 scripts/h6_ccl.py results/h6_4b.json >> $L 2>&1; cp results/h6_server.log results/h6_server_4b.log
BLOCK=4b python3 scripts/h6_tasks.py c1 2 results/h6_tasks_c1.json >> $L 2>&1
BLOCK=9b C4_CTX=65536 python3 scripts/h6_ccl.py results/h6_9b.json >> $L 2>&1; cp results/h6_server.log results/h6_server_9b.log
BLOCK=9b C4_CTX=65536 python3 scripts/h6_tasks.py c4 2 results/h6_tasks_c4.json >> $L 2>&1
echo "end $(date)" >> $L
pmset -g log | grep -E "^$(date +%F).* (Sleep|Wake) " | tail -6 >> $L
