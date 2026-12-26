"""PHASE 9, Q1 (owner, 2026-12-26, post hoc; docs/phase9/part1_plan.md section 14): the rule against the never-switching
on-robot plan e-e-e with the same pre-wake on both sides. MAIN: both cap-compliant (final time model); beside: the
best case (frozen, retries foreseen) as an upper bound for e-e-e, both best case, and the rule as registered (GPU
awake). Both robots (the industrial robot has no GPU gating), base mix (theta = 0) and 0.61, models B1 (main), A, B0.64,
B2.571, mixed-retry bracket (a) / (b) / (c). Computation: scripts/q11h_rule_prewake.prewake_table on object-weighted
counts. Output: results/p9-part2/q1_prewake.json
"""
from __future__ import annotations

import json
import os

import scripts.q11b_model_B_full as Q
import scripts.q11g_mixed_retry_bracket as G
import scripts.q11h_rule_prewake as H
from scripts.p9_part1 import solve_theta
from scripts.p9_q1 import MODELS, load, p_obj, weighted

OUT = "results/p9-part2/q1_prewake.json"


def loo(scenes, objs, C, costs, tv):
    """Leave-one-object-out for the MAIN same-pre-wake comparison: B(1), bracket (a), B = 2,000 (as the main run),
    base mix (theta = 0) and 0.61 (theta re-solved on the other 47)."""
    import numpy as np
    d = "results/p9-part2/q1_prewake_loo"
    os.makedirs(d, exist_ok=True)
    tt, mt = tv["B1"]
    uo = sorted(set(objs.tolist()))
    for label, tg in (("base", None), ("0.61", 0.61)):
        for o in uo:
            f = os.path.join(d, f"{label}_{o}.json")
            if os.path.exists(f):
                continue
            keep = objs != o
            sc = [s_ for s_, k in zip(scenes, keep) if k]
            _, pk = p_obj(C[keep], objs[keep])
            th = 0.0 if tg is None else solve_theta(pk, tg)[0]
            Cw, pm, ne = weighted(C[keep], objs[keep], th)
            r = H.prewake_table(Cw, objs[keep], sc, costs, tt, mt, "a")
            r = {k: v for k, v in r.items() if (":MAIN" in k or "upper bound" in k) and (k.endswith(":gain") or k.endswith(":gain_equal_abandonment"))}
            json.dump({"mix": label, "left_out": o, "theta": th, "n_eff": ne, "intervals": r}, open(f, "w"))
            print(f"prewake loo {label} {o}", flush=True)


def main():
    import sys
    scenes, objs, C, costs, tv = load()
    if "--loo" in sys.argv:
        loo(scenes, objs, C, costs, tv)
        return
    _, p = p_obj(C, objs)
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for label, tg in (("base (theta = 0)", None), ("0.61", 0.61)):
        th = 0.0 if tg is None else solve_theta(p, tg)[0]
        Cw, pm, ne = weighted(C, objs, th)
        for m in MODELS:
            key = f"{label} | {m}"
            if key in res:
                continue
            tt, mt = tv[m]
            r = {"theta": th, "mean_p": pm, "n_eff": ne}
            if tg is None:
                r["checks"] = H.checks(C, costs, tt, mt)
            for br in G.BRACKETS:
                r[br] = H.prewake_table(Cw, objs, scenes, costs, tt, mt, br)
            res[key] = Q.jnorm(r)
            json.dump(res, open(OUT, "w"), indent=1)
            x = r["a"]["light:0.75:MAIN:gain"]
            print(f"{key}: MAIN light 0.75 (a) {100 * x['estimate']:+.1f}% {[round(100 * v, 1) for v in x['ci95_objects_resampled']]}", flush=True)


if __name__ == "__main__":
    main()
