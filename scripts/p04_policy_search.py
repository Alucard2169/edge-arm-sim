"""P0-4: exhaustive policy search on tuning seeds (W2, W5, W10, W22).

For every scenario in the grid (sim/experiment.py), runs on tuning seeds 0-29:
    - all 81 tables x battery thresholds x rate thresholds (SoC battery bit, live reading)
    - pacing-bit tables, radio-map tables, the Lagrangian oracle grid

Writes policy_scores.csv.gz (one row per scenario x policy) and selections.json:
the policies chosen on tuning seeds that P0-5 evaluates on fresh seeds.

Usage:
    python -m scripts.p04_policy_search --out results/p0-4-<hash> [--workers 2]
"""

from __future__ import annotations

import argparse
import datetime
import json
import multiprocessing as mp
import os

import numpy as np
import pandas as pd

from sim.experiment import (
    CAP_SHARE, TUNING_SEEDS, map_policies, oracle_policies, pacing_policies, per_seed,
    scenario_grid, table_policies,
)
from sim.metrics import write_manifest
from sim.policies import RULE_CODE, Policy
from sim.shift import make_scenario, make_world, simulate


def all_policies() -> list[Policy]:
    extra = [Policy(hysteresis=3.0)]
    return table_policies() + pacing_policies() + map_policies() + oracle_policies() + extra


def _run_env(args):
    profile, env, objects, scenarios, seeds = args
    pols = all_policies()
    w = make_world(make_scenario(profile, env, objects, 8.0, 1.0), seeds)
    frames = []
    for scn in scenarios:
        res = simulate(scn, pols, seeds, w)
        d = per_seed(res)
        e = per_seed(res, "energy_total_j")
        frames.append(pd.DataFrame({
            "scenario_id": scn.scenario_id, "policy_id": [p.policy_id for p in pols],
            "code": [p.code for p in pols], "kind": [p.kind for p in pols],
            "battery": [p.battery for p in pols], "network": [p.network for p in pols],
            "theta": [p.theta for p in pols], "rate_thr_mbps": [p.rate_thr_mbps for p in pols],
            "hysteresis": [p.hysteresis for p in pols], "mu": [p.mu for p in pols], "nu": [p.nu for p in pols],
            "battery_blind": [p.battery_blind for p in pols], "network_blind": [p.network_blind for p in pols],
            "mean_delivered": d.mean(axis=1), "sd_delivered": d.std(axis=1, ddof=1),
            "energy_per_item_j": e.sum(axis=1) / np.maximum(d.sum(axis=1), 1),
            "over_cap_share": res.pooled_exceed_share(),
            "p95_latency_s": res.pooled_latency_quantile(0.95),
        }))
        print(f"done {scn.scenario_id}", flush=True)
    return pd.concat(frames, ignore_index=True)


# ----------------------------------------------------------------- selection

def _best(g: pd.DataFrame, mask) -> str | None:
    c = g[mask & g.feasible]
    if c.empty:
        c = g[mask]                       # no feasible member: report the least-bad, flagged later
    return None if c.empty else c.loc[c.mean_delivered.idxmax(), "policy_id"]


def select(scores: pd.DataFrame) -> dict:
    scores = scores.copy()
    scores["feasible"] = scores.over_cap_share <= CAP_SHARE
    is_table = scores.kind == "table"
    reading = scores.network == "reading"
    soc = scores.battery == "soc"
    default_thr = (scores.theta == 0.3) & (scores.rate_thr_mbps == 2.0) & (scores.hysteresis == 0)
    constant = scores.code.str.len().eq(4) & scores.code.apply(lambda c: len(set(c)) == 1)
    out = {"per_scenario": {}, "per_profile_single": {}}
    for sid, g in scores.groupby("scenario_id", sort=False):
        idx = g.index
        sel = {
            "rule_default": g.loc[is_table[idx] & (g.code == RULE_CODE) & default_thr[idx] & soc[idx]
                                  & reading[idx], "policy_id"].iloc[0],
            "rule_hysteresis": g.loc[(g.code == RULE_CODE) & (g.hysteresis == 3.0), "policy_id"].iloc[0],
            "rule_tuned": _best(g, is_table[idx] & (g.code == RULE_CODE) & soc[idx] & reading[idx]
                                & (g.hysteresis == 0)),
            "best_fixed": _best(g, is_table[idx] & constant[idx]),
            "best_table_default": _best(g, is_table[idx] & default_thr[idx] & ~(g.battery == "pacing")
                                        & reading[idx] & (g.hysteresis == 0)),
            "best_table": _best(g, is_table[idx] & ~(g.battery == "pacing") & reading[idx]),
            "best_battery_blind": _best(g, is_table[idx] & g.battery_blind & reading[idx]),
            "best_battery_soc": _best(g, is_table[idx] & ~g.battery_blind & soc[idx] & reading[idx]),
            "best_battery_pacing": _best(g, is_table[idx] & ~g.battery_blind & (g.battery == "pacing")),
            "best_network_reading": _best(g, is_table[idx] & ~g.network_blind & reading[idx]
                                          & ~(g.battery == "pacing")),
            "best_network_map": _best(g, is_table[idx] & ~g.network_blind & (g.network == "map")),
            "best_network_blind": _best(g, is_table[idx] & g.network_blind),
            "oracle": _best(g, g.kind == "oracle"),
        }
        out["per_scenario"][sid] = sel
    # Best single 2-bit table per robot profile (fixed table and thresholds for all its scenarios).
    t = scores[is_table & ~(scores.battery == "pacing") & reading]
    for prof in sorted({s.split("/")[0] for s in scores.scenario_id.unique()}):
        tp = t[t.scenario_id.str.startswith(prof + "/")].copy()
        best_in = tp.groupby("scenario_id").mean_delivered.transform("max")
        tp["rel"] = np.where(tp.feasible, tp.mean_delivered / best_in, 0.0)
        agg = tp.groupby("policy_id").rel.mean()
        out["per_profile_single"][prof] = {"policy_id": agg.idxmax(), "mean_relative_score": float(agg.max())}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seeds", type=int, default=30)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    seeds = TUNING_SEEDS[: args.seeds]
    grid = scenario_grid()
    jobs = {}
    for s in grid:
        jobs.setdefault((s.profile.name, s.env.name, s.objects.name), []).append(s)
    tasks = [(p, e, o, scns, seeds) for (p, e, o), scns in jobs.items()]
    with mp.get_context("fork").Pool(args.workers) as pool:
        frames = pool.map(_run_env, tasks, chunksize=1)
    scores = pd.concat(frames, ignore_index=True)
    scores.to_csv(f"{args.out}/policy_scores.csv.gz", index=False)
    sel = select(scores)
    with open(f"{args.out}/selections.json", "w") as f:
        json.dump(sel, f, indent=1)
    pols = {p.policy_id: p.__dict__ for p in all_policies()}
    with open(f"{args.out}/policies.json", "w") as f:
        json.dump(pols, f, indent=1)
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started,
                   outputs=[f"{args.out}/selections.json", f"{args.out}/policies.json"],
                   extra={"seeds": seeds, "n_policies": len(pols), "n_scenarios": len(grid)})
    print("wrote", args.out)


if __name__ == "__main__":
    main()
