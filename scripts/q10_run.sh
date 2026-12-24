#!/bin/bash
# FINAL EXPERIMENT chain (owner-approved 2026-12-24): main trials -> timing on a quiet CPU -> analysis, once.
# Nothing else runs on the CPU meanwhile. Stops if main does not finish cleanly.
set -e
cd /home/gin/edge-arm-sim
source .venv/bin/activate
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
O=results/q10-final
nice -n 19 python -m scripts.q10_final_trials --stage main --out $O > $O/main.log 2>&1
grep -q MAIN_DONE $O/main.log || { echo "MAIN_NOT_DONE" >> $O/chain.log; exit 1; }
echo "MAIN_DONE $(date '+%H:%M')" >> $O/chain.log
nice -n 19 python -m scripts.q10_final_trials --stage timing --out $O > $O/timing.log 2>&1
echo "TIMING_DONE $(date '+%H:%M')" >> $O/chain.log
nice -n 19 python -m scripts.q10b_final_analysis --out $O > $O/analysis.log 2>&1
echo "ALL_DONE $(date '+%H:%M')" >> $O/chain.log
