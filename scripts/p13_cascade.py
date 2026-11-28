"""P1-3: modelled confidence cascade vs the best 2-bit table (W11).

The cascade's value depends on how well the light model's confidence
separates good from bad grasps (AUC), which is not measured (P1-2 is
blocked in this environment). This sweeps AUC and reports the gain over
the best table chosen in P0-4, with tau and the rate threshold tuned on
tuning seeds and the comparison made on evaluation seeds.

Usage:
    python -m scripts.p13_cascade --p04 results/p0-4-<h> --out results/p1-3-<h>
"""

from __future__ import annotations

import argparse
import datetime
import itertools
import json
import os

import numpy as np
import pandas as pd

from sim import plotting
from sim.experiment import EVAL_SEEDS, TUNING_SEEDS, feasible, paired, per_seed
from sim.metrics import git_state, write_manifest
from sim.policies import Policy
from sim.shift import make_scenario, make_world, simulate

from sim.params import MEASURED_LIGHT_AUC

AUCS = (0.5, MEASURED_LIGHT_AUC.value, 0.7, 0.8, 0.9)   # 0.554 measured in P1-2 (results/p1-2-final-ceffbec/auc.csv)
TAUS = (-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5)
SCENARIOS = [(p, e, o, T) for o in ("adversarial", "measured") for p in ("industrial", "light")
             for e in ("end-ap", "mid-ap") for T in (8.0, 4.5)]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--p04", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started, git0 = datetime.datetime.now(datetime.timezone.utc), git_state()
    os.makedirs(args.out, exist_ok=True)
    sel = json.load(open(f"{args.p04}/selections.json"))["per_scenario"]
    lookup = {k: Policy(**v) for k, v in json.load(open(f"{args.p04}/policies.json")).items()}
    rows = []
    for prof, env, obj, T in SCENARIOS:
        scn = make_scenario(prof, env, obj, T, 1.0)
        best_tab = lookup[sel[scn.scenario_id]["best_table"]]
        for auc in AUCS:
            cands = [Policy(kind="cascade", auc=auc, tau=t, rate_thr_mbps=r) for t, r in itertools.product(TAUS, (0.42, 10.0))]
            res = simulate(scn, cands, TUNING_SEEDS, make_world(scn, TUNING_SEEDS))
            m = per_seed(res).mean(axis=1)
            k = int(np.argmax(np.where(feasible(res), m, -np.inf)))
            ev = simulate(scn, [cands[k], best_tab], EVAL_SEEDS, make_world(scn, EVAL_SEEDS))
            d = per_seed(ev)
            pr = paired(d[0], d[1])
            esc = ev.runs["n_escalated"][: len(EVAL_SEEDS)].sum() / ev.runs["n_attempts"][: len(EVAL_SEEDS)].sum()
            rows.append({"scenario_id": scn.scenario_id, "auc": auc, "cascade": cands[k].policy_id,
                         "best_table": best_tab.policy_id, "gain_pct": 100 * pr["diff"] / d[1].mean(),
                         "gain_ci_pct": 100 * (pr["ci_high"] - pr["diff"]) / d[1].mean(),
                         "escalation_share": esc, "cascade_over_cap": float(ev.pooled_exceed_share()[0])})
            print(rows[-1], flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(f"{args.out}/cascade.csv", index=False)

    import matplotlib.pyplot as plt
    plotting.style()
    fig, ax = plt.subplots(figsize=(6.0, 3.2))
    for k, (sid, g) in enumerate(df.groupby("scenario_id", sort=False)):
        ax.errorbar(g.auc + (k - 3.5) * 0.004, g.gain_pct, yerr=g.gain_ci_pct, fmt="o-", ms=3.5, linewidth=1.0,
                    color=plotting.SERIES[k % 8], elinewidth=0.8, label=sid.replace("/adversarial", "").replace("/s0=1", ""))
    ax.axhline(0, color=plotting.TEXT2, linewidth=0.8)
    ax.set_xlabel("assumed AUC of the light model's confidence (not measured)")
    ax.set_ylabel("cascade vs best 2-bit table (% items)")
    ax.set_title("P1-3 (modelled): confidence cascade, adversarial objects")
    ax.legend(fontsize=6, ncol=2)
    files = [f"{args.out}/cascade.csv"] + plotting.save(fig, f"{args.out}/fig_cascade")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   git_at_start=git0, extra={"aucs": AUCS, "taus": TAUS, "scenarios": SCENARIOS})


if __name__ == "__main__":
    main()
