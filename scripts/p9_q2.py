"""PHASE 9, Part 2, Q2: DESCRIPTIVE ONLY (owner, 2026-12-26: the decision rule was withdrawn before any Q2 output;
docs/phase9/part1_plan.md section 10). Follow-on, outside the frozen thesis. Arm e rows only (GR-ConvNet, corrected setup).

At each target (objects reweighted w_o ~ exp(-theta p_o), as Q1):
  bound       every retriable first failure succeeds at attempt 2 at e's cost: an UPPER BOUND on any after-failure
              chooser, against e-e-e and against the best of e, e-e, e-e-e within the cap (e-e-e + 1 point), chosen
              in each draw (phase 5b's method). Light robot B(1), q11e controller, cap-compliant wake only where the
              policy can still retry; link not used (A = 1). Industrial robot beside it.
  clustering  weighted attempt-2 success after a first failure (interval), per-object values, state-weighted
              percentiles, share of states on objects that never recovered, permutation homogeneity test, Spearman
              of first-attempt vs attempt-2 success
  states      post-failure states per object; effective number of objects supplying them
Interval: frozen q10b boot (objects, then placements), B = 2,000, seed 20261226.
Output: results/p9-part2/q2/q2.json
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11e_prewake_fix as PF
from scripts.p9_part1 import TARGETS, kish, solve_theta

OUT = "results/p9-part2/q2"
B, SEED = 2_000, 20261226
CONT = (1, 2, 4)


def cost_tables(c, tt, mt, n, spec=True):
    """t[k, y], e[k, y] for attempt k < n with outcome y under policy e x n, and (t, e) of a stop. Mirrors q11e
    evaluate_fixed at A = 1, with q11b's speculative wake charged only where the policy can still retry (k < n - 1)."""
    gpu = "prewake" if c["gating"] else "awake"
    Pbg = c["P_bg"] + N.gpu_base(c, gpu)
    ctrl = bool(c["gating"] and gpu == "prewake")
    fw = PF._frozen_wait(c, tt) if ctrl else 0.0
    need = c["wake"] + c["sleep_entry"]
    dP = (c["P_gi"] - c["P_gs"]) if ctrl else 0.0
    adj_first = dP * (min(N.TRAVEL, need) - need)
    T, E = np.zeros((3, 5)), np.zeros((3, 5))
    for k in range(n):
        for y in range(5):
            t, e, _ = Q._AC("e", gpu, c, tt, mt, k, y)          # frozen q10b attempt_cost
            if spec and ctrl and k < n - 1 and y in (0, 3):
                e += dP * (c["wake"] + c["sleep_entry"])
            if ctrl:
                t -= fw
                e -= Pbg * fw
                e += adj_first if k == 0 else 0.0
            if ctrl and not (y in (0, 3) or k == 2) and y in CONT and k + 1 < n:
                e += dP * (min(float(tt[y]), need) - need)
            T[k, y], E[k, y] = t, e
    return T, E, N.TRAVEL, Pbg * N.TRAVEL


def pseudo_counts(P):
    """Per-item expected attempt counts from attempt rates P (..., 3, 5): r_0 = 1, r_k+1 = r_k x P(continue at k)."""
    cnt = np.zeros_like(P)
    r = np.ones(P.shape[:-2])
    for k in range(3):
        cnt[..., k, :] = r[..., None] * P[..., k, :]
        r = r * P[..., k, list(CONT)].sum(-1)
    return cnt


def totals(cnt, tabs, n):
    T, E, ts, es = tabs[n]
    X = cnt[..., :n, :]
    D = X[..., 0].sum(-1)
    Tt = (X * T[:n]).sum((-1, -2))
    Ee = (X * E[:n]).sum((-1, -2))
    stop = cnt[..., n - 1, list(CONT)].sum(-1)
    Ab = X[..., 3].sum(-1) + stop
    if n < 3:
        Tt = Tt + stop * ts
        Ee = Ee + stop * es
    return np.stack([D, Tt, Ee, Ab], -1)


def bound_totals(cnt, tabs):
    T2, E2 = tabs[2][0], tabs[2][1]
    X0 = cnt[..., 0, :]
    r = X0[..., list(CONT)].sum(-1)
    return np.stack([X0[..., 0] + r, (X0 * T2[0]).sum(-1) + r * T2[1, 0], (X0 * E2[0]).sum(-1) + r * E2[1, 0], X0[..., 3]], -1)


