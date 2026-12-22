"""Q2 v2: power recheck with estimator diagnostics (Phase 2 pre-registration v0.2) [calc].

Why v2: the owner noted that the v1 table (scripts/q2_power.py) reported
power 0.99 for a 6.9% gain with a 6.0-point half-width, which a calibrated
interval cannot give. v1 re-selected the policies inside every bootstrap
replicate and read percentile intervals; this script measures what that
does and compares interval methods.

Same generative planning model as v1 (imported). New in v2:
- comparisons: E_after vs R (edge model after a failure), E_all vs R (edge
  model on every attempt where the link is up), E_after vs E_all, R vs HHH;
- conservative comparator: best R on the evaluation half;
- for every simulated pilot: point estimate (evaluation placements only),
  the *realised* truth (true population value of the policies the pilot
  selected) and the *optimal* truth (best policies under the true model);
- three intervals: 'full' bootstrap percentile (v1 method: re-select in each
  replicate), 'basic' (reverse percentile of the same replicates), and
  'cond' (policies fixed at the pilot's selection, resample objects and
  evaluation placements only);
- coverage of realised and optimal truth, estimate SD, bias, half-widths;
- power: 3% test (estimate >= 3% and Holm-worst-case 97.5% lower bound > 0),
  gate rule (97.5% lower bound > 3%), absence rule (97.5% upper bound < 3%);
- which R policy is best in the true population under each guardrail baseline.

Placement split as pre-registered: the first m/2 placements of each object
are the selection half, the last m/2 the evaluation half.

Usage: python -m scripts.q2_power_v2 --out results/q2-power-v2 [--reps 100 --boot 200]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

from scripts import q2_power as v1
from scripts.q2_power import ONROBOT, OPTS, STOP, TRAVEL_S, cool_down, measure, thermal_wait, true_probs

U_LINK = 0.9
T_SUCC = 12.0     # successful attempt: full arm cycle [Phase 1 Table 3.3]
T_FAIL = 12.0     # failed attempt; the pilot measures it (pre-registration item 7); --t-fail for sensitivity


def iph(S, A):
    """Items per hour with separate durations for successful (S per item) and failed (A - S) attempts.
    With T_FAIL == T_SUCC this equals scripts.q2_power.iph."""
    return 3600 * S / (TRAVEL_S + T_SUCC * S + T_FAIL * (A - S))
NR = len(ONROBOT)
EAFTER = [(k, ee) for k in range(NR) for ee in (0, 1)]
EALL = [(k, mode) for k in range(NR) for mode in (1, 2, 3)]
IR = np.arange(NR)
IA = NR + np.arange(len(EAFTER))
IL = NR + len(EAFTER) + np.arange(len(EALL))
REF = ONROBOT.index((0, 0, 0))
GUARD = 0.01


def name(k):
    f, o2, o3 = ONROBOT[k]
    s = "HL"[f]
    for o in (o2, o3):
        if o != STOP:
            s += OPTS[o].replace("m", "m")
    return s


def policy_SA(p1, p2, p3, e1, e):
    """(n, P) arrays of S and A for R (42), E_after (84) and E_all (126)."""
    n = p1.shape[0]
    S = np.zeros((n, NR + len(EAFTER) + len(EALL)))
    A = np.zeros_like(S)
    for j, (f, o2, o3) in enumerate(ONROBOT):
        a1 = p1[:, f]
        s, a = a1.copy(), np.ones(n)
        if o2 != STOP:
            b = p2[:, f, o2]
            s += (1 - a1) * b
            a += 1 - a1
            if o3 != STOP:
                c = p3[:, f, o2, o3]
                s += (1 - a1) * (1 - b) * c
                a += (1 - a1) * (1 - b)
        S[:, j], A[:, j] = s, a
    for j, (k, ee) in enumerate(EAFTER):
        a1 = p1[:, ONROBOT[k][0]]
        SE = a1 + (1 - a1) * e + (1 - a1) * (1 - e) * e * ee
        AE = 1 + (1 - a1) + (1 - a1) * (1 - e) * ee
        S[:, IA[j]] = U_LINK * SE + (1 - U_LINK) * S[:, k]
        A[:, IA[j]] = U_LINK * AE + (1 - U_LINK) * A[:, k]
    for j, (k, mode) in enumerate(EALL):
        SE = e1 + (mode >= 2) * (1 - e1) * e + (mode >= 3) * (1 - e1) * (1 - e) * e
        AE = 1 + (mode >= 2) * (1 - e1) + (mode >= 3) * (1 - e1) * (1 - e)
        S[:, IL[j]] = U_LINK * SE + (1 - U_LINK) * S[:, k]
        A[:, IL[j]] = U_LINK * AE + (1 - U_LINK) * A[:, k]
    return S, A


def select(s, a):
    """Indices chosen from mean S and A vectors, with the pre-registered guardrails."""
    v = iph(s, a)
    ab = 1 - s
    r = IR[np.argmax(np.where(ab[IR] <= ab[REF] + GUARD, v[IR], -np.inf))]
    qa = IA[np.argmax(np.where(ab[IA] <= ab[r] + GUARD, v[IA], -np.inf))]
    ql = IL[np.argmax(np.where(ab[IL] <= ab[r] + GUARD, v[IL], -np.inf))]
    return r, qa, ql


def gains(s, a, r, qa, ql, r_cons=None):
    v = iph(s, a)
    out = {"after_vs_R": v[qa] / v[r] - 1, "all_vs_R": v[ql] / v[r] - 1, "after_vs_all": v[qa] / v[ql] - 1,
           "R_vs_HHH": v[r] / v[REF] - 1,
           "guard_after_vs_all": (1 - s[qa]) - (1 - s[ql])}
    if r_cons is not None:
        out["after_vs_Rcons"] = v[qa] / v[r_cons] - 1
    return out


def best_R_on(s, a):
    v, ab = iph(s, a), 1 - s
    return IR[np.argmax(np.where(ab[IR] <= ab[REF] + GUARD, v[IR], -np.inf))]


KEYS = ["after_vs_R", "all_vs_R", "after_vs_all", "R_vs_HHH"]


def run_config(K, m, rho, e1, e, sig_u, sig_v, reps, B, seed):
    v1.SIG_U, v1.SIG_V = sig_u, sig_v
    rng = np.random.default_rng(seed)
    h = m // 2
    # truth population: all placements; policy means
    _, tp1, tp2, tp3 = true_probs(rng, 2000, 20, rho)
    tS, tA = policy_SA(tp1, tp2, tp3, e1, e)
    st, at = tS.mean(0), tA.mean(0)
    opt = gains(st, at, *select(st, at))
    # guardrail-baseline sensitivity in the truth population
    vt, abt = iph(st, at), 1 - st
    base = {"none": np.inf, "HHH": abt[REF], "H (cap 1)": abt[ONROBOT.index((0, STOP, STOP))],
            "LLL": abt[ONROBOT.index((1, 1, 1))], "HLH": abt[ONROBOT.index((0, 1, 0))]}
    guard = {}
    for bname, b in base.items():
        k = IR[np.argmax(np.where(abt[IR] <= b + GUARD, vt[IR], -np.inf))]
        guard[bname] = {"policy": name(k), "items_per_hour": float(vt[k]), "abandoned": float(abt[k])}
    rows = []
    for _ in range(reps):
        cool_down()
        obj, p1, p2, p3 = true_probs(rng, K, m, rho)
        h1, h2, h3, _ = measure(rng, p1, p2, p3, 4, 4, 2)
        S, A = policy_SA(h1, h2, h3, e1, e)
        sel = (np.arange(K)[:, None] * m + np.arange(h)[None, :]).ravel()
        ev = (np.arange(K)[:, None] * m + h + np.arange(h)[None, :]).ravel()
        r, qa, ql = select(S[sel].mean(0), A[sel].mean(0))
        rc = best_R_on(S[ev].mean(0), A[ev].mean(0))
        est = gains(S[ev].mean(0), A[ev].mean(0), r, qa, ql, rc)
        real = gains(st, at, r, qa, ql)
        full, cond = {k: [] for k in KEYS}, {k: [] for k in KEYS}
        for _ in range(B):
            picks = rng.integers(0, K, K)
            bs = ((picks * m)[:, None] + rng.integers(0, h, (K, h))).ravel()
            be = ((picks * m + h)[:, None] + rng.integers(0, h, (K, h))).ravel()
            se, ae = S[be].mean(0), A[be].mean(0)
            g_full = gains(se, ae, *select(S[bs].mean(0), A[bs].mean(0)))
            g_cond = gains(se, ae, r, qa, ql)
            for k in KEYS:
                full[k].append(g_full[k])
                cond[k].append(g_cond[k])
        row = {"est": est, "real": real}
        for k in KEYS:
            f, c = np.array(full[k]), np.array(cond[k])
            pf = np.percentile(f, [1.25, 2.5, 97.5, 98.75])
            pc = np.percentile(c, [1.25, 2.5, 97.5, 98.75])
            g = est[k]
            row[k] = {"full": pf.tolist(), "basic": [2 * g - pf[3], 2 * g - pf[2], 2 * g - pf[1], 2 * g - pf[0]],
                      "cond": pc.tolist()}
        rows.append(row)
    out = {"K": K, "m": m, "rho": rho, "e1": e1, "e": e, "sig_u": sig_u, "sig_v": sig_v, "reps": reps, "boot": B,
           "optimal_truth": {k: float(opt[k]) for k in KEYS}, "guardrail_baselines_truth": guard}
    for k in KEYS:
        est_k = np.array([rw["est"][k] for rw in rows])
        real_k = np.array([rw["real"][k] for rw in rows])
        d = {"est_mean": est_k.mean(), "est_sd": est_k.std(ddof=1), "realised_mean": real_k.mean(),
             "bias_vs_realised": (est_k - real_k).mean(), "bias_vs_optimal": est_k.mean() - opt[k]}
        for meth in ("full", "basic", "cond"):
            iv = np.array([rw[k][meth] for rw in rows])     # cols: lo97.5, lo95, hi95, hi97.5
            d[meth] = {"halfwidth95": float(((iv[:, 2] - iv[:, 1]) / 2).mean()),
                       "lower_dist95": float((est_k - iv[:, 1]).mean()), "upper_dist95": float((iv[:, 2] - est_k).mean()),
                       "lower_dist975": float((est_k - iv[:, 0]).mean()),
                       "cover95_realised": float(((iv[:, 1] <= real_k) & (real_k <= iv[:, 2])).mean()),
                       "cover95_optimal": float(((iv[:, 1] <= opt[k]) & (opt[k] <= iv[:, 2])).mean()),
                       "power_3pct_test": float(((est_k >= 0.03) & (iv[:, 0] > 0)).mean()),
                       "p_lb975_gt3": float((iv[:, 0] > 0.03).mean()),
                       "p_ub975_lt3": float((iv[:, 3] < 0.03).mean())}
        out[k] = {kk: (float(vv) if not isinstance(vv, dict) else vv) for kk, vv in d.items()}
    cons = np.array([rw["est"]["after_vs_Rcons"] for rw in rows])
    out["conservative_check"] = {"est_mean": float(cons.mean()), "p_ge_3pct": float((cons >= 0.03).mean())}
    gd = np.array([rw["est"]["guard_after_vs_all"] for rw in rows])
    out["guard_after_vs_all_pass"] = float((gd <= GUARD).mean())
    return out


CASES = [  # (label, K, m, rho, e1, e, sig_u, sig_v)
    ("ceiling, scene difficulty only", 48, 10, 0.0, 0.975, 0.975, 1.0, 0.5),
    ("ceiling, strong repeats", 48, 10, 0.6, 0.975, 0.975, 1.0, 0.5),
    ("ceiling, Phase 1 model right", 48, 10, 0.0, 0.975, 0.975, 0.0, 0.0),
    ("real e=0.7, strong repeats", 48, 10, 0.6, 0.7, 0.7, 1.0, 0.5),
    ("real e=0.6, strong repeats", 48, 10, 0.6, 0.6, 0.6, 1.0, 0.5),
    ("real e=0.45, strong repeats", 48, 10, 0.6, 0.45, 0.45, 1.0, 0.5),
    ("real e=0.3, scene difficulty only", 48, 10, 0.0, 0.3, 0.3, 1.0, 0.5),
    ("real e=0.6, strong repeats", 24, 20, 0.6, 0.6, 0.6, 1.0, 0.5),
    ("ceiling, strong repeats", 24, 20, 0.6, 0.975, 0.975, 1.0, 0.5),
    ("real e=0.5, strong repeats", 48, 10, 0.6, 0.5, 0.5, 1.0, 0.5),     # added for the detectable gain
    ("real e=0.55, strong repeats", 48, 10, 0.6, 0.55, 0.55, 1.0, 0.5),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--boot", type=int, default=200)
    ap.add_argument("--t-fail", type=float, default=12.0)
    ap.add_argument("--cases", default="all", help="'all' or comma-separated case indices")
    a = ap.parse_args()
    global T_FAIL
    T_FAIL = a.t_fail
    os.makedirs(a.out, exist_ok=True)
    jl = f"{a.out}/power_v2.jsonl" if a.t_fail == 12.0 else f"{a.out}/power_v2_tfail{a.t_fail:g}.jsonl"
    done = {(d["label"], d["K"], d["m"]) for d in map(json.loads, open(jl))} if os.path.exists(jl) else set()
    t0 = time.time()
    for i, (label, K, m, rho, e1, e, su, sv) in enumerate(CASES):
        if a.cases != "all" and str(i) not in a.cases.split(","):
            continue
        if (label, K, m) in done:
            continue
        waited, tc = thermal_wait(limit_c=75.0)
        t1 = time.time()
        r = run_config(K, m, rho, e1, e, su, sv, a.reps, a.boot, seed=7000 + i)
        r.update({"label": label, "t_fail": T_FAIL, "piece_s": round(time.time() - t1, 1), "thermal_wait_s": waited, "tctl_at_start": tc})
        open(jl, "a").write(json.dumps(r) + "\n")
        print(label, K, m, f"after_vs_R est {r['after_vs_R']['est_mean']:+.3f} sd {r['after_vs_R']['est_sd']:.3f}",
              f"[{time.time() - t0:.0f}s]", flush=True)


if __name__ == "__main__":
    main()
