"""P2-2b / H2c: does the fluid mix bound predict the battery bit's value?

Protocol fixed before running: docs/p22_bound_validation.md.

Part 1: bound for each of the 140 P2-1 variants, against P2-1's observed
        battery value (results/p2-1-e5c2dd8/sensitivity.csv).
Part 2: a sweep of the battery through the balanced zone (rho 0.3-1.2),
        2 robots x 2 object sets, select on seeds 0-29, evaluate on 30-59.
Part 3: bound map over rho and a compute-power factor (descriptive).

Outputs (in --out): part1_variants.csv, part2_sweep.csv, part3_map.csv,
h2c.json, fig_part1, fig_part2, fig_part3, manifest.json.

Usage:
    python -m scripts.p22_bound_validation --out results/p2-2b-<hash> [--workers 10]
"""

from __future__ import annotations

import argparse
import datetime
import json
import multiprocessing as mp
import os
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy import stats

from sim import plotting
from sim.experiment import (EVAL_SEEDS, TUNING_SEEDS, feasible, fluid_regime, long_run_rates, paired,
                            pacing_policies, per_seed, table_policies)
from sim.metrics import git_state, write_manifest
from sim.params import with_values
from sim.policies import Policy, all_codes, canonical
from sim.shift import make_scenario, make_world, simulate

P21 = "results/p2-1-e5c2dd8/sensitivity.csv"
RHOS = tuple(round(0.3 + 0.1 * k, 1) for k in range(10))
SWEEP_CELLS = [(p, o) for p in ("light", "industrial") for o in ("measured", "adversarial")]
MAP_FACTORS = (0.25, 0.5, 1.0, 2.0, 4.0)
MAP_RHOS = tuple(round(0.2 + 0.02 * k, 2) for k in range(66))
PRACTICAL_PT = 1.0


def blind_policies() -> list[Policy]:
    """Battery-blind fixed-path tables at each rate threshold, as in P0-2 gap_rows."""
    return canonical([Policy(code=c, battery="none", rate_thr_mbps=r)
                      for c in all_codes() if c[:2] == c[2:] for r in (0.42, 2.0, 10.0)])


def rates(scn) -> pd.DataFrame:
    df, _ = long_run_rates(scn, blind_policies(), TUNING_SEEDS)
    return df[df.feasible]


def bound_from(r: pd.DataFrame, T: float, E0: float):
    return fluid_regime(r, T, E0)


def p_fast(r: pd.DataFrame) -> float:
    k = r.per_s.idxmax()
    return float(r.per_s[k] / r.per_j[k])          # average power of the fastest policy (W)


def h2c_check(bound, gain, lo=None, hi=None) -> dict:
    """H2c (i) and (ii). With an interval (lo, hi) the protocol's interval
    rules apply; without it, point estimates."""
    bound, gain = np.asarray(bound, float), np.asarray(gain, float)
    if lo is None:
        fail_i = gain > bound + PRACTICAL_PT
        fail_ii = (gain >= 1.0) & (bound < 1.0)
    else:
        lo = np.asarray(lo, float)
        fail_i = lo > bound + PRACTICAL_PT
        fail_ii = (lo > 0) & (gain >= 1.0) & (bound < 1.0)
    return {"n": int(len(bound)), "fail_i": int(fail_i.sum()), "fail_ii": int(fail_ii.sum()),
            "h2c_holds": bool(not fail_i.any() and not fail_ii.any()),
            "fail_i_rows": np.flatnonzero(fail_i).tolist(), "fail_ii_rows": np.flatnonzero(fail_ii).tolist()}


# ------------------------------------------------------------------ jobs

def _part1(row: dict) -> dict:
    from scripts.p21_sensitivity import build
    g = None if row["group"] == "base" else row["group"]
    scn = build(row["base"], g, None if g is None else row["parameter"], None if g is None else row["value"])
    reg = bound_from(rates(scn), scn.shift_s, scn.energy_budget_j)
    return {**{k: row[k] for k in ("base", "group", "parameter", "level", "value")},
            "observed_pct": row["battery_value_pct"], "bound_pct": reg.mix_gain_pct, "regime": reg.regime}


def zone_rhos(prof: str, obj: str, k: int = 8) -> list[float]:
    """Protocol amendment: k values inside the predicted balanced zone (rho_lean, 1)."""
    r = rates(make_scenario(prof, "end-ap", obj, 4.5, 1.0))
    kl = r.per_j.idxmax()
    lo = float((r.per_s[kl] / r.per_j[kl]) / p_fast(r))
    if 1 - lo < 0.01:          # empty zone: fastest policy is also the leanest, bound 0 everywhere
        return []
    return [lo + (1 - lo) * i / (k + 1) for i in range(1, k + 1)]


def _zone_job(cell):
    return cell, zone_rhos(*cell)


