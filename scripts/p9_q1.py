"""PHASE 9, Part 2, Q1 (sensitivity only; follow-on, outside the frozen thesis). Do the phase-2 readings hold when the
existing objects are reweighted, w_o ~ exp(-theta p_o), so that the mean GR-ConvNet first-grasp success hits a target?

The weights multiply every row of object o in the frozen count tensor C (normalised to mean 1 over objects). The frozen
q10b boot / comparisons / rule_comparison, the q11e sleep-only-if-worthwhile controller and the q11b cap-compliant
table and implementable-rule blocks then run unchanged on the weighted counts (same seeds and B). Retries keep each
object's measured behaviour. theta is fixed at its full-data value (owner's plan, decision 3).
Modes:
  --validate   theta = 0 at B(1): must reproduce results/q11-time-check/model_B1.json (main, spec_prewake, rule, rule_impl)
  (default)    models B1, A, B0.64, B2.571 x targets 0.95 0.90 0.80 0.70 0.61; one file per pair (resumable)
  --loo        B(1) only: each target x each object left out, theta re-solved on the other 47; B = 2,000 screen
Output: results/p9-part2/q1/. Paced: q8 pace() before every bootstrap chunk (via q11b), one job, single thread.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q          # installs the paced weights() and the cap-compliant attempt_cost
import scripts.q11e_prewake_fix as PF
from scripts.p9_part1 import TARGETS, kish, solve_theta

OUT = "results/p9-part2/q1"
MODELS = ("B1", "A", "B0.64", "B2.571")


def load():
    PF.install()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    tv = {"A": N.durations(rows)[:2]}
    for m in MODELS[1:] + ("B1",):
        if m != "A":
            tt, mt, _ = Q.durations_k(rows, float(m[1:]))
            tv[m] = (tt, mt)
    return scenes, objs, C, costs, tv


def p_obj(C, objs):
    uo = sorted(set(objs.tolist()))
    e = N.ARMS.index("e")
    return uo, np.array([C[objs == o, e, 0, 0].sum() / C[objs == o, e, 0].sum() for o in uo])


def weighted(C, objs, theta):
    uo, p = p_obj(C, objs)
    z = -theta * p
    w = np.exp(z - z.max())
    w = w / w.mean()
    wmap = dict(zip(uo, w))
    ws = np.array([wmap[o] for o in objs])
    return C * ws[:, None, None, None], float((w * p).sum() / w.sum()), kish(w)


def main_fn(costs, tt, mt):
    base = N.comparisons(costs, tt, mt)

    def fn(P):
        o = base(P)
        o["cluster:e_attempt2_success"] = P["e"][:, 1, 0]
        o["cluster:e_attempt3_success"] = P["e"][:, 2, 0]
        return o
    return fn


def run_one(Cw, objs, scenes, costs, tt, mt, B_main, impl=True):
    t0 = time.time()
    est, dr = N.boot(Cw, objs, main_fn(costs, tt, mt), B_main, N.BOOT_SEED + 1, True)
    r = {"main": {k: {"estimate": v, "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}}
    keep = N.B_MAIN
    N.B_MAIN = B_main
    try:
        r["spec_prewake"] = Q.spec_table(Cw, objs, costs, tt, mt)
    finally:
        N.B_MAIN = keep
    r["rule"] = Q.jnorm(N.rule_comparison(Cw, objs, scenes, costs, tt, mt, N.B_SEC))
    if impl:
        r["rule_impl"] = Q.jnorm(Q.rule_impl(Cw, objs, scenes, costs, tt, mt, r["rule"]))
    r["seconds"] = time.time() - t0
    return Q.jnorm(r)


def validate(scenes, objs, C, costs, tv):
    Cw, pm, ne = weighted(C, objs, 0.0)
    r = run_one(Cw, objs, scenes, costs, *tv["B1"], N.B_MAIN)
    ref = json.load(open("results/q11-time-check/model_B1.json"))
    mm = []
    m = ref["main"]
    pairs = [(r["main"]["light:O_vs_e_prewake:gain"], m["O_vs_e_prewake_light"]),
             (r["main"]["industrial:O_vs_e:gain"], m["T2_industrial_descriptive"]["O vs e"]),
             (r["main"]["industrial:O_vs_L:gain"], m["T2_industrial_descriptive"]["O vs L"]),
             (r["main"]["light:O_vs_e:gain"], m["tests"]["T2-light"]["parts"]["O vs e"]),
             (r["main"]["light:O_vs_L:gain"], m["tests"]["T2-light"]["parts"]["O vs L"])]
    for a, b in pairs:
        if abs(a["estimate"] - b["estimate"]) > 1e-12 or max(abs(x - y) for x, y in zip(a["ci95_objects_resampled"], b["ci95_objects_resampled"])) > 1e-12:
            mm.append(("main", a, b))
    for blk in ("spec_prewake", "rule", "rule_impl"):
        mm += [f"{blk}{x}" for x in Q.compare(r[blk], ref[blk])]
    out = {"theta": 0.0, "mean_p": pm, "n_eff": ne, "mismatches": len(mm), "first": [str(x)[:300] for x in mm[:5]],
           "seconds": r["seconds"]}
    json.dump(out, open(os.path.join(OUT, "validate_theta0_B1.json"), "w"), indent=1)
    print(json.dumps(out, indent=1), flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--loo", action="store_true")
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--targets", default=",".join(map(str, TARGETS)))
    ap.add_argument("--B", type=int, default=N.B_MAIN)
    ap.add_argument("--recheck", default="", help="leave-one-out recheck at --B: target:object,target:object,...")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    scenes, objs, C = None, None, None
    scenes, objs, C, costs, tv = load()
    if a.validate:
        validate(scenes, objs, C, costs, tv)
        return
    targets = [float(x) for x in a.targets.split(",")]
    if a.loo or a.recheck:
        d = os.path.join(OUT, "loo" if not a.recheck else "loo_recheck")
        os.makedirs(d, exist_ok=True)
        tt, mt = tv["B1"]
        uo = sorted(set(objs.tolist()))
        jobs = ([(float(x.split(":")[0]), x.split(":")[1]) for x in a.recheck.split(",")] if a.recheck
                else [(tg, o) for tg in targets for o in uo])
        for tg, o in jobs:
            if True:
                f = os.path.join(d, f"B1_{tg}_{o}.json")
                if os.path.exists(f):
                    continue
                keep = objs != o
                sc = [s for s, k in zip(scenes, keep) if k]
                _, p = p_obj(C[keep], objs[keep])
                th, _ = solve_theta(p, tg)
                Cw, pm, ne = weighted(C[keep], objs[keep], th)
                r = run_one(Cw, objs[keep], sc, costs, tt, mt, a.B, impl=False)
                r.update({"model": "B1", "target": tg, "left_out": o, "theta": th, "mean_p": pm, "n_eff": ne, "B_main": a.B})
                json.dump(r, open(f, "w"))
                print(f"loo B1 {tg} {o}: {r['seconds']:.0f} s", flush=True)
        return
    _, p = p_obj(C, objs)
    for mname in a.models.split(","):
        tt, mt = tv[mname]
        for tg in targets:
            f = os.path.join(OUT, f"{mname}_{tg}.json")
            if os.path.exists(f):
                continue
            th, _ = solve_theta(p, tg)
            Cw, pm, ne = weighted(C, objs, th)
            r = run_one(Cw, objs, scenes, costs, tt, mt, a.B)
            r.update({"model": mname, "target": tg, "theta": th, "mean_p": pm, "n_eff": ne, "B_main": a.B,
                      "t_type": list(map(float, tt)), "mv_type": list(map(float, mt))})
            json.dump(r, open(f, "w"), indent=1)
            print(f"{mname} {tg}: theta {th:.3f}, n_eff {ne:.1f}, {r['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
