"""POST HOC (owner, 2026-12-26; branch phase2-time-check): one treatment for every MIXED RETRY, a retry by a different
method or location than the failed attempt (edge O after on-robot e, e after O, GG-CNN2 L after GR-ConvNet, ...).

MODELLING ASSUMPTION (applies to the frozen rule evaluation too): no trial ran a mixed retry. The frozen q10b shift
model gives a mixed retry at attempt k the retrying method's own attempt-k rate, measured after that method's own
failures. Unmeasured. Bracketed here:
  (a) as modelled: the retrying method's own retry rate (equals the frozen model exactly);
  (b) the retrying method's first-attempt rate;
  (c) the lower of the two methods' attempt-k retry rates (the outcome distribution of whichever has the lower success).
It applies to every policy that can mix: the rule's tables (O when the link is up, e or L when it is down), offloading
O (e on demand when down), outage-fallback candidates, and on-robot sequences such as e-L or e-L-L.

How: the frozen chain's state is (attempt k, link up/down), which does not record the previous attempt's method. Here
the state is (k, link now, link at the previous attempt), so the previous method act[(k-1, link then)] is known;
costs, link process, GPU modes and the q11e controller are copied from q11e evaluate_fixed unchanged. Under (a) this
chain equals evaluate_fixed exactly (checked for every policy used).

Reported, as the frozen rule comparison (q10b rule_comparison, re-run under each bracket): theta on the selection half,
the rule's table, the best fixed policy re-chosen on the selection half from the frozen candidates under the cap
(e-e-e awake + 1 point) and the latency limit; then on the evaluation half (8 h, 5 s outages, availability 0.5 / 0.75 /
0.95; objects resampled, B = 2,000, seed 20261224 + 13): rule vs best fixed, and rule vs two never-switching plans:
  robot e-e-e [prewake] (light; [awake] on the industrial robot, which has no GPU gating);
  edge only (owner): never runs on the robot; if the link is down when an attempt starts, the robot waits at the
  station until it returns, then offloads. Phase 8's outage-wait model (scripts/p8_d7.py 'Owait': the wait is charged
  at background power with the GPU asleep, it counts in that attempt's perception latency, and the attempt then starts
  with the link up), with the wait distribution of the link used here: the frozen two-state Markov link's remaining
  outage, exponential with mean D = 5 s (memoryless). Phase 8's D7 waits came from the Phase I radio trace, a different
  link, so they are not used at these availabilities. Checked against a Monte Carlo of the same plan.
  (A skip-on-outage version was never computed.)
Abandonment of each side, the cap, and the gain at equal abandonment (a side above the cap mixed in time shares with
e-e-e awake just enough to meet it) are beside every comparison.
Usage: python -m scripts.q11g_mixed_retry_bracket   Output: results/q11-time-check/mixed_retry_bracket.json
bracket_table() is reused by phase 9 with object-weighted counts.
"""
from __future__ import annotations

import json
import os

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
import scripts.q11e_prewake_fix as PF

OUT = "results/q11-time-check"
MODELS = ("A", "B0.64", "B1", "B1.5", "B2", "B2.571")
BRACKETS = ("a", "b", "c")
AV = ("0.5", "0.75", "0.95")
CONT = PF.CONT


def _rate(P, m, mprev, k, br):
    own = P[m][:, k, :]
    if k == 0 or mprev is None or mprev == m or br == "a":
        return own
    if br == "b":
        return P[m][:, 0, :]
    oth = P[mprev][:, k, :]
    return np.where((own[:, 0] <= oth[:, 0])[:, None], own, oth)


