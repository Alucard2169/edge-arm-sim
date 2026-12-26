"""POST HOC MODELLING FIX, found after the B(k) sweep (owner, 2026-12-26): a sleep-only-if-worthwhile GPU controller
for every policy that sleeps the GPU between on-robot GR-ConvNet perceptions ('prewake' mode: e with pre-wake, the
speculative / cap-compliant variant, the best-fixed candidates with pre-wake, and the rule's local branch run with a
sleeping GPU).

Why: the frozen q10b model gives every pre-woken perception the same wait, max(0, wake + sleep entry - shortest motion
of any kind before a perception). At fast arm speeds the shortest motion (a quick failed grasp) is under 4 s, so every
pre-woken attempt waited: at B(0.64), 1.43 s each, so 100% of them exceeded the 1 s latency limit.

Controller (owner's definition):
  - After a perception, the GPU sleeps only if the time until the next possible perception is at least sleep entry +
    wake (0.5 + 3.5 = 4 s); it then wakes in time. Otherwise it stays awake and the gap is charged at idle-awake power.
    No perception waits for a wake.
  - First attempt of an item: the gap is the travel (and, after a success, the delivery drive) before it, at least the
    8 s station travel, so the GPU sleeps.
  - Retry after a failed attempt of type y: the gap is that attempt's remaining motion after its perception,
    t_type[y] (the failed attempt's duration).
  - Speculative wake (cap-compliant variant) may start waking earlier, as defined before: its wasted wake for every
    non-final attempt that ends the item is charged on top (scripts/q11b_model_B_full.py).
  Energy per gap before an on-robot perception, above the asleep power that the background already carries:
  (P_awake - P_asleep) x min(gap, 4 s) (sleep entry + wake if it sleeps, the whole gap if it stays awake); the frozen
  model charged 4 s for every perception. Inference itself is charged as frozen.
  A retry's gap depends on how the attempt before it failed, so the adjustment is charged on that failed attempt's
  transition into an on-robot pre-wake retry, weighted by the link state at the next attempt (which decides the next
  method; the rule offloads when the link is up). Per-shift totals are unchanged by this attribution.

evaluate_fixed is a copy of the frozen scripts/q10b_final_analysis.evaluate (frozen file untouched). It equals the frozen
evaluate exactly for every policy that does not use 'prewake' mode, and for 'prewake' policies whenever no gap is shorter
than 4 s (model A; B(k) for k >= 1.5). install() swaps it in for N.evaluate inside the calling process only.
(A per-attempt-wait version of this fix was started and stopped before it produced any result; it is superseded.)

IMPLEMENTABLE LINK-DROP WAKE, mode 'sleep_impl' (owner, 2026-12-26, post hoc): for the rule's local branch and the
outage-fallback baselines (O when the link is up, an on-robot sequence when it is down) without foresight of link
drops. The GPU sleeps while the robot offloads. The link is the frozen two-state Markov process in time (it does not
depend on position, so no radio-map variant applies). The robot sees a drop when it happens and starts the GPU wake
then; an on-robot perception that follows an offloaded one waits max(0, wake - time since the drop). The wait and its
background energy are charged on the offloaded attempt's transition into the link-down on-robot perception, averaged
over when the drop fell within that gap (given the link up at the offloaded perception and down at the next one);
its share of attempts over 1 s is attributed the same way. Between on-robot perceptions the sleep controller applies.
'ideal rule' (mode 'prewake' with O up) keeps the frozen meaning: every on-robot perception foreseen 3.5 s ahead. It is
a reference, not a method.
"""
from __future__ import annotations

import numpy as np

import scripts.q10b_final_analysis as N

_FROZEN_EVALUATE = N.evaluate
CONT = (1, 2, 4)        # failure types after which the item continues: not lifted, dropped in bin A, timeout


def _frozen_wait(c, t_type):
    avail_min = min(N.TRAVEL, float(min(t_type[1:])))
    return max(0.0, c["wake"] + c["sleep_entry"] - avail_min)


def _is_h(m):
    return m is not None and m not in ("O", "L")


_DROP_CACHE: dict = {}


def wait_after_drop(t, A, D, wake, thr, n=4001):
    """Given the link up at time 0 (an offloaded perception) and down at time t (the next perception, on the robot):
    E[max(0, wake - a)] and P(wake - a > thr), a = time since the last up->down switch. Two-state Markov link with
    availability A and mean outage D (q10b link_up_next)."""
    key = (round(float(t), 9), float(A), float(D), float(wake), round(float(thr), 9))
    if key in _DROP_CACHE:
        return _DROP_CACHE[key]
    r = 1.0 / (D * A)
    lam, mu = (1 - A) * r, A * r
    sg = np.linspace(0.0, float(t), n)
    g = (A + (1 - A) * np.exp(-r * sg)) * lam * np.exp(-mu * (t - sg))
    a = t - sg
    z = np.trapezoid(g, sg)
    W = float(np.trapezoid(g * np.maximum(0.0, wake - a), sg) / z)
    P1 = float(np.trapezoid(g * (wake - a > thr), sg) / z)
    _DROP_CACHE[key] = (W, P1)
    return W, P1


