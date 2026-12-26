"""PHASE 9, Q1 (owner, 2026-12-26, post hoc; docs/phase9/part1_plan.md section 15): the rule in two cap-compliant forms,
(i) wake before every attempt and (ii) wake at the drop. NEITHER IS THE PRE-REGISTERED RULE. Each fixed plan is used
in its best cap-compliant form. The rule's best form at each availability is compared with the best fixed plan and
with cap-compliant e-e-e, for both robots, at the base mix (theta = 0) and at 0.61, under models B1 (main), A, B0.64
and B2.571 and the mixed-retry bracket (a) / (b) / (c). Computation: scripts/q11i_rule_forms.forms_table on
object-weighted counts. Output: results/p9-part2/q1_forms.json
"""
from __future__ import annotations

import json
import os

import scripts.q11b_model_B_full as Q
import scripts.q11g_mixed_retry_bracket as G
import scripts.q11i_rule_forms as F
from scripts.p9_part1 import solve_theta
from scripts.p9_q1 import MODELS, load, p_obj, weighted

OUT = "results/p9-part2/q1_forms.json"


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
            if tg is None:
                r["checks"] = F.checks(C, costs, tt, mt)
            for br in G.BRACKETS:
                r[br] = F.forms_table(Cw, objs, scenes, costs, tt, mt, br)
            res[key] = Q.jnorm(r)
            json.dump(res, open(OUT, "w"), indent=1)
            rw = r["a"]["light"]["rows"]
            print(f"{key}: light (a) rule best form / best fixed: " + "; ".join(f"{A}: {rw[A]['rule_best_form']} / {rw[A]['best_fixed']}" for A in F.AV), flush=True)


if __name__ == "__main__":
    main()
