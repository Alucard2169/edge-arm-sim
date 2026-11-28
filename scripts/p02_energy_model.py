"""P0-2 evidence: energy breakdown, closed-form check, break-even, fast-vs-lean gap.

Outputs (in --out):
    energy_breakdown.csv/.png/.pdf   share of energy per delivered item by component
    closed_form_check.csv            simulator vs closed form, local constant policies
    break_even.csv                   arm-motion power at which light and heavy tie (W4)
    fast_lean_gap.csv                per scenario: regime and fluid gap (objective.md Sec. 3)
    summary.txt                      the numbers PROGRESS.md quotes
    manifest.json

Usage:
    python -m scripts.p02_energy_model --out results/p0-2-<hash>
"""

from __future__ import annotations

import argparse
import datetime
import os

import numpy as np
import pandas as pd

from scripts.closed_form import break_even_motion_power, expected_constant_policy
from sim import plotting
from sim.experiment import BUDGETS, ENVS, OBJECTS, PROFILES, TUNING_SEEDS, fluid_regime, long_run_rates, unlimited
from sim.metrics import write_manifest
from sim.params import with_values
from sim.policies import Policy, all_codes, constant
from sim.shift import ENERGY_COMPONENTS, make_scenario, make_world, simulate


def breakdown(seeds) -> pd.DataFrame:
    rows = []
    for prof in PROFILES:
        scn = unlimited(make_scenario(prof, "mid-ap", "household", 8.0, 1.0))
        w = make_world(scn, seeds)
        res = simulate(scn, [constant(c) for c in "LHO"], seeds, w)
        df = res.runs_frame()
        for pid, g in df.groupby("policy_id", sort=False):
            dlv = g.n_delivered.sum()
            row = {"profile": prof, "path": {"LLLL": "light-local", "HHHH": "heavy-local",
                                             "OOOO": "offload"}[pid]}
            for c in ENERGY_COMPONENTS:
                row[f"{c}_j_per_item"] = g[f"energy_{c}_j"].sum() / dlv
            row["total_j_per_item"] = g.energy_total_j.sum() / dlv
            rows.append(row)
    return pd.DataFrame(rows)


def plot_breakdown(df: pd.DataFrame, stem: str) -> list[str]:
    import matplotlib.pyplot as plt
    plotting.style()
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 2.8), sharey=False)
    fig.subplots_adjust(wspace=0.75)
    for ax, (prof, g) in zip(axes, df.groupby("profile", sort=False)):
        y = np.arange(len(g))
        left = np.zeros(len(g))
        for k, c in enumerate(ENERGY_COMPONENTS):
            share = 100 * g[f"{c}_j_per_item"].values / g.total_j_per_item.values
            ax.barh(y, share, left=left, color=plotting.SERIES[k], height=0.6,
                    edgecolor="white", linewidth=1.0, label=c)
            for yi, s, l0 in zip(y, share, left):
                if s >= 6:
                    ax.text(l0 + s / 2, yi, f"{s:.0f}%", ha="center", va="center", fontsize=7, color="white")
            left += share
        for yi, tot in zip(y, g.total_j_per_item.values):
            ax.text(101, yi, f"{tot / 1000:.2f} kJ", va="center", fontsize=7, color=plotting.TEXT2)
        ax.set_yticks(y, g.path.values)
        ax.set_xlim(0, 125)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xlabel("share of energy per delivered item (%)")
        ax.set_title(f"{prof} robot")
        ax.invert_yaxis()
    axes[0].legend(ncol=5, loc="upper left", bbox_to_anchor=(0.0, 1.32), fontsize=7)
    fig.text(0.5, -0.06, "Inference and radio together are below 0.2% of energy per item for every path "
             "(see energy_breakdown.csv), so their bars are not visible.", ha="center", fontsize=7,
             color=plotting.TEXT2)
    return plotting.save(fig, stem)


def closed_form_rows(seeds) -> pd.DataFrame:
    rows = []
    for prof in PROFILES:
        for obj in OBJECTS:
            scn = unlimited(make_scenario(prof, "mid-ap", obj, 8.0, 1.0))
            w = make_world(scn, seeds)
            res = simulate(scn, [constant("L"), constant("H")], seeds, w)
            for k, path in enumerate("LH"):
                m = res.runs["policy_index"] == k
                sim = res.runs["energy_total_j"][m].sum() / res.runs["n_delivered"][m].sum()
                cf = expected_constant_policy(scn, path)["energy_per_delivered_j"]
                rows.append({"profile": prof, "objects": obj, "path": path,
                             "sim_j_per_item": sim, "closed_form_j_per_item": cf,
                             "rel_error_pct": 100 * (sim - cf) / cf})
    return pd.DataFrame(rows)


