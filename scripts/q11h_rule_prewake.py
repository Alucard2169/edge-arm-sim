"""POST HOC (owner, 2026-12-26; branch phase2-time-check): the rule against the never-switching on-robot plan e-e-e with
the SAME pre-wake on both sides.

Pre-wake variants (light robot; the industrial robot has no GPU gating, so pre-wake does not apply there):
  cap-compliant (final time model; MAIN): sleep only if the gap is long enough (q11e controller); a speculative wake
    for every possible retry (q11b: a wasted wake for each non-final attempt that ends the item); no perception waits.
    - e-e-e: mode 'prewake' with the q11b speculative wake.
    - the rule (O when the link is up, e when it is down): a link drop cannot be foreseen, so to keep every on-robot
      perception from waiting the GPU is woken before every attempt, offloaded ones included ('spec_all' in
      q11g.evaluate_mixed): (P_awake - P_asleep) x min(gap, sleep entry + wake) before each perception, the wasted
      wake for each possible retry that does not happen, inference at awake power as frozen.
  best case (frozen pre-wake, retries foreseen; and for the rule also link drops foreseen): mode 'prewake' without
    the speculative wake. For e-e-e this is an UPPER BOUND; for the rule it is the ideal-rule reference.
  as registered: the rule with the GPU awake (the frozen rule evaluation).
Comparisons, on the evaluation half as the frozen rule comparison (8 h, 5 s outages, availability 0.5 / 0.75 / 0.95;
objects resampled, B = 2,000, seed 20261224 + 13), under the mixed-retry bracket (a) / (b) / (c) of q11g (the rule
switches between edge and robot; e-e-e never switches):
  MAIN  rule (cap-compliant) vs e-e-e (cap-compliant)
  beside: rule (cap-compliant) vs e-e-e (best case, upper bound for e-e-e); rule (best case) vs e-e-e (best case);
          rule as registered (GPU awake) vs e-e-e (cap-compliant) and vs e-e-e (best case)
  industrial: rule as registered vs e-e-e (both GPU awake; no gating)
Abandonment, the cap (e-e-e awake + 1 point), the equal-abandonment gain and the share of attempts over 1 s beside each.
Checks: 'prewake' paths equal q11e evaluate_fixed (with and without the q11b speculative wake); 'spec_all' against a
Monte Carlo of the same accounting with a continuous-time link.
Usage: python -m scripts.q11h_rule_prewake   Output: results/q11-time-check/rule_prewake.json
prewake_table() is reused by phase 9 with object-weighted counts.
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11e_prewake_fix as PF
import scripts.q11g_mixed_retry_bracket as G

OUT = "results/q11-time-check"
AV = ("0.5", "0.75", "0.95")
sp = N.seq_policy


def policies(c):
    if c["gating"]:
        return {"rule (cap-compliant pre-wake)": (sp(("O",) * 3, ("e",) * 3, "spec_all"), False),
                "rule (best case: drops and retries foreseen)": (sp(("O",) * 3, ("e",) * 3, "prewake"), False),
                "rule as registered (GPU awake)": (sp(("O",) * 3, ("e",) * 3, "awake"), False),
                "e-e-e (cap-compliant pre-wake)": (sp(("e",) * 3, ("e",) * 3, "prewake"), True),
                "e-e-e (best case: retries foreseen; upper bound)": (sp(("e",) * 3, ("e",) * 3, "prewake"), False)}
    return {"rule as registered (GPU awake)": (sp(("O",) * 3, ("e",) * 3, "awake"), False),
            "e-e-e (GPU awake; no gating)": (sp(("e",) * 3, ("e",) * 3, "awake"), False)}


PAIRS_LIGHT = [("MAIN", "rule (cap-compliant pre-wake)", "e-e-e (cap-compliant pre-wake)"),
               ("e-e-e upper bound", "rule (cap-compliant pre-wake)", "e-e-e (best case: retries foreseen; upper bound)"),
               ("both best case", "rule (best case: drops and retries foreseen)", "e-e-e (best case: retries foreseen; upper bound)"),
               ("as registered vs cap-compliant e-e-e", "rule as registered (GPU awake)", "e-e-e (cap-compliant pre-wake)"),
               ("as registered vs best-case e-e-e (earlier rows)", "rule as registered (GPU awake)", "e-e-e (best case: retries foreseen; upper bound)")]
PAIRS_IND = [("MAIN (no gating)", "rule as registered (GPU awake)", "e-e-e (GPU awake; no gating)")]


def ev(pol, spec, P, c, tt, mt, A, br):
    Q.SPEC["on"] = spec
    try:
        return G.evaluate_mixed(pol, P, c, tt, mt, A, 5.0, None, br)
    finally:
        Q.SPEC["on"] = False


def prewake_table(C, objs, scenes, costs, tt, mt, br, B=None, seed=None):
    B = N.B_SEC if B is None else B
    seed = N.BOOT_SEED + 13 if seed is None else seed
    ps = np.array([p for _, p in scenes])
    evh = ps % 2 == 1
    eee_awake = sp(("e",) * 3, ("e",) * 3, "awake")

    def fn(P):
        o = {}
        for rn, c in costs.items():
            pol = policies(c)
            for A in AV:
                v = {n: ev(p_, s_, P, c, tt, mt, float(A), br) for n, (p_, s_) in pol.items()}
                ve = ev(eee_awake, False, P, c, tt, mt, float(A), br)
                cap = ve["abandoned"] + N.GUARD
                for lab, x, y in (PAIRS_LIGHT if c["gating"] else PAIRS_IND):
                    k = f"{rn}:{A}:{lab}"
                    o[f"{k}:gain"] = v[x]["items"] / v[y]["items"] - 1
                    o[f"{k}:gain_equal_abandonment"] = G._mix(v[x], ve, cap, c) / G._mix(v[y], ve, cap, c) - 1
                    o[f"{k}:x_abandoned"], o[f"{k}:y_abandoned"] = v[x]["abandoned"], v[y]["abandoned"]
                    o[f"{k}:x_over_1s"], o[f"{k}:y_over_1s"] = v[x]["over_1s_share"], v[y]["over_1s_share"]
                    o[f"{k}:x_items"], o[f"{k}:y_items"] = v[x]["items"], v[y]["items"]
        return o
    est, dr = N.boot(C[evh], objs[evh], fn, B, seed, True)
    return {k: {"estimate": float(v_), "ci95_objects_resampled": N.ci(dr[k])} for k, v_ in est.items()}


def checks(C, costs, tt, mt):
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    c = costs["light"]
    worst = 0.0
    for pol, spec in ((sp(("O",) * 3, ("e",) * 3, "prewake"), False), (sp(("e",) * 3, ("e",) * 3, "prewake"), True),
                      (sp(("e",) * 3, ("e",) * 3, "prewake"), False)):
        for A in (0.5, 0.95):
            Q.SPEC["on"] = spec
            try:
                a = PF.evaluate_fixed(pol, P0, c, tt, mt, A, 5.0)
            finally:
                Q.SPEC["on"] = False
            b = ev(pol, spec, P0, c, tt, mt, A, "a")
            worst = max(worst, float(abs(b["items"][0] / a["items"][0] - 1)))
    mc = {f"A={A}": mc_spec_all(P0, c, tt, mt, A) for A in (0.5, 0.95)}
    return {"prewake_paths_vs_evaluate_fixed_max_rel_diff": worst, "spec_all_monte_carlo": mc,
            "ok": bool(worst < 1e-9 and all(v["within_0.5pct"] for v in mc.values()))}


def mc_spec_all(P0, c, tt, mt, A, D=N.D_MAIN, seeds=range(9400, 9405), items=20_000):
    """Monte Carlo of the rule with the cap-compliant pre-wake ('spec_all'): O when the link is up at an attempt, e when
    it is down; GPU energy (P_awake - P_asleep) x min(gap, 4 s) before every perception, inference at awake power for e,
    a wasted wake for each possible retry that does not happen."""
    gpu = "prewake"
    Pbg = c["P_bg"] + N.gpu_base(c, gpu)
    need = c["wake"] + c["sleep_entry"]
    dP = c["P_gi"] - c["P_gs"]
    fw = PF._frozen_wait(c, tt)
    mu, lam = 1.0 / D, (1.0 - A) / (A * D)
    cum = {m: np.cumsum(P0[m][0], axis=1) for m in ("O", "e")}
    T_ = E_ = D_ = 0.0
    for sd in seeds:
        rng = np.random.default_rng(sd)
        up = bool(rng.random() < A)

        def advance(up, dt):
            while True:
                w_ = rng.exponential(1.0 / (lam if up else mu))
                if w_ >= dt:
                    return up
                dt -= w_
                up = not up
        gap = N.TRAVEL
        for _ in range(items):
            for k in range(3):
                m = "O" if up else "e"
                y = min(int(np.searchsorted(cum[m][k], rng.random() * cum[m][k][-1], side="right")), 4)
                t, e, _ = Q._AC(m, gpu, c, tt, mt, k, y)        # frozen attempt cost (prewake GPU terms for e)
                if m == "e":
                    t, e = t - fw, e - Pbg * fw                  # no perception waits
                    e += dP * (min(gap, need) - need)            # frozen e_p charges the full 4 s; a short gap stays awake
                else:
                    e += dP * min(gap, need)                     # speculative wake before an offloaded perception
                end = y in (0, 3) or k == 2
                if k < 2 and y in (0, 3):
                    e += dP * need                               # wake started for a retry that does not happen
                T_ += t
                E_ += e
                D_ += y == 0
                gap = N.TRAVEL if end else float(tt[y])
                up = advance(up, t)
                if end:
                    break
    cf = G.evaluate_mixed(sp(("O",) * 3, ("e",) * 3, "spec_all"), P0, c, tt, mt, A, D, None, "a")
    md, me = D_ / T_, E_ / T_
    return {"mc_delivery_per_s": md, "cf_delivery_per_s": float(cf["d_rate"][0]), "mc_energy_w": me, "cf_energy_w": float(cf["e_rate"][0]),
            "within_0.5pct": bool(abs(md / cf["d_rate"][0] - 1) <= 0.005 and abs(me / cf["e_rate"][0] - 1) <= 0.005)}


def main():
    scenes, objs, C, costs = G.setup()
    res = {"note": "POST HOC rule vs e-e-e with the same pre-wake; see the module docstring", "models": {}}
    for m in G.MODELS:
        mf = json.load(open(os.path.join(OUT, f"model_{m}.json")))
        tt, mt = np.array(mf["t_type"]), np.array(mf["mv_type"])
        r = {"checks": checks(C, costs, tt, mt)}
        for br in G.BRACKETS:
            r[br] = prewake_table(C, objs, scenes, costs, tt, mt, br)
        res["models"][m] = r
        x = r["a"]["light:0.75:MAIN:gain"]
        print(f"{m}: checks ok {r['checks']['ok']} (prewake paths {r['checks']['prewake_paths_vs_evaluate_fixed_max_rel_diff']:.1e}); "
              f"MAIN light 0.75 (a): {100 * x['estimate']:+.1f}% {[round(100 * v, 1) for v in x['ci95_objects_resampled']]}", flush=True)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "rule_prewake.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
