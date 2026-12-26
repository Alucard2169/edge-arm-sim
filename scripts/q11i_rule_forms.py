"""POST HOC (owner, 2026-12-26; branch phase2-time-check): the rule in two cap-compliant forms, and every fixed plan in
its best cap-compliant form. NEITHER RULE FORM IS THE PRE-REGISTERED RULE (which keeps the GPU awake; rows 29-31). No
frozen statement is changed.

Rule (O when the link is up, e when it is down; GG-CNN2 instead when theta is defined and availability >= theta):
  (i)  wake before every attempt ('spec_all' in q11g): the GPU is woken before every attempt, offloaded ones included,
       so no on-robot perception waits;
  (ii) wake at the drop ('sleep_impl' of q11e with the q11b speculative wake for retries): the GPU sleeps while
       offloading and the wake starts when the link drops, so the first on-robot attempt after an unforeseen drop
       may wait (max(0, 3.5 s - time since the drop)); between on-robot perceptions the cap-compliant pre-wake applies.
  A form counts only where at most 5% of its attempts exceed 1 s (the latency cap of objective.md).
Fixed plans: every frozen candidate sequence, in each cap-compliant form it can take:
  robot sequences with e: GPU awake; cap-compliant pre-wake (q11b speculative wake + q11e controller);
  robot sequences of L only: GPU asleep;
  offload sequences (O while up | sequence when down) with e: GPU awake; on demand; (i); (ii);
  offload sequences with L only when down: GPU asleep.
  (The frozen pre-wake with retries foreseen is a best case, not a cap-compliant form, and is not a candidate here.)
Selection as the frozen rule comparison, on the selection half: theta; the rule's best form at each availability (the
form with more items among those meeting the latency cap); the best fixed plan = the best (plan, form) pair meeting the
latency cap and the frozen abandonment cap (e-e-e awake + 1 point). The rule is not held to the abandonment cap, as
frozen. Evaluation half, objects resampled, B = 2,000, seed 20261224 + 13: the rule's best form vs the best fixed plan,
and vs cap-compliant e-e-e (light; GPU awake on the industrial robot, which has no gating); abandonment, the
equal-abandonment gain and the share of attempts over 1 s beside each. The rule's twin among the fixed plans (offload
O x3 | down e-e-e in the same form) is reported, with whether the abandonment cap excluded it.
Mixed-retry bracket (a) / (b) / (c) of q11g applies (the rule and the offload plans switch between edge and robot).
Usage: python -m scripts.q11i_rule_forms   Output: results/q11-time-check/rule_forms.json
forms_table() is reused by phase 9 with object-weighted counts.
"""
from __future__ import annotations

import json
import os
from itertools import product

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11e_prewake_fix as PF
import scripts.q11g_mixed_retry_bracket as G

OUT = "results/q11-time-check"
AV = ("0.5", "0.75", "0.95")
LAT_CAP = 0.05
sp = N.seq_policy


def with_spec(pol):
    return dict(pol, spec=True)


def rule_forms(c, table="TL"):
    down = ("e",) * 3 if table == "TL" else ("L",) * 3
    if table != "TL" or not c["gating"]:
        mode = "asleep" if table != "TL" else "awake"
        return {"(i) wake before every attempt": sp(("O",) * 3, down, mode), "(ii) wake at the drop": sp(("O",) * 3, down, mode)}
    return {"(i) wake before every attempt": sp(("O",) * 3, down, "spec_all"),
            "(ii) wake at the drop": with_spec(sp(("O",) * 3, down, "sleep_impl"))}


def plan_forms(gating):
    """{plan name: {form name: policy}} over the frozen candidate sequences."""
    out = {}
    for n in (1, 2, 3):
        for s in product(("e", "L"), repeat=n):
            nm = "-".join(s)
            has_e = "e" in s
            if has_e:
                f = {"GPU awake": sp(s, s, "awake")}
                if gating:
                    f["cap-compliant pre-wake"] = with_spec(sp(s, s, "prewake"))
            else:
                f = {"GPU asleep": sp(s, s, "asleep")}
            out[f"robot {nm}"] = f
            o = ("O",) * n
            if has_e:
                f = {"GPU awake": sp(o, s, "awake")}
                if gating:
                    f.update({"on demand": sp(o, s, "ondemand"), "(i) wake before every attempt": sp(o, s, "spec_all"),
                              "(ii) wake at the drop": with_spec(sp(o, s, "sleep_impl"))})
            else:
                f = {"GPU asleep": sp(o, s, "asleep")}
            out[f"offload O x{n} | down {nm}"] = f
    return out


