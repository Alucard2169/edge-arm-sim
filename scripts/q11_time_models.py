"""SUPERSEDED FOR MODELS B AND C (owner, 2026-12-26): see scripts/q11b_model_B_full.py for the redefined B(k).
POST HOC time-model check (owner, 2026-12-26; branch phase2-time-check from phase2-c1-pilot b386214).
No new trials. Frozen files are not changed: scripts/q10b_final_analysis.py is imported, and inside this process only
its module constant TRAVEL and two functions (attempt_cost, perception_terms) are swapped for the variants below.
Inputs: results/q10-final/trials.jsonl and timing.json (frozen).

Time models (owner's definitions):
  A  frozen: every attempt duration stretched x2.571 (medians by type, success = 12 s), 8 s station travel per item.
  B  arm time unstretched (the same medians / 2.571); a success also includes the s8 delivery drive, 8 s at base power
     only (time added, no arm-motion power); failures arm time only; the 8 s station travel kept.
  C  B without the 8 s station travel. Shown as a reference: item 1 (docs/phase2/time_check.md) could not settle
     whether the station travel duplicates the delivery drive, because the Phase 1 report (Table 3.3) is not on file.
Pre-wake: "with retry foresight" = frozen 'prewake' (every perception predicted 3.5 s ahead). "Without retry
  foresight" = the first attempt of an item pre-woken as frozen, every retry woken on demand (the frozen 'ondemand'
  terms: a 3.5 s wait at awake power). The motion before a first perception is min(8 s, shortest failure motion) as
  frozen; under C the 8 s is the delivery drive instead of the station travel (the same minimum in practice).
Intervals: objects resampled, the frozen bootstrap (seed 20261224 + 1, B = 50,000, chunks of 1,000), so A reproduces
  the frozen object-resampled intervals exactly. Pacing: q8 pace() (75/70 C, battery < 50%) between chunks.

Usage: python -m scripts.q11_time_models [--B 50000] [--out results/q11-time-check]
"""
from __future__ import annotations

import argparse
import json
import os
import time
from collections import defaultdict

import numpy as np

import scripts.q10b_final_analysis as N
from scripts.q8_crop_wall_trials import pace

DRIVE = 8.0          # s8 delivery drive per success: transit 3.07->7.07 s + return 8.37->12.37 s (baseline-a1581a4 log)
_AC, _PT, _TRAVEL = N.attempt_cost, N.perception_terms, N.TRAVEL
FLAGS = {"no_foresight": False, "motion_before_first": _TRAVEL}


def attempt_cost(m, gpu, c, t_type, mv_type, k, y):
    if FLAGS["no_foresight"] and gpu == "prewake" and k >= 1:
        gpu = "ondemand"            # same GPU base (asleep) and energy terms; latency +3.5 s wake
    return _AC(m, gpu, c, t_type, mv_type, k, y)


def perception_terms(m, gpu, c, t_type):
    """Frozen perception_terms with the motion before a first perception made explicit (TRAVEL in the frozen code)."""
    if m == "O" or m == "L" or not (c["gating"] and gpu == "prewake"):
        keep = N.TRAVEL
        N.TRAVEL = FLAGS["motion_before_first"]
        try:
            return _PT(m, gpu, c, t_type)
        finally:
            N.TRAVEL = keep
    lat = c["lat_h"] + c["cpu"][m]
    e_p = c["inc_h"] * c["lat_h"] + c["p_cpu"] * c["cpu"][m]
    e_p += (c["P_gi"] - c["P_gs"]) * (c["wake"] + c["lat_h"] + c["sleep_entry"])
    avail_min = min(FLAGS["motion_before_first"], float(min(t_type[1:])))
    lat += max(0.0, c["wake"] + c["sleep_entry"] - avail_min)
    return lat, e_p


N.attempt_cost = attempt_cost
N.perception_terms = perception_terms


def models(t, mv, scale):
    tb, mb = t / scale, mv / scale
    tb = tb.copy()
    tb[0] += DRIVE
    return {"A": {"t_type": t, "mv_type": mv, "travel": _TRAVEL, "motion_before_first": _TRAVEL},
            "B": {"t_type": tb, "mv_type": mb, "travel": _TRAVEL, "motion_before_first": _TRAVEL},
            "C": {"t_type": tb, "mv_type": mb, "travel": 0.0, "motion_before_first": DRIVE}}


def policies():
    sp = N.seq_policy
    p = N.main_policies()
    p["eee_prewake_nf"] = p["eee_prewake"]
    p["rule"] = sp(("O",) * 3, ("e",) * 3, "awake")      # the rule as run (theta undefined): O up, e down, GPU awake
    return p


PAIRS = [("e_vs_a", "eee", "aaa", False), ("O_vs_e", "O", "eee", False), ("O_vs_L", "O", "LLL", False),
         ("O_vs_e_prewake", "O", "eee_prewake", True), ("O_vs_e_prewake_nf", "O", "eee_prewake_nf", True),
         ("e_prewake_vs_e_awake", "eee_prewake", "eee", True), ("e_prewake_nf_vs_e_awake", "eee_prewake_nf", "eee", True),
         ("rule_vs_e_awake", "rule", "eee", True), ("rule_vs_e_prewake", "rule", "eee_prewake", True),
         ("rule_vs_e_prewake_nf", "rule", "eee_prewake_nf", True)]