def items_of(tot, c):
    return tot[..., 0] * np.minimum(c["T"] / tot[..., 1], c["E0"] / tot[..., 2])


def aband(tot):
    return tot[..., 3] / (tot[..., 0] + tot[..., 3])


def bound_fn(costs, tabs_by):
    def fn(P):
        cnt = pseudo_counts(P["e"])
        out = {"e:attempt2_success": P["e"][:, 1, 0], "e:attempt3_success": P["e"][:, 2, 0],
               "e:share_items_reaching_attempt2": cnt[:, 1].sum(-1)}
        for rn, c in costs.items():
            tabs = tabs_by[rn]
            pol = {n: totals(cnt, tabs, n) for n in (1, 2, 3)}
            it = {n: items_of(v, c) for n, v in pol.items()}
            ab = {n: aband(v) for n, v in pol.items()}
            cap = ab[3] + N.GUARD
            best = np.max([np.where(ab[n] <= cap + 1e-12, it[n], -np.inf) for n in (1, 2, 3)], axis=0)
            bt = bound_totals(cnt, tabs)
            bi = items_of(bt, c)
            for n, lab in ((1, "e"), (2, "e-e"), (3, "e-e-e")):
                out[f"{rn}:{lab}:items"], out[f"{rn}:{lab}:abandoned"] = it[n], ab[n]
            out[f"{rn}:best_fixed_capped:items"] = best
            out[f"{rn}:best_fixed_n"] = 1.0 + np.argmax([np.where(ab[n] <= cap + 1e-12, it[n], -np.inf) for n in (1, 2, 3)], axis=0)
            out[f"{rn}:bound:items"], out[f"{rn}:bound:abandoned"] = bi, aband(bt)
            out[f"{rn}:bound_vs_best_fixed_capped:gain"] = bi / best - 1
            out[f"{rn}:bound_vs_eee:gain"] = bi / it[3] - 1
            out[f"{rn}:bound_vs_best_fixed_uncapped:gain"] = bi / np.max([it[n] for n in (1, 2, 3)], axis=0) - 1
        return out
    return fn


def self_check(C, costs, tabs_by, tt, mt):
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    Ce = C[:, N.ARMS.index("e")]
    ok_rows = bool(np.allclose(Ce[:, 1].sum(-1), Ce[:, 0, list(CONT)].sum(-1)) and np.allclose(Ce[:, 2].sum(-1), Ce[:, 1, list(CONT)].sum(-1)))
    cnt_rates = pseudo_counts(P0["e"])[0] * Ce[:, 0].sum()
    ok_pseudo = bool(np.allclose(cnt_rates, Ce.sum(0)))
    worst = 0.0
    for rn, c in costs.items():
        g = "prewake" if c["gating"] else "awake"
        for n in (1, 2, 3):
            for spec in ((False, True) if n == 3 else (False,)):
                tabs = {m: cost_tables(c, tt, mt, m, spec) for m in (1, 2, 3)}
                mine = items_of(totals(pseudo_counts(P0["e"]), tabs, n), c)[0]
                Q.SPEC["on"] = spec
                try:
                    ref = PF.evaluate_fixed(N.seq_policy(("e",) * n, ("e",) * n, g), P0, c, tt, mt, A=1.0)["items"][0]
                finally:
                    Q.SPEC["on"] = False
                worst = max(worst, abs(mine / ref - 1))
    return {"rows_follow_retriable_failures": ok_rows, "rate_counts_equal_data_counts": ok_pseudo,
            "max_rel_diff_vs_evaluate_fixed": float(worst), "ok": bool(ok_rows and ok_pseudo and worst < 1e-9)}


def wquant(x, w, qs):
    o = np.argsort(x)
    cw = np.cumsum(w[o]) / w.sum()
    return [float(x[o][np.searchsorted(cw, q)]) for q in qs]


