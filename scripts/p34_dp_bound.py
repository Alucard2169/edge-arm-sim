"""Upper bound for any policy, against the best table found (P3-4, oracle O2).

`sim/dp_oracle.py` computes, by Lagrangian duality and an exact DP of the
relaxed problem, an upper bound on expected items per shift for every
policy of the shift simulator that does not foresee grasp outcomes and
meets the latency constraint (p95 <= cap), including learned (RL) policies
with the same or less information. The oracle is given more information
than any table: a perfect radio map, the realised rate of the current
attempt, its GPU state, and the item and attempt index.

Part 1 (validity): for fixed paths, the single-action bound against the
    simulated fixed policy on the same seeds. The bound is on the
    expectation; the simulated mean carries sampling noise from the
    Bernoulli grasp draws, so the check is bound >= sim - 2 SE.
Part 2 (headroom): for every scenario of the main grid with measured grasp
    success, the bound on EVAL_SEEDS against the best table and the best
    battery-blind table of results/p0-5-e5c2dd8 (same seeds, same worlds).

Usage:
    python -m scripts.p34_dp_bound --out results/p3-4-<hash> [--workers 8]
"""

from __future__ import annotations

import argparse
import datetime
import multiprocessing as mp
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from sim import dp_oracle as D
from sim.experiment import EVAL_SEEDS, per_seed, scenario_grid
from sim.metrics import git_state, write_manifest
from sim.policies import Policy
from sim.shift import make_scenario, make_world, simulate

P05 = "results/p0-5-e5c2dd8/scenario_summary.csv"
VALID_CELLS = [(p, e, T) for p in ("industrial", "light") for e in ("end-ap", "mid-ap") for T in (4.5, 8.0)]


def _valid(job):
    prof, env, T, a, code = job
    scn = make_scenario(prof, env, "measured", T, 1.0)
    w = make_world(scn, EVAL_SEEDS)
    b = D.dual_bound(scn, w, actions=(a,))
    d = per_seed(simulate(scn, [Policy(code=code)], EVAL_SEEDS, w))[0]
    se = d.std(ddof=1) / np.sqrt(len(d))
    print("valid", prof, env, T, code, flush=True)
    return {"profile": prof, "env": env, "shift_h": T, "path": code, "bound": b.mean, "sim": float(d.mean()),
            "sim_se": float(se), "gap_pct": 100 * (b.mean - d.mean()) / d.mean(),
            "valid": bool(b.mean >= d.mean() - 2 * se)}


def _headroom(scn):
    w = make_world(scn, EVAL_SEEDS)
    b = D.dual_bound(scn, w)
    print("bound", scn.scenario_id, round(b.mean, 1), flush=True)
    return {"scenario_id": scn.scenario_id, "bound": b.mean, "lam": b.lam, "nu": b.nu, "kap": b.kap,
            "evals": b.n_evals}


def fig(df: pd.DataFrame, stem: str) -> list[str]:
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for k, (prof, g) in enumerate(df.groupby("profile")):
        g = g.sort_values("headroom_best_table_pct")
        x = np.arange(len(g)) + (0 if prof == "industrial" else len(df) / 2 + 2)
        ax.bar(x, g.headroom_best_table_pct, color="#3b6fb6" if prof == "industrial" else "#d1495b",
               label=f"{prof} robot")
    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks([])
    ax.set_xlabel("scenarios with measured grasp success (AP layout × shift length × battery), sorted")
    ax.set_ylabel("most any policy could add over\nthe best table found (%)")
    ax.set_title("Ceiling for any policy, including learned ones (Lagrangian DP bound)", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    out = []
    for ext in ("png", "pdf"):
        fig.savefig(f"{stem}.{ext}", dpi=160)
        out.append(f"{stem}.{ext}")
    plt.close(fig)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    git0 = git_state()
    os.makedirs(args.out, exist_ok=True)

    scns = [s for s in scenario_grid() if s.objects.name == "measured"]
    vjobs = [(p, e, T, a, c) for (p, e, T) in VALID_CELLS for a, c in ((0, "LLLL"), (1, "HHHH"))]
    with mp.get_context("fork").Pool(args.workers) as pool:
        valid = pd.DataFrame(pool.map(_valid, vjobs, chunksize=1))
        bounds = pd.DataFrame(pool.map(_headroom, scns, chunksize=1))
    valid.to_csv(f"{args.out}/validity.csv", index=False)

    s = pd.read_csv(P05)
    df = bounds.merge(s[["scenario_id", "regime", "best_table__policy", "best_table__mean",
                         "best_battery_blind__policy", "best_battery_blind__mean", "best_fixed__mean"]],
                      on="scenario_id", how="left")
    df["profile"] = df.scenario_id.str.split("/").str[0]
    df["headroom_best_table_pct"] = 100 * (df.bound - df.best_table__mean) / df.best_table__mean
    df["headroom_blind_pct"] = 100 * (df.bound - df.best_battery_blind__mean) / df.best_battery_blind__mean
    df.to_csv(f"{args.out}/headroom.csv", index=False)
    files = [f"{args.out}/validity.csv", f"{args.out}/headroom.csv"] + fig(df, f"{args.out}/fig_headroom")

    L = ["P3-4: Lagrangian DP upper bound (sim/dp_oracle.py)", "",
         "Part 1, fixed paths (bound vs simulated, 30 eval seeds):",
         valid.round(3).to_string(index=False), "",
         f"valid (bound >= sim - 2 SE): {int(valid.valid.sum())}/{len(valid)}; "
         f"gap {valid.gap_pct.min():+.2f}% .. {valid.gap_pct.max():+.2f}%", "",
         "Part 2, headroom over the best table found (measured success, 30 scenarios):"]
    for prof, g in df.groupby("profile"):
        L.append(f"  {prof}: over best table {g.headroom_best_table_pct.min():+.2f}% .. {g.headroom_best_table_pct.max():+.2f}% "
                 f"(median {g.headroom_best_table_pct.median():+.2f}%); over best battery-blind "
                 f"{g.headroom_blind_pct.min():+.2f}% .. {g.headroom_blind_pct.max():+.2f}%")
    L.append("")
    L.append(df[["scenario_id", "bound", "best_table__mean", "best_battery_blind__mean", "headroom_best_table_pct",
                 "headroom_blind_pct"]].round(2).to_string(index=False))
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"eval_seeds": EVAL_SEEDS, "p05": P05, "valid_cells": VALID_CELLS}, git_at_start=git0)


if __name__ == "__main__":
    main()