def make_fn(costs, tt, mt):
    pols = policies()

    def fn(P):
        out = {}
        for rn, c in costs.items():
            ev = {}
            for n, pol in pols.items():
                if (n.startswith("eee_prewake") or n == "rule") and not c["gating"]:
                    continue
                FLAGS["no_foresight"] = n == "eee_prewake_nf"
                try:
                    ev[n] = N.evaluate(pol, P, c, tt, mt)
                finally:
                    FLAGS["no_foresight"] = False
            for n, v in ev.items():
                out[f"{rn}:{n}:items"] = v["items"]
                out[f"{rn}:{n}:abandoned"] = v["abandoned"]
                out[f"{rn}:{n}:over_1s"] = v["over_1s_share"]
                out[f"{rn}:{n}:ends_by_time"] = v["ends_by_time"].astype(float)
            for key, x, y, gating_only in PAIRS:
                if gating_only and not c["gating"]:
                    continue
                out[f"{rn}:{key}:gain"] = ev[x]["items"] / ev[y]["items"] - 1
                out[f"{rn}:{key}:aband_diff"] = ev[x]["abandoned"] - ev[y]["abandoned"]
        return out
    return fn


def boot_objects(C, objs, fn, Bn, seed):
    """As frozen N.boot(..., resample_objects=True), with pacing between chunks (same draws)."""
    pooled = C.sum(0)
    fb = pooled / np.maximum(pooled.sum(-1, keepdims=True), 1e-300)
    P0 = {arm: fb[ai][None] for ai, arm in enumerate(N.ARMS)}
    est = {k: float(v[0]) for k, v in fn(P0).items()}
    rng = np.random.default_rng(seed)
    draws = defaultdict(list)
    for s in range(0, Bn, N.CHUNK):
        pace()
        W = N.weights(objs, rng, min(N.CHUNK, Bn - s), True)
        Nn = np.einsum("bs,sakt->bakt", W, C)
        P = {arm: N.probs(Nn[:, ai], fb[ai]) for ai, arm in enumerate(N.ARMS)}
        for k, v in fn(P).items():
            draws[k].append(v)
    return est, {k: np.concatenate(v) for k, v in draws.items()}


def frozen_reference():
    a = json.load(open(os.path.join(N.OUT, "analysis.json")))["main"]
    ph = json.load(open("results/q10-posthoc/posthoc_tables.json"))
    ref = {f"{k}:items": v["items"] for k, v in a["levels"].items()}
    ref.update({f"{k}:items_ci95": v["items_ci95_objects"] for k, v in a["levels"].items()})
    t = a["tests"]
    for rn in ("light", "industrial"):
        ref[f"{rn}:e_vs_a:gain_ci95"] = t[f"T1-{rn}"]["ci95_objects_resampled"]
    ref["light:O_vs_e:gain_ci95"] = t["T2-light"]["parts"]["O vs e"]["ci95_objects_resampled"]
    ref["light:O_vs_L:gain_ci95"] = t["T2-light"]["parts"]["O vs L"]["ci95_objects_resampled"]
    ref["light:O_vs_e_prewake:gain_ci95"] = a["O_vs_e_prewake_light"]["ci95_objects_resampled"]
    ref["industrial:O_vs_e:gain_ci95"] = a["T2_industrial_descriptive"]["O vs e"]["ci95_objects_resampled"]
    ref["industrial:O_vs_L:gain_ci95"] = a["T2_industrial_descriptive"]["O vs L"]["ci95_objects_resampled"]
    p2 = ph["P2_prewake_vs_awake"]["main (7 W awake, 1.1 W asleep, 3.5 s wake, 0.5 s sleep entry)"]
    ref["light:e_prewake_vs_e_awake:gain_ci95"] = p2["ci95_objects_resampled"]
    return ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--B", type=int, default=N.B_MAIN)
    ap.add_argument("--out", default="results/q11-time-check")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    t, mv, scale = N.durations(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    out = {"note": "POST HOC time-model check; frozen files untouched; see the module docstring",
           "scale": scale, "B": a.B, "seed": N.BOOT_SEED + 1, "durations_by_type": list(N.TYPES), "models": {}}
    for name, md in models(t, mv, scale).items():
        N.TRAVEL = md["travel"]
        FLAGS["motion_before_first"] = md["motion_before_first"]
        try:
            est, dr = boot_objects(C, objs, make_fn(costs, md["t_type"], md["mv_type"]), a.B, N.BOOT_SEED + 1)
        finally:
            N.TRAVEL = _TRAVEL
            FLAGS["motion_before_first"] = _TRAVEL
        res = {"t_type": md["t_type"].tolist(), "mv_type": md["mv_type"].tolist(), "station_travel_s": md["travel"],
               "values": {k: {"estimate": v, "ci95_objects": N.ci(dr[k])} for k, v in est.items()}}
        out["models"][name] = res
        print(f"model {name} done, {time.time() - t0:.0f} s", flush=True)
    ref = frozen_reference()
    A = out["models"]["A"]["values"]
    chk = {}
    for k, v in ref.items():
        if k.endswith("_ci95"):
            key = k[:-5] if k.endswith(":items_ci95") else k.replace("_ci95", "")
            key = key if key in A else key + ":items"
            if key in A:
                chk[k] = bool(np.allclose(A[key]["ci95_objects"], v, atol=1e-9))
        elif k in A:
            chk[k] = bool(abs(A[k]["estimate"] - v) < 1e-9)
    out["model_A_reproduces_frozen"] = {"checked": len(chk), "all_equal": all(chk.values()), "detail": chk}
    out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(a.out, "time_models.json"), "w"), indent=1, default=float)
    print(json.dumps(out["model_A_reproduces_frozen"]["checked"]), out["model_A_reproduces_frozen"]["all_equal"])


if __name__ == "__main__":
    main()
