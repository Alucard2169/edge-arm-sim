#!/bin/bash
cd /home/gin/edge-arm-sim-diagnosis
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
nice -n 19 /home/gin/edge-arm-sim/.venv/bin/python -m scripts.phase4.c_picks_lost --splits 20 --settings MAIN,BEST --group position > results/phase4/c_picks_lost/c.log 2>&1