def _part2(job) -> dict:
    prof, obj, rho = job[:3]
    grid = job[3] if len(job) > 3 else "fixed"
    base = make_scenario(prof, "end-ap", obj, 4.5, 1.0)
    r = rates(base)
    cap = rho * base.shift_s * p_fast(r)
    scn = replace(base, profile=with_values(base.profile, capacity_j=cap))
    reg = bound_from(r, scn.shift_s, scn.energy_budget_j)
    pols = table_policies() + pacing_policies()
    res = simulate(scn, pols, TUNING_SEEDS, make_world(scn, TUNING_SEEDS))
    m, f = per_seed(res).mean(axis=1), feasible(res)
    blind = np.array([p.battery_blind for p in pols])
    ia = int(np.argmax(np.where(~blind & f, m, -np.inf)))
    ib = int(np.argmax(np.where(blind & f, m, -np.inf)))
    ev = simulate(scn, [pols[ia], pols[ib]], EVAL_SEEDS, make_world(scn, EVAL_SEEDS))
    d = per_seed(ev)
    pr = paired(d[0], d[1])
    base_items = d[1].mean()
    out = {"profile": prof, "objects": obj, "rho": rho, "grid": grid, "capacity_j": cap, "p_fast_w": p_fast(r),
           "bound_pct": reg.mix_gain_pct, "regime": reg.regime, "fast": reg.fast, "lean": reg.lean,
           "aware_policy": pols[ia].policy_id, "blind_policy": pols[ib].policy_id,
           "blind_items": base_items, "gain_pct": 100 * pr["diff"] / base_items,
           "gain_lo_pct": 100 * pr["ci_low"] / base_items, "gain_hi_pct": 100 * pr["ci_high"] / base_items,
           "eval_over_cap": [float(x) for x in ev.pooled_exceed_share()]}
    print(f"part2 {prof}/{obj} rho={rho}: bound {out['bound_pct']:.2f}% gain {out['gain_pct']:+.2f}%", flush=True)
    return out


def _part3(job) -> list[dict]:
    prof, fac = job
    base = make_scenario(prof, "end-ap", "measured", 8.0, 1.0)
    pr = base.profile
    ch = {"p_heavy_inc_w": pr.p_heavy_inc_w.value * fac}
    if pr.gpu_gating.value:
        ch["p_gpu_idle_w"] = pr.p_gpu_idle_w.value * fac
    scn = replace(base, profile=with_values(pr, **ch))
    r = rates(scn)
    pf = p_fast(r)
    rows = []
    for T_h in (4.5, 8.0):
        T = T_h * 3600.0
        for rho in MAP_RHOS:
            reg = bound_from(r, T, rho * T * pf)
            rows.append({"profile": prof, "factor": fac, "shift_h": T_h, "rho": rho, "bound_pct": reg.mix_gain_pct,
                         "regime": reg.regime})
        rows.append({"profile": prof, "factor": fac, "shift_h": T_h, "rho": pr.capacity_j.value / (T * pf),
                     "bound_pct": bound_from(r, T, pr.capacity_j.value).mix_gain_pct, "regime": None, "real": True})
    return rows


# --------------------------------------------------------------- figures

def fig1(df: pd.DataFrame, stem: str):
    import matplotlib.pyplot as plt
    plotting.style()
    fig, ax = plt.subplots(figsize=(4.4, 3.6))
    for k, (b, g) in enumerate(df.groupby("base", sort=False)):
        ax.scatter(g.bound_pct, g.observed_pct, s=14, color=plotting.SERIES[k], label=b, alpha=0.85)
    lim = max(df.bound_pct.max(), df.observed_pct.max()) + 0.5
    xs = np.array([0, lim])
    ax.plot(xs, xs, color=plotting.TEXT, linewidth=0.8, label="observed = bound")
    ax.plot(xs, xs + PRACTICAL_PT, color=plotting.TEXT2, linewidth=0.8, linestyle="--", label="bound + 1 point")
    ax.set_xlabel("fluid bound (%)")
    ax.set_ylabel("observed battery value (%)")
    ax.set_title(f"P2-1 variants ({len(df)})", fontsize=9)
    ax.legend(fontsize=6.5, loc="upper left")
    fig.tight_layout()
    return plotting.save(fig, stem)