def chi2_homog(n, s):
    p = s.sum() / n.sum()
    ex1, ex0 = n * p, n * (1 - p)
    return float((((s - ex1) ** 2) / np.maximum(ex1, 1e-12) + (((n - s) - ex0) ** 2) / np.maximum(ex0, 1e-12)).sum())


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    os.makedirs(OUT, exist_ok=True)
    PF.install()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    tt, mt, _ = Q.durations_k(rows, 1.0)
    tabs_by = {rn: {n: cost_tables(c, tt, mt, n) for n in (1, 2, 3)} for rn, c in costs.items()}
    sc = self_check(C, costs, tabs_by, tt, mt)
    print("self-check", sc, flush=True)
    if not sc["ok"]:
        raise SystemExit("self-check failed")
    e = N.ARMS.index("e")
    uo = sorted(set(objs.tolist()))
    n1 = np.array([C[objs == o, e, 0].sum() for o in uo])
    p1 = np.array([C[objs == o, e, 0, 0].sum() for o in uo]) / n1
    n2 = np.array([C[objs == o, e, 1].sum() for o in uo])
    s2 = np.array([C[objs == o, e, 1, 0].sum() for o in uo])
    n3 = np.array([C[objs == o, e, 2].sum() for o in uo])
    s3 = np.array([C[objs == o, e, 2, 0].sum() for o in uo])
    has = n2 > 0
    p2 = np.where(has, s2 / np.maximum(n2, 1), np.nan)
    # unweighted homogeneity of attempt-2 success across objects (permutation chi-square, 10,000 permutations)
    rng = np.random.default_rng(SEED)
    obs = chi2_homog(n2[has], s2[has])
    lab = np.repeat(np.arange(has.sum()), n2[has].astype(int))
    succ = np.concatenate([np.r_[np.ones(int(a)), np.zeros(int(b - a))] for a, b in zip(s2[has], n2[has])])
    perm = np.empty(10_000)
    for i in range(perm.size):
        sp = rng.permutation(succ)
        perm[i] = chi2_homog(n2[has], np.bincount(lab, weights=sp, minlength=has.sum()))
    m3 = n2 >= 3
    res = {"self_check": sc, "note": "DESCRIPTIVE ONLY (Q2 decision rule withdrawn by the owner before any Q2 output)",
           "homogeneity_attempt2_unweighted": {"objects": int(has.sum()), "states": int(n2.sum()), "chi2": obs,
                                               "p_permutation": float((perm >= obs).mean()), "permutations": perm.size},
           "spearman_p1_vs_p2_objects_with_3plus_states": {"objects": int(m3.sum()), "rho": spearman(p1[m3], p2[m3])},
           "per_object": {o: {"p1": float(p1[i]), "n2": int(n2[i]), "s2": int(s2[i]), "n3": int(n3[i]), "s3": int(s3[i])}
                          for i, o in enumerate(uo)},
           "targets": {}}
    for tg in TARGETS:
        th, w = solve_theta(p1, tg)
        w = w / w.mean()
        ws = np.array([w[uo.index(o)] for o in objs])
        Cw = C * ws[:, None, None, None]
        est, dr = N.boot(Cw, objs, bound_fn(costs, tabs_by), B, SEED, True)
        r = {"theta": th, "n_eff_objects": kish(w),
             "estimates": {k: {"estimate": float(v), "ci95": N.ci(dr[k])} for k, v in est.items()}}
        sw = w * n2                                     # weighted post-failure states per object
        r["states"] = {"attempt2_states_weighted_total": float(sw.sum()), "attempt3_states_weighted_total": float((w * n3).sum()),
                       "n_eff_objects_supplying_attempt2_states": kish(sw[sw > 0]),
                       "top5_objects_share_of_attempt2_states": float(np.sort(sw)[-5:].sum() / sw.sum()),
                       "top5_objects": [uo[i] for i in np.argsort(sw)[-5:][::-1]],
                       "objects_with_attempt2_states": int(has.sum()), "objects_with_attempt3_states": int((n3 > 0).sum())}
        r["clustering"] = {"state_weighted_p2_quantiles_10_50_90": wquant(p2[has], sw[has], (0.1, 0.5, 0.9)),
                           "share_of_states_on_objects_never_recovering": float(sw[has & (s2 == 0)].sum() / sw.sum()),
                           "share_of_states_on_objects_with_p2_at_most_0.27": float(sw[has & (p2 <= 0.27)].sum() / sw.sum()),
                           "weights": {o: float(w[i]) for i, o in enumerate(uo)}}
        res["targets"][str(tg)] = r
        g = r["estimates"]["light:bound_vs_best_fixed_capped:gain"]
        print(f"{tg}: bound vs best fixed {g['estimate']:+.4f} {g['ci95']}", flush=True)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "q2.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
