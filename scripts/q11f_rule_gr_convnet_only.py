"""POST HOC (owner, 2026-12-26; branch phase2-time-check). The frozen rule-vs-best-fixed comparison (thesis numbers 29
and 31) picks its best fixed policy from candidates that include switching to GG-CNN2 (L) after a GR-ConvNet failure.
The frozen choice is robot e-L [prewake] (light) and robot e-L [awake] (industrial). No trial ran GG-CNN2 after a
GR-ConvNet failure: the frozen q10b model gives such an attempt GG-CNN2's own measured rate at that attempt, which was
measured after GG-CNN2's own failures [A, unmeasured].

This script repeats the comparison exactly as pre-registered (q10b rule_comparison: selection on the even placement
seeds under the cap (e-e-e awake + 1 point) and the latency limit (at most 5% of attempts over 1 s); 8 h, 5 s outages,
availability 0.5 / 0.75 / 0.95; the rule's table as run; evaluation half, objects resampled, B = 2,000, seed
20261224 + 13). The only change is that the candidates are restricted to GR-ConvNet only: frozen candidates that never
use L (on the robot, e, or on the edge server, O). The q11e sleep-only-if-worthwhile controller is installed, as for
every B(k) number. Models A and B(k), k = 0.64, 1, 1.5, 2, 2.571.
Check: with the full candidate set the same code reproduces each model file's rule_vs_best_fixed intervals exactly.
Output: results/q11-time-check/rule_gr_convnet_only.json. Frozen files untouched.
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11e_prewake_fix as PF

OUT = "results/q11-time-check"
MODELS = ("A", "B0.64", "B1", "B1.5", "B2", "B2.571")
AV = ("0.5", "0.75", "0.95")


def eonly(cands):
    return {n: p for n, p in cands.items() if "L" not in [v for v in p["act"].values() if v is not None]}


def main():
    PF.install()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    ps = np.array([p for _, p in scenes])
    sel, evh = ps % 2 == 0, ps % 2 == 1
    Nn = C[sel].sum(0)
    Ps = {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    sp = N.seq_policy
    TL, BL = sp(("O",) * 3, ("e",) * 3, "awake"), sp(("O",) * 3, ("L",) * 3, "asleep")
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    res = {"note": __doc__.split("\n")[0], "models": {}}
    for m in MODELS:
        mf = json.load(open(os.path.join(OUT, f"model_{m}.json")))
        tt, mt = np.array(mf["t_type"]), np.array(mf["mv_type"])
        out, plan = {}, {}
        for rn, c in costs.items():
            cands = N.fixed_candidates(c["gating"])
            ce = eonly(cands)
            rr = mf["rule"][rn]["outage 5 s, 8 h"]
            out[rn] = {}
            for A in AV:
                Af = float(A)
                cap = N.evaluate(eee, Ps, c, tt, mt, Af, 5.0, 8 * 3600.0)["abandoned"][0] + N.GUARD
                best, bn = None, None
                for n, p_ in ce.items():
                    v = N.evaluate(p_, Ps, c, tt, mt, Af, 5.0, 8 * 3600.0)
                    if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (best is None or v["items"][0] > best):
                        best, bn = float(v["items"][0]), n
                tab = TL if rr[A]["rule_mode"] in ("time-limited", "battery-limited TL") else BL
                plan[(rn, A, "gr_convnet_only")] = (tab, ce[bn], c)
                plan[(rn, A, "frozen_candidates")] = (tab, cands[rr[A]["best_fixed"]], c)
                out[rn][A] = {"best_fixed_frozen_candidates": rr[A]["best_fixed"], "best_fixed_gr_convnet_only": bn,
                              "rule_mode": rr[A]["rule_mode"]}

        def fn(P):
            o = {}
            for (rn, A, lab), (tab, bf, c) in plan.items():
                r_ = N.evaluate(tab, P, c, tt, mt, float(A), 5.0)
                b_ = N.evaluate(bf, P, c, tt, mt, float(A), 5.0)
                o[f"{rn}:{A}:{lab}:rule_vs_best_fixed"] = r_["items"] / b_["items"] - 1
                o[f"{rn}:{A}:{lab}:rule_abandoned"] = r_["abandoned"]
                o[f"{rn}:{A}:{lab}:best_fixed_abandoned"] = b_["abandoned"]
                o[f"{rn}:{A}:{lab}:best_fixed_over_1s"] = b_["over_1s_share"]
            return o
        est, dr = N.boot(C[evh], objs[evh], fn, N.B_SEC, N.BOOT_SEED + 13, True)
        worst = 0.0
        for rn in costs:
            for A in AV:
                ref = mf["rule"][rn]["intervals_8h_5s"][f"{A}:rule_vs_best_fixed"]
                k = f"{rn}:{A}:frozen_candidates:rule_vs_best_fixed"
                worst = max(worst, abs(est[k] - ref["estimate"]), *[abs(x - y) for x, y in zip(N.ci(dr[k]), ref["ci95_objects_resampled"])])
                for lab in ("gr_convnet_only", "frozen_candidates"):
                    for q in ("rule_vs_best_fixed", "rule_abandoned", "best_fixed_abandoned", "best_fixed_over_1s"):
                        kk = f"{rn}:{A}:{lab}:{q}"
                        out[rn][A][f"{lab}:{q}"] = {"estimate": float(est[kk]), "ci95_objects_resampled": N.ci(dr[kk])}
        res["models"][m] = {"rows": out, "reproduces_model_file_max_abs_diff": worst}
        print(f"{m}: reproduces the model file's rule intervals to {worst:.1e}; light GR-ConvNet-only best: "
              f"{[out['light'][A]['best_fixed_gr_convnet_only'] for A in AV]}", flush=True)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "rule_gr_convnet_only.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
