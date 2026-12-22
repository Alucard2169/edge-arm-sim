"""Q2 v3: power for pre-registration v0.3 [calc].

Adds to v2 (scripts/q2_power_v2.py, same planning model and seeds scheme):
- Step 3 gate tested two ways in one Holm family of 4 (2 ways x 2 robots):
  (a) E_after vs R, (b) E_all vs R; each passes if its Holm-adjusted lower
  bound > 3% and its conservative check (vs the best R on the evaluation
  half) >= 3%. Gate passes if (a) or (b) passes.
- Step 4 families: H4 (E_after and E_all vs R) with 12 tests (3 models x 2
  robots x 2 ways); H5 (E_after vs E_all) with 6 tests; H2 with 2.
- Holm-adjusted bounds: read from the per-pilot 95% bootstrap interval by
  scaling its lower (upper) distance by z_{1-a/(2k)} / z_{0.975} (worst-case
  Holm step, k tests). The pilot itself uses percentile bounds with B = 10,000.
- Coverage of the realised truth at 95% for every confirmatory comparison
  under: 'cond' (primary), 'full' (v1 method), 'obj' (one-stage cluster
  bootstrap: resample objects, keep all their evaluation placements), and
  'cond97.5' (the cond 97.5% interval used as the 95% interval). H1: coverage
  of the 90% interval of d (failure-weighted same-model post-failure success
  minus first-attempt success, heavy network).
- Edge requests per delivered item for the selected E_after and E_all.

Usage: python -m scripts.q2_power_v3 --out results/q2-power-v3 [--reps 200 --boot 300]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
from scipy.stats import norm

from scripts import q2_power as v1
from scripts import q2_power_v2 as v2
from scripts.q2_power import ONROBOT, cool_down, measure, thermal_wait, true_probs
from scripts.q2_power_v2 import EAFTER, EALL, IA, IL, IR, REF, GUARD

Z975 = norm.ppf(0.975)
COMPS = ["after_vs_R", "all_vs_R", "after_vs_all", "R_vs_HHH"]


def zk(k):
    return norm.ppf(1 - 0.05 / (2 * k))


def requests(p1, e1, e):
    """Edge requests per item for each E_after and E_all policy, link-up items only weighted by U_LINK."""
    n = p1.shape[0]
    Q = np.zeros((n, len(EAFTER) + len(EALL)))
    for j, (k, ee) in enumerate(EAFTER):
        a1 = p1[:, ONROBOT[k][0]]
        Q[:, j] = v2.U_LINK * ((1 - a1) + (1 - a1) * (1 - e) * ee)
    for j, (k, mode) in enumerate(EALL):
        Q[:, len(EAFTER) + j] = v2.U_LINK * (1 + (mode >= 2) * (1 - e1) + (mode >= 3) * (1 - e1) * (1 - e))
    return Q


def all_gains(s, a, r, qa, ql, rc):
    g = v2.gains(s, a, r, qa, ql, rc)
    v = v2.iph(s, a)
    g["all_vs_Rcons"] = v[ql] / v[rc] - 1
    return g


def d_H(k1, h2, ix, R0=4):
    w = 1 - k1[ix, 0] / R0
    return (w * h2[ix, 0, 0]).sum() / max(w.sum(), 1e-9) - (k1[ix, 0] / R0).mean()


def _counts(idx, n):
    """(B, k) index array -> (B, n) count matrix."""
    B = idx.shape[0]
    flat = (idx + np.arange(B)[:, None] * n).ravel()
    return np.bincount(flat, minlength=B * n).reshape(B, n).astype(float)


def _select_v(s, a):
    """Vectorised v2.select over rows of (B, P) mean matrices."""
    v, ab = v2.iph(s, a), 1 - s
    rows = np.arange(s.shape[0])
    r = IR[np.argmax(np.where(ab[:, IR] <= ab[:, [REF]] + GUARD, v[:, IR], -np.inf), 1)]
    qa = IA[np.argmax(np.where(ab[:, IA] <= ab[rows, r][:, None] + GUARD, v[:, IA], -np.inf), 1)]
    ql = IL[np.argmax(np.where(ab[:, IL] <= ab[rows, r][:, None] + GUARD, v[:, IL], -np.inf), 1)]
    return r, qa, ql


def _gains_v(s, a, r, qa, ql):
    v = v2.iph(s, a)
    rows = np.arange(s.shape[0])
    vr, vqa, vql = v[rows, r], v[rows, qa], v[rows, ql]
    return {"after_vs_R": vqa / vr - 1, "all_vs_R": vql / vr - 1, "after_vs_all": vqa / vql - 1,
            "R_vs_HHH": vr / v[:, REF] - 1}


def run_config(K, m, rho, e1, e, sig_u, sig_v, reps, B, seed):
    v1.SIG_U, v1.SIG_V = sig_u, sig_v
    rng = np.random.default_rng(seed)
    h = m // 2
    n = K * m
    _, tp1, tp2, tp3 = true_probs(rng, 2000, 20, rho)
    tS, tA = v2.policy_SA(tp1, tp2, tp3, e1, e)
    st, at = tS.mean(0), tA.mean(0)
    tQ = requests(tp1, e1, e).mean(0)
    ropt, qaopt, qlopt = v2.select(st, at)
    opt = v2.gains(st, at, ropt, qaopt, qlopt)
    w_t = 1 - tp1[:, 0]
    d_true = (w_t * tp2[:, 0, 0]).sum() / w_t.sum() - tp1[:, 0].mean()
    req_opt = {"after": float(tQ[qaopt - IA[0]] / st[qaopt]), "all": float(tQ[qlopt - IA[0]] / st[qlopt])}
    recs = []
    for _ in range(reps):
        cool_down()
        obj, p1, p2, p3 = true_probs(rng, K, m, rho)
        h1, h2, h3, k1 = measure(rng, p1, p2, p3, 4, 4, 2)
        S, A = v2.policy_SA(h1, h2, h3, e1, e)
        Qr = requests(h1, e1, e)
        sel = (np.arange(K)[:, None] * m + np.arange(h)[None, :]).ravel()
        ev = (np.arange(K)[:, None] * m + h + np.arange(h)[None, :]).ravel()
        r, qa, ql = v2.select(S[sel].mean(0), A[sel].mean(0))
        se, ae = S[ev].mean(0), A[ev].mean(0)
        rc = v2.best_R_on(se, ae)
        est = all_gains(se, ae, r, qa, ql, rc)
        real = v2.gains(st, at, r, qa, ql)
        qe = Qr[ev].mean(0)
        req = {"after": qe[qa - IA[0]] / se[qa], "all": qe[ql - IA[0]] / se[ql]}
        # bootstrap index matrices (two-stage: objects, then placements within object)
        picks = rng.integers(0, K, (B, K))
        bs = (picks[:, :, None] * m + rng.integers(0, h, (B, K, h))).reshape(B, -1)
        be = (picks[:, :, None] * m + h + rng.integers(0, h, (B, K, h))).reshape(B, -1)
        bo = (picks[:, :, None] * m + h + np.arange(h)[None, None, :]).reshape(B, -1)
        ball = (picks[:, :, None] * m + rng.integers(0, m, (B, K, m))).reshape(B, -1)
        Ws, We, Wo, Wd = (_counts(x, n) for x in (bs, be, bo, ball))
        Ms_s, Ms_a = Ws @ S / bs.shape[1], Ws @ A / bs.shape[1]
        Me_s, Me_a = We @ S / be.shape[1], We @ A / be.shape[1]
        Mo_s, Mo_a = Wo @ S / bo.shape[1], Wo @ A / bo.shape[1]
        rep_ = lambda x: np.full(B, x)
        g_cond = _gains_v(Me_s, Me_a, rep_(r), rep_(qa), rep_(ql))
        g_full = _gains_v(Me_s, Me_a, *_select_v(Ms_s, Ms_a))
        g_obj = _gains_v(Mo_s, Mo_a, rep_(r), rep_(qa), rep_(ql))
        wd = 1 - k1[:, 0] / 4
        dboot = (Wd @ (wd * h2[:, 0, 0])) / np.maximum(Wd @ wd, 1e-9) - (Wd @ (k1[:, 0] / 4)) / ball.shape[1]
        rec = {"est": est, "real": real, "req": req, "d": d_H(k1, h2, np.arange(n))}
        for meth, g in (("cond", g_cond), ("full", g_full), ("obj", g_obj)):
            for k in COMPS:
                rec[(meth, k)] = np.percentile(g[k], [1.25, 2.5, 97.5, 98.75])
        rec["d_ci90"] = np.percentile(dboot, [5, 95])
        recs.append(rec)
    out = {"K": K, "m": m, "rho": rho, "e1": e1, "e": e, "sig_u": sig_u, "sig_v": sig_v, "reps": reps, "boot": B,
           "optimal_truth": {k: float(opt[k]) for k in COMPS}, "true_d_H": float(d_true),
           "requests_per_delivered_optimal": req_opt}
    est = {k: np.array([rc_["est"][k] for rc_ in recs]) for k in COMPS + ["after_vs_Rcons", "all_vs_Rcons"]}
    real = {k: np.array([rc_["real"][k] for rc_ in recs]) for k in COMPS}

    def bounds(meth, k, kk):
        iv = np.array([rc_[(meth, k)] for rc_ in recs])
        lo = est[k] - (est[k] - iv[:, 1]) * zk(kk) / Z975
        hi = est[k] + (iv[:, 2] - est[k]) * zk(kk) / Z975
        return lo, hi, iv

    cov = {}
    for k in COMPS:
        cov[k] = {}
        for meth in ("cond", "full", "obj"):
            _, _, iv = bounds(meth, k, 1)
            cov[k][meth] = float(((iv[:, 1] <= real[k]) & (real[k] <= iv[:, 2])).mean())
        _, _, iv = bounds("cond", k, 1)
        cov[k]["cond97.5"] = float(((iv[:, 0] <= real[k]) & (real[k] <= iv[:, 3])).mean())
        cov[k]["est_mean"], cov[k]["est_sd"] = float(est[k].mean()), float(est[k].std(ddof=1))
        cov[k]["optimal"] = float(opt[k])
    dci = np.array([rc_["d_ci90"] for rc_ in recs])
    cov["H1_d"] = {"cover90": float(((dci[:, 0] <= d_true) & (d_true <= dci[:, 1])).mean()),
                   "p_equivalent": float(((dci[:, 0] > -0.11) & (dci[:, 1] < 0.11)).mean()), "true_d": float(d_true)}
    out["coverage"] = cov
    def gate_and_step4(mult):
        """mult = 1: as pre-registered; mult = 2: coverage correction (alpha halved == Holm k doubled)."""
        la, ha, _ = bounds("cond", "after_vs_R", 4 * mult)
        ll, hl, _ = bounds("cond", "all_vs_R", 4 * mult)
        pa = (la > 0.03) & (est["after_vs_Rcons"] >= 0.03)
        pb = (ll > 0.03) & (est["all_vs_Rcons"] >= 0.03)
        gate = {"p_pass": float((pa | pb).mean()), "p_a": float(pa.mean()), "p_b": float(pb.mean()),
                "p_only_b": float((pb & ~pa).mean()),
                "p_stop_show_estar": float((~(pa | pb) & ((est["after_vs_R"] >= 0.03) | (est["all_vs_R"] >= 0.03))).mean()),
                "p_no_gain_both_ub_lt3": float(((ha < 0.03) & (hl < 0.03)).mean())}

        def test3(k, kk):
            lo, hi, _ = bounds("cond", k, kk * mult)
            return float(((est[k] >= 0.03) & (lo > 0)).mean()), float((hi < 0.03).mean())
        step4 = {"H4a_power_k12": test3("after_vs_R", 12)[0], "H4b_power_k12": test3("all_vs_R", 12)[0],
                 "H5_power_k6": test3("after_vs_all", 6)[0],
                 "H4a_ub_lt3_k12": test3("after_vs_R", 12)[1], "H4b_ub_lt3_k12": test3("all_vs_R", 12)[1],
                 "H2_power_k2": test3("R_vs_HHH", 2)[0], "H2_ub_lt3_k2": test3("R_vs_HHH", 2)[1],
                 "cons_after_ge3": float((est["after_vs_Rcons"] >= 0.03).mean()),
                 "cons_all_ge3": float((est["all_vs_Rcons"] >= 0.03).mean())}
        return gate, step4
    out["gate"], out["step4"] = gate_and_step4(1)
    out["gate_corrected"], out["step4_corrected"] = gate_and_step4(2)
    out["requests_per_delivered_est"] = {"after": float(np.mean([rc_["req"]["after"] for rc_ in recs])),
                                         "all": float(np.mean([rc_["req"]["all"] for rc_ in recs]))}
    return out


CASES = [c for c in v2.CASES if c[1] == 48]   # 48 x 10 only (design fixed)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--reps", type=int, default=200)
    ap.add_argument("--boot", type=int, default=300)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    jl = f"{a.out}/power_v3.jsonl"
    done = {d["label"] for d in map(json.loads, open(jl))} if os.path.exists(jl) else set()
    t0 = time.time()
    for i, (label, K, m, rho, e1, e, su, sv) in enumerate(CASES):
        if label in done:
            continue
        waited, tc = thermal_wait(limit_c=75.0)
        t1 = time.time()
        r = run_config(K, m, rho, e1, e, su, sv, a.reps, a.boot, seed=9000 + i)
        r.update({"label": label, "piece_s": round(time.time() - t1, 1), "thermal_wait_s": waited, "tctl_at_start": tc})
        open(jl, "a").write(json.dumps(r) + "\n")
        print(label, f"gate {r['gate']['p_pass']:.2f}", f"[{time.time() - t0:.0f}s]", flush=True)


if __name__ == "__main__":
    main()
