"""Disturbance cases for the headroom check (docs/phase3-headroom/stop_rule.md, section 3)."""
from __future__ import annotations

from functools import lru_cache

import numpy as np

from scripts.phase3.fleet_sim import T_SHIFT, N_ZONES, stream

MASTER = 20261225
L_VALUES = (10.0, 60.0, 300.0, 900.0, 3600.0)
SHARES = (0.001, 0.01, 0.05, 0.10)
EXTRA = (3600.0, 0.125)           # one 60-min outage: no listed share fits one (owner's grid), added and flagged
SPIKE_LEN = 1800.0
TAUS = (5.0, 30.0, 60.0)
QS = (1, 2, 3, 5, 8)
QS_LONG = (16, 32)                # descriptive check only
FLEETS = (4, 8, 16)
LOADS = (0.60, 0.80, 0.95, "full")
DEADLINES = (900.0, 1800.0, 3600.0)

SEED_SETS = {
    "calib": (0, tuple(range(100, 110))),
    "tune": (1, tuple(range(1000, 1010))),
    "test": (2, tuple(range(2000, 2030))),
}
STREAM = {"B": 0, "K": 1, "WP": 2, "WA": 3, "S": 4}


def share_code(share: float) -> int:
    return int(round(share * 10000))


def combos():
    """(L, share, k, extra) for every possible combination: one whole outage must fit in the share."""
    out = []
    for L in L_VALUES:
        for sh in SHARES:
            if L <= sh * T_SHIFT + 1e-9:
                out.append((L, sh, int(round(sh * T_SHIFT / L)), False))
    L, sh = EXTRA
    out.append((L, sh, 1, True))
    return out


def types_for(load):
    base = ["B", "K", "WP", "WA", "ALL"]
    return base if load == "full" else base[:1] + ["S2", "S3"] + base[1:]


@lru_cache(maxsize=None)
def _start_table(set_name: str, stream_id: int, L: float, sc: int, k: int):
    """Stratified starts: slot i of width T/k; seed j of N gets fraction (perm_i[j] + u_ij) / N of the free part."""
    set_id, seeds = SEED_SETS[set_name]
    N = len(seeds)
    rng = stream([MASTER, set_id, stream_id, int(L), sc, k])
    w = T_SHIFT / k
    free = w - L
    tab = np.empty((N, k))
    for i in range(k):
        perm = rng.permutation(N)
        u = rng.random(N)
        tab[:, i] = i * w + free * (perm + u) / N
    return tab


def starts(set_name, seed, stream_name, L, share, k):
    _, seeds = SEED_SETS[set_name]
    j = seeds.index(seed)
    return _start_table(set_name, STREAM[stream_name], float(L), share_code(share), int(k))[j]


def spike_start(set_name, seed):
    return float(starts(set_name, seed, "S", SPIKE_LEN, 1.0, 1)[0])


def build_events(dtype, L, share, k, set_name, seed, n):
    """Returns (events, spike multiplier or None). Events: (kind, start, end, arg)."""
    ev = []
    sc = share_code(share)

    def add(kind):
        s = starts(set_name, seed, kind, L, share, k)
        if kind == "B":
            args = stream([seed, 7, n, int(L), sc, k]).integers(0, n, size=k)
        elif kind == "WP":
            args = stream([seed, 8, int(L), sc, k]).integers(0, N_ZONES, size=k)
        else:
            args = np.zeros(k, dtype=int)
        for si, a in zip(s, args):
            ev.append((kind, float(si), float(si) + L, int(a)))

    spike = None
    if dtype in ("B", "K", "WP", "WA"):
        add(dtype)
    elif dtype == "ALL":
        add("B")
        add("K")
        add("WP")
        spike = 3
    elif dtype in ("S2", "S3"):
        spike = int(dtype[1])
    elif dtype == "NONE":
        pass
    else:
        raise ValueError(dtype)
    ev.sort(key=lambda e: (e[1], e[0]))
    return ev, spike


def event_windows(dtype, events, set_name, seed, spike, L=None):
    """All disturbance windows (start, end, kind) for per-outage measures, including the spike."""
    w = [(e[1], e[2], e[0]) for e in events]
    if spike is not None:
        s = spike_start(set_name, seed)
        w.append((s, s + SPIKE_LEN, f"S{spike}"))
    w.sort()
    return w