def evaluate_fixed(pol, P, c, t_type, mv_type, A=N.A_MAIN, D=N.D_MAIN, T=None):
    Bn = next(iter(P.values())).shape[0]
    gpu = pol["gpu"]
    impl = gpu == "sleep_impl"
    if impl:
        gpu = "prewake" if c["gating"] else "awake"      # no GPU to sleep on the industrial robot
        impl = bool(c["gating"])
    act = pol["act"]
    Pbg = c["P_bg"] + N.gpu_base(c, gpu)
    ctrl = bool(c["gating"] and gpu == "prewake")
    fw = _frozen_wait(c, t_type) if ctrl else 0.0
    need = c["wake"] + c["sleep_entry"]
    dP = (c["P_gi"] - c["P_gs"]) if ctrl else 0.0
    adj_first = dP * (min(N.TRAVEL, need) - need)                       # 0 while the 8 s travel is kept
    adj_y = {y: dP * (min(float(t_type[y]), need) - need) for y in CONT}
    M = np.zeros((Bn, 6, 6))
    R = {k: np.zeros((Bn, 6)) for k in ("t", "e", "d", "a", "att", "over")}
    for k in range(3):
        for up in (0, 1):
            i = 2 * k + up
            m = act.get((k, up))
            if m is None:
                pu = N.link_up_next(A, D, bool(up), N.TRAVEL)
                R["t"][:, i] += N.TRAVEL
                R["e"][:, i] += Pbg * N.TRAVEL
                R["a"][:, i] += 1.0
                M[:, i, 1] += pu
                M[:, i, 0] += 1 - pu
                continue
            own_h = ctrl and _is_h(m)
            base_lat = (N.perception_terms(m, gpu, c, t_type)[0] - fw) if own_h else None
            nxt_h = {b: (ctrl and k < 2 and _is_h(act.get((k + 1, b)))) for b in (0, 1)}
            Pk = P[m][:, k, :]
            lat = 0.0
            over_next = np.zeros(Bn)
            for y in range(5):
                p = Pk[:, y]
                t, e, lat = N.attempt_cost(m, gpu, c, t_type, mv_type, k, y)
                if own_h:
                    t = t - fw                                     # no perception waits for a wake
                    e = e - Pbg * fw + (adj_first if k == 0 else 0.0)
                end = y in (0, 3) or k == 2
                if own_h and not end and y in CONT and (nxt_h[0] or nxt_h[1]):
                    pu0 = N.link_up_next(A, D, bool(up), t)
                    frac = pu0 * nxt_h[1] + (1 - pu0) * nxt_h[0]
                    e = e + frac * adj_y[y]                        # the next on-robot perception's gap, if < 4 s
                if impl and not _is_h(m):
                    nk_ = 0 if end else k + 1
                    m_dn = act.get((nk_, 0))
                    if _is_h(m_dn):                                # an unforeseen drop: wake starts at the drop
                        pdn = 1 - N.link_up_next(A, D, bool(up), t)
                        base_next = N.perception_terms(m_dn, gpu, c, t_type)[0] - fw
                        W, P1 = wait_after_drop(t, A, D, c["wake"], 1.0 - base_next)
                        t = t + pdn * W
                        e = e + Pbg * pdn * W
                        over_next = over_next + p * pdn * P1
                pu = N.link_up_next(A, D, bool(up), t)
                nk = 0 if end else k + 1
                M[:, i, 2 * nk + 1] += p * pu
                M[:, i, 2 * nk] += p * (1 - pu)
                R["t"][:, i] += p * t
                R["e"][:, i] += p * e
                R["d"][:, i] += p * (y == 0)
                R["a"][:, i] += p * (end and y != 0)
            R["att"][:, i] += 1.0
            R["over"][:, i] += (float(base_lat > 1.0) if own_h else float(lat > 1.0)) + over_next
    Am = np.transpose(M, (0, 2, 1)) - np.eye(6)[None]
    Am[:, -1, :] = 1.0
    b = np.zeros((Bn, 6))
    b[:, -1] = 1.0
    pi = np.linalg.solve(Am, b[..., None])[..., 0]
    s = {k: (pi * v).sum(1) for k, v in R.items()}
    T = c["T"] if T is None else T
    d_rate, e_rate = s["d"] / s["t"], s["e"] / s["t"]
    life = np.minimum(T, c["E0"] / e_rate)
    return {"items": d_rate * life, "abandoned": s["a"] / (s["d"] + s["a"]), "ends_by_time": T <= c["E0"] / e_rate,
            "over_1s_share": s["over"] / s["att"], "energy_per_item_j": s["e"] / s["d"], "d_rate": d_rate, "e_rate": e_rate}


def install():
    N.evaluate = evaluate_fixed


def self_check(rows, t_vectors):
    """evaluate_fixed against the frozen evaluate at the pooled rates: every main and best-fixed candidate policy, the
    rule's tables and the rule with a sleeping GPU, both robots. {model: max relative difference in items}."""
    import json
    import os
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    costs = {rn: N.robot_costs(rn, timing, checks, fb) for rn in ("light", "industrial")}
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    sp = N.seq_policy
    extra = {"rule TL": sp(("O",) * 3, ("e",) * 3, "awake"), "rule BL_L": sp(("O",) * 3, ("L",) * 3, "asleep"),
             "rule local branch sleeping": sp(("O",) * 3, ("e",) * 3, "prewake")}
    out = {}
    for name, (tt, mt) in t_vectors.items():
        worst_pw, worst_other = 0.0, 0.0
        for rn, c in costs.items():
            pols = dict(N.main_policies(), **N.fixed_candidates(c["gating"]), **extra)
            for pn, pol in pols.items():
                if pol["gpu"] == "prewake" and not c["gating"]:
                    continue
                a = _FROZEN_EVALUATE(pol, P0, c, tt, mt)["items"][0]
                b = evaluate_fixed(pol, P0, c, tt, mt)["items"][0]
                d = abs(b / a - 1)
                if pol["gpu"] == "prewake":
                    worst_pw = max(worst_pw, d)
                else:
                    worst_other = max(worst_other, d)
        out[name] = {"max_rel_diff_prewake_policies": worst_pw, "max_rel_diff_other_policies": worst_other}
    return out
