"""Channel model checked against measured factory data (P3-1, NIST TN 1951).

The default channel is the 3GPP TR 38.901 indoor-factory model. NIST
Technical Note 1951 (Candell et al. 2017) measured channel gain at
2.245 and 5.4 GHz in a machine shop, a steam plant and a transmission
assembly plant and tabulates a log-distance fit per site (Table 4.1).
This script:

A. compares the 3GPP path loss with the four 5.4 GHz NIST fits over the
   aisle distances used here, and the outage share along the aisle;
B. reruns the network results with each NIST fit in place of 3GPP:
   - RQ1: best live-reading table vs best radio-map (or network-blind)
     table, tuned on TUNING_SEEDS, compared on EVAL_SEEDS;
   - F4: best network-aware table vs best network-blind table.
   Battery-blind tables, 8 h, full battery, as in the RQ1 sweep of P0-5.

Only the path-loss curve changes; shadowing (3GPP sigma, correlation
distance), the MCS table and everything else stay as in docs/parameters.md.
NIST's gains include its sounder antennas; our tx power and antenna gains
are kept, so the comparison is of the distance dependence.

Usage:
    python -m scripts.p31_nist_channel --out results/p3-1-<hash> [--workers 4]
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

from scripts.p05_main_eval import rq1_policies
from sim.experiment import EVAL_SEEDS, TUNING_SEEDS, feasible, paired, per_seed
from sim.metrics import git_state, write_manifest
from sim.params import ENVIRONMENTS, RadioParams, with_values
from sim.radio import NIST_SITES_5G, path_loss_for
from sim.shift import make_scenario, make_world, simulate

CHANNELS = ["3gpp-inf"] + list(NIST_SITES_5G)
PROFILES = ("industrial", "light")
ENVS = ("end-ap", "mid-ap", "two-ap")
OBJECTS = ("household", "measured")


def radio_for(channel: str) -> RadioParams:
    if channel == "3gpp-inf":
        return RadioParams()
    g, b = NIST_SITES_5G[channel]
    return with_values(RadioParams(), pl_model="nist", pl_gamma=g, pl_intercept_db=b)


# ------------------------------------------------------------------ part A

def path_loss_table() -> pd.DataFrame:
    d = np.array([3.6, 5, 10, 20, 30, 50, 70, 100])
    rows = []
    for ch in CHANNELS:
        pl = path_loss_for(d, radio_for(ch))
        rows += [{"channel": ch, "distance_m": float(x), "path_loss_db": float(v)} for x, v in zip(d, pl)]
    return pd.DataFrame(rows)


def outage_table(seeds=TUNING_SEEDS[:10]) -> pd.DataFrame:
    rows = []
    for ch in CHANNELS:
        for env in ENVS:
            scn = make_scenario("industrial", env, "household", 1.0, 1.0, radio=radio_for(ch))
            w = make_world(scn, seeds, tag="p31")
            x = np.arange(0.0, ENVIRONMENTS[env].route_len_m + 0.01, 1.0)
            t = np.linspace(0, 3000, 25)
            si = np.repeat(np.arange(len(seeds)), len(x) * len(t))
            xx = np.tile(np.repeat(x, len(t)), len(seeds))
            tt = np.tile(t, len(seeds) * len(x))
            r = w.rate_mbps(si, xx, tt)
            rows.append({"channel": ch, "env": env, "outage_share": float((r <= 0).mean()),
                         "below_2mbps_share": float((r < 2.0).mean()),
                         "median_rate_mbps": float(np.median(r))})
    return pd.DataFrame(rows)


def fig_path_loss(stem: str) -> list[str]:
    d = np.logspace(np.log10(3.6), 2, 200)
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    for ch in CHANNELS:
        ax.plot(d, path_loss_for(d, radio_for(ch)), lw=2.4 if ch == "3gpp-inf" else 1.4,
                color="black" if ch == "3gpp-inf" else None,
                label="3GPP InF (used in thesis)" if ch == "3gpp-inf" else ch.replace("nist-", "NIST ")
                + f" (γ={NIST_SITES_5G[ch][0]})")
    r = RadioParams()
    outage_pl = r.tx_dbm.value + r.gains_db.value - r.sens_dbm.value[0]
    ax.axhline(outage_pl, ls="--", color="grey", lw=1)
    ax.text(4, outage_pl + 1.5, "outage above this loss (MCS0)", color="grey", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("distance robot to AP (m)")
    ax.set_ylabel("path loss (dB)")
    ax.set_title("Path loss: 3GPP model vs NIST factory measurements (5 GHz)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    out = []
    for ext in ("png", "pdf"):
        fig.savefig(f"{stem}.{ext}", dpi=160)
        out.append(f"{stem}.{ext}")
    plt.close(fig)
    return out


# ------------------------------------------------------------------ part B

def _one(args):
    ch, prof, env, obj = args
    scn = make_scenario(prof, env, obj, 8.0, 1.0, radio=radio_for(ch))
    pols = rq1_policies()
    res_t = simulate(scn, pols, TUNING_SEEDS, make_world(scn, TUNING_SEEDS))
    res_e = simulate(scn, pols, EVAL_SEEDS, make_world(scn, EVAL_SEEDS))
    d_t, f_t, d_e = per_seed(res_t), feasible(res_t), per_seed(res_e)
    m_t = d_t.mean(axis=1)
    blind = np.array([p.network_blind for p in pols])
    read = np.array([p.network == "reading" and not p.network_blind for p in pols])
    rmap = np.array([p.network == "map" and not p.network_blind for p in pols])

    def pick(mask):
        return int(np.argmax(np.where(mask & f_t, m_t, -np.inf)))

    kr, km, kb = pick(read), pick(rmap | blind), pick(blind)
    ids = [p.policy_id for p in pols]

    def gain(a, b):
        pr = paired(d_e[a], d_e[b])
        base = d_e[b].mean()
        return 100 * pr["diff"] / base, 100 * (pr["ci_high"] - pr["diff"]) / base

    g1, c1 = gain(kr, km)
    g2, c2 = gain(kr, kb)
    print("done", ch, prof, env, obj, flush=True)
    return {"channel": ch, "profile": prof, "env": env, "objects": obj,
            "best_reading": ids[kr], "best_map_or_blind": ids[km], "best_blind": ids[kb],
            "items_best_blind": float(d_e[kb].mean()),
            "rq1_reading_vs_map_pct": g1, "rq1_ci_pct": c1,
            "network_value_pct": g2, "network_value_ci_pct": c2}


def fig_gains(df: pd.DataFrame, stem: str) -> list[str]:
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.0), sharey=False)
    for ax, col, ci, title in ((axes[0], "rq1_reading_vs_map_pct", "rq1_ci_pct", "Live reading vs radio map (RQ1)"),
                               (axes[1], "network_value_pct", "network_value_ci_pct", "Network-aware vs network-blind")):
        lab = []
        for i, ((prof, env, obj), g) in enumerate(df.groupby(["profile", "env", "objects"])):
            g = g.set_index("channel").loc[CHANNELS]
            xs = np.arange(len(CHANNELS)) + (i - 6) * 0.06
            ax.errorbar(xs, g[col], yerr=g[ci], fmt="o", ms=3, lw=0.8, alpha=0.8)
        ax.axhline(0, color="black", lw=0.8)
        ax.axhline(1, color="grey", ls=":", lw=0.8)
        ax.set_xticks(range(len(CHANNELS)))
        ax.set_xticklabels([c.replace("nist-", "NIST\n") for c in CHANNELS], fontsize=8)
        ax.set_ylabel("items per shift (%)")
        ax.set_title(title, fontsize=10)
        ax.grid(alpha=0.3)
    fig.suptitle("Each dot: one robot / AP layout / object set, 30 fresh seeds, 95% CI", fontsize=9)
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
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    git0 = git_state()
    os.makedirs(args.out, exist_ok=True)
    files = []

    pl = path_loss_table()
    pl.to_csv(f"{args.out}/path_loss.csv", index=False)
    ot = outage_table()
    ot.to_csv(f"{args.out}/outage.csv", index=False)
    files += [f"{args.out}/path_loss.csv", f"{args.out}/outage.csv"] + fig_path_loss(f"{args.out}/fig_path_loss")

    tasks = [(c, p, e, o) for c in CHANNELS for p in PROFILES for e in ENVS for o in OBJECTS]
    with mp.get_context("fork").Pool(args.workers) as pool:
        df = pd.DataFrame(pool.map(_one, tasks, chunksize=1))
    df.to_csv(f"{args.out}/network_results.csv", index=False)
    files += [f"{args.out}/network_results.csv"] + fig_gains(df, f"{args.out}/fig_network_gains")

    L = ["P3-1: channel checked against NIST TN 1951 (5.4 GHz fits, Table 4.1)", ""]
    piv = pl.pivot(index="distance_m", columns="channel", values="path_loss_db")[CHANNELS]
    L.append("Path loss (dB) by distance:\n" + piv.round(1).to_string())
    L.append("")
    L.append("Outage / below-2-Mbps share along the aisle:\n"
             + ot.pivot(index="channel", columns="env", values="outage_share").loc[CHANNELS].round(3).to_string())
    L.append("")
    for ch, g in df.groupby("channel", sort=False):
        L.append(f"{ch:14s} RQ1 reading-vs-map {g.rq1_reading_vs_map_pct.min():+.2f}% .. {g.rq1_reading_vs_map_pct.max():+.2f}%"
                 f" (>=1% with CI excluding <1%: {int(((g.rq1_reading_vs_map_pct - g.rq1_ci_pct) >= 1).sum())}/{len(g)});"
                 f" network value {g.network_value_pct.min():+.2f}% .. {g.network_value_pct.max():+.2f}%")
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"nist_sites_5g": NIST_SITES_5G, "tuning_seeds": TUNING_SEEDS, "eval_seeds": EVAL_SEEDS,
                          "source": "Candell et al., NIST TN 1951 (2017), Table 4.1, doi:10.6028/NIST.TN.1951"},
                   git_at_start=git0)


if __name__ == "__main__":
    main()