def break_even_rows(seeds) -> pd.DataFrame:
    rows = []
    for prof in PROFILES:
        for obj in OBJECTS:
            scn = unlimited(make_scenario(prof, "mid-ap", obj, 8.0, 1.0))
            cf = break_even_motion_power(scn)
            # Simulator: energy per delivered at two motion powers, linear interpolation.
            vals = {}
            for pm in (0.0, 400.0):
                s2 = type(scn)(with_values(scn.profile, p_arm_move_w=pm), scn.objects, scn.env,
                               scn.shift_s, scn.soc0, scn.task, scn.radio)
                res = simulate(s2, [constant("L"), constant("H")], seeds, make_world(s2, seeds))
                e = [res.runs["energy_total_j"][res.runs["policy_index"] == k].sum()
                     / res.runs["n_delivered"][res.runs["policy_index"] == k].sum() for k in (0, 1)]
                vals[pm] = e[0] - e[1]           # light minus heavy
            slope = (vals[400.0] - vals[0.0]) / 400.0
            sim_be = -vals[0.0] / slope if slope != 0 else float("nan")
            rows.append({"profile": prof, "objects": obj, "break_even_closed_form_w": cf,
                         "break_even_sim_w": sim_be,
                         "profile_arm_move_w": scn.profile.p_arm_move_w.value})
    return pd.DataFrame(rows)


def gap_rows(seeds) -> pd.DataFrame:
    blind = [Policy(code=c, battery="none", rate_thr_mbps=r)
             for c in all_codes() if c[:2] == c[2:] for r in (0.42, 2.0, 10.0)]
    from sim.policies import canonical
    blind = canonical(blind)
    rows = []
    for prof in PROFILES:
        for env in ENVS:
            for obj in OBJECTS:
                base = make_scenario(prof, env, obj, 8.0, 1.0)
                rates, _ = long_run_rates(base, blind, seeds)
                feas = rates[rates.feasible]
                for T, s0 in BUDGETS:
                    scn = make_scenario(prof, env, obj, T, s0)
                    reg = fluid_regime(feas, scn.shift_s, scn.energy_budget_j)
                    rows.append({"scenario_id": scn.scenario_id, "profile": prof, "env": env,
                                 "objects": obj, "shift_h": T, "soc0": s0, "regime": reg.regime,
                                 "fast_policy": reg.fast, "lean_policy": reg.lean,
                                 "fast_items": reg.fast_items, "lean_items": reg.lean_items,
                                 "o3_items": reg.o3_items, "best_single_policy": reg.best_single,
                                 "best_single_items": reg.best_single_items,
                                 "mix_gain_pct": reg.mix_gain_pct, "fast_lean_gap_pct": reg.fast_lean_gap_pct,
                                 "n_feasible_blind": len(feas)})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=30)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    seeds = TUNING_SEEDS[: args.seeds]
    files = []

    bd = breakdown(seeds)
    bd.to_csv(f"{args.out}/energy_breakdown.csv", index=False)
    files += [f"{args.out}/energy_breakdown.csv"] + plot_breakdown(bd, f"{args.out}/energy_breakdown")
    cf = closed_form_rows(seeds)
    cf.to_csv(f"{args.out}/closed_form_check.csv", index=False)
    be = break_even_rows(seeds)
    be.to_csv(f"{args.out}/break_even.csv", index=False)
    gp = gap_rows(seeds)
    gp.to_csv(f"{args.out}/fast_lean_gap.csv", index=False)
    files += [f"{args.out}/{n}.csv" for n in ("closed_form_check", "break_even", "fast_lean_gap")]

    lines = []
    for _, r in bd.iterrows():
        inf_share = 100 * (r.inference_j_per_item + r.radio_j_per_item) / r.total_j_per_item
        lines.append(f"{r.profile:10s} {r.path:12s} {r.total_j_per_item:8.1f} J/item; inference+radio "
                     f"{inf_share:.3f}%; gpu {100 * r.gpu_j_per_item / r.total_j_per_item:.1f}%")
    lines.append(f"closed-form max |error| = {cf.rel_error_pct.abs().max():.3f}%")
    for _, r in be.iterrows():
        lines.append(f"break-even {r.profile}/{r.objects}: closed form {r.break_even_closed_form_w:.1f} W, "
                     f"simulator {r.break_even_sim_w:.1f} W (profile uses {r.profile_arm_move_w:.1f} W)")
    for prof, g in gp.groupby("profile"):
        lines.append(f"{prof}: regimes {g.regime.value_counts().sort_index().to_dict()}; "
                     f"max fast-lean gap {g.fast_lean_gap_pct.max():.2f}%; "
                     f"max mix gain (bound on battery-bit value) {g.mix_gain_pct.max():.2f}%; "
                     f"scenarios with mix gain >= 1%: {int((g.mix_gain_pct >= 1).sum())}")
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"seeds": seeds})


if __name__ == "__main__":
    main()
