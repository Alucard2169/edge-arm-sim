"""P4-0: re-analysis of committed results before the fleet reformulation.

Three checks on files already in results/, with no new simulation:

1. Holm correction per hypothesis family (H1, H2a, H2b separately) next to
   the pooled correction that p05_main_eval.py applies to all 138 tests.
2. Grasp success at the object level (the unit that varies), instead of
   treating the 120 trials per network as independent.
3. How each shift ends (battery depleted or clock ran out), to state
   whether the battery binds.

Usage:
    python -m scripts.p40_record_check --p05 results/p0-5-e5c2dd8 \
        --p12 results/p1-2-final-ceffbec --out results/p4-0-<h>
"""

from __future__ import annotations

import argparse
import datetime
import os

import numpy as np
import pandas as pd
from scipy import stats

from sim.experiment import holm
from sim.metrics import git_state, write_manifest

N_BOOT = 20000
BOOT_SEED = 0


def holm_by_family(hy: pd.DataFrame) -> pd.DataFrame:
    out = hy[["hypothesis", "unit", "estimate_pct", "ci_pct", "p", "holm_significant"]].copy()
    out = out.rename(columns={"holm_significant": "holm_pooled"})
    out["holm_within_family"] = False
    for _, g in hy.groupby("hypothesis"):
        sig = holm({str(i): p for i, p in zip(g.index, g.p)})
        out.loc[g.index, "holm_within_family"] = [sig[str(i)] for i in g.index]
    return out.sort_values(["hypothesis", "p"])


def grasp_by_object(trials: pd.DataFrame, rng: np.random.Generator) -> tuple[pd.DataFrame, dict]:
    t = trials[(trials.object_class == "ycb") & (trials.compression == "none")
               & (trials.model.isin(["ggcnn2", "grconvnet"]))]
    per = t.pivot_table(index="object", columns="model", values="success", aggfunc="mean")
    per["n_per_model"] = t.groupby("object").size() // 2
    per["diff_heavy_minus_light"] = per["grconvnet"] - per["ggcnn2"]
    d = per["diff_heavy_minus_light"].to_numpy()
    tt = stats.ttest_1samp(d, 0.0)
    wx = stats.wilcoxon(d)
    boot = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(N_BOOT)])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    stats_out = {
        "n_objects": int(len(d)),
        "mean_diff": float(d.mean()),
        "paired_t_p": float(tt.pvalue),
        "wilcoxon_p": float(wx.pvalue),
        "cluster_boot_ci": (float(lo), float(hi)),
        "largest_object": str(per["diff_heavy_minus_light"].idxmax()),
        "largest_share": float(per["diff_heavy_minus_light"].max() / d[d > 0].sum()),
    }
    return per.reset_index(), stats_out


def shift_endings(runs: pd.DataFrame) -> pd.DataFrame:
    r = runs.copy()
    parts = r.scenario_id.str.split("/", expand=True)
    r["robot"], r["shift_len"] = parts[0], parts[3]
    r["end_h"] = r.end_time_s / 3600.0
    g = r.groupby(["robot", "shift_len"])
    return pd.DataFrame({
        "runs": g.size(),
        "share_depleted": g.end_reason.apply(lambda s: float((s == "depleted").mean())),
        "end_h_min": g.end_h.min(),
        "end_h_median": g.end_h.median(),
        "end_h_max": g.end_h.max(),
    }).reset_index()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--p05", required=True)
    ap.add_argument("--p12", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started, git0 = datetime.datetime.now(datetime.timezone.utc), git_state()
    os.makedirs(args.out, exist_ok=True)
    rng = np.random.default_rng(BOOT_SEED)

    hy = pd.read_csv(os.path.join(args.p05, "hypotheses.csv"))
    fam = holm_by_family(hy)
    fam.to_csv(os.path.join(args.out, "holm_families.csv"), index=False)

    per, gs = grasp_by_object(pd.read_csv(os.path.join(args.p12, "trials.csv")), rng)
    per.to_csv(os.path.join(args.out, "grasp_by_object.csv"), index=False)

    ends = shift_endings(pd.read_csv(os.path.join(args.p05, "eval_runs.csv.gz")))
    ends.to_csv(os.path.join(args.out, "shift_endings.csv"), index=False)

    L = []
    for h, g in fam.groupby("hypothesis"):
        L.append(f"{h}: {len(g)} tests; Holm-significant pooled (all {len(fam)}): {int(g.holm_pooled.sum())}; "
                 f"within family: {int(g.holm_within_family.sum())}")
    for _, row in fam[fam.holm_within_family & ~fam.holm_pooled].iterrows():
        L.append(f"  differs: {row.hypothesis} {row.unit}: +{row.estimate_pct:.2f}% (CI +/-{row.ci_pct:.2f}), p={row.p:.4f}")
    L.append(f"Grasp gap heavy-light at object level: mean {100*gs['mean_diff']:+.1f} points over "
             f"{gs['n_objects']} objects; paired t p={gs['paired_t_p']:.3f}; Wilcoxon p={gs['wilcoxon_p']:.3f}; "
             f"object bootstrap 95% CI {100*gs['cluster_boot_ci'][0]:+.1f} to {100*gs['cluster_boot_ci'][1]:+.1f}; "
             f"{gs['largest_object']} gives {100*gs['largest_share']:.0f}% of the positive differences")
    for _, row in ends.iterrows():
        L.append(f"Shift endings {row.robot}/{row.shift_len}: {100*row.share_depleted:.1f}% of {row.runs} runs end by "
                 f"battery depletion; end time {row.end_h_min:.2f}-{row.end_h_max:.2f} h (median {row.end_h_median:.2f})")
    with open(os.path.join(args.out, "summary.txt"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))

    write_manifest(os.path.join(args.out, "manifest.json"), args=vars(args), started_at=started,
                   outputs=[os.path.join(args.out, n) for n in
                            ("holm_families.csv", "grasp_by_object.csv", "shift_endings.csv", "summary.txt")],
                   extra={"n_boot": N_BOOT, "boot_seed": BOOT_SEED}, git_at_start=git0)


if __name__ == "__main__":
    main()
