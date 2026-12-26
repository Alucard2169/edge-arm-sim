"""PHASE 9, Q1 (owner, 2026-12-26, post hoc; docs/phase9/part1_plan.md section 16): the rule in its best cap-compliant
form against edge only (waiting for the link) and against cap-compliant e-e-e, and the SWITCHING GAIN (the rule against
the better of the two, chosen on the selection half among plans meeting the latency and abandonment caps). Time model
B(1), mixed-retry cases (a) / (b) / (c), both robots, base mix (theta = 0) and 0.61. The rule's best form per cell comes
from results/p9-part2/q1_forms.json. Computation: scripts/q11j_switching_gain.switching_table on object-weighted counts.
Output: results/p9-part2/q1_switching.json
"""
from __future__ import annotations

import json

import scripts.q11b_model_B_full as Q
import scripts.q11g_mixed_retry_bracket as G
import scripts.q11j_switching_gain as S
from scripts.p9_part1 import solve_theta
from scripts.p9_q1 import load, p_obj, weighted

OUT = "results/p9-part2/q1_switching.json"


def main():
    scenes, objs, C, costs, tv = load()
    _, p = p_obj(C, objs)
    forms = json.load(open("results/p9-part2/q1_forms.json"))
    tt, mt = tv["B1"]
    res = {}
    for label, tg, fk in (("base (theta = 0)", None, "base (theta = 0) | B1"), ("0.61", 0.61, "0.61 | B1")):
        th = 0.0 if tg is None else solve_theta(p, tg)[0]
        Cw, pm, ne = weighted(C, objs, th)
        r = {"theta": th, "mean_p": pm, "n_eff": ne}
        for br in G.BRACKETS:
            r[br] = S.switching_table(Cw, objs, scenes, costs, tt, mt, br, {rn: forms[fk][br][rn]["rows"] for rn in costs})
        r["check_vs_q11i_max_abs_diff"] = S.check(r, forms[fk])
        res[f"{label} | B1"] = Q.jnorm(r)
        iv = r["a"]["intervals"]
        print(f"{label}: check {r['check_vs_q11i_max_abs_diff']:.1e}; light (a) switching gain: "
              + "; ".join(f"{A} vs {r['a']['light']['rows'][A]['better_baseline']}: {100 * iv[f'light:{A}:switching gain:gain']['estimate']:+.1f}%"
                          for A in S.AV if f"light:{A}:switching gain:gain" in iv), flush=True)
    json.dump(res, open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
