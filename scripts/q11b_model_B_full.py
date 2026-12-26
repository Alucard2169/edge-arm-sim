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
    a = ap.parse_args()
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
        json.dump(res, open(os.path.join(a.out, f"model_{name}.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
