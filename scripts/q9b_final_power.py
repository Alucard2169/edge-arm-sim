"""PLANNING ONLY (revised 2026-12-24 ~21:35 IST: the "mean" truth mode added beside "draw"; both reported) (owner, 2026-12-24): power and run time for the draft final experiment
(docs/phase2/final_preregistration.md). No trial; existing pilot-seed data only.

Arms (complete items, up to 3 attempts, each retry from the arm's own failure):
  a   pilot setup, GR-ConvNet                         rates: pilot H first attempts and H-after-H retries
  e   fixed setup, GR-ConvNet                          rates: q8 first attempts (e) and q8 fixe retries (near/away at
                                                       the pilot's 0.401 share)
  O   e offloaded on JPEG-20 depth                     [A] rates = e (the pilot's O matched H on first attempts)
  L   GG-CNN2, raised camera and wall check            [A] rates = the pilot's L (camera 0.40 m, no wall check):
                                                       no data exist for this arm
  S   e with the scorer (only if the offline check is a go) [A] e plus the offline gain on first attempts

Simulation (conservative: arms independent, no pairing within scenes):
  each replicate resamples the 48 objects with replacement, draws each object's true rates from a beta posterior
  (prior = the arm's pooled rate, strength 4), simulates n placements per object, and computes items per 8 h shift
  with the renewal-reward model of scripts/q8b_crop_wall_analysis.py (attempt 3 reuses the retry rates).
  SE = SD of the estimated gain over replicates.
Costs for the planning effects of the offloading test [A, planning only]: light robot, GR-ConvNet on the robot keeps
  the add-on GPU awake (7.0 W); O and L let it sleep (1.1 W); industrial robot: same power for all arms.
3% test (pilot rule): estimate >= 3% and Holm-adjusted lower bound > 0, coverage correction (bounds at alpha/2);
  4 tests in one family, so the strictest level is a two-sided 1 - 0.05 / 8 interval: z = 2.734 (worst case).
"""
import json
import os
from collections import defaultdict

import numpy as np

import scripts.q8_crop_wall_trials as Q
from scripts.q8b_crop_wall_analysis import ROBOTS, S_PILOT, items_per_shift

OUT = "results/q9-final-power"
Z_HOLM = 2.734
Z80 = 0.8416


def counts(rows, pred):
    k, n, lost = defaultdict(int), defaultdict(int), defaultdict(int)
    for r in rows:
        if pred(r):
            o = r["object"]
            n[o] += 1
            k[o] += r["outcome"] == "success"
            lost[o] += r["outcome"] in ("lost", "error")
    return k, n, lost


def arm_data(rows, first, fixe):
    A = {}
    A["a"] = (counts(rows, lambda r: not r["history"] and r["option"] == "H"),
              counts(rows, lambda r: r["history"] == ["H"] and r["option"] == "H"), None)
    A["L"] = (counts(rows, lambda r: not r["history"] and r["option"] == "L"),
              counts(rows, lambda r: r["history"] == ["L"] and r["option"] == "L"), None)
    e1 = counts(first, lambda r: r["variant"] == "e")
    en = counts(fixe, lambda r: r["variant"] == "e" and r["near"])
    ea = counts(fixe, lambda r: r["variant"] == "e" and not r["near"])
    A["e"] = (e1, None, (en, ea))
    return A


def pooled(c):
    k, n, lost = c
    K, N, L = sum(k.values()), sum(n.values()), sum(lost.values())
    return K / N, (L / (N - K) if N > K else 0.0)


def arm_rates(A, arm):
    """(pooled first (p, l), pooled retry (p, l), per-object (k, n) for first and retry)."""
    if arm in ("a", "L"):
        c1, c2, _ = A[arm]
        return pooled(c1), pooled(c2), c1, c2
    c1, _, (cn, ca) = A["e"]
    pn, ln_ = pooled(cn)
    pa, la = pooled(ca)
    p2 = (S_PILOT * pn + (1 - S_PILOT) * pa, S_PILOT * ln_ + (1 - S_PILOT) * la)
    k = defaultdict(int)
    n = defaultdict(int)
    for c in (cn, ca):
        for o in c[1]:
            k[o] += c[0][o]
            n[o] += c[1][o]
    return pooled(c1), p2, c1, (k, n, None)


def cost_robots(arm):
    out = {}
    for rn, rob in ROBOTS.items():
        r = dict(rob)
        if rn == "light" and arm in ("O", "L"):
            r["P"] = 43.2 + 1.1
        out[rn] = r
    return out


def items(p1, p2, rob, t_f, mv_f):
    return items_per_shift(p1, p2, p2, rob, S_PILOT, t_f, mv_f)


def simulate(R1, objs, n, rng, t_f, mv_f, arms, B=400, s_gain=0.0, truth="draw"):
    draws = []
    for _ in range(B):
        bo = np.arange(len(objs)) if truth == "objects fixed" else rng.integers(len(objs), size=len(objs))
        est = {}
        for arm in arms:
            base = "e" if arm in ("O", "S") else arm
            (P1, L1), (P2, L2), c1, c2 = R1[base]
            x = np.zeros(6)
            for i in bo:
                o = objs[i]
                k1, n1 = c1[0].get(o, 0), c1[1].get(o, 0)
                k2, n2 = c2[0].get(o, 0), c2[1].get(o, 0)
                if truth == "draw":
                    p1 = rng.beta(k1 + 4 * P1, n1 - k1 + 4 * (1 - P1))
                    p2 = rng.beta(k2 + 4 * P2, n2 - k2 + 4 * (1 - P2))
                else:
                    p1 = (k1 + 4 * P1) / (n1 + 4)
                    p2 = (k2 + 4 * P2) / (n2 + 4)
                if arm == "S":
                    p1 = min(1.0, p1 + s_gain)
                s1 = rng.binomial(n, p1)
                f1 = n - s1
                l1 = rng.binomial(f1, L1)
                r1 = f1 - l1
                s2 = rng.binomial(r1, p2)
                f2 = r1 - s2
                l2 = rng.binomial(f2, L2)
                r2 = f2 - l2
                s3 = rng.binomial(r2, p2)
                f3 = r2 - s3
                l3 = rng.binomial(f3, L2)
                x += [n, s1, l1, r1 + r2, s2 + s3, l2 + l3]
            p1h = (x[1] / x[0], x[2] / max(1, x[0] - x[1]))
            p2h = (x[4] / x[3], x[5] / max(1, x[3] - x[4]))
            est[arm] = {rn: items(p1h, p2h, rob, t_f, mv_f)[0] for rn, rob in cost_robots(arm).items()}
        draws.append(est)
    return draws


