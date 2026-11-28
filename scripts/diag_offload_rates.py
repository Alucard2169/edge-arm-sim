"""Decision-time rate vs upload rate on offload cycles (W3, W23).

The sweep CSV logs only the decision-time rate (data_rate_mbps). The
upload rate is recovered from tx_latency_s = frame_bits / rate. This
script compares the two per variant and per base-station distance, so
it shows whether the network bit predicts the upload once distance is
held fixed.

Usage:
    python -m scripts.diag_offload_rates --input data/sweep_results.csv
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from sim.paths import OffloadConfig


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/sweep_results.csv")
    args = ap.parse_args()

    frame_mbit = OffloadConfig().frame_size_bits / 1e6
    df = pd.read_csv(args.input)
    off = df[df.path == "offload"].copy()
    off["upload_mbps"] = frame_mbit / off.tx_latency_s

    print("Offload cycles: decision-time rate vs upload rate")
    print(f"(upload rate = {frame_mbit:.1f} Mbit / tx_latency_s)\n")

    rows = []
    for (variant, bs_y), g in off.groupby(["decision_variant", "basestation_y"]):
        corr = (np.corrcoef(np.log(g.data_rate_mbps), np.log(g.upload_mbps))[0, 1]
                if len(g) > 2 else np.nan)
        rows.append({
            "variant": variant,
            "bs_y": bs_y,
            "n": len(g),
            "decision_median_mbps": g.data_rate_mbps.median(),
            "upload_median_mbps": g.upload_mbps.median(),
            "upload_share_below_2mbps": (g.upload_mbps < 2.0).mean(),
            "corr_log_rates": corr,
        })
    print(pd.DataFrame(rows).round(3).to_string(index=False))

    print("\nPooled over distances (mean of per-seed means):")
    for variant, g in off.groupby("decision_variant"):
        per_seed = g.groupby("seed")[["data_rate_mbps", "upload_mbps"]].mean().mean()
        print(f"  {variant:<15s} decision {per_seed.data_rate_mbps:7.2f} Mbps   "
              f"upload {per_seed.upload_mbps:7.2f} Mbps")


if __name__ == "__main__":
    main()
