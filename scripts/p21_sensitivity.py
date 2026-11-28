"""P2-1: one-at-a-time sensitivity of the main findings (W14).

Base scenarios: industrial/mid-ap/adversarial/8 h and light/end-ap/adversarial/4.5 h
(the light scenario where P0-2 found the largest mix gain). For each parameter at a
low and a high value, all tables (default and threshold grid) and pacing tables run
on 20 seeds and three quantities are recorded:

    battery_value_pct  best battery-conditioned table - best battery-blind table
    rule_gap_pct       thesis rule HHLO (default thresholds) - best table
    network_value_pct  best network-aware table - best network-blind table

Policies are picked and scored on the same seeds here, which biases the "best"
values upward; the sensitivity question is which parameters move them, not their level.

Usage:
    python -m scripts.p21_sensitivity --out results/p2-1-<h> [--workers 2]
"""

from __future__ import annotations

import argparse
import datetime
import multiprocessing as mp
import os
from dataclasses import replace

import numpy as np
import pandas as pd

from sim import plotting
from sim.experiment import feasible, pacing_policies, per_seed, table_policies
from sim.metrics import git_state, write_manifest
from sim.params import RadioParams, TaskParams, with_values
from sim.policies import RULE_CODE
from sim.shift import make_scenario, make_world, simulate

SEEDS = list(range(20))
BASES = {"industrial": ("industrial", "mid-ap", "adversarial", 8.0), "light": ("light", "end-ap", "adversarial", 4.5),
         # P1-2 measured grasp success (sim/params.py MEASURED), same robots and environments
         "industrial-measured": ("industrial", "mid-ap", "measured", 8.0),
         "light-measured": ("light", "end-ap", "measured", 4.5)}

# (group, field, low, high); profile factors are multipliers of the base value.
SWEEP = [
    ("profile", "p_base_w", 0.8, 1.2),
    ("profile", "p_heavy_inc_w", 0.5, 2.0),
    ("profile", "lat_heavy_s", 0.3, 4.0),
    ("profile", "capacity_j", 0.8, 1.2),
    ("profile", "p_gpu_idle_w", 0.5, 2.0),
    ("profile", "p_arm_move_w", 0.5, 1.5),
    ("objects", "p_light", -0.04, 0.08),
    ("objects", "offload_penalty", 0.0, 0.05),
    ("task", "frame_bits", 0.5, 3.75),
    ("task", "motion_s", 10.0 / 12, 14.0 / 12),
    ("task", "max_attempts", 1, 5),
    ("radio", "mac_efficiency", 0.5, 0.8),
    ("radio", "tx_dbm", 14.0, 20.0),
    ("radio", "temporal_share", 0.0, 0.7),
    ("radio", "meas_noise_db", 0.0, 6.0),
    ("radio", "staleness_s", 0.1, 5.0),
    ("radio", "sigma_db", 5.7, 9.0),
]


def build(base_key, group=None, field=None, value=None):
    prof, env, obj, T = BASES[base_key]
    scn = make_scenario(prof, env, obj, T, 1.0)
    if group is None:
        return scn
    if group == "profile":
        return replace(scn, profile=with_values(scn.profile, **{field: getattr(scn.profile, field).value * value}))
    if group == "objects":
        if field == "p_light":
            return replace(scn, objects=with_values(scn.objects, p_light=scn.objects.p_light.value + value))
        return replace(scn, objects=with_values(scn.objects, **{field: value}))
    if group == "task":
        v = int(value) if field == "max_attempts" else getattr(scn.task, field).value * value
        return replace(scn, task=with_values(scn.task, **{field: v}))
    return replace(scn, radio=with_values(scn.radio, **{field: value}))


def measure(scn) -> dict:
    pols = table_policies() + pacing_policies()
    res = simulate(scn, pols, SEEDS, make_world(scn, SEEDS))
    m = per_seed(res).mean(axis=1)
    f = feasible(res)

    def best(mask):
        v = np.where(mask & f, m, -np.inf)
        return v.max() if np.isfinite(v.max()) else np.nan

    blind = np.array([p.battery_blind for p in pols])
    netblind = np.array([p.network_blind for p in pols])
    allm = np.ones(len(pols), dtype=bool)
    rule = [i for i, p in enumerate(pols) if p.code == RULE_CODE and p.theta == 0.3
            and p.rate_thr_mbps == 2.0 and p.battery == "soc"][0]
    b_all, b_blind = best(allm), best(blind)
    return {"battery_value_pct": 100 * (best(~blind) - b_blind) / b_blind,
            "rule_gap_pct": 100 * (m[rule] - b_all) / b_all,
            "network_value_pct": 100 * (best(~netblind) - best(netblind)) / best(netblind),
            "best_items": b_all, "rule_feasible": bool(f[rule])}


def _job(a):
    base_key, group, field, level, value = a
    out = measure(build(base_key, group, field, value))
    out.update({"base": base_key, "group": group or "base", "parameter": field or "base", "level": level, "value": value})
    print(out, flush=True)
    return out


def tornado(df: pd.DataFrame, metric: str, stem: str, title: str):
    import matplotlib.pyplot as plt
    plotting.style()
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.4))
    for ax, (base, g) in zip(axes, df.groupby("base", sort=False)):
        b = g[g.parameter == "base"][metric].iloc[0]
        s = g[g.parameter != "base"].pivot(index="parameter", columns="level", values=metric)
        s["span"] = (s[["low", "high"]] - b).abs().max(axis=1)
        s = s.sort_values("span")
        y = np.arange(len(s))
        ax.barh(y, s["low"] - b, left=b, color=plotting.SERIES[0], height=0.35, label="low value")
        ax.barh(y + 0.38, s["high"] - b, left=b, color=plotting.SERIES[1], height=0.35, label="high value")
        ax.axvline(b, color=plotting.TEXT, linewidth=0.8)
        ax.set_yticks(y + 0.19, s.index, fontsize=7)
        ax.set_title(f"{base} base (base = {b:+.2f}%)", fontsize=9)
        ax.set_xlabel(f"{metric} (%)")
    axes[0].legend(fontsize=7, loc="lower right")
    fig.suptitle(title, fontsize=10)
    fig.tight_layout()
    return plotting.save(fig, stem)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()
    started, git0 = datetime.datetime.now(datetime.timezone.utc), git_state()
    os.makedirs(args.out, exist_ok=True)
    jobs = []
    for base in BASES:
        jobs.append((base, None, None, "base", None))
        for group, field, lo, hi in SWEEP:
            if field == "p_gpu_idle_w" and base == "industrial":
                continue                     # no add-on GPU on the industrial profile
            if field == "p_arm_move_w" and base == "light":
                continue                     # arm power is inside the light base average
            jobs += [(base, group, field, "low", lo), (base, group, field, "high", hi)]
    with mp.get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(_job, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    df.to_csv(f"{args.out}/sensitivity.csv", index=False)
    files = [f"{args.out}/sensitivity.csv"]
    files += tornado(df, "battery_value_pct", f"{args.out}/tornado_battery_value", "What a battery bit adds over the best battery-blind table")
    files += tornado(df, "rule_gap_pct", f"{args.out}/tornado_rule_gap", "Thesis rule HHLO vs best table")
    files += tornado(df, "network_value_pct", f"{args.out}/tornado_network_value", "What the network bit adds over the best network-blind table")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   git_at_start=git0, extra={"seeds": SEEDS, "bases": BASES, "sweep": SWEEP})


if __name__ == "__main__":
    main()