def main():
    rows = Q.pilot_rows("results/q3-pilot/trials")
    first = [json.loads(ln) for ln in open("results/q8-crop-wall/first_trials.jsonl")]
    fixe_rows = [json.loads(ln) for ln in open("results/q8-crop-wall/fixe_trials.jsonl")]
    fixe = [r for r in fixe_rows if r["variant"] == "e"]
    fz = json.load(open("results/q3-analysis-9f8628b/report.json"))
    ft, tc, mc = fz["failure_types"], fz["attempt_costs"]["t_type"], fz["attempt_costs"]["mv_type"]
    nf = sum(ft.values())
    t_f = sum(ft[k] * tc[k if k != "error" else "lost"] for k in ft) / nf
    mv_f = sum(ft[k] * mc[k if k != "error" else "lost"] for k in ft) / nf
    A = arm_data(rows, first, fixe)
    R1 = {arm: arm_rates(A, arm) for arm in ("a", "e", "L")}
    objs = sorted(R1["a"][2][1])
    sc = os.path.exists("results/q9-scorer-offline/scorer_offline.json") and json.load(open("results/q9-scorer-offline/scorer_offline.json"))
    s_go = bool(sc and sc.get("go"))
    s_gain = sc["train_100pct"]["mean_gain_over_splits"] if s_go else 0.0
    arms = ["a", "e", "O", "L"] + (["S"] if s_go else [])
    out = {"note": "PLANNING ONLY; existing pilot-seed data; [A] O = e rates, L = the pilot's L rates, S = e + offline gain",
           "rates": {arm: {"first": R1[arm][0], "retry": R1[arm][1]} for arm in R1}, "scorer_arm": s_go, "scorer_gain_used": s_gain}
    # expected attempts per item and planning effects
    exp_att, point = {}, {}
    for arm in arms:
        base = "e" if arm in ("O", "S") else arm
        (P1, L1), (P2, L2) = R1[base][0], R1[base][1]
        if arm == "S":
            P1 = min(1.0, P1 + s_gain)
        a2 = (1 - P1) * (1 - L1)
        exp_att[arm] = 1 + a2 + a2 * (1 - P2) * (1 - L2)
        point[arm] = {rn: items((P1, L1), (P2, L2), rob, t_f, mv_f)[0] for rn, rob in cost_robots(arm).items()}
    out["expected_attempts_per_item"] = exp_att
    out["planning_items"] = point
    comps = [("e", "a"), ("O", "e"), ("O", "L")] + ([("S", "e")] if s_go else [])
    rng = np.random.default_rng(20261224)
    per_n = {}
    for truth, n in [(t, n) for t in ("draw", "mean", "objects fixed") for n in (20, 30, 36, 40, 45, 60)]:
        d = simulate(R1, objs, n, rng, t_f, mv_f, arms, B=300, s_gain=s_gain, truth=truth)
        res = {}
        for x, y in comps:
            for rn in ROBOTS:
                g = np.array([dd[x][rn] / dd[y][rn] - 1 for dd in d])
                se = float(g.std())
                eff = point[x][rn] / point[y][rn] - 1
                mde = max(0.03, Z_HOLM * se) + Z80 * se
                from math import erf, sqrt
                pw = 0.5 * (1 + erf((eff - max(0.03, Z_HOLM * se)) / se / sqrt(2)))
                res[f"{x} vs {y}, {rn}"] = {"se": se, "planning_effect": eff, "mde_80": mde, "power_at_planning_effect": pw}
        per_n[f"{truth} {n}"] = res
    out["by_placements_per_object"] = per_n
    out["truth_modes"] = {"draw": "each replicate draws every object's true rates from its beta posterior, independently per "
                                  "arm: pessimistic, because the posterior spread (e has 4 first-attempt runs per object) "
                                  "is added to the between-object spread",
                          "mean": "each object's true rates fixed at the shrunk estimates: optimistic, because shrinkage "
                                  "understates the between-object spread",
                          "objects fixed": "true rates as 'mean', objects NOT resampled: inference conditional on these 48 "
                                           "objects (a different target from the pilot's object-resampling bootstrap)"}
    # run time: 2.7 s per attempt, 1.5 s per item to build the world (q8 stage rates), plus checks and timing
    out["run_time_h"] = {n: {"sequences": sum(48 * n * (2.7 * exp_att[a_] + 1.5) for a_ in arms) / 3600} for n in (20, 30, 36, 40, 45, 60)}
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(os.path.join(OUT, "power.json"), "w"), indent=1, default=float)
    print(json.dumps({"arms": arms, "expected_attempts": exp_att, "run_time_h": out["run_time_h"],
                      "draw 45": per_n["draw 45"], "mean 45": per_n["mean 45"], "objects fixed 45": per_n["objects fixed 45"]},
                     indent=1, default=float))


if __name__ == "__main__":
    main()
