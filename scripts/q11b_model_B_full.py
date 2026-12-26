"""POST HOC (owner, 2026-12-26; branch phase2-time-check): the frozen final-experiment analyses rerun under time model B,
with model A (frozen durations) run through the same code as a reproduction check. No new trials; frozen files untouched.

Model B(k), REDEFINED (owner, 2026-12-26, before any B(k) result was reported; the earlier whole-duration B(k) is
  superseded): per outcome type, attempt time = (median duration - median moving time) + k x median moving time, from
  the trial data's duration_s and moving_s (simulated seconds; dropped and lost pooled and error rows left out, as in
  the frozen durations()). Gripper close/open, settling and timeout waiting (the non-moving part) are not scaled.
  Arm-motion energy uses k x moving time (the arm-motion increment); all time, waits included, draws background power.
  A success also includes the s8 delivery drive, 8 s at base power only. Failures: arm attempt time only. The 8 s
  station travel is kept. k = 0.64: the xArm 6 at its rated maximum joint speed (180 deg/s, UFACTORY technical
  specifications) against the simulator's 2 rad/s; k = 1: simulator speed; k = 2.571: model A's stretch, applied here
  to moving time only. At k = 1 the attempt times equal the frozen medians / 2.571; the success's arm-moving time is
  its measured median (3.05 s), where the frozen model set it equal to the success duration.
Run here, exactly as pre-registered or as frozen (same functions, seeds and B):
  - q10b run_tests (Holm family T1-light, T1-industrial, T2-light; levels; O vs e with pre-wake; T2-industrial)
  - q10b sensitivities, rule_comparison (theta on the selection half, evaluation half), mc_check
  - q10d post hoc tables P1 (all scenes, evaluation half), P2, theta explanation, T1 split
New (owner, item 1): cap-compliant pre-wake for retries. The GPU starts waking before every non-final attempt ends (so a
  retry never waits beyond the frozen pre-wake rule) and sleeps again if the item ends there (success, or lost); the
  wasted wake is charged at awake power: (P_awake - P_asleep) x (wake 3.5 s + sleep entry 0.5 s) per non-final attempt
  that ends the item. Latency as frozen pre-wake, so no attempt exceeds 1 s. Objects resampled, seed 20261225,
  B = 50,000. Under both A and B.
Pacing: q8 pace() before every bootstrap chunk (wrapped around the frozen weights(); same draws).
Usage: python -m scripts.q11b_model_B_full [--models A,B0.64,B1,B1.5,B2,B2.571] [--out results/q11-time-check]
Output: one file per model, results/q11-time-check/model_<name>.json.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q10d_posthoc_tables as D
from scripts.q8_crop_wall_trials import pace

DRIVE = 8.0
_W, _AC = N.weights, N.attempt_cost
SPEC = {"on": False}


def paced_weights(*a, **k):
    pace()
    return _W(*a, **k)


def attempt_cost(m, gpu, c, t_type, mv_type, k, y):
    t, e, lat = _AC(m, gpu, c, t_type, mv_type, k, y)
    if SPEC["on"] and c["gating"] and gpu == "prewake" and m not in ("O", "L") and k < 2 and y in (0, 3):
        e = e + (c["P_gi"] - c["P_gs"]) * (c["wake"] + c["sleep_entry"])
    return t, e, lat


N.weights = paced_weights
N.attempt_cost = attempt_cost


def durations_k(rows, k):
    """Redefined B(k) vectors (see the module docstring)."""
    from collections import defaultdict
    d, m = defaultdict(list), defaultdict(list)
    for r in rows:
        if r.get("kind", "final") != "final" or r["outcome"] == "error" or "duration_s" not in r:
            continue
        o = "dropped_in_bin_a" if r["outcome"] == "lost" else r["outcome"]
        d[o].append(r["duration_s"])
        m[o].append(r.get("moving_s", r["duration_s"]))
    tt, mt, parts = [], [], {}
    for o in N.TYPES:
        key = "dropped_in_bin_a" if o == "lost" else o
        D, M = float(np.median(d[key])), float(np.median(m[key]))
        tt.append((D - M) + k * M + (DRIVE if o == "success" else 0.0))
        mt.append(k * M)
        parts[o] = {"median_duration_s": D, "median_moving_s": M, "not_scaled_s": D - M}
    return np.array(tt), np.array(mt), parts


def jnorm(x):
    return json.loads(json.dumps(x, default=lambda v: v.item() if hasattr(v, "item") else (v.tolist() if hasattr(v, "tolist") else str(v))))


def spec_table(C, objs, costs, tt, mt):
    sp = N.seq_policy
    pols = {"O": N.main_policies()["O"], "eee": sp(("e",) * 3, ("e",) * 3, "awake"),
            "eee_prewake": sp(("e",) * 3, ("e",) * 3, "prewake"), "eee_prewake_spec": sp(("e",) * 3, ("e",) * 3, "prewake"),
            "rule": sp(("O",) * 3, ("e",) * 3, "awake")}
    c = costs["light"]

    def fn(P):
        ev = {}
        for n, p in pols.items():
            SPEC["on"] = n == "eee_prewake_spec"
            try:
                ev[n] = N.evaluate(p, P, c, tt, mt)
            finally:
                SPEC["on"] = False
        out = {}
        for n, v in ev.items():
            out[f"{n}:items"], out[f"{n}:abandoned"], out[f"{n}:over_1s"] = v["items"], v["abandoned"], v["over_1s_share"]
        for key, x, y in (("O_vs_e_prewake_spec", "O", "eee_prewake_spec"), ("O_vs_e_prewake", "O", "eee_prewake"),
                          ("e_prewake_spec_vs_e_awake", "eee_prewake_spec", "eee"), ("e_prewake_spec_vs_e_prewake", "eee_prewake_spec", "eee_prewake"),
                          ("rule_vs_e_prewake_spec", "rule", "eee_prewake_spec")):
            out[f"{key}:gain"] = ev[x]["items"] / ev[y]["items"] - 1
        return out
    est, dr = N.boot(C, objs, fn, N.B_MAIN, N.BOOT_SEED + 1, True)
    return {k: {"estimate": v, "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}


def policy_table(C, costs, tt, mt):
    """Point estimates at the pooled rates: items per shift, abandoned share, share of attempts over 1 s."""
    sp = N.seq_policy
    pooled = C.sum(0)
    P0 = {arm: (pooled[ai] / np.maximum(pooled[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    pols = {"a-a-a awake": sp(("a",) * 3, ("a",) * 3, "awake"), "e-e-e awake": sp(("e",) * 3, ("e",) * 3, "awake"),
            "e-e-e pre-wake": sp(("e",) * 3, ("e",) * 3, "prewake"), "e-e-e speculative": sp(("e",) * 3, ("e",) * 3, "prewake"),
            "L-L-L": sp(("L",) * 3, ("L",) * 3, "asleep"), "O (on-demand e when down)": N.main_policies()["O"],
            "rule as registered (O up, e awake down)": sp(("O",) * 3, ("e",) * 3, "awake"),
            "ideal-rule reference (O up, e pre-wake down, drops foreseen 3.5 s ahead)": sp(("O",) * 3, ("e",) * 3, "prewake"),
            "rule / outage-fallback baseline, implementable (O up, e down, GPU sleeps, wake starts at an unforeseen drop)":
                sp(("O",) * 3, ("e",) * 3, "sleep_impl")}
    out = {}
    for rn, c in costs.items():
        for n, p in pols.items():
            if p["gpu"] == "prewake" and not c["gating"]:
                continue
            SPEC["on"] = n == "e-e-e speculative"
            try:
                v = N.evaluate(p, P0, c, tt, mt)
            finally:
                SPEC["on"] = False
            out[f"{rn}|{n}"] = {"items": float(v["items"][0]), "abandoned": float(v["abandoned"][0]),
                                "over_1s_share": float(v["over_1s_share"][0])}
    return out


def rule_sleeping(C, objs, scenes, costs, tt, mt, rule_out):
    """The rule with its local branch sleeping the GPU (O up, e with pre-wake down) against the best fixed policy that
    the pre-registered comparison chose on the selection half; evaluation half, 8 h, 5 s outages, objects resampled,
    B = 2,000, the same seed as the pre-registered intervals (20261224 + 13)."""
    ps = np.array([p for _, p in scenes])
    ev = ps % 2 == 1
    out = {}
    for rn, c in costs.items():
        if not c["gating"]:
            continue
        cands = N.fixed_candidates(True)
        tl = N.seq_policy(("O",) * 3, ("e",) * 3, "prewake")
        reg = N.seq_policy(("O",) * 3, ("e",) * 3, "awake")
        fixed = {A: (rule_out[rn]["outage 5 s, 8 h"][A]["best_fixed"]) for A in ("0.5", "0.75", "0.95")}

        def fn(P, c=c, fixed=fixed):
            o = {}
            for A, bn in fixed.items():
                if bn is None:
                    continue
                r_ = N.evaluate(tl, P, c, tt, mt, float(A), 5.0)
                b_ = N.evaluate(cands[bn], P, c, tt, mt, float(A), 5.0)
                g_ = N.evaluate(reg, P, c, tt, mt, float(A), 5.0)
                o[f"{A}:rule_sleeping_vs_best_fixed"] = r_["items"] / b_["items"] - 1
                o[f"{A}:rule_sleeping_vs_rule_as_registered"] = r_["items"] / g_["items"] - 1
                o[f"{A}:rule_sleeping_over_1s"] = r_["over_1s_share"]
                o[f"{A}:best_fixed_over_1s"] = b_["over_1s_share"]
            return o
        est, dr = N.boot(C[ev], objs[ev], fn, N.B_SEC, N.BOOT_SEED + 13, True)
        out[rn] = {"best_fixed": fixed, **{k: {"estimate": v, "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}}
    return out


def impl_candidates(gating):
    """Frozen best-fixed candidates plus implementable outage-fallback baselines: every 'offload O | down <seq with e>'
    candidate also with the GPU sleeping while offloading and woken at an unforeseen drop (post hoc)."""
    cands = dict(N.fixed_candidates(gating))
    if gating:
        from itertools import product
        for n in (1, 2, 3):
            for sq in product(("e", "L"), repeat=n):
                if "e" in sq:
                    cands[f"offload O x{n} | down {'-'.join(sq)} [sleep_impl]"] = N.seq_policy(("O",) * n, sq, "sleep_impl")
    return cands


def rule_impl(C, objs, scenes, costs, tt, mt, rule_out):
    """POST HOC, owner 2026-12-26: the implementable rule (theta undefined, so its time-limited table: O when the link
    is up, e when down, GPU sleeping, woken at an unforeseen drop) against the best fixed policy re-chosen on the
    selection half from the frozen candidates plus implementable outage-fallback baselines, under the pre-registered
    cap (e-e-e awake + 1 point) and latency limit (at most 5% of attempts over 1 s); evaluation half, 8 h, 5 s outages,
    objects resampled, B = 2,000, seed 20261224 + 13. The rule as registered and the ideal-rule reference are
    evaluated against the same best fixed policy for comparison."""
    ps = np.array([p for _, p in scenes])
    sel, ev = ps % 2 == 0, ps % 2 == 1

    def pooled_P(mask):
        Nn = C[mask].sum(0)
        return {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    Ps, Pe = pooled_P(sel), pooled_P(ev)
    sp = N.seq_policy
    out = {}
    for rn, c in costs.items():
        theta = rule_out[rn]["theta"]
        if theta is not None:
            out[rn] = {"note": f"theta = {theta} is defined; the implementable rule would switch tables; not evaluated"}
            continue
        cands = impl_candidates(c["gating"])
        versions = {"implementable": sp(("O",) * 3, ("e",) * 3, "sleep_impl"),
                    "as registered": sp(("O",) * 3, ("e",) * 3, "awake")}
        if c["gating"]:
            versions["ideal-rule reference"] = sp(("O",) * 3, ("e",) * 3, "prewake")
        best = {}
        for A in ("0.5", "0.75", "0.95"):
            Af = float(A)
            cap = N.evaluate(sp(("e",) * 3, ("e",) * 3, "awake"), Ps, c, tt, mt, Af, 5.0)["abandoned"][0] + N.GUARD
            bi, bn, info = None, None, None
            for n, p in cands.items():
                v = N.evaluate(p, Ps, c, tt, mt, Af, 5.0)
                if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (bi is None or v["items"][0] > bi):
                    bi, bn = float(v["items"][0]), n
            best[A] = bn
        pt = {}
        for A, bn in best.items():
            Af = float(A)
            b_ = N.evaluate(cands[bn], Pe, c, tt, mt, Af, 5.0)
            pt[A] = {"best_fixed": bn, "best_fixed_over_1s": float(b_["over_1s_share"][0])}
            for vn, vp in versions.items():
                r_ = N.evaluate(vp, Pe, c, tt, mt, Af, 5.0)
                pt[A][f"{vn}: over_1s"] = float(r_["over_1s_share"][0])
                pt[A][f"{vn}: abandoned"] = float(r_["abandoned"][0])

        def fn(P, c=c, best=best, cands=cands, versions=versions):
            o = {}
            for A, bn in best.items():
                Af = float(A)
                b_ = N.evaluate(cands[bn], P, c, tt, mt, Af, 5.0)["items"]
                for vn, vp in versions.items():
                    o[f"{A}:{vn}_vs_best_fixed"] = N.evaluate(vp, P, c, tt, mt, Af, 5.0)["items"] / b_ - 1
            return o
        est, dr = N.boot(C[ev], objs[ev], fn, N.B_SEC, N.BOOT_SEED + 13, True)
        out[rn] = {"theta": theta, "point": pt,
                   **{k: {"estimate": v, "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}}
    return out


def run_model(name, tt, mt, data):
    scenes, objs, C, args, costs = data
    t0 = time.time()
    c = costs["light"]
    ps = np.array([p for _, p in scenes])
    ev = ps % 2 == 1
    pooled = C.sum(0)
    P0 = {arm: (pooled[ai] / np.maximum(pooled[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    r = {"t_type": list(map(float, tt)), "mv_type": list(map(float, mt))}
    r["main"] = N.run_tests(C, objs, costs, tt, mt, N.B_MAIN)
    print(f"{name}: main {time.time() - t0:.0f} s", flush=True)
    r["sensitivity"] = N.sensitivities(C, objs, args, tt, mt, N.B_SEC)
    r["rule"] = N.rule_comparison(C, objs, scenes, costs, tt, mt, N.B_SEC)
    chk = {}
    for rn, cc in costs.items():
        for n, pol in N.main_policies().items():
            if n == "eee_prewake" and not cc["gating"]:
                continue
            for A, Dd in ((N.A_MAIN, N.D_MAIN), (0.5, 120.0)):
                chk[f"{rn}:{n}:A{A}:D{Dd}"] = N.mc_check(P0, cc, tt, mt, pol, A, Dd, items=20_000)
    r["mc_check"] = chk
    r["mc_check_all_within_0.5pct"] = all(v["within_0.5pct"] for v in chk.values())
    print(f"{name}: sens, rule, mc {time.time() - t0:.0f} s", flush=True)
    r["posthoc"] = {"P1_all_scenes": D.table_p1(C, objs, c, tt, mt, 10_000, D.SEED),
                    "P1_evaluation_half": D.table_p1(C[ev], objs[ev], c, tt, mt, 10_000, D.SEED + 1),
                    "P2_prewake_vs_awake": D.table_p2(C, objs, args, tt, mt)}
    r["theta"] = D.theta_explanation(scenes, C, c, tt, mt)
    r["t1_split"] = D.t1_split(C, objs, args, tt, mt)
    r["spec_prewake"] = spec_table(C, objs, costs, tt, mt)
    r["policies"] = policy_table(C, costs, tt, mt)
    r["rule_sleeping"] = rule_sleeping(C, objs, scenes, costs, tt, mt, jnorm(r["rule"]))   # = ideal-rule reference
    r["rule_impl"] = rule_impl(C, objs, scenes, costs, tt, mt, jnorm(r["rule"]))
    r["seconds"] = time.time() - t0
    print(f"{name}: done {r['seconds']:.0f} s", flush=True)
    return jnorm(r)


def compare(a, b, path="", out=None, tol=1e-9):
    out = [] if out is None else out
    if isinstance(b, dict):
        for k, v in b.items():
            if k in ("note", "seconds", "B", "family", "reading", "comparison", "inference") or k not in a:
                if k not in a and k not in ("note", "seconds"):
                    out.append(f"missing {path}/{k}")
                continue
            compare(a[k], v, f"{path}/{k}", out, tol)
    elif isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            out.append(f"len {path}")
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                compare(x, y, f"{path}[{i}]", out, tol)
    elif isinstance(b, (int, float)) and not isinstance(b, bool):
        if not isinstance(a, (int, float)) or abs(a - b) > tol * max(1.0, abs(b)):
            out.append(f"value {path}: {a} vs {b}")
    elif a != b:
        out.append(f"other {path}: {a} vs {b}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/q11-time-check")
    ap.add_argument("--models", default="B0.64,B1,B1.5,B2,B2.571", help="A and/or B<k>, comma-separated")
    ap.add_argument("--prewake-fix", action="store_true",
                    help="post hoc modelling fix: sleep-only-if-worthwhile GPU controller (scripts/q11e_prewake_fix.py)")
    ap.add_argument("--compare-dir", default=None, help="compare each output with the same model file in this folder")
    ap.add_argument("--extra-only", action="store_true",
                    help="add only the policy table and the sleeping-rule comparison to existing model files")
    a = ap.parse_args()
    if a.prewake_fix:
        import scripts.q11e_prewake_fix as PF
        PF.install()
    os.makedirs(a.out, exist_ok=True)
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    t, mv, scale = N.durations(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    args = (timing, checks, fb)
    costs = {rn: N.robot_costs(rn, *args) for rn in ("light", "industrial")}
    data = (scenes, objs, C, args, costs)
    out_models = [m for m in a.models.split(",") if m]
    if a.extra_only:
        for name in out_models:
            fpath = os.path.join(a.out, f"model_{name}.json")
            res = json.load(open(fpath))
            tt, mt = np.array(res["t_type"]), np.array(res["mv_type"])
            res["policies"] = policy_table(C, costs, tt, mt)
            res["rule_sleeping"] = jnorm(rule_sleeping(C, objs, scenes, costs, tt, mt, res["rule"]))
            res["rule_impl"] = jnorm(rule_impl(C, objs, scenes, costs, tt, mt, res["rule"]))
            res["extra_blocks_timing"] = ("sleep-only-if-worthwhile controller" if a.prewake_fix else "frozen pre-wake timing")
            json.dump(res, open(fpath, "w"), indent=1)
            print(f"{name}: extra blocks added", flush=True)
        return
    for name in out_models:
        if name == "A":
            tt, mt = t, mv
        else:
            k = float(name[1:])
            tt, mt, parts = durations_k(rows, k)
        res = run_model(name, tt, mt, data)
        if name != "A":
            res["duration_parts_sim_s"] = parts
            res["definition"] = "redefined B(k): (duration - moving) + k x moving; success + 8 s drive"
        res["k"] = None if name == "A" else float(name[1:])
        if name == "A":
            fa = json.load(open(os.path.join(N.OUT, "analysis.json")))
            ph = json.load(open("results/q10-posthoc/posthoc_tables.json"))
            mism = {"main": compare(res["main"], fa["main"]), "sensitivity": compare(res["sensitivity"], fa["sensitivity"]),
                    "rule": compare(res["rule"], fa["rule"]),
                    "posthoc_tables": compare(res["posthoc"], {k_: ph[k_] for k_ in ("P1_all_scenes", "P1_evaluation_half", "P2_prewake_vs_awake")}),
                    "theta": compare(res["theta"], json.load(open("results/q10-posthoc/posthoc_theta.json"))),
                    "t1_split": compare(res["t1_split"], json.load(open("results/q10-posthoc/posthoc_t1_split.json")))}
            mc_ref = {k_: v["within_0.5pct"] for k_, v in fa["mc_check"].items()}
            mism["mc_check_flags"] = [k_ for k_, v in mc_ref.items() if res["mc_check"].get(k_, {}).get("within_0.5pct") != v]
            res["reproduces_frozen"] = {k_: {"mismatches": len(v), "first": v[:5]} for k_, v in mism.items()}
            res["reproduces_frozen_all"] = all(len(v) == 0 for v in mism.values())
            print(json.dumps(res["reproduces_frozen"], indent=1), res["reproduces_frozen_all"], flush=True)
        res["scale"] = scale
        res["prewake_timing"] = ("sleep-only-if-worthwhile controller (post hoc modelling fix, scripts/q11e_prewake_fix.py)" if a.prewake_fix
                                 else "frozen (shortest motion of any kind)")
        if a.compare_dir and os.path.exists(os.path.join(a.compare_dir, f"model_{name}.json")):
            old = json.load(open(os.path.join(a.compare_dir, f"model_{name}.json")))
            skip = {"seconds", "prewake_timing", "definition", "duration_parts_sim_s", "k", "scale", "policies", "rule_sleeping", "rule_impl"}
            mm = compare(res, {k_: v for k_, v in old.items() if k_ not in skip})
            res["same_as_previous_run"] = {"folder": a.compare_dir, "mismatches": len(mm), "first": mm[:5]}
            print(f"{name}: compared with {a.compare_dir}: {len(mm)} mismatches", flush=True)
        json.dump(res, open(os.path.join(a.out, f"model_{name}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
