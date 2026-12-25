"""Saturation throughput mu_n (orders/s) of n robots with no disturbance, at full load, on calibration seeds 100-109.
Load rho means orders arrive at rho * mu_n. Writes results/phase3-headroom/calibration.json."""
from __future__ import annotations

import json
import os

import numpy as np

from scripts.phase3 import fleet_sim as F
from scripts.phase3 import scenarios as S
from scripts.phase3.pacing import pace


def main():
    out = {"mu_orders_per_s": {}, "per_seed": {}, "items_per_shift_full": {}, "seeds": list(S.SEED_SETS["calib"][1])}
    for n_idx, n in enumerate(S.FLEETS):
        mus, items = [], []
        for seed in S.SEED_SETS["calib"][1]:
            pace()
            od = F.merge(F.make_base(seed, n_idx, 3, None, full_load_n=n * 500), full_load=True)
            r = F.simulate(od, n, [], F.policy("C0"))
            mus.append(r.delivered / F.T_SHIFT)
            items.append(r.items)
        out["mu_orders_per_s"][str(n)] = float(np.mean(mus))
        out["per_seed"][str(n)] = mus
        out["items_per_shift_full"][str(n)] = float(np.mean(items))
        print(n, np.mean(mus), np.std(mus), np.mean(items))
    os.makedirs("results/phase3-headroom", exist_ok=True)
    json.dump(out, open("results/phase3-headroom/calibration.json", "w"), indent=1)


if __name__ == "__main__":
    main()
