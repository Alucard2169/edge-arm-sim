"""Deployment rule against today's practice (P3-5).

The problem: a mobile manipulator loses items per shift to failed grasps
(an inaccurate model forces retries), to offload stalls in Wi-Fi dead zones
(responses past the 1 s cap), and to an add-on GPU kept awake. The
deployment rule below follows from F1-F10 and is fixed before this run
(nothing is tuned on these seeds):

    heavy model on a GPU inside the main computer  ->  always heavy-local
    heavy model needs an add-on GPU (gating)        ->  offload where a
        one-time radio map of the aisle says the link is up (>= R* =
        0.42 Mbps, the rate that meets the 1 s cap), light-local elsewhere;
        the add-on GPU stays asleep
    no battery signal, no live link measurement

Baselines ("today's practice"): always offload (the cloud/fog robotics
default, e.g. FogROS2), always heavy-local, always light-local, and the
thesis's original battery-first rule HHLO (30%, 2 Mbps live reading).
References: the best of all tables tuned on TUNING_SEEDS (P0-4 search,
re-run here per scenario on the 81 battery-blind and battery-aware tables).

Grid: both robots x three AP layouts x five budgets (sim.experiment.BUDGETS)
x five channels (3GPP InF and the four NIST TN 1951 fits, F9), measured
grasp success, 30 evaluation seeds (paired: every policy sees the same
world).

Usage:
    python -m scripts.p35_practice --out results/p3-5-<hash> [--workers 2]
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

from scripts.p31_nist_channel import CHANNELS, radio_for
from sim.experiment import BUDGETS, EVAL_SEEDS, TUNING_SEEDS, feasible, paired, per_seed
from sim.metrics import git_state, write_manifest
from sim.policies import Policy, all_codes, canonical
from sim.shift import make_scenario, make_world, simulate

ENVS = ("end-ap", "mid-ap", "two-ap")
PROFILES = ("industrial", "light")


RULE = "v1"            # set from --rule before the pool forks
SEEDS = EVAL_SEEDS


def heavy_power_w(scn) -> float:
    """Average robot power running heavy-local all shift (closed form, scripts/closed_form.py)."""
    from scripts.closed_form import expected_constant_policy
    r = expected_constant_policy(scn, "H")
    return r["energy_per_item_j"] / r["time_per_item_s"]


def deployment_rule(profile: str, scn=None) -> Policy:
    """v1: fixed per compute type. v2 (added after the v1 run, evaluated on unused
    seeds 60-89): a one-time check at shift start, rho_H = usable energy / (shift
    length x heavy-path power); if rho_H >= 1 the battery covers the shift and
    the rule runs heavy-local, else v1."""
    if profile == "industrial":            # heavy model on the integrated GPU
        return Policy(code="HHHH", battery="none")
    if RULE == "v2" and scn is not None and scn.energy_budget_j >= scn.shift_s * heavy_power_w(scn):
        return Policy(code="HHHH", battery="none")
    return Policy(code="LOLO", battery="none", network="map", rate_thr_mbps=0.42)


BASELINES = {
    "always offload": Policy(code="OOOO"),
    "always heavy-local": Policy(code="HHHH"),
    "always light-local": Policy(code="LLLL"),
    "battery-first rule HHLO": Policy(),
}


def tuned_tables() -> list[Policy]:
    return canonical([Policy(code=c, rate_thr_mbps=r) for c in all_codes() for r in (0.42, 2.0, 10.0)])


def _one(job):
    ch, prof, env, (T, s0) = job
    scn = make_scenario(prof, env, "measured", T, s0, radio=radio_for(ch))
    # tuned reference: best feasible table on tuning seeds
    tabs = tuned_tables()
    rt = simulate(scn, tabs, TUNING_SEEDS, make_world(scn, TUNING_SEEDS))
    m, f = per_seed(rt).mean(axis=1), feasible(rt)
    best = tabs[int(np.argmax(np.where(f, m, -np.inf)))]

    names = ["deployment rule"] + list(BASELINES) + ["best table (tuned)"]
    pols = [deployment_rule(prof, scn)] + list(BASELINES.values()) + [best]
    res = simulate(scn, pols, SEEDS, make_world(scn, SEEDS))
    d = per_seed(res)
    over = res.pooled_exceed_share()
    rows = []
    for k, n in enumerate(names):
        pr = paired(d[0], d[k])
        base = d[k].mean()
        rows.append({"channel": ch, "profile": prof, "env": env, "shift_h": T, "soc0": s0,
                     "policy": n, "policy_id": pols[k].policy_id, "items": float(base),
                     "over_cap_share": float(over[k]), "meets_cap": bool(over[k] <= 0.05),
                     "rule_gain_pct": 100 * pr["diff"] / base if k else 0.0,
                     "rule_gain_ci_pct": 100 * (pr["ci_high"] - pr["diff"]) / base if k else 0.0})
    print("done", ch, prof, env, T, s0, flush=True)
    return rows


def fig(df: pd.DataFrame, stem: str) -> list[str]:
    base = [n for n in BASELINES] + ["best table (tuned)"]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharex=True)
    for ax, prof in zip(axes, PROFILES):
        g = df[(df.profile == prof) & (df.policy != "deployment rule")]
        for i, n in enumerate(base):
            v = g[g.policy == n].rule_gain_pct.to_numpy()
            ax.scatter(v, np.full(len(v), i) + np.random.default_rng(i).uniform(-0.18, 0.18, len(v)),
                       s=8, alpha=0.45, color="#d1495b" if n != "best table (tuned)" else "grey")
            ax.plot([np.median(v)] * 2, [i - 0.3, i + 0.3], color="black", lw=2)
            ax.text(ax.get_xlim()[1] if False else 0, i + 0.36, f"median {np.median(v):+.1f}%", fontsize=7,
                    ha="center")
        ax.axvline(0, color="black", lw=0.8)
        ax.set_yticks(range(len(base)))
        ax.set_yticklabels(base, fontsize=8)
        ax.invert_yaxis()
        ax.set_xlabel("deployment rule's extra items per shift vs this policy (%)")
        ax.set_title(f"{prof} robot (150 scenarios: 3 AP layouts × 5 budgets × 5 channels)", fontsize=9)
        ax.grid(axis="x", alpha=0.3)
    fig.suptitle("Deployment rule against today's practice, measured grasp success, 30 fresh seeds each",
                 fontsize=10)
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
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--rule", choices=("v1", "v2"), default="v1")
    ap.add_argument("--seed-start", type=int, default=EVAL_SEEDS[0])
    args = ap.parse_args()
    global RULE, SEEDS
    RULE, SEEDS = args.rule, list(range(args.seed_start, args.seed_start + 30))
    started = datetime.datetime.now(datetime.timezone.utc)
    git0 = git_state()
    os.makedirs(args.out, exist_ok=True)

    jobs = [(c, p, e, b) for c in CHANNELS for p in PROFILES for e in ENVS for b in BUDGETS]
    with mp.get_context("fork").Pool(args.workers) as pool:
        out = pool.map(_one, jobs, chunksize=1)
    df = pd.DataFrame([r for rows in out for r in rows])
    df.to_csv(f"{args.out}/practice.csv", index=False)
    files = [f"{args.out}/practice.csv"] + fig(df, f"{args.out}/fig_practice")

    L = [f"P3-5: deployment rule {RULE} vs today's practice (measured success), seeds {SEEDS[0]}-{SEEDS[-1]}", ""]
    for prof, g in df.groupby("profile"):
        L.append(f"{prof} robot; rule {RULE}: " + ", ".join(sorted(set(g[g.policy == 'deployment rule'].policy_id))))
        r = g[g.policy == "deployment rule"]
        L.append(f"  rule meets the 1 s cap (p95) in {int(r.meets_cap.sum())}/{len(r)} scenarios")
        for n, h in g[g.policy != "deployment rule"].groupby("policy", sort=False):
            L.append(f"  vs {n:26s} median {h.rule_gain_pct.median():+6.2f}%  range {h.rule_gain_pct.min():+6.2f}% .. "
                     f"{h.rule_gain_pct.max():+6.2f}%  | baseline meets cap in {int(h.meets_cap.sum())}/{len(h)}")
        L.append("")
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"channels": CHANNELS, "budgets": BUDGETS, "eval_seeds": SEEDS, "rule": RULE}, git_at_start=git0)


if __name__ == "__main__":
    main()
