"""POST HOC (2026-12-25, after splits 0-3 were seen): healthy references (failure rate p0, mean and SD of each
signal) on the tuning and scoring halves of splits 2 and 3. Usage: python scripts/phase4/c_fa_cause.py
"""
import sys; sys.path.insert(0, "/home/gin/edge-arm-sim-diagnosis")
import numpy as np
from scripts.phase4 import c_picks_lost as C, b_analysis as BA
rows = BA.load(); T, scenes, park_dir = C.load_tables(rows)
objs = sorted({o for o, _ in scenes}); st = C.SETTINGS["MAIN"]
for s in (2, 3):
    perm = np.random.default_rng(1000 + s).permutation(len(objs)); half = {objs[j] for j in perm[:21]}
    ia = np.array([i for i, (o, _) in enumerate(scenes) if o in half]); ib = np.array([i for i, (o, _) in enumerate(scenes) if o not in half])
    for name, tu, sc in (("A->B", ia, ib), ("B->A", ib, ia)):
        Tf, _ = C.recentre(T, [], tu)
        mt, sdt, pt = C.healthy_stats(Tf, st, tu, np.random.default_rng(0))
        ms, sds, ps = C.healthy_stats(Tf, st, sc, np.random.default_rng(0))
        print(s, name, "p0 tune %.3f score %.3f" % (pt, ps), " ".join(f"{k}: mu {mt[k]:.2f}->{ms[k]:.2f} sd {sdt[k]:.2f}->{sds[k]:.2f}" for k in ("arm", "bin", "width", "slip")))
