"""Scenario grid, statistics and the fluid-mix reference (P0-4, P0-5).

Seeds: tuning 0-29, evaluation 30-59 (docs/objective.md Sec. 5-6).
Policies are selected on tuning seeds and reported on evaluation seeds.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, replace

import numpy as np
import pandas as pd
from scipy import stats

from sim.params import with_values
from sim.policies import Policy, all_codes, canonical
from sim.shift import Scenario, ShiftResult, make_scenario, make_world, simulate

TUNING_SEEDS = list(range(0, 30))
EVAL_SEEDS = list(range(30, 60))

PROFILES = ("industrial", "light")
ENVS = ("end-ap", "mid-ap", "two-ap")
OBJECTS = ("household", "adversarial", "measured")   # measured: P1-2, sim/params.py MEASURED
BUDGETS = ((8.0, 1.0), (6.0, 1.0), (4.5, 1.0), (4.0, 1.0), (2.0, 0.5))

THETAS = (0.2, 0.3, 0.5)
RATE_THRS = (0.42, 2.0, 10.0)     # 0.42 Mbps = R* from the 1.0 s latency cap (objective.md Sec. 2)
PRACTICAL = 0.01                  # 1% practical-significance threshold
CAP_SHARE = 0.05                  # p95 latency <= cap  <=>  <= 5% of attempts over the cap


def scenario_grid() -> list[Scenario]:
    return [make_scenario(p, e, o, T, s0)
            for p, e, o, (T, s0) in itertools.product(PROFILES, ENVS, OBJECTS, BUDGETS)]


# ------------------------------------------------------------- policy sets

def table_policies(thetas=THETAS, thrs=RATE_THRS) -> list[Policy]:
    """All 81 tables x threshold grid, deduplicated by behaviour."""
    out = [Policy(code=c, theta=th, rate_thr_mbps=r)
           for c in all_codes() for th in thetas for r in thrs]
    return canonical(out)


def pacing_policies(thrs=RATE_THRS) -> list[Policy]:
    return canonical([Policy(code=c, battery="pacing", rate_thr_mbps=r)
                      for c in all_codes() if c[:2] != c[2:] for r in thrs])


def map_policies(thetas=THETAS, thrs=RATE_THRS) -> list[Policy]:
    return canonical([Policy(code=c, network="map", theta=th, rate_thr_mbps=r)
                      for c in all_codes() if not (c[0] == c[1] and c[2] == c[3])
                      for th in thetas for r in thrs])


ORACLE_GRID = (0.0, 1.0, 3.0, 10.0, 30.0)


def oracle_policies() -> list[Policy]:
    return [Policy(kind="oracle", mu=m, nu=n) for m in ORACLE_GRID for n in ORACLE_GRID]


def unlimited(scn: Scenario) -> Scenario:
    """Same scenario with a battery that never binds (for long-run rates)."""
    return replace(scn, profile=with_values(scn.profile, capacity_j=1e12))


# --------------------------------------------------------------- statistics

def t_ci(x) -> tuple[float, float]:
    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 2:
        return float(x.mean()), float("nan")
    return float(x.mean()), float(stats.t.ppf(0.975, n - 1) * x.std(ddof=1) / np.sqrt(n))


def wilson_ci(successes: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    """Wilson score 95% interval for a binomial proportion (P1-2)."""
    if n == 0:
        return float("nan"), float("nan")
    ph = successes / n
    den = 1 + z * z / n
    centre = (ph + z * z / (2 * n)) / den
    half = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return float(max(0.0, centre - half)), float(min(1.0, centre + half))


def paired(a, b) -> dict:
    """Paired comparison of per-seed values a - b."""
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    mean, hw = t_ci(d)
    n = len(d)
    sd = d.std(ddof=1)
    t = mean / (sd / np.sqrt(n)) if sd > 0 else (np.inf if mean > 0 else (-np.inf if mean < 0 else 0.0))
    p_one = float(stats.t.sf(t, n - 1)) if np.isfinite(t) else (0.0 if t > 0 else 1.0)
    return {"diff": mean, "ci_low": mean - hw, "ci_high": mean + hw, "p_greater": p_one, "n": n}


def holm(pvals: dict[str, float], alpha=0.05) -> dict[str, bool]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, stop = len(items), {}, False
    for k, (name, p) in enumerate(items):
        ok = (not stop) and p <= alpha / (m - k)
        if not ok:
            stop = True
        out[name] = ok
    return out


# ------------------------------------------------------------- per policy

def per_seed(res: ShiftResult, col="n_delivered") -> np.ndarray:
    """(n_policies, n_seeds) array of a run column, seeds in res.seeds order."""
    P, S = len(res.policies), len(res.seeds)
    return np.asarray(res.runs[col], dtype=float).reshape(P, S)


def feasible(res: ShiftResult) -> np.ndarray:
    return res.pooled_exceed_share() <= CAP_SHARE


# ---------------------------------------------------------- fluid mix (O3)

@dataclass
class Regime:
    regime: int                 # 1 time-bound, 2 energy-bound, 3 marginal
    fast: str
    lean: str
    o3_items: float
    fast_items: float
    lean_items: float
    best_single: str
    best_single_items: float
    mix_gain_pct: float         # (O3 - best single battery-blind policy) / best single: the most
                                # a battery bit can add in the fluid limit (objective.md Prop. 2)
    fast_lean_gap_pct: float    # |fast - lean| items in this scenario, % of the smaller


def fluid_regime(rates: pd.DataFrame, T: float, E0: float) -> Regime:
    """rates: rows = feasible battery-blind policies, columns per_s, per_j."""
    r = rates
    fast = r.per_s.idxmax()
    lean = r.per_j.idxmax()

    def single(k):
        return min(T * r.per_s[k], E0 * r.per_j[k])

    singles = {k: single(k) for k in r.index}
    best_k = max(singles, key=singles.get)
    best = singles[best_k]
    for i, j in itertools.combinations(r.index, 2):
        A = np.array([[1 / r.per_j[i], 1 / r.per_j[j]], [1 / r.per_s[i], 1 / r.per_s[j]]])
        try:
            n = np.linalg.solve(A, [E0, T])
        except np.linalg.LinAlgError:
            continue
        if (n >= 0).all():
            best = max(best, float(n.sum()))
    f_items, l_items = single(fast), single(lean)
    if E0 >= T * r.per_s[fast] / r.per_j[fast]:
        reg = 1
    elif E0 * r.per_j[lean] / r.per_s[lean] <= T:
        reg = 2
    else:
        reg = 3
    lo = min(f_items, l_items)
    return Regime(reg, fast, lean, best, f_items, l_items, best_k, singles[best_k],
                  100.0 * (best - singles[best_k]) / singles[best_k], 100.0 * abs(f_items - l_items) / lo)


def long_run_rates(scn: Scenario, policies: list[Policy], seeds) -> tuple[pd.DataFrame, ShiftResult]:
    """Deliveries per second and per joule of each policy with an unlimited battery."""
    u = unlimited(scn)
    res = simulate(u, policies, seeds, make_world(u, seeds))
    d = per_seed(res).sum(axis=1)
    e = per_seed(res, "energy_total_j").sum(axis=1)
    t = per_seed(res, "end_time_s").sum(axis=1)
    df = pd.DataFrame({"per_s": d / t, "per_j": d / e, "feasible": feasible(res)},
                      index=[p.policy_id for p in policies])
    return df, res
