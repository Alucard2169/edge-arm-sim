"""PHASE 9, Q1: mixed-retry bracket (owner, 2026-12-26, post hoc; docs/phase9/part1_plan.md section 13). One treatment for
every mixed retry (a retry by a different method or location than the failed attempt). The frozen model gives it the
retrying method's own retry rate; no trial ran one. Bracket: (a) as modelled, (b) the retrying method's first-attempt
rate, (c) the lower of the two methods' retry rates. Reported: the rule vs the best fixed policy (re-chosen under each
bracket) and vs two never-switching plans (robot e-e-e; edge only), both robots, at the base mix (theta = 0; the
same numbers as results/q11-time-check/mixed_retry_bracket.json) and at the 0.61 target, models B1 (main), A, B0.64,
B2.571. Computation: scripts/q11g_mixed_retry_bracket.bracket_table on object-weighted counts.
Output: results/p9-part2/q1_bracket.json
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q11b_model_B_full as Q
import scripts.q11g_mixed_retry_bracket as G
from scripts.p9_part1 import solve_theta
from scripts.p9_q1 import MODELS, load, p_obj, weighted

OUT = "results/p9-part2/q1_bracket.json"


def main():
    scenes, objs, C, costs, tv = load()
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
            for br in G.BRACKETS:
                r[br] = G.bracket_table(Cw, objs, scenes, costs, tt, mt, br)
            if tg is None:
                r["check_a_vs_evaluate_fixed"] = G.check_a(C, costs, tt, mt)
            res[key] = Q.jnorm(r)
            json.dump(res, open(OUT, "w"), indent=1)
            g = {br: r[br]["intervals"]["light:0.75:rule_vs_best fixed:gain"]["estimate"] for br in G.BRACKETS}
            print(f"{key}: light rule vs best fixed at 0.75, (a/b/c): " + " / ".join(f"{100 * v:+.1f}%" for v in g.values()), flush=True)


if __name__ == "__main__":
    main()