def forms_table(C, objs, scenes, costs, tt, mt, br, B=None, seed=None):
    B = N.B_SEC if B is None else B
    seed = N.BOOT_SEED + 13 if seed is None else seed
    ev_ = lambda pol, P, c, A, T=None: G.evaluate_mixed(pol, P, c, tt, mt, A, 5.0, T, br)     # noqa: E731
    ps = np.array([p for _, p in scenes])
    sel, evh = ps % 2 == 0, ps % 2 == 1

    def pooled_P(mask):
        Nn = C[mask].sum(0)
        return {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    Ps, Pe = pooled_P(sel), pooled_P(evh)
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    BL = sp(("O",) * 3, ("L",) * 3, "asleep")
    out, plan = {}, {}
    for rn, c in costs.items():
        # theta exactly as the frozen rule comparison (q11g.bracket_table), under this bracket
        ref = {A: ev_(eee, Ps, c, A) for A in N.AVAILS}
        rng = np.random.default_rng(N.BOOT_SEED + 11)
        idx = np.where(sel)[0]
        Wb = np.zeros((200, len(objs)))
        for b in range(200):
            np.add.at(Wb[b], idx[rng.integers(len(idx), size=len(idx))], 1.0)
        Nb = np.einsum("bs,sakt->bakt", Wb, C)
        fb = C[sel].sum(0)
        fb = fb / np.maximum(fb.sum(-1, keepdims=True), 1e-300)
        Pb = {arm: N.probs(Nb[:, ai], fb[ai]) for ai, arm in enumerate(N.ARMS)}
        ok_at = {}
        for A in N.AVAILS:
            brr = ev_(BL, Ps, c, A)["abandoned"][0]
            se = float(np.std(ev_(BL, Pb, c, A)["abandoned"] - ev_(eee, Pb, c, A)["abandoned"]))
            ok_at[A] = brr <= ref[A]["abandoned"][0] + N.GUARD - max(0.01, 2 * se)
        theta = next((A for A in N.AVAILS if all(ok_at[x] for x in N.AVAILS if x >= A)), None)
        pf = plan_forms(c["gating"])
        ccee = with_spec(sp(("e",) * 3, ("e",) * 3, "prewake")) if c["gating"] else eee
        rows = {}
        for A in (0.5, 0.75, 0.95):
            table = "BL_L" if (theta is not None and A >= theta) else "TL"
            rf = rule_forms(c, table)
            rsel = {n: ev_(p_, Ps, c, A, 8 * 3600.0) for n, p_ in rf.items()}
            ok = {n: float(v["over_1s_share"][0]) <= LAT_CAP for n, v in rsel.items()}
            cand = [n for n in rf if ok[n]]
            rbest = max(cand, key=lambda n: rsel[n]["items"][0]) if cand else None
            cap = ev_(eee, Ps, c, A, 8 * 3600.0)["abandoned"][0] + N.GUARD
            best, bn, twin = None, None, {}
            for pn, forms in pf.items():
                for fn_, p_ in forms.items():
                    v = ev_(p_, Ps, c, A, 8 * 3600.0)
                    lat_ok = float(v["over_1s_share"][0]) <= LAT_CAP
                    ab_ok = float(v["abandoned"][0]) <= cap + 1e-12
                    if pn == "offload O x3 | down e-e-e" and fn_ in rf:
                        twin[fn_] = {"items": float(v["items"][0]), "abandoned": float(v["abandoned"][0]),
                                     "over_1s": float(v["over_1s_share"][0]), "meets_latency_cap": lat_ok, "meets_abandonment_cap": ab_ok}
                    if lat_ok and ab_ok and (best is None or v["items"][0] > best):
                        best, bn = float(v["items"][0]), (pn, fn_)
            rows[str(A)] = {"rule_table": table,
                            "rule_forms_selection_half": {n: {"items": float(v["items"][0]), "over_1s": float(v["over_1s_share"][0]),
                                                              "abandoned": float(v["abandoned"][0]), "meets_latency_cap": ok[n]}
                                                          for n, v in rsel.items()},
                            "rule_best_form": rbest, "best_fixed": list(bn) if bn else None, "abandonment_cap": float(cap),
                            "rule_twin_among_fixed_plans": twin}
            if rbest and bn:
                plan[(rn, str(A))] = (rf[rbest], pf[bn[0]][bn[1]], ccee, c)
            for n in rf:
                plan[(rn, str(A), n)] = rf[n]
        out[rn] = {"theta": theta, "rows": rows}

    def fn(P):
        o = {}
        for key, val in plan.items():
            if len(key) == 3:
                rn, A, n = key
                v = ev_(val, P, costs[rn], float(A))
                o[f"{rn}:{A}:rule form {n}:over_1s"] = v["over_1s_share"]
                o[f"{rn}:{A}:rule form {n}:items"] = v["items"]
                continue
            rn, A = key
            rp, bp, ep, c = val
            vr, vb, vc = ev_(rp, P, c, float(A)), ev_(bp, P, c, float(A)), ev_(ep, P, c, float(A))
            ve = ev_(eee, P, c, float(A))
            cap = ve["abandoned"] + N.GUARD
            for lab, vo in (("best fixed (best cap-compliant forms)", vb), ("cap-compliant e-e-e", vc)):
                k = f"{rn}:{A}:rule best form vs {lab}"
                o[f"{k}:gain"] = vr["items"] / vo["items"] - 1
                o[f"{k}:gain_equal_abandonment"] = G._mix(vr, ve, cap, c) / G._mix(vo, ve, cap, c) - 1
                o[f"{k}:rule_abandoned"], o[f"{k}:other_abandoned"] = vr["abandoned"], vo["abandoned"]
                o[f"{k}:rule_over_1s"], o[f"{k}:other_over_1s"] = vr["over_1s_share"], vo["over_1s_share"]
        return o
    est, dr = N.boot(C[evh], objs[evh], fn, B, seed, True)
    out["intervals"] = {k: {"estimate": float(v), "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}
    return out


def checks(C, costs, tt, mt):
    """The wake-at-drop form and the speculative flag against q11e evaluate_fixed (with the q11b speculative wake), for
    policies where both charge the same wakes (the policy-aware flag skips wakes before a retry that cannot be on-robot)."""
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    worst = 0.0
    for rn, c in costs.items():
        for pol, specs in ((sp(("O",) * 3, ("e",) * 3, "sleep_impl"), (False, True)), (sp(("O",) * 2, ("e", "L"), "sleep_impl"), (False,)),
                           (sp(("e",) * 3, ("e",) * 3, "prewake"), (False, True))):
            for spec in specs:
                for A in (0.5, 0.95):
                    Q.SPEC["on"] = spec
                    try:
                        a = PF.evaluate_fixed(pol, P0, c, tt, mt, A, 5.0)
                    finally:
                        Q.SPEC["on"] = False
                    b = G.evaluate_mixed(dict(pol, spec=spec), P0, c, tt, mt, A, 5.0, None, "a")
                    for k in ("items", "abandoned", "over_1s_share"):
                        worst = max(worst, float(abs(b[k][0] - a[k][0]) / max(1e-12, abs(a[k][0]))))
    return {"wake_at_drop_and_spec_vs_evaluate_fixed_max_rel_diff": worst, "ok": bool(worst < 1e-9)}


def main():
    scenes, objs, C, costs = G.setup()
    res = {"note": "POST HOC rule forms (not the pre-registered rule); see the module docstring", "models": {}}
    for m in G.MODELS:
        mf = json.load(open(os.path.join(OUT, f"model_{m}.json")))
        tt, mt = np.array(mf["t_type"]), np.array(mf["mv_type"])
        r = {"checks": checks(C, costs, tt, mt)}
        for br in G.BRACKETS:
            r[br] = forms_table(C, objs, scenes, costs, tt, mt, br)
        res["models"][m] = r
        rw = r["a"]["light"]["rows"]
        print(f"{m}: checks ok {r['checks']['ok']} ({r['checks']['wake_at_drop_and_spec_vs_evaluate_fixed_max_rel_diff']:.1e}); light (a): "
              + "; ".join(f"A={A} rule {rw[A]['rule_best_form']} vs {rw[A]['best_fixed']} "
                          f"{100 * r['a']['intervals'][f'light:{A}:rule best form vs best fixed (best cap-compliant forms):gain']['estimate']:+.1f}%"
                          for A in AV if rw[A]['rule_best_form']), flush=True)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "rule_forms.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
