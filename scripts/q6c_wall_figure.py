"""EXPLORATORY figure for results/q6-wall-effect/wall_curve.json: items per 8 h shift against the share of failures
that end near a wall (0-60%), per post-failure option, light and industrial robots. No trial, no simulation."""
import argparse
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

SER = [("retry", "Retry GR-ConvNet", "#257de0", "-"), ("switch", "Switch to GG-CNN2", "#f47230", "--"),
       ("hand-placed", "Hand-placed grasp (stronger-model stand-in)", "#00b894", "-."),
       ("push 8 s", "Push to centre, 8 s (band 4-16 s), then retry", "#f2a600", "-"),
       ("best case (free relocation)", "Best case: free relocation, then retry", "#ee7fac", ":")]
INK, INK2 = "#191919", "#666666"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--curve", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    r = json.load(open(a.curve))
    s_bin = r["share"]["all"]["near_share"]
    lo, hi = r["share"]["all"]["ci95"]
    g = r["geometry"]
    est = sorted([g["estimate_60x40"], g["calibrated_60x40"]])
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), dpi=160)
    for ax, (rn, title) in zip(axes, (("light", "Light robot (GPU on board)"), ("industrial", "Industrial robot"))):
        c = r["curves"][rn]
        x = [100 * s for s in c["share_grid"]]
        ax.axvspan(100 * lo, 100 * hi, color="#efefef", zorder=0)
        ax.axvline(100 * s_bin, color=INK2, lw=1, zorder=1)
        ax.axvspan(100 * est[0], 100 * est[1], facecolor="none", edgecolor=INK2, hatch="//", lw=0, alpha=0.5, zorder=0)
        band_lo = [v["items"] for v in c["options"]["push 16 s"]]
        band_hi = [v["items"] for v in c["options"]["push 4 s"]]
        ax.fill_between(x, band_lo, band_hi, color="#f2a600", alpha=0.18, lw=0, zorder=2)
        ends = []
        for key, lab, col, ls in SER:
            y = [v["items"] for v in c["options"][key]]
            ax.plot(x, y, color=col, lw=2, ls=ls, zorder=3, label=lab, solid_capstyle="round")
            ends.append(y[-1])
        ymin, ymax = ax.get_ylim()
        gap, placed = 0.035 * (ymax - ymin), []
        for v in sorted(ends):                      # end labels, nudged apart so none collide
            yy = max(v, placed[-1] + gap) if placed else v
            placed.append(yy)
            ax.annotate(f"{v:.0f}", (x[-1], v), xytext=(x[-1] + 0.8, yy), textcoords="data", va="center", fontsize=8, color=INK)
        ax.text(100 * s_bin + 0.8, ymin + 0.03 * (ymax - ymin), f"30 x 30 cm bin\nmeasured {100 * s_bin:.0f}%\n[{100 * lo:.0f}-{100 * hi:.0f}%]",
                fontsize=8, color=INK, va="bottom")
        ax.text(100 * est[0] - 0.5, ymin + 0.03 * (ymax - ymin), "60 x 40 cm\nESTIMATE", fontsize=8, color=INK2, ha="right", va="bottom")
        s3 = c["share_for_3pct_gain"]["best case (free relocation)"]
        ax.set_title(f"{title}: free relocation gains 3% at {100 * s3:.0f}%", fontsize=10, color=INK, loc="left")
        ax.set_xlabel("Share of failures that end with the object within 50 mm of a wall (%)", fontsize=9, color=INK)
        ax.set_ylabel("Items per 8 h shift", fontsize=9, color=INK)
        ax.set_xlim(0, 64)
        ax.grid(axis="y", color="#e5e5e5", lw=0.8)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color("#bbbbbb")
        ax.tick_params(colors=INK2, labelsize=8)
    h, lab = axes[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.suptitle("EXPLORATORY (pilot rates, no new trials): items per shift against the near-wall share of failures; "
                 "abandonment cap met by all options except switch at 0%", fontsize=9, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.1, 1, 0.95))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    fig.savefig(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
