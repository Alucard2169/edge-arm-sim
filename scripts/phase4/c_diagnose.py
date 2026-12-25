"""POST HOC (written 2026-12-25 after the MAIN same-data step-c result was seen): instrumented copy of
c_picks_lost.run for M and B2 on the same-data fold at MAIN, position group. Logs per condition picks lost, the
first alarm, labels and actions. c_picks_lost.py itself is not changed. Diagnosis only; not part of the go rule.
Usage: python scripts/phase4/c_diagnose.py > results/phase4/c_picks_lost/diagnose_same_data_MAIN.txt
"""
import sys, json, math
from collections import Counter
import numpy as np
sys.path.insert(0, "/home/gin/edge-arm-sim-diagnosis")
from scripts.phase4 import c_picks_lost as C
from scripts.phase4 import b_analysis as BA

def run_dbg(method, det, kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, idx, N, rng):
    vals, sch = C.schedule(kind, full, R)
    nz = C.Noise(st, N, rng)
    S = np.zeros((N, len(det.names))); active = np.ones(N, bool); lost = np.zeros(N); down_tot = np.zeros(N)
    first_name = ["-"] * N; first_lab = ["-"] * N; first_pick = np.full(N, -1); nact = np.zeros(N, int); fixpick = np.full(N, -1)
    stop_dir = rng.uniform(0, 2 * np.pi, N); abuf = np.zeros((N, C.STOP, 4)); cnt = np.zeros(N, int)
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]; ph_mean = float(np.mean(scene_ph[idx]))
    acts = Counter()
    for i, (lv, nxt, w) in enumerate(sch):
        sc = rng.choice(idx, N)
        hrow = np.where(rng.integers(0, 2, N)[:, None] == 0, H0[sc], H1[sc])
        row = (lambda L: hrow if L == 0 else T[(kind, round(vals[L], 6), 0)][sc])
        A = row(lv).copy()
        s = (rng.random(N) < np.nan_to_num((1 - w) * row(lv)[:, 7] + w * row(nxt)[:, 7], nan=1 - p0)).astype(float)
        A[:, 7] = s
        if kind in ("park", "cam+park"):
            if i % C.STOP == 0: stop_dir = rng.uniform(0, 2 * np.pi, N)
            dth = stop_dir - park_dir[sc]; c, sn = np.cos(dth), np.sin(dth)
            if kind == "cam+park":
                ex, ey = A[:, 0] - A[:, 2], A[:, 1] - A[:, 3]
                A[:, 0], A[:, 1] = A[:, 2] + c * ex - sn * ey, A[:, 3] + sn * ex + c * ey
            else:
                A[:, 0], A[:, 1] = c * A[:, 0] - sn * A[:, 1], sn * A[:, 0] + c * A[:, 1]
        A = nz.apply(A)
        lost += active * (scene_ph[sc] - s)
        S = np.where(active[:, None], np.maximum(0.0, S + det.inc(C.zsig(A, mu, sd, st["force"]), s)), 0.0)
        abuf[:, i % C.STOP] = A[:, 0:4]; cnt = np.minimum(cnt + 1, C.STOP)
        fired = active & (S > det.h[None, :]).any(1)
        for e in np.nonzero(fired)[0]:
            name = det.names[int(np.argmax(S[e] - det.h))]
            buf = abuf[e, :cnt[e]]
            down, fixes, lab, right = C.repair(method, name, kind, buf[:, 0:2], buf[:, 2:4], sd, st)
            lost[e] += down / C.T_PICK * ph_mean; down_tot[e] += down / C.T_PICK * ph_mean
            acts[(name, lab, bool(fixes))] += 1
            if nact[e] == 0: first_name[e], first_lab[e], first_pick[e] = name, lab, i
            nact[e] += 1; S[e] = 0.0
            if fixes: active[e] = False; fixpick[e] = i
        if not active.any(): break
    return {"lost": round(float(lost.mean()), 1), "down": round(float(down_tot.mean()), 1), "fixed": float((~active).mean()),
            "first_pick_med": float(np.median(first_pick[first_pick >= 0])) if (first_pick >= 0).any() else None,
            "fix_pick_med": float(np.median(fixpick[fixpick >= 0])) if (fixpick >= 0).any() else None,
            "nact_mean": round(float(nact.mean()), 2), "acts": {f"{a}|{b}|{c}": n for (a, b, c), n in acts.most_common(6)}}

rows = BA.load(); T, scenes, park_dir = C.load_tables(rows)
scene_ph = np.nanmean(np.stack([T[("healthy", 0.0, 0)][:, 7], T[("healthy", 0.0, 1)][:, 7]]), 0)
st = C.SETTINGS["MAIN"]; idx = np.arange(len(scenes)); rng = np.random.default_rng(99)
Tf, rf = C.recentre(T, rows, idx)
mu, sd, p0 = C.healthy_stats(Tf, st, idx, rng)
design, p1_shift, b2k = C.design_from(BA.analyse(rf, st))
print("p0", round(p0, 3), "p1_shift", p1_shift, "b2k", b2k)
print("design", {k: (v["size"], [round(x, 2) for x in v["delta"]], round(v["p"], 3)) for k, v in design.items()})
dets = {"B2": C.Detectors("B2", p0, st["force"], p1_shift=p1_shift, b2k=b2k), "M": C.Detectors("M", p0, st["force"], design=design, p1_shift=p1_shift)}
for m, d in dets.items():
    C.tune(d, C.healthy_incs(d, Tf, st, mu, sd, idx, 2000, 2500, 100))
    print(m, "names", d.names, "h", [round(x, 2) for x in d.h], flush=True)
print("M ph", [round(x, 3) for x in dets["M"].ph])
conds = [c for c in C.CONDS if c[0] in ("cam", "park", "cam+park")]
for kind, full, R in conds:
    C.pace()
    out = {m: run_dbg(m, d, kind, full, R, Tf, st, mu, sd, p0, scene_ph, park_dir, idx, 100, rng) for m, d in dets.items()}
    print(kind, full, R, json.dumps(out), flush=True)
print("DIAG_DONE", flush=True)
