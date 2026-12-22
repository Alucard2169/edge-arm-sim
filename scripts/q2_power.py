"""Q2: simulation-based power calculation for the Phase 2 headroom pilot [calc].

Plans the number of objects (K), placements per object (m) and depth-noise
seeds (R0 first attempt, R1 second attempt, R2 third attempt) for the pilot
in docs/phase2/preregistration.md. Nothing here is measured: the generative
model is a planning assumption calibrated loosely on Phase 1's per-object
success rates (results/p1-2-final-ceffbec/success.csv, YCB).

Generative model (per object o, placement s, model m in {H, L}):
  logit p1[s,m] = logit pbar[o,m] + u[s] + v[s,m],  u ~ N(0, SIG_U), v ~ N(0, SIG_V)
  pbar[o,.] = a Phase 1 YCB object's (GR-ConvNet, GG-CNN2) rates, logit-jittered N(0, 0.5)
Post-failure success (repeat strength rho in [0, 1]):
  same model, unmasked   (1 - rho)       * p1[s, model]
  same model, masked     (1 - 0.5 rho)   * p1[s, model]
  other model, unmasked  (1 - 0.3 rho)   * p1[s, model]
  other model, masked    (1 - 0.15 rho)  * p1[s, model]
  (attempt 3: the factor uses whether that model already failed unmasked/masked)
Edge model (hypothetical ceiling): success E_CEIL at attempts 2-3 where the
link is up (probability U_LINK per item), else the policy's on-robot fallback.

Measurement: R0 first-attempt seeds per model per scene; the first failing
seed's state is kept; R1 seeds per option from it; the first failing seed of
each option gives the attempt-3 state; R2 seeds per option from it.

Analysis (as pre-registered): placements split in half per object
(selection / evaluation); best on-robot policy (42 sequences incl. stopping
early) and best edge policy chosen on the selection half under the 1-point
abandonment guardrail; gain measured on the evaluation half; two-stage
cluster bootstrap (objects, then placements) of the whole procedure.
Success criterion: estimate >= 3% and lower bound of the 97.5% interval
(Holm, 2 robot profiles, worst case) > 0.

Items per hour use the time-only renewal model of scripts/q1_retry_calc.py.

Usage: python -m scripts.q2_power --out results/q2-power [--reps 150 --boot 300]
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import time

import numpy as np

ATTEMPT_S, TRAVEL_S = 12.0, 8.0
E_CEIL, U_LINK = 0.975, 0.9
SIG_U, SIG_V = 1.0, 0.5
PHASE1_OBJ = np.array([[1.00, 1.00], [0.25, 0.35], [0.95, 0.75], [0.90, 0.70], [0.70, 0.25], [0.80, 0.90]])  # (H, L)
OPTS = ["H", "L", "Hm", "Lm"]          # option index 0..3; model = opt[0]
STOP = -1
ONROBOT = [(f, o2, o3) for f in (0, 1) for o2 in [STOP, 0, 1, 2, 3] for o3 in ([STOP] if o2 == STOP else [STOP, 0, 1, 2, 3])]
REF = ONROBOT.index((0, 0, 0))         # HHH, Phase 1 practice
EDGE = [(k, ee) for k in range(len(ONROBOT)) for ee in (0, 1)]   # fallback continuation, E-then-E?
DELTA_H = 0.11                          # equivalence margin (q1: 3% items/hour), heavy model


def logit(p):
    p = np.clip(p, 1e-3, 1 - 1e-3)
    return np.log(p / (1 - p))


def sigm(x):
    return 1 / (1 + np.exp(-x))


def factor(rho, first_model, used_unmasked, used_masked, opt):
    """Multiplier on p1 for option `opt` given which models already failed."""
    m, masked = OPTS[opt][0], OPTS[opt].endswith("m")
    if m in used_unmasked:
        c = 0.5 if masked else 1.0
    elif m in used_masked:
        c = 0.5 if masked else 0.75
    else:
        c = 0.15 if masked else 0.3
    return 1 - rho * c


def true_probs(rng, K, m, rho):
    """Per-scene true probabilities: p1 (n,2), p2 (n,2,4), p3 (n,2,4,4); object index (n,)."""
    objs = PHASE1_OBJ[rng.integers(0, len(PHASE1_OBJ), K)]
    pbar = sigm(logit(objs) + rng.normal(0, 0.5, objs.shape))
    if SIG_U == 0 and SIG_V == 0:      # 'iid truth': every object at the pooled Phase 1 rates
        pbar = np.tile([0.767, 0.658], (K, 1))
    n = K * m
    obj = np.repeat(np.arange(K), m)
    p1 = sigm(logit(pbar[obj]) + rng.normal(0, SIG_U, (n, 1)) + rng.normal(0, SIG_V, (n, 2)))
    p2 = np.zeros((n, 2, 4))
    p3 = np.zeros((n, 2, 4, 4))
    for f in (0, 1):
        fm = "HL"[f]
        for o in range(4):
            om = OPTS[o][0]
            p2[:, f, o] = factor(rho, fm, {fm}, set(), o) * p1[:, "HL".index(om)]
            un = {fm} | ({om} if not OPTS[o].endswith("m") else set())
            ma = {om} if OPTS[o].endswith("m") else set()
            for o3 in range(4):
                p3[:, f, o, o3] = factor(rho, fm, un, ma - un, o3) * p1[:, "HL".index(OPTS[o3][0])]
    return obj, p1, p2, p3


def measure(rng, p1, p2, p3, R0, R1, R2):
    """Empirical rates from simulated trials (first failing seed's state is kept)."""
    n = p1.shape[0]
    k1 = rng.binomial(R0, p1)                       # (n,2)
    h1 = k1 / R0
    fail1 = k1 < R0
    h2 = rng.binomial(R1, p2) / R1                  # (n,2,4)
    k2 = h2 * R1
    fail2 = k2 < R1
    h3 = rng.binomial(R2, p3) / R2                  # (n,2,4,4)
    h2 = np.where(fail1[:, :, None], h2, 0.0)
    h3 = np.where((fail1[:, :, None] & fail2)[:, :, :, None], h3, 0.0)
    return h1, h2, h3, k1


def policy_SA(p1, p2, p3, e=None, u=None):
    """Per-scene (S, A) for on-robot and edge policies: arrays (n, P)."""
    e = E_CEIL if e is None else e
    u = U_LINK if u is None else u
    n = p1.shape[0]
    S_on = np.zeros((n, len(ONROBOT)))
    A_on = np.zeros((n, len(ONROBOT)))
    for j, (f, o2, o3) in enumerate(ONROBOT):
        a1 = p1[:, f]
        S, A = a1.copy(), np.ones(n)
        if o2 != STOP:
            b = p2[:, f, o2]
            S += (1 - a1) * b
            A += 1 - a1
            if o3 != STOP:
                c = p3[:, f, o2, o3]
                S += (1 - a1) * (1 - b) * c
                A += (1 - a1) * (1 - b)
        S_on[:, j], A_on[:, j] = S, A
    S_ed = np.zeros((n, len(EDGE)))
    A_ed = np.zeros((n, len(EDGE)))
    for j, (k, ee) in enumerate(EDGE):
        f = ONROBOT[k][0]
        a1 = p1[:, f]
        SE = a1 + (1 - a1) * e + (1 - a1) * (1 - e) * e * ee
        AE = 1 + (1 - a1) + (1 - a1) * (1 - e) * ee
        S_ed[:, j] = u * SE + (1 - u) * S_on[:, k]
        A_ed[:, j] = u * AE + (1 - u) * A_on[:, k]
    return S_on, A_on, S_ed, A_ed


def iph(S, A):
    return 3600 * S / (TRAVEL_S + ATTEMPT_S * A)


def select_and_eval(SA, sel, ev):
    """Returns gain of best edge over best on-robot and of best on-robot over HHH, evaluated on `ev`."""
    S_on, A_on, S_ed, A_ed = SA
    s_on, a_on = S_on[sel].mean(0), A_on[sel].mean(0)
    s_ed, a_ed = S_ed[sel].mean(0), A_ed[sel].mean(0)
    v_on, v_ed = iph(s_on, a_on), iph(s_ed, a_ed)
    ok_on = (1 - s_on) <= (1 - s_on[REF]) + 0.01
    r = int(np.argmax(np.where(ok_on, v_on, -np.inf)))
    ok_ed = (1 - s_ed) <= (1 - s_on[r]) + 0.01
    q = int(np.argmax(np.where(ok_ed, v_ed, -np.inf)))
    e_on = iph(S_on[ev, r].mean(), A_on[ev, r].mean())
    e_ref = iph(S_on[ev, REF].mean(), A_on[ev, REF].mean())
    e_ed = iph(S_ed[ev, q].mean(), A_ed[ev, q].mean())
    return e_ed / e_on - 1, e_on / e_ref - 1


def cluster_resample(rng, obj, half, K):
    """Two-stage bootstrap indices: objects with replacement, then placements within object."""
    picks = rng.integers(0, K, K)
    sel, ev = [], []
    for o in picks:
        for h, lst in ((0, sel), (1, ev)):
            idx = np.flatnonzero((obj == o) & (half == h))
            lst.append(rng.choice(idx, idx.size))
    return np.concatenate(sel), np.concatenate(ev)


def tost_d(k1, h2, obj, rng, B, K):
    """d = failure-weighted post-failure same-model success (heavy first) - first-attempt rate; 90% CI."""
    def est(ix):
        w = 1 - k1[ix, 0] / R0G
        return (w * h2[ix, 0, 0]).sum() / max(w.sum(), 1e-9) - (k1[ix, 0] / R0G).mean()
    allix = np.arange(len(obj))
    d = est(allix)
    bs = []
    for _ in range(B):
        picks = rng.integers(0, K, K)
        ix = np.concatenate([rng.choice(np.flatnonzero(obj == o), (obj == o).sum()) for o in picks])
        bs.append(est(ix))
    lo, hi = np.percentile(bs, [5, 95])
    return d, lo, hi


R0G = 4


def _read(path):
    try:
        return open(path).read().strip()
    except OSError:
        return None


def thermal_wait(limit_c=75.0, poll_s=30.0, rest_s=0.0):
    """Pacing (owner's rule, revised 2026-12-22): before each piece wait
    until the CPU's Tctl (k10temp) is below `limit_c` (75 C) and AC power is on."""
    import glob
    time.sleep(rest_s)
    tpath = next((os.path.join(os.path.dirname(n), "temp1_input") for n in glob.glob("/sys/class/hwmon/hwmon*/name")
                  if _read(n) == "k10temp"), None)
    ac = next(iter(glob.glob("/sys/class/power_supply/A*/online")), None)
    waited = 0.0
    while True:
        t = int(_read(tpath)) / 1000 if tpath and _read(tpath) else None
        on_ac = (_read(ac) == "1") if ac else True
        if (t is None or t < limit_c) and on_ac:
            return waited, t
        time.sleep(poll_s)
        waited += poll_s


def cool_down(hi_c=75.0, lo_c=70.0, poll_s=15.0):
    """Inside a piece: if Tctl reaches hi_c, pause until it is below lo_c."""
    import glob
    tpath = next((os.path.join(os.path.dirname(n), "temp1_input") for n in glob.glob("/sys/class/hwmon/hwmon*/name")
                  if _read(n) == "k10temp"), None)
    if not tpath:
        return 0.0
    waited = 0.0
    if int(_read(tpath)) / 1000 >= hi_c:
        while int(_read(tpath)) / 1000 >= lo_c:
            time.sleep(poll_s)
            waited += poll_s
    return waited


def run_config(K, m, rho, R0, R1, R2, reps, B, seed):
    global R0G
    R0G = R0
    rng = np.random.default_rng(seed)
    # truth: large population, true probabilities
    tobj, tp1, tp2, tp3 = true_probs(rng, 2000, 20, rho)
    thalf = np.tile(np.arange(20) % 2, 2000)
    tSA = policy_SA(tp1, tp2, tp3)
    g_true, onr_true = select_and_eval(tSA, np.flatnonzero(thalf == 0), np.flatnonzero(thalf == 1))
    w = 1 - tp1[:, 0]
    d_true = (w * tp2[:, 0, 0]).sum() / w.sum() - tp1[:, 0].mean()
    res = []
    for _ in range(reps):
        cool_down()
        obj, p1, p2, p3 = true_probs(rng, K, m, rho)
        half = np.tile(np.arange(m) % 2, K)
        h1, h2, h3, k1 = measure(rng, p1, p2, p3, R0, R1, R2)
        SA = policy_SA(h1, h2, h3)
        g, gon = select_and_eval(SA, np.flatnonzero(half == 0), np.flatnonzero(half == 1))
        bg, bgon = [], []
        for _ in range(B):
            sel, ev = cluster_resample(rng, obj, half, K)
            a, b = select_and_eval(SA, sel, ev)
            bg.append(a)
            bgon.append(b)
        lo975, hi975 = np.percentile(bg, [1.25, 98.75])
        lo95, hi95 = np.percentile(bg, [2.5, 97.5])
        olo, ohi = np.percentile(bgon, [1.25, 98.75])
        d, dlo, dhi = tost_d(k1, h2, obj, rng, 200, K)
        res.append((g, lo975, hi975, lo95, hi95, gon, olo, d, dlo, dhi))
    r = np.array(res)
    trials_per_scene = 2 * R0 + 2 * 0.6 * 4 * R1 + 2 * 0.6 * 4 * 0.6 * 4 * R2   # rough count for budgeting
    return {"K": K, "m": m, "rho": rho, "R0": R0, "R1": R1, "R2": R2, "reps": reps,
            "true_edge_gain": g_true, "true_onrobot_gain_vs_HHH": onr_true, "true_d_H": d_true,
            "mean_est_edge_gain": float(r[:, 0].mean()),
            "power_edge_est3_lb975gt0": float(((r[:, 0] >= 0.03) & (r[:, 1] > 0)).mean()),
            "p_edge_lb975gt3": float((r[:, 1] > 0.03).mean()),
            "mean_halfwidth95_edge": float(((r[:, 4] - r[:, 3]) / 2).mean()),
            "power_onrobot_est3_lb975gt0": float(((r[:, 5] >= 0.03) & (r[:, 6] > 0)).mean()),
            "p_equivalence_H_delta": float(((r[:, 8] > -DELTA_H) & (r[:, 9] < DELTA_H)).mean()),
            "mean_d_H": float(r[:, 7].mean()),
            "approx_trials": int(K * m * trials_per_scene)}


def main_round2(a):
    """Round 2 (added after round 1, same day, before any pilot run): designs
    with more objects and fewer placements at a similar trial budget; a
    'real' edge model with post-failure success e < ceiling; and the pure
    iid truth (no scene heterogeneity, rho = 0) to get TOST power when
    Phase 1's model is right."""
    global E_CEIL, SIG_U, SIG_V
    rows = []
    t0 = time.time()
    cases = []
    for (K, m) in [(24, 20), (48, 10), (72, 6)]:
        for e in (0.6, 0.7, 0.8):
            cases.append((K, m, 0.6, e, 1.0, 0.5))
    for (K, m) in [(24, 20), (48, 10)]:
        cases.append((K, m, 0.0, 0.975, 0.0, 0.0))     # iid truth
    if a.only_iid:      # added after K=72 took 27 min per config (2026-12-22): skip remaining K=72 cases
        cases = [c for c in cases if c[4] == 0.0]
    jl = f"{a.out}/power_round2.jsonl"
    done = {(d["K"], d["m"], d["rho"], d["edge_e"], d["sig_u"]) for d in map(json.loads, open(jl))} if os.path.exists(jl) else set()
    last = 0.0
    for K, m, rho, e, su, sv in cases:
        if (K, m, rho, e, su) in done:
            continue
        waited, tc = thermal_wait(rest_s=0.0)   # owner 2026-12-22: no fixed rest; pause only past 75 C
        E_CEIL, SIG_U, SIG_V = e, su, sv
        t1 = time.time()
        r = run_config(K, m, rho, 4, 4, 2, a.reps, a.boot, seed=5000 + K * 100 + m + int(e * 100) + int(su * 10))
        last = time.time() - t1
        r.update({"edge_e": e, "sig_u": su, "sig_v": sv, "piece_s": round(last, 1), "thermal_wait_s": waited, "tctl_at_start": tc})
        rows.append(r)
        open(jl, "a").write(json.dumps(r) + "\n")
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), f"[{time.time() - t0:.0f}s]", flush=True)
    rows = [json.loads(l) for l in open(jl)]
    E_CEIL, SIG_U, SIG_V = 0.975, 1.0, 0.5
    json.dump({"assumptions": {"U_LINK": U_LINK, "DELTA_H": DELTA_H, "attempt_s": ATTEMPT_S, "travel_s": TRAVEL_S},
               "rows": rows}, open(f"{a.out}/power_round2.json", "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=150)
    ap.add_argument("--boot", type=int, default=300)
    ap.add_argument("--round2", action="store_true")
    ap.add_argument("--only-iid", action="store_true")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.round2:
        return main_round2(a)
    rows = []
    t0 = time.time()
    for (K, m), rho in itertools.product([(12, 20), (18, 20), (24, 20), (24, 10), (24, 30)], [0.0, 0.3, 0.6, 0.9]):
        r = run_config(K, m, rho, 4, 4, 2, a.reps, a.boot, seed=1000 + K * 100 + m + int(rho * 10))
        rows.append(r)
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), f"[{time.time() - t0:.0f}s]", flush=True)
    json.dump({"assumptions": {"E_CEIL": E_CEIL, "U_LINK": U_LINK, "SIG_U": SIG_U, "SIG_V": SIG_V,
                               "DELTA_H": DELTA_H, "attempt_s": ATTEMPT_S, "travel_s": TRAVEL_S},
               "rows": rows}, open(f"{a.out}/power.json", "w"), indent=1)


if __name__ == "__main__":
    main()
