"""POST HOC check (2026-12-25, after splits 0-3 were seen): false alarms after the fixed re-tune on the worst folds.
Runs tuning and the false-alarm check only (no episodes). Usage: python scripts/phase4/c_fa_check.py
"""
import sys, warnings; sys.path.insert(0, "/home/gin/edge-arm-sim-diagnosis"); warnings.filterwarnings("ignore")
import numpy as np
from scripts.phase4 import c_picks_lost as C, b_analysis as BA
rows = BA.load(); T, scenes, park_dir = C.load_tables(rows)
scene_ph = np.nanmean(np.stack([T[("healthy", 0.0, 0)][:, 7], T[("healthy", 0.0, 1)][:, 7]]), 0)
objs = sorted({o for o, _ in scenes}); st = C.SETTINGS["MAIN"]
for s, which in ((2, 1), (1, 1), (3, 0)):
    perm = np.random.default_rng(1000 + s).permutation(len(objs)); half = {objs[j] for j in perm[:21]}
    ia = np.array([i for i, (o, _) in enumerate(scenes) if o in half]); ib = np.array([i for i, (o, _) in enumerate(scenes) if o not in half])
    ra = [r for r in rows if r["object"] in half]; rb = [r for r in rows if r["object"] not in half]
    tu, sc, rr = (ia, ib, ra) if which == 0 else (ib, ia, rb)
    f = C.fold(rows, T, park_dir, scene_ph, st, tu, sc, rr, 10 * s + 1 + which, 1, conds=[], rival_choice=False)
    print(s, which, "before", {k: round(v, 2) for k, v in f["fa_per_24000_scoring"].items()}, "after", {k: round(v, 2) for k, v in f["fa_after"].items()}, "equal", f["fa_equal_after"], flush=True)
