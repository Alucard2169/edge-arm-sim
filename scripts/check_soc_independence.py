"""Numerical check of Proposition 1 in docs/objective.md.

Claim: if per-attempt energy and success do not depend on state of
charge, and the objective is items delivered per charge (run until
the battery is empty, no time limit), then the best 2x2 rule table
ignores the battery bit: its High row equals its Low row.

This runs all 3^4 = 81 tables under the current sweep model (15 J
battery, inference-only energy) until depletion, and reports the
ranking. It uses only existing sim/ classes; no model is changed.

Table codes list the path for the cells in this order:
    (High, Bad) (High, Good) (Low, Bad) (Low, Good)
with L = light-local, H = heavy-local, O = offload. The thesis rule
is HHLO.

Usage:
    python -m scripts.check_soc_independence [--seeds 10] [--output FILE]
"""

from __future__ import annotations

import argparse
import datetime
import itertools
import os

import numpy as np

from scripts import s9_sweep as sw
from sim.battery import Battery, BatteryConfig
from sim.metrics import write_manifest
from sim.decision import HEAVY_LOCAL, LIGHT_LOCAL, OFFLOAD, Decision, DecisionConfig
from sim.network import NetworkChannel, NetworkConfig
from sim.paths import (
    HeavyLocal, HeavyLocalConfig,
    LightLocal, LightLocalConfig,
    Offload, OffloadConfig,
)

CELLS = [(False, False), (False, True), (True, False), (True, True)]
CODE = {"L": LIGHT_LOCAL, "H": HEAVY_LOCAL, "O": OFFLOAD}
MAX_ATTEMPTS = 50_000   # safety cap; no table reaches it at 15 J


def table_from_code(code: str) -> dict[tuple[bool, bool], str]:
    return {cell: CODE[c] for cell, c in zip(CELLS, code)}


def items_per_charge(code: str, bs_xy, seed_idx: int) -> tuple[int, int]:
    seed = sw._stable_seed(f"1.0|{bs_xy}|{seed_idx}")
    battery = Battery(BatteryConfig(capacity_j=sw.SWEEP_BATTERY_CAPACITY_J,
                                    soc_initial=1.0,
                                    soc_low_threshold=sw.SWEEP_SOC_LOW_THRESHOLD))
    network = NetworkChannel(NetworkConfig(basestation_xy=bs_xy, seed=seed))
    decision = Decision(DecisionConfig(rule_table=table_from_code(code)))
    paths = {
        LIGHT_LOCAL: LightLocal(LightLocalConfig(seed=seed + 1)),
        HEAVY_LOCAL: HeavyLocal(HeavyLocalConfig(seed=seed + 2)),
        OFFLOAD: Offload(OffloadConfig(seed=seed + 3)),
    }
    delivered = attempts = 0
    t = 0.0
    while not battery.is_depleted() and attempts < MAX_ATTEMPTS:
        oc = sw.simulate_cycle(attempts, t, sw.DECISION_AGV_XY, battery,
                               network, decision, paths)
        delivered += oc.physically_delivered
        attempts += 1
        t = oc.finished_at_s
    return delivered, attempts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--output", default=None, help="also write the report here")
    args = ap.parse_args()
    started_at = datetime.datetime.now(datetime.timezone.utc)

    bs_positions = [(0.0, 2.0), (0.0, 5.0), (0.0, 10.0), (0.0, 20.0)]
    codes = ["".join(c) for c in itertools.product("LHO", repeat=4)]
    lines: list[str] = []

    def out(s: str = "") -> None:
        print(s)
        lines.append(s)

    out(f"Items delivered per 15 J charge, run to depletion, {args.seeds} seeds, SoC 1.0")
    out("Table code order: (High,Bad) (High,Good) (Low,Bad) (Low,Good)")
    for bs in bs_positions:
        res = {}
        for code in codes:
            vals = [items_per_charge(code, bs, k)[0] for k in range(args.seeds)]
            res[code] = (float(np.mean(vals)), 1.96 * float(np.std(vals, ddof=1)) / np.sqrt(len(vals)))
        ranked = sorted(res, key=lambda c: -res[c][0])
        rank_rule = ranked.index("HHLO") + 1
        best = ranked[0]
        out()
        out(f"Base station {bs}:")
        for c in ranked[:5]:
            tag = "  battery-blind" if c[:2] == c[2:] else ""
            out(f"  {c}  {res[c][0]:8.1f} ± {res[c][1]:6.1f}{tag}")
        out(f"  best table is battery-blind: {best[:2] == best[2:]}")
        out(f"  rule HHLO: rank {rank_rule}/81, {res['HHLO'][0]:.1f} ± {res['HHLO'][1]:.1f}")

    if args.output:
        with open(args.output, "w") as f:
            f.write("\n".join(lines) + "\n")
        write_manifest(
            os.path.splitext(args.output)[0] + ".manifest.json",
            args=vars(args),
            started_at=started_at,
            outputs=[args.output],
            extra={"tables": codes, "basestation_xy": bs_positions,
                   "sweep_constants": {
                       "SWEEP_BATTERY_CAPACITY_J": sw.SWEEP_BATTERY_CAPACITY_J,
                       "SWEEP_SOC_LOW_THRESHOLD": sw.SWEEP_SOC_LOW_THRESHOLD,
                       "DECISION_AGV_XY": sw.DECISION_AGV_XY}},
        )


if __name__ == "__main__":
    main()
