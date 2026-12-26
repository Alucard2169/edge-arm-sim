"""Phase 8, Part 1 input: upload goodput distribution of the frozen Phase I link model (calculation only).

Frozen code, imported and not changed: sim/radio.py World.rate_mbps (3GPP TR 38.901 InF-DL path loss bounded by
InF-LOS, 7.2 dB shadowing with spatial and temporal AR(1) parts, 802.11ac VHT20 1SS MCS table, goodput = PHY x 0.65
[mac_efficiency, an assumption in sim/params.py]). The pilot's frozen radio scenario is mid-AP, 3GPP InF
(scripts/q3_pilot_shift.scenario). Rates are sampled at every pick station along the 100 m aisle, every 5 s over an
8 h shift, for 30 seeds, with uniform weight (each station is visited equally often in the ping-pong route).

Usage: python -m scripts.p8_link_rates [--out results/phase8/link_rates.json]
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from sim.params import ENVIRONMENTS, RadioParams
from sim.radio import World


def rates(env_name, seeds=range(30), shift_s=8 * 3600.0, dt=5.0):
    from scripts.q8_crop_wall_trials import pace
    env = ENVIRONMENTS[env_name]
    n_st = int(env.route_len_m // env.station_spacing_m)
    st = env.station_spacing_m / 2 + env.station_spacing_m * np.arange(n_st)
    out = []
    for s in seeds:
        pace()
        w = World(env, RadioParams(), [s], shift_s + 600.0, 4, 3, tag="")
        tt = np.arange(0.0, shift_s, dt)
        X, Tm = np.meshgrid(st, tt)
        r = w.rate_mbps(np.zeros(X.size, dtype=np.int64), X.ravel(), Tm.ravel())
        out.append(r)
    return np.concatenate(out)


def summary(r):
    q = lambda p: float(np.percentile(r, p))  # noqa: E731
    return {"n": int(r.size), "median_mbps": q(50), "p5_mbps": q(5), "p1_mbps": q(1), "p25_mbps": q(25),
            "p75_mbps": q(75), "max_mbps": float(r.max()), "share_zero": float(np.mean(r <= 0)),
            "share_below_10": float(np.mean(r < 10.0)), "mean_mbps": float(r.mean())}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/phase8/link_rates.json")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    res = {"note": __doc__.splitlines()[0], "goodput_levels_mbps": sorted(set(
        (np.asarray(RadioParams().phy_mbps.value) * RadioParams().mac_efficiency.value).round(3).tolist()))}
    for env in ("mid-ap", "end-ap", "two-ap"):
        res[env] = summary(rates(env))
        print(env, json.dumps(res[env]))
    json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
