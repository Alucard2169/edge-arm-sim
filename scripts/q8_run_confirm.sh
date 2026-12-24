#!/bin/bash
# EXPLORATORY (owner, 2026-12-24 17:53 IST): after scripts/q8_run_all.sh, the step-3 confirmation runs (replaced go/no-go).
set -e
cd /home/gin/edge-arm-sim
source .venv/bin/activate
export OMP_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
O=results/q8-crop-wall
while kill -0 "$1" 2>/dev/null; do sleep 20; done
grep -q ALL_DONE $O/run_all.log || { echo "q8_run_all.sh did not finish"; exit 1; }
nice -n 19 python -m scripts.q8_crop_wall_trials --stage confirm --out $O
nice -n 19 python -m scripts.q8b_crop_wall_analysis > $O/analysis_final.log 2>&1
echo ALL_DONE