def fig2(df: pd.DataFrame, stem: str):
    import matplotlib.pyplot as plt
    plotting.style()
    fig, axes = plt.subplots(2, 2, figsize=(7.6, 5.2))
    for ax, ((prof, obj), g) in zip(axes.ravel(), df.groupby(["profile", "objects"], sort=False)):
        if prof == "light":            # the balanced zone is rho 0.88-1.0; points outside it are all 0
            g = g[(g.rho >= 0.85) & (g.rho <= 1.02)]
        g = g.sort_values("rho")
        ax.plot(g.rho, g.bound_pct, color=plotting.SERIES[0], marker="o", ms=3, label="fluid bound")
        ax.errorbar(g.rho, g.gain_pct, yerr=[g.gain_pct - g.gain_lo_pct, g.gain_hi_pct - g.gain_pct],
                    color=plotting.SERIES[1], marker="s", ms=3, linewidth=1, capsize=2, label="observed gain (seeds 30-59)")
        ax.axhline(0, color=plotting.GRID, linewidth=0.8)
        ax.set_title(f"{prof} / {obj}" + (" (zoom: rho 0.85-1.02)" if prof == "light" else ""), fontsize=9)
        ax.set_ylabel("% items per shift")
    fig.supxlabel("rho = battery energy / energy the fastest path needs for the shift", fontsize=8)
    axes[0, 0].legend(fontsize=6.5)
    fig.tight_layout()
    return plotting.save(fig, stem)


def fig3(df: pd.DataFrame, stem: str):
    import matplotlib.pyplot as plt
    plotting.style()
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.2), sharey=True)
    grid = df[df.real != True]  # noqa: E712
    real = df[df.real == True]  # noqa: E712
    # Against rho the bound does not depend on the shift length (both budgets scale with T),
    # so one set of curves serves both shifts.
    for ax, (prof, g) in zip(axes, grid[grid.shift_h == 8.0].groupby("profile", sort=False)):
        for k, (fac, h) in enumerate(g.groupby("factor")):
            ax.plot(h.rho, h.bound_pct, color=plotting.SERIES[k], linewidth=1, label=f"compute x{fac:g}")
        for T_h, mk in ((8.0, "v"), (4.5, "^")):
            rr = real[(real.profile == prof) & (real.factor == 1.0) & (real.shift_h == T_h)]
            ax.scatter(rr.rho, rr.bound_pct, color=plotting.TEXT, marker=mk, s=30, zorder=5,
                       label=f"sourced robot, {T_h:g} h shift")
        ax.set_title(f"{prof} robot (measured success; any shift length)", fontsize=9)
        ax.set_xlabel("rho")
    axes[0].set_ylabel("fluid bound on battery value (%)")
    axes[0].legend(fontsize=6)
    fig.tight_layout()
    return plotting.save(fig, stem)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    git0 = git_state()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    p21 = pd.read_csv(P21)
    with mp.get_context("fork").Pool(args.workers) as pool:
        r1 = pool.map(_part1, p21.to_dict("records"), chunksize=1)
        zones = dict(pool.map(_zone_job, SWEEP_CELLS))
        jobs2 = [(p, o, rho, "fixed") for p, o in SWEEP_CELLS for rho in RHOS] + \
                [(p, o, rho, "zone") for (p, o), rs in zones.items() for rho in rs]
        r2 = pool.map(_part2, jobs2, chunksize=1)
        r3 = [x for rows in pool.map(_part3, [(p, f) for p in ("light", "industrial") for f in MAP_FACTORS]) for x in rows]
    d1, d2, d3 = pd.DataFrame(r1), pd.DataFrame(r2), pd.DataFrame(r3)
    out = {n: f"{args.out}/{n}.csv" for n in ("part1_variants", "part2_sweep", "part3_map")}
    d1.to_csv(out["part1_variants"], index=False)
    d2.to_csv(out["part2_sweep"], index=False)
    d3.to_csv(out["part3_map"], index=False)
    res = {"part1": h2c_check(d1.bound_pct, d1.observed_pct),
           "part2": h2c_check(d2.bound_pct, d2.gain_pct, d2.gain_lo_pct, d2.gain_hi_pct),
           "part1_spearman": float(stats.spearmanr(d1.bound_pct, d1.observed_pct)[0]),
           "part2_spearman": float(stats.spearmanr(d2.bound_pct, d2.gain_pct)[0]),
           "part2_max_gain_pct": float(d2.gain_pct.max()), "part2_max_bound_pct": float(d2.bound_pct.max())}
    res["h2c_holds"] = res["part1"]["h2c_holds"] and res["part2"]["h2c_holds"]
    out["h2c"] = f"{args.out}/h2c.json"
    with open(out["h2c"], "w") as fh:
        json.dump(res, fh, indent=2)
    figs = fig1(d1, f"{args.out}/fig_part1") + fig2(d2, f"{args.out}/fig_part2") + fig3(d3, f"{args.out}/fig_part3")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started,
                   outputs=list(out.values()) + figs, git_at_start=git0,
                   extra={"protocol": "docs/p22_bound_validation.md", "rhos": RHOS, "sweep_cells": SWEEP_CELLS,
                          "map_factors": MAP_FACTORS, "p21_source": P21})
    print(json.dumps({k: v for k, v in res.items() if not isinstance(v, dict)}, indent=2))
    print("part1:", {k: v for k, v in res["part1"].items() if "rows" not in k})
    print("part2:", {k: v for k, v in res["part2"].items() if "rows" not in k})


if __name__ == "__main__":
    main()
