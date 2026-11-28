"""P3-2: compact figures for the slide deck, drawn from committed P0-5 results.

Usage:
    python -m scripts.p32_slide_figures --p05 results/p0-5-<h> --out results/p3-2-<h>
"""

from __future__ import annotations

import argparse
import datetime
import os

import numpy as np
import pandas as pd

from sim import plotting
from sim.metrics import git_state, write_manifest

ROLES = [("rule_default", "thesis rule\nHHLO"), ("best_fixed", "best fixed\npath"),
         ("best_battery_soc", "best battery-\naware table"), ("best_table", "best 2-bit\ntable"),
         ("oracle", "oracle\n(reference)")]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--p05", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started, git0 = datetime.datetime.now(datetime.timezone.utc), git_state()
    os.makedirs(args.out, exist_ok=True)
    s = pd.read_csv(f"{args.p05}/scenario_summary.csv")
    s["profile"] = s.scenario_id.str.split("/").str[0]
    import matplotlib.pyplot as plt
    plotting.style()
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2), sharey=True)
    rng = np.random.default_rng(0)
    rows = []
    for ax, prof in zip(axes, ("industrial", "light")):
        g = s[s.profile == prof]
        for k, (role, lab) in enumerate(ROLES):
            y = g[f"{role}__vs_blind_pct"].values
            ax.scatter(k + rng.uniform(-0.18, 0.18, len(y)), y, s=12, color=plotting.SERIES[k], alpha=0.8,
                       edgecolor="white", linewidth=0.4)
            ax.text(k, y.min() - 0.45, f"mean {y.mean():+.2f}%", ha="center", fontsize=6.5, color=plotting.TEXT2)
            rows.append({"profile": prof, "role": role, "mean_pct": y.mean(), "min_pct": y.min(), "max_pct": y.max()})
        ax.axhline(0, color=plotting.TEXT2, linewidth=0.8)
        ax.set_xticks(range(len(ROLES)), [lab for _, lab in ROLES], fontsize=7)
        ax.set_title(f"{prof} robot (30 scenarios, evaluation seeds)", fontsize=9)
    axes[0].set_ylabel("items per shift vs best\nbattery-blind table (%)")
    axes[0].set_ylim(-9.5, 2.5)
    fig.tight_layout()
    files = plotting.save(fig, f"{args.out}/fig_roles_strip")
    pd.DataFrame(rows).to_csv(f"{args.out}/fig_roles_strip.csv", index=False)
    files.append(f"{args.out}/fig_roles_strip.csv")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files, git_at_start=git0)


if __name__ == "__main__":
    main()
