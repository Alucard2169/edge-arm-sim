#!/bin/bash
cd /home/gin/edge-arm-sim-diagnosis
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
nice -n 19 /home/gin/edge-arm-sim/.venv/bin/python -m scripts.phase4.b0_bin_edges > results/phase4/b_signals/b0.log 2>&1
