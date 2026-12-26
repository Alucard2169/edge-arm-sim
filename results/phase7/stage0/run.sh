#!/bin/sh
# Phase 7 Stage 0 (docs/phase7/plan.md §7): one process, single-threaded, nice 19, q8 pace() before every forked run.
cd "$(dirname "$0")/../../.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
exec nice -n 19 /home/gin/edge-arm-sim/.venv/bin/python -m scripts.phase7.stage0 --out results/phase7/stage0