def evaluate_mixed(pol, P, c, t_type, mv_type, A=N.A_MAIN, D=N.D_MAIN, T=None, br="a"):
    """q11e evaluate_fixed with the state extended by the link state at the previous attempt; mixed retries per br.
    pol may carry "spec": True (q11b speculative wake for retries, as the cap-compliant pre-wake)."""
    spec = bool(pol.get("spec"))         # speculative wake for a possible on-robot retry (policy-aware q11b wake)
    Bn = next(iter(P.values())).shape[0]
    gpu = pol["gpu"]
    impl = gpu == "sleep_impl"            # q11e: GPU sleeps while offloading; the wake starts at an unforeseen drop
    if impl:
        gpu = "prewake" if c["gating"] else "awake"
        impl = bool(c["gating"])
    spec_all = gpu == "spec_all"        # cap-compliant pre-wake for a policy that may run on the robot at any attempt
    if spec_all:
        gpu = "prewake"
    act = pol["act"]
    can_h = lambda k: k < 3 and (PF._is_h(act.get((k, 0))) or PF._is_h(act.get((k, 1))))   # noqa: E731
    Pbg = c["P_bg"] + N.gpu_base(c, gpu)
    ctrl = bool(c["gating"] and gpu == "prewake")
    fw = PF._frozen_wait(c, t_type) if ctrl else 0.0
    need = c["wake"] + c["sleep_entry"]
    dP = (c["P_gi"] - c["P_gs"]) if ctrl else 0.0
    adj_first = dP * (min(N.TRAVEL, need) - need)
    adj_y = {y: dP * (min(float(t_type[y]), need) - need) for y in CONT}
    S = 12
    idx = lambda k, up, pu: 4 * k + 2 * up + pu          # noqa: E731
    M = np.zeros((Bn, S, S))
    R = {k: np.zeros((Bn, S)) for k in ("t", "e", "d", "a", "att", "over")}
    for k in range(3):
        for up in (0, 1):
            for pu_prev in (0, 1):
                i = idx(k, up, pu_prev)
                m = act.get((k, up))
                if m is None:
                    pu = N.link_up_next(A, D, bool(up), N.TRAVEL)
                    R["t"][:, i] += N.TRAVEL
                    R["e"][:, i] += Pbg * N.TRAVEL
                    R["a"][:, i] += 1.0
                    M[:, i, idx(0, 1, 0)] += pu
                    M[:, i, idx(0, 0, 0)] += 1 - pu
                    continue
                mprev = act.get((k - 1, pu_prev)) if k > 0 else None
                wait = m == "Owait"
                if wait:
                    m = "O"
                    if up:
                        raise ValueError("Owait is a link-down action")
                mprev = "O" if mprev == "Owait" else mprev
                own_h = ctrl and PF._is_h(m)
                base_lat = (N.perception_terms(m, gpu, c, t_type)[0] - fw) if own_h else None
                nxt_h = {b: (ctrl and k < 2 and (PF._is_h(act.get((k + 1, b))) or (spec_all and can_h(k + 1) and act.get((k + 1, b)) is not None)))
                         for b in (0, 1)}
                gap_src = own_h or (spec_all and ctrl)
                Pk = _rate(P, m, mprev, k, br)
                lat = 0.0
                over_next = np.zeros(Bn)
                for y in range(5):
                    p = Pk[:, y]
                    t, e, lat = N.attempt_cost(m, gpu, c, t_type, mv_type, k, y)
                    up_eff = up
                    if wait:                                   # wait for the link (mean D), then offload with it up
                        t, e, up_eff = t + D, e + Pbg * D, 1
                    if own_h:
                        t = t - fw
                        e = e - Pbg * fw + (adj_first if k == 0 else 0.0)
                    end = y in (0, 3) or k == 2
                    if spec_all and ctrl and not own_h and can_h(k):
                        e = e + dP * need                      # speculative wake before an offloaded perception (unused)
                    if spec_all and ctrl and k < 2 and y in (0, 3) and can_h(k + 1):
                        e = e + dP * need                      # wake started for a possible retry that does not happen
                    if spec and ctrl and own_h and k < 2 and y in (0, 3) and can_h(k + 1):
                        e = e + dP * need                      # q11b speculative wake, only where an on-robot retry can follow
                    if gap_src and not end and y in CONT and (nxt_h[0] or nxt_h[1]):
                        pu0 = N.link_up_next(A, D, bool(up), t)
                        e = e + (pu0 * nxt_h[1] + (1 - pu0) * nxt_h[0]) * adj_y[y]
                    if impl and not PF._is_h(m):               # q11e: an unforeseen drop; the wake starts at the drop
                        nk_ = 0 if end else k + 1
                        m_dn = act.get((nk_, 0))
                        if PF._is_h(m_dn):
                            pdn = 1 - N.link_up_next(A, D, bool(up), t)
                            base_next = N.perception_terms(m_dn, gpu, c, t_type)[0] - fw
                            W, P1 = PF.wait_after_drop(t, A, D, c["wake"], 1.0 - base_next)
                            t = t + pdn * W
                            e = e + Pbg * pdn * W
                            over_next = over_next + p * pdn * P1
                    pu = N.link_up_next(A, D, bool(up_eff), t - (D if wait else 0.0))
                    if end:
                        M[:, i, idx(0, 1, 0)] += p * pu
                        M[:, i, idx(0, 0, 0)] += p * (1 - pu)
                    else:
                        M[:, i, idx(k + 1, 1, up)] += p * pu
                        M[:, i, idx(k + 1, 0, up)] += p * (1 - pu)
                    R["t"][:, i] += p * t
                    R["e"][:, i] += p * e
                    R["d"][:, i] += p * (y == 0)
                    R["a"][:, i] += p * (end and y != 0)
                R["att"][:, i] += 1.0
                if wait:                                       # P(wait + perception latency > 1 s), wait ~ Exp(mean D)
                    R["over"][:, i] += float(np.exp(-max(0.0, 1.0 - lat) / D))
                else:
                    R["over"][:, i] += (float(base_lat > 1.0) if own_h else float(lat > 1.0)) + over_next
    Am = np.transpose(M, (0, 2, 1)) - np.eye(S)[None]
    Am[:, -1, :] = 1.0
    b = np.zeros((Bn, S))
    b[:, -1] = 1.0
    pi = np.linalg.solve(Am, b[..., None])[..., 0]
    s = {k: (pi * v).sum(1) for k, v in R.items()}
    T = c["T"] if T is None else T
    d_rate, e_rate = s["d"] / s["t"], s["e"] / s["t"]
    life = np.minimum(T, c["E0"] / e_rate)
    return {"items": d_rate * life, "abandoned": s["a"] / (s["d"] + s["a"]), "ends_by_time": T <= c["E0"] / e_rate,
            "over_1s_share": s["over"] / s["att"], "energy_per_item_j": s["e"] / s["d"], "d_rate": d_rate, "e_rate": e_rate}


