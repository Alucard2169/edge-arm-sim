#!/bin/bash
# EXPLORATORY (owner, 2026-12-24): the remaining q8 stages, one at a time. Stage fix resumes from its recorded rows.
set -e
cd /home/gin/edge-arm-sim
source .venv/bin/activate
export OMP_NUM_THREADS=1 EDGE_ARM_YCB_ROOT=/home/gin/edge-arm-sim/ext/pilot_objects
O=results/q8-crop-wall
nice -n 19 python -m scripts.q8_crop_wall_trials --stage fix --resume --out $O
echo FIX_DONE
nice -n 19 python - <<'PY'
import numpy as np, scripts.q3_pilot_tree as PT, scripts.q8_crop_wall_trials as Q
rows = Q.pilot_rows("results/q3-pilot/trials"); near, away = Q.pick_states(rows)
for s in (near[0], near[5], away[0]):
    w = PT.replay_world([s["object"]], s["ps"], [{"opt": s["first"], "nseed": s["nseed"], "centres": [], "expect": {"outcome": s["outcome"], "final_pose": s["final_pose"]}}])
    per = Q.Perceiver(w); nseed = PT.noise_seed("pilot", s["obj_index"], s["ps"], 2 + 9 * (s["first"] == "L"), 0)
    de = per.depth_e(nseed); obj = de < (Q.H_E - 0.01) - 0.005
    g, info = per.grasp(de, "e")
    print("check e:", s["object"], "near" if s["near"] else "away", "robot seen", per.view_e_clear(), "object px", int(obj.sum()),
          "grasp-centre offset mm", np.round(1000 * np.subtract(g.xy, s["final_pose"][:2]), 1), "wall mm", round(info.get("wall_dist_mm", -1), 1), flush=True)
    assert obj.sum() > 50 and info["camera_height"] == Q.H_E
    per.close(); w.close()
PY
nice -n 19 python -m scripts.q8_crop_wall_trials --stage fixe --out $O
echo FIXE_DONE
nice -n 19 python -m scripts.q8_crop_wall_trials --stage first --variants d e --out $O
echo FIRST_DONE
nice -n 19 python -m scripts.q8a_crop_flaw > $O/crop_flaw.log 2>&1
nice -n 19 python -m scripts.q8b_crop_wall_analysis > $O/analysis_step2.log 2>&1
V=$(python3 -I -c "import json; print(json.load(open('$O/analysis.json'))['best_setup']['chosen'])")
echo "best setup: $V"
nice -n 19 python -m scripts.q8_crop_wall_trials --stage cands --variant "$V" --out $O
nice -n 19 python -m scripts.q8b_crop_wall_analysis > $O/analysis_final.log 2>&1
echo ALL_DONE
