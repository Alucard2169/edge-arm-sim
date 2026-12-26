"""POST HOC (owner, 2026-12-26; branch phase2-time-check): what switching adds. Time model B(1); mixed-retry cases
(a) / (b) / (c) (q11g); both robots.

The rule (O when the link is up, e when it is down) in its best cap-compliant form at each availability (as chosen in
scripts/q11i_rule_forms.py: (i) wake before every attempt, or (ii) wake on link drop) is compared on the evaluation half
(8 h, 5 s outages, availability 0.5 / 0.75 / 0.95; objects resampled, B = 2,000, seed 20261224 + 13) with two plans that
never switch:
  - cap-compliant e-e-e: always on the robot (cap-compliant pre-wake; GPU awake on the industrial robot, no gating);
  - edge only, waiting for the link: never runs on the robot; if the link is down when an attempt starts, the robot
    waits at the station until it returns (q11g 'Owait'; the wait counts in that attempt's latency).
SWITCHING GAIN = the rule against the better of the two in each cell: on the selection half, the one with more items
among those meeting the latency cap (at most 5% of attempts over 1 s). The abandonment cap is NOT used to choose it:
edge only fails it for the same reason as the rule's own twin (GR-ConvNet on the edge loses more objects), and the rule
is not held to it, so choosing by it would let offloading's gain into the switching column. Abandonment is handled as
everywhere in phase 9: both sides' abandonment and the gain at equal abandonment are reported beside it. Only this
column measures what switching adds; the rule against e-e-e at high availability measures offloading over on-robot
execution.
Check: the rule against cap-compliant e-e-e reproduces q11i's 'rule best form vs cap-compliant e-e-e' exactly.
Usage: python -m scripts.q11j_switching_gain   Output: results/q11-time-check/rule_switching_gain.json
switching_table() is reused by phase 9 with object-weighted counts.
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11g_mixed_retry_bracket as G
import scripts.q11i_rule_forms as F

OUT = "results/q11-time-check"
AV = ("0.5", "0.75", "0.95")
LAT_CAP = 0.05
sp = N.seq_policy
EDGE = "edge only (waits at the station for the link)"


def switching_table(C, objs, scenes, costs, tt, mt, br, forms_rows, B=None, seed=None):
    """forms_rows: {robot: {availability: q11i row}} giving the rule's table and best form under this bracket."""
    B = N.B_SEC if B is None else B
    seed = N.BOOT_SEED + 13 if seed is None else seed
    ev_ = lambda pol, P, c, A, T=None: G.evaluate_mixed(pol, P, c, tt, mt, A, 5.0, T, br)     # noqa: E731
    ps = np.array([p for _, p in scenes])
    sel, evh = ps % 2 == 0, ps % 2 == 1
    Nn = C[sel].sum(0)
    Ps = {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    out, plan = {}, {}
    for rn, c in costs.items():
        ccee = F.with_spec(sp(("e",) * 3, ("e",) * 3, "prewake")) if c["gating"] else eee
        edge = G.never_switching(c)[EDGE]
        rows = {}
        for A in AV:
            fr = forms_rows[rn][A]
            if not fr["rule_best_form"]:
                continue
            rule = F.rule_forms(c, fr["rule_table"])[fr["rule_best_form"]]
            cap = ev_(eee, Ps, c, float(A), 8 * 3600.0)["abandoned"][0] + N.GUARD
            cand = {}
            for nm, pol in (("cap-compliant e-e-e", ccee), ("edge only, waiting for the link", edge)):
                v = ev_(pol, Ps, c, float(A), 8 * 3600.0)
                cand[nm] = {"items": float(v["items"][0]), "over_1s": float(v["over_1s_share"][0]), "abandoned": float(v["abandoned"][0]),
                            "meets_latency_cap": float(v["over_1s_share"][0]) <= LAT_CAP, "meets_abandonment_cap": float(v["abandoned"][0]) <= cap + 1e-12}
            ok = [n for n, v in cand.items() if v["meets_latency_cap"]]
            better = max(ok, key=lambda n: cand[n]["items"]) if ok else None
            rows[A] = {"rule_form": fr["rule_best_form"], "rule_table": fr["rule_table"], "baselines_selection_half": cand,
                       "better_baseline": better, "abandonment_cap": float(cap)}
            plan[(rn, A)] = (rule, ccee, edge, better, c)
        out[rn] = {"rows": rows}

    def fn(P):
        o = {}
        for (rn, A), (rule, ccee, edge, better, c) in plan.items():
            vr, vc, vg = ev_(rule, P, c, float(A)), ev_(ccee, P, c, float(A)), ev_(edge, P, c, float(A))
            ve = ev_(eee, P, c, float(A))
            cap = ve["abandoned"] + N.GUARD
            vb = {"cap-compliant e-e-e": vc, "edge only, waiting for the link": vg}.get(better)
            for lab, vo in (("vs cap-compliant e-e-e", vc), ("vs edge only, waiting for the link", vg), ("switching gain", vb)):
                if vo is None:
                    continue
                k = f"{rn}:{A}:{lab}"
                o[f"{k}:gain"] = vr["items"] / vo["items"] - 1
                o[f"{k}:gain_equal_abandonment"] = G._mix(vr, ve, cap, c) / G._mix(vo, ve, cap, c) - 1
                o[f"{k}:other_over_1s"] = vo["over_1s_share"]
                o[f"{k}:other_abandoned"] = vo["abandoned"]
            o[f"{rn}:{A}:rule_over_1s"] = vr["over_1s_share"]
            o[f"{rn}:{A}:rule_abandoned"] = vr["abandoned"]
        return o
    est, dr = N.boot(C[evh], objs[evh], fn, B, seed, True)
    out["intervals"] = {k: {"estimate": float(v), "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}
    return out


def check(res, forms):
    worst = 0.0
    for br in G.BRACKETS:
        for rn in ("light", "industrial"):
            for A in AV:
                k = f"{rn}:{A}:vs cap-compliant e-e-e:gain"
                r = f"{rn}:{A}:rule best form vs cap-compliant e-e-e:gain"
                if k in res[br]["intervals"] and r in forms[br]["intervals"]:
                    a, b = res[br]["intervals"][k], forms[br]["intervals"][r]
                    worst = max(worst, abs(a["estimate"] - b["estimate"]),
                                *[abs(x - y) for x, y in zip(a["ci95_objects_resampled"], b["ci95_objects_resampled"])])
    return worst


def main():
    scenes, objs, C, costs = G.setup()
    mf = json.load(open(os.path.join(OUT, "model_B1.json")))
    tt, mt = np.array(mf["t_type"]), np.array(mf["mv_type"])
    forms = json.load(open(os.path.join(OUT, "rule_forms.json")))["models"]["B1"]
    res = {"note": "POST HOC switching gain, B(1); see the module docstring"}
    for br in G.BRACKETS:
        res[br] = switching_table(C, objs, scenes, costs, tt, mt, br, {rn: forms[br][rn]["rows"] for rn in costs})
    res["check_vs_q11i_max_abs_diff"] = check(res, forms)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "rule_switching_gain.json"), "w"), indent=1)
    iv = res["a"]["intervals"]
    print(f"check vs q11i: {res['check_vs_q11i_max_abs_diff']:.1e}; light (a) switching gain: "
          + "; ".join(f"{A} vs {res['a']['light']['rows'][A]['better_baseline']}: {100 * iv[f'light:{A}:switching gain:gain']['estimate']:+.1f}%"
                      for A in AV if f"light:{A}:switching gain:gain" in iv), flush=True)


if __name__ == "__main__":
    main()
