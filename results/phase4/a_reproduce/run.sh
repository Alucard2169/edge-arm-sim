#!/bin/bash
# Step (a): both parts, one after the other, single thread, nice 19.
cd /home/gin/edge-arm-sim-diagnosis
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
for part in 0 1; do
  nice -n 19 /home/gin/edge-arm-sim/.venv/bin/python -m scripts.phase4.a_reproduce $part > results/phase4/a_reproduce/part$part.log 2>&1
done
echo ALL_DONE >> results/phase4/a_reproduce/part1.log
