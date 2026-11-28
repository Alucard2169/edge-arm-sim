"""P0-3 evidence: channel model, reading-vs-upload correlation, mispredictions, hysteresis.

Outputs (in --out):
    rate_vs_distance.csv/.png/.pdf   goodput percentiles vs AP distance, new model vs legacy
    reading_correlation.csv          predicted vs measured corr(reading, upload) over a grid
    misprediction_switches.csv       rule HHLO per environment: offload mispredictions,
                                     fallbacks, switches per hour, with and without hysteresis
    summary.txt, manifest.json

Usage:
    python -m scripts.p03_channel --out results/p0-3-<hash>
"""

from __future__ import annotations

import argparse
import datetime
import math
import os

import numpy as np
import pandas as pd

from sim import plotting
from sim.experiment import ENVS, TUNING_SEEDS
from sim.metrics import write_manifest
from sim.network import NetworkChannel, NetworkConfig
from sim.params import ENVIRONMENTS, Environment, RadioParams, with_values
from sim.policies import Policy
from sim.radio import World
from sim.shift import make_scenario, make_world, simulate


def rate_vs_distance(n_seeds=200) -> pd.DataFrame:
    env = Environment("probe", "AP at x=0", 100.0, 4.0, (0.0,))
    rd = RadioParams()
    w = World(env, rd, list(range(n_seeds)), 3600.0, 10, 3, tag="probe")
    xs = np.arange(1.0, 100.5, 1.0)
    rows = []
    legacy = NetworkChannel(NetworkConfig(basestation_xy=(0.0, 0.0), seed=7))
    for x in xs:
        si = np.repeat(np.arange(n_seeds), 20)
        tt = np.tile(np.arange(20) * 97.0 + 5.0, n_seeds)
        r = w.rate_mbps(si, np.full(si.size, x), tt)
        d = math.sqrt(x * x + rd.ap_offset_m.value ** 2 + rd.height_diff_m.value ** 2)
        leg = np.array([legacy.data_rate_at((d, 0.0)) for _ in range(400)]) / 1e6
        rows.append({"distance_m": d, "p10_mbps": np.percentile(r, 10), "p50_mbps": np.percentile(r, 50),
                     "p90_mbps": np.percentile(r, 90), "outage_share": float((r == 0).mean()),
                     "no_shadow_mbps": float(w.median_rate_mbps(np.array([x]))[0]),
                     "legacy_p50_mbps": np.percentile(leg, 50)})
    return pd.DataFrame(rows)


def plot_rate(df: pd.DataFrame, stem: str) -> list[str]:
    import matplotlib.pyplot as plt
    plotting.style()
    fig, ax = plt.subplots(figsize=(6.0, 3.0))
    c1, c2 = plotting.SERIES[0], plotting.SERIES[1]
    ax.fill_between(df.distance_m, df.p10_mbps, df.p90_mbps, color=c1, alpha=0.18, linewidth=0)
    ax.plot(df.distance_m, df.p50_mbps, color=c1, label="this model, median (band: 10th-90th pct)")
    ax.plot(df.distance_m, df.legacy_p50_mbps, color=c2, linestyle="--", label="legacy sim/network.py, median")
    for thr, lab in ((2.0, "2 Mbps (rule threshold)"), (0.42, "0.42 Mbps (R* from 1 s cap)")):
        ax.axhline(thr, color=plotting.TEXT2, linewidth=0.8, linestyle=":")
        ax.text(99, thr * 1.12, lab, ha="right", fontsize=7, color=plotting.TEXT2)
    ax.set_yscale("log")
    ax.set_ylim(0.01, 200)
    ax.set_xlabel("distance from access point (m)")
    ax.set_ylabel("uplink goodput (Mbps, log)")
    ax.legend(loc="lower left", fontsize=7)
    ax.set_title("Uplink rate vs distance: 3GPP InF-DL + 802.11ac MCS table")
    return plotting.save(fig, stem)