def can_mix(pol):
    a = pol["act"]
    return any(a.get((k, u)) is not None and a.get((k - 1, v)) is not None and a.get((k, u)) != a.get((k - 1, v))
               for k in (1, 2) for u in (0, 1) for v in (0, 1))


def never_switching(c):
    sp = N.seq_policy
    return {"robot e-e-e (never switches)": sp(("e",) * 3, ("e",) * 3, "prewake" if c["gating"] else "awake"),
            "edge only (waits at the station for the link)": sp(("O",) * 3, ("Owait",) * 3, "asleep")}


def _mix(vx, vref, cap, c):
    d, p, a = vx["d_rate"], vx["e_rate"], vx["abandoned"]
    dr, pr, ar = vref["d_rate"], vref["e_rate"], vref["abandoned"]
    bx, br_ = d * a / (1 - a), dr * ar / (1 - ar)
    gx, gr = bx - cap * (bx + d), br_ - cap * (br_ + dr)
    s = np.where(gx > 0, np.clip(gx / np.maximum(gx - gr, 1e-300), 0, 1), 0.0)
    dm, pm = (1 - s) * d + s * dr, (1 - s) * p + s * pr
    return dm * np.minimum(c["T"], c["E0"] / pm)


def bracket_table(C, objs, scenes, costs, tt, mt, br, B=None, seed=None):
    """The frozen rule comparison re-run with mixed retries per bracket br. C may carry object weights."""
    B = N.B_SEC if B is None else B
    seed = N.BOOT_SEED + 13 if seed is None else seed
    ev_ = lambda pol, P, c, A=N.A_MAIN, D=N.D_MAIN, T=None: evaluate_mixed(pol, P, c, tt, mt, A, D, T, br)   # noqa: E731
    ps = np.array([p for _, p in scenes])
    sel, evh = ps % 2 == 0, ps % 2 == 1

    def pooled_P(mask):
        Nn = C[mask].sum(0)
        return {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    Ps, Pe = pooled_P(sel), pooled_P(evh)
    sp = N.seq_policy
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    TL, BL = sp(("O",) * 3, ("e",) * 3, "awake"), sp(("O",) * 3, ("L",) * 3, "asleep")
    out, plan = {}, {}
    for rn, c in costs.items():
        cands = N.fixed_candidates(c["gating"])
        ref = {A: ev_(eee, Ps, c, A, 5.0) for A in N.AVAILS}
        rng = np.random.default_rng(N.BOOT_SEED + 11)
        idx = np.where(sel)[0]
        Wb = np.zeros((200, len(objs)))
        for b in range(200):
            np.add.at(Wb[b], idx[rng.integers(len(idx), size=len(idx))], 1.0)
        Nb = np.einsum("bs,sakt->bakt", Wb, C)
        fb = C[sel].sum(0)
        fb = fb / np.maximum(fb.sum(-1, keepdims=True), 1e-300)
        Pb = {arm: N.probs(Nb[:, ai], fb[ai]) for ai, arm in enumerate(N.ARMS)}
        ok_at = {}
        for A in N.AVAILS:
            brr = ev_(BL, Ps, c, A, 5.0)["abandoned"][0]
            se = float(np.std(ev_(BL, Pb, c, A, 5.0)["abandoned"] - ev_(eee, Pb, c, A, 5.0)["abandoned"]))
            ok_at[A] = brr <= ref[A]["abandoned"][0] + N.GUARD - max(0.01, 2 * se)
        theta = next((A for A in N.AVAILS if all(ok_at[x] for x in N.AVAILS if x >= A)), None)
        rows = {}
        for A in (0.5, 0.75, 0.95):
            tl = ev_(TL, Pe, c, A, 5.0, 8 * 3600.0)
            mode = ("time-limited" if bool(np.all(tl["ends_by_time"]))
                    else "battery-limited " + ("BL_L" if (theta is not None and A >= theta) else "TL"))
            cap = ev_(eee, Ps, c, A, 5.0, 8 * 3600.0)["abandoned"][0] + N.GUARD
            best, bn = None, None
            for n, p_ in cands.items():
                v = ev_(p_, Ps, c, A, 5.0, 8 * 3600.0)
                if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (best is None or v["items"][0] > best):
                    best, bn = float(v["items"][0]), n
            tab = TL if mode in ("time-limited", "battery-limited TL") else BL
            rows[str(A)] = {"rule_mode": mode, "best_fixed": bn, "best_fixed_can_mix": bool(can_mix(cands[bn])) if bn else None}
            if bn:
                plan[(rn, str(A), "best fixed")] = (tab, cands[bn], c)
            for nn, pp in never_switching(c).items():
                plan[(rn, str(A), nn)] = (tab, pp, c)
        out[rn] = {"theta": theta, "rows": rows}

    def fn(P):
        o = {}
        for (rn, A, lab), (tab, other, c) in plan.items():
            vr = ev_(tab, P, c, float(A), 5.0)
            vo = ev_(other, P, c, float(A), 5.0)
            ve = ev_(eee, P, c, float(A), 5.0)
            cap = ve["abandoned"] + N.GUARD
            k = f"{rn}:{A}:rule_vs_{lab}"
            o[f"{k}:gain"] = vr["items"] / vo["items"] - 1
            o[f"{k}:gain_equal_abandonment"] = _mix(vr, ve, cap, c) / _mix(vo, ve, cap, c) - 1
            o[f"{k}:rule_abandoned"], o[f"{k}:other_abandoned"], o[f"{k}:cap"] = vr["abandoned"], vo["abandoned"], cap
            o[f"{k}:other_over_1s"] = vo["over_1s_share"]
        return o
    est, dr = N.boot(C[evh], objs[evh], fn, B, seed, True)
    out["intervals"] = {k: {"estimate": float(v), "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}
    return out


def check_a(C, costs, tt, mt):
    """Bracket (a) against evaluate_fixed for every frozen candidate, the rule's tables, O and the plans above."""
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    sp = N.seq_policy
    worst = 0.0
    for rn, c in costs.items():
        pols = dict(N.fixed_candidates(c["gating"]), TL=sp(("O",) * 3, ("e",) * 3, "awake"), BL=sp(("O",) * 3, ("L",) * 3, "asleep"),
                    O=N.main_policies()["O"], **{k: v for k, v in never_switching(c).items() if not k.startswith("edge only")})
        for n, pol in pols.items():
            for A in (0.5, 0.95):
                a = PF.evaluate_fixed(pol, P0, c, tt, mt, A, 5.0)
                b = evaluate_mixed(pol, P0, c, tt, mt, A, 5.0, None, "a")
                for key in ("items", "abandoned", "over_1s_share"):
                    worst = max(worst, float(abs(b[key][0] - a[key][0]) / max(1e-12, abs(a[key][0]))))
    return worst


def mc_edge_only(C, c, tt, mt, A, D=N.D_MAIN, seeds=range(9400, 9405), items=20_000):
    """Monte Carlo of the edge-only plan with a continuous-time link: long-run delivery and energy rates against the
    closed form (within 0.5%)."""
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    pol = never_switching(c)["edge only (waits at the station for the link)"]
    Pbg = c["P_bg"] + N.gpu_base(c, "asleep")
    mu, lam = 1.0 / D, (1.0 - A) / (A * D)
    cum = np.cumsum(P0["O"][0], axis=1)
    tt_, ee_, dd_, oo_, aa_ = 0.0, 0.0, 0.0, 0.0, 0.0
    for sd in seeds:
        rng = np.random.default_rng(sd)
        up = bool(rng.random() < A)

        def advance(up, dt):
            while True:
                w_ = rng.exponential(1.0 / (lam if up else mu))
                if w_ >= dt:
                    return up
                dt -= w_
                up = not up
        for _ in range(items):
            for k in range(3):
                w = 0.0
                if not up:
                    w = rng.exponential(1.0 / mu)               # remaining outage
                    up = True
                y = min(int(np.searchsorted(cum[k], rng.random() * cum[k][-1], side="right")), 4)
                t, e, lat = N.attempt_cost("O", "asleep", c, tt, mt, k, y)
                tt_ += t + w
                ee_ += e + Pbg * w
                dd_ += y == 0
                aa_ += 1
                oo_ += (lat + w) > 1.0
                up = advance(up, t)
                if y in (0, 3) or k == 2:
                    break
    cf = evaluate_mixed(pol, P0, c, tt, mt, A, D)
    md, me = dd_ / tt_, ee_ / tt_
    return {"mc_delivery_per_s": md, "cf_delivery_per_s": float(cf["d_rate"][0]), "mc_energy_w": me, "cf_energy_w": float(cf["e_rate"][0]),
            "mc_over_1s": oo_ / aa_, "cf_over_1s": float(cf["over_1s_share"][0]),
            "within_0.5pct": bool(abs(md / cf["d_rate"][0] - 1) <= 0.005 and abs(me / cf["e_rate"][0] - 1) <= 0.005)}


def setup():
    PF.install()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    return scenes, objs, C, costs


def main():
    scenes, objs, C, costs = setup()
    res = {"note": "POST HOC mixed-retry bracket; see the module docstring", "models": {}}
    for m in MODELS:
        mf = json.load(open(os.path.join(OUT, f"model_{m}.json")))
        tt, mt = np.array(mf["t_type"]), np.array(mf["mv_type"])
        wa = check_a(C, costs, tt, mt)
        r = {"check_bracket_a_vs_evaluate_fixed_max_rel_diff": wa}
        if m in ("A", "B1"):
            r["mc_edge_only"] = {f"{rn}|A={A}": mc_edge_only(C, c, tt, mt, A) for rn, c in costs.items() for A in (0.5, 0.95)}
            print(m, "edge-only Monte Carlo within 0.5%:", all(v["within_0.5pct"] for v in r["mc_edge_only"].values()), flush=True)
        for br in BRACKETS:
            Q.pace() if hasattr(Q, "pace") else None
            r[br] = bracket_table(C, objs, scenes, costs, tt, mt, br)
        # (a) must reproduce the model file's rule comparison (theta, choice, intervals)
        worst = 0.0
        same = True
        for rn in costs:
            same &= r["a"][rn]["theta"] == mf["rule"][rn]["theta"]
            for A in AV:
                same &= r["a"][rn]["rows"][A]["best_fixed"] == mf["rule"][rn]["outage 5 s, 8 h"][A]["best_fixed"]
                x, y = r["a"]["intervals"][f"{rn}:{A}:rule_vs_best fixed:gain"], mf["rule"][rn]["intervals_8h_5s"][f"{A}:rule_vs_best_fixed"]
                worst = max(worst, abs(x["estimate"] - y["estimate"]), *[abs(u - v) for u, v in zip(x["ci95_objects_resampled"], y["ci95_objects_resampled"])])
        r["check_a_reproduces_model_file"] = {"same_selection": bool(same), "max_abs_diff_rule_intervals": worst}
        res["models"][m] = r
        print(f"{m}: (a) vs evaluate_fixed {wa:.1e}; reproduces model file: {same}, {worst:.1e}; light best fixed (a/b/c) at 0.75: "
              f"{[r[b]['light']['rows']['0.75']['best_fixed'] for b in BRACKETS]}", flush=True)
    json.dump(Q.jnorm(res), open(os.path.join(OUT, "mixed_retry_bracket.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
