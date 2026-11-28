"""Plain-language slide figure for the end-semester deck (P3-2b).

Redraws the H2c sweep (results/p2-2b-c6d0eff/part2_sweep.csv) without
symbols: battery size as a percentage of what the fastest option needs for
the whole shift, measured grasp success, light and industrial robots. No
new simulation; values are copied from the CSV.

Usage:
    python -m scripts.p32b_slide_figures --out results/p3-2b-<hash>
"""

from __future__ import annotations

import argparse
import datetime
import os

import pandas as pd

from sim import plotting
from sim.metrics import git_state, write_manifest

SRC = "results/p2-2b-c6d0eff/part2_sweep.csv"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    git0 = git_state()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    import matplotlib.pyplot as plt
    plotting.style()
    d = pd.read_csv(SRC)
    d = d[d.objects == "measured"].sort_values("rho")
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 3.3))
    for ax, prof, title, lo, hi in ((axes[0], "light", "Light robot (Stretch-class, GPU)", 85, 102),
                                    (axes[1], "industrial", "Industrial robot (MiR250 + xArm 6)", 25, 125)):
        g = d[(d.profile == prof) & (100 * d.rho >= lo) & (100 * d.rho <= hi)]
        x = 100 * g.rho
        ax.plot(x, g.bound_pct, color=plotting.SERIES[0], marker="o", ms=3.5, label="predicted (no rule simulated)")
        ax.errorbar(x, g.gain_pct, yerr=[g.gain_pct - g.gain_lo_pct, g.gain_hi_pct - g.gain_pct],
                    color=plotting.SERIES[1], marker="s", ms=3.5, linewidth=1.2, capsize=2,
                    label="measured best battery-aware rule")
        ax.axhline(0, color=plotting.TEXT2, linewidth=0.6)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("battery size, % of what the fastest option needs for the shift")
        ax.set_ylabel("extra items per shift (%)")
    axes[1].set_ylim(-1, 3.5)
    axes[1].legend(fontsize=7.5, loc="upper right")
    fig.tight_layout()
    files = plotting.save(fig, f"{args.out}/fig_battery_value_plain")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   git_at_start=git0, extra={"source": SRC, "objects": "measured"})
    print(files)


if __name__ == "__main__":
    main()