def correlation_grid(n_seeds=120) -> pd.DataFrame:
    rows = []
    for stale in (0.0, 0.5, 5.0, 30.0):
        for share in (0.0, 0.3, 0.7):
            for noise in (0.0, 2.0, 6.0):
                rd = with_values(RadioParams(), staleness_s=stale, temporal_share=share, meas_noise_db=noise)
                w = World(ENVIRONMENTS["mid-ap"], rd, list(range(n_seeds)), 4000.0, 10, 3, tag="corr")
                rng = np.random.default_rng(1)
                n = n_seeds
                si = np.arange(n)
                reads, ups = [], []
                for k in range(15):
                    x = np.full(n, 10.0 + 5.0 * k)
                    tt = np.full(n, 200.0 + 211.0 * k)
                    reads.append(w.rx_dbm(si, x, tt - stale) + noise * rng.standard_normal(n))
                    ups.append(w.rx_dbm(si, x, tt))
                # Remove the distance mean so only shadowing is compared.
                R, U = np.stack(reads), np.stack(ups)
                R -= R.mean(axis=1, keepdims=True)
                U -= U.mean(axis=1, keepdims=True)
                emp = float(np.corrcoef(R.ravel(), U.ravel())[0, 1])
                sig, tau = rd.sigma_db.value, rd.temporal_tau_s.value
                pred = ((1 - share) + share * math.exp(-stale / tau)) * sig ** 2 / math.sqrt(
                    (sig ** 2 + noise ** 2) * sig ** 2)
                rows.append({"staleness_s": stale, "temporal_share": share, "meas_noise_db": noise,
                             "predicted_corr": pred, "measured_corr": emp})
    return pd.DataFrame(rows)


def mispred_switch(seeds) -> pd.DataFrame:
    rows = []
    for env in ENVS:
        scn = make_scenario("industrial", env, "household", 8.0, 1.0)
        w = make_world(scn, seeds)
        pols = [Policy(), Policy(hysteresis=3.0), Policy(code="LOLO", battery="none"),
                Policy(code="LOLO", battery="none", hysteresis=3.0)]
        res = simulate(scn, pols, seeds, w)
        df = res.runs_frame()
        for pid, g in df.groupby("policy_id", sort=False):
            hours = g.end_time_s.sum() / 3600
            rows.append({"env": env, "policy_id": pid,
                         "offload_share": g.n_offload.sum() / g.n_attempts.sum(),
                         "mispredict_share_of_offloads": g.n_mispredict.sum() / max(g.n_offload.sum(), 1),
                         "fallback_share_of_offloads": g.n_fallback.sum() / max(g.n_offload.sum(), 1),
                         "switches_per_hour": g.n_switches.sum() / hours,
                         "over_cap_share": g.n_over_cap.sum() / g.n_attempts.sum(),
                         "delivered_mean": g.n_delivered.mean()})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=30)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    files = []
    rv = rate_vs_distance()
    rv.to_csv(f"{args.out}/rate_vs_distance.csv", index=False)
    files += [f"{args.out}/rate_vs_distance.csv"] + plot_rate(rv, f"{args.out}/rate_vs_distance")
    cg = correlation_grid()
    cg.to_csv(f"{args.out}/reading_correlation.csv", index=False)
    ms = mispred_switch(TUNING_SEEDS[: args.seeds])
    ms.to_csv(f"{args.out}/misprediction_switches.csv", index=False)
    files += [f"{args.out}/reading_correlation.csv", f"{args.out}/misprediction_switches.csv"]

    lines = [f"correlation: max |measured - predicted| = {(cg.measured_corr - cg.predicted_corr).abs().max():.3f} "
             f"over {len(cg)} configurations",
             f"rate at 10/30/50/90 m (median Mbps): " + ", ".join(
                 f"{rv.iloc[(rv.distance_m - d).abs().argmin()].p50_mbps:.1f}" for d in (10, 30, 50, 90)),
             f"outage share at 90 m: {rv.iloc[(rv.distance_m - 90).abs().argmin()].outage_share:.2f}"]
    for _, r in ms.iterrows():
        lines.append(f"{r.env:7s} {r.policy_id:45s} offload {100 * r.offload_share:5.1f}%  "
                     f"mispredict {100 * r.mispredict_share_of_offloads:5.1f}%  fallback "
                     f"{100 * r.fallback_share_of_offloads:5.1f}%  switches/h {r.switches_per_hour:6.1f}  "
                     f"over cap {100 * r.over_cap_share:4.2f}%")
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files)


if __name__ == "__main__":
    main()
