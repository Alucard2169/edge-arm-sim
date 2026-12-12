"""Dynamic-programming oracle O2: an upper bound on items per shift (P0-4, W5).

docs/objective.md Sec. 5 asks for a clairvoyant oracle that knows, at each
attempt, the realised upload rate, the remaining energy and the remaining
shift time, does not know grasp outcomes, and maximises expected
deliveries. An exact DP over (remaining time, remaining energy) is not
computable at the resolution the question needs: paths differ by about
0.05 s and 1 J per attempt while the budgets are 8 h and 5 MJ, so a grid
fine enough to see the differences has ~1e11 cells per seed, and any
coarser grid with optimistic rounding is looser than the effects measured
(docs/dp_oracle.md).

This module computes the same bound by Lagrangian duality instead. For
multipliers lam (per J), nu (per s) and kap (per over-cap attempt) >= 0,

    E[N(pi)] <= lam * E0 + nu * (T + d_max) + kap * CAP_SHARE + V(lam, nu, kap)

for every policy pi of the shift simulator that is non-anticipating in
grasp outcomes and meets the latency constraint in expectation, where V
is the value of the *relaxed* problem: no battery or shift limit, each
attempt earns p - lam*e - nu*t - kap*(over - CAP_SHARE), each travel
costs lam*e + nu*t, and the robot may stop at any moment. Proof sketch
(docs/dp_oracle.md): let pi' follow pi and stop right after pi's last
attempt that finishes with E <= E0. pi' delivers what pi delivers, uses
at most E0 joules and at most T + d_max seconds (that attempt started
before T), and makes at most one attempt fewer. The bound is minimised
over the three multipliers; any multipliers give a valid bound, so the
optimiser only affects tightness.

V is an exact finite DP over (item index, attempt index, GPU awake
state). Information given to the oracle (all at least what any policy in
`sim/policies.py` has, except the cascade's confidence signal):
    - the seed's spatial shadowing at every station (a perfect radio map),
    - the realised rate (MCS level) of the current attempt,
    - its own GPU state, the item and attempt index.
Temporal shadowing at successive attempts (>= 12 s apart) is treated as
independent; in the model its correlation is exp(-12 / 5) = 0.09. This is
the one approximation in the bound (docs/dp_oracle.md, caveats).

Latency jitter (uniform, +-20%) enters time, energy and the over-cap
indicator linearly, so expectations are exact. The GPU's remaining awake
time after a non-heavy attempt is taken at the longest jitter, which
lowers later idle energy and keeps the bound valid.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

from sim.radio import X_STEP_M, World, path_loss_for

CAP_SHARE = 0.05         # p95 <= cap  <=>  <= 5% of attempts over the cap (sim/experiment.py)
A_LIGHT, A_HEAVY, A_OFFLOAD = 0, 1, 2


# ------------------------------------------------------------------ jitter

class _Jitter:
    """jit ~ U(1 - J, 1 + J); probabilities and conditional means of intervals."""

    def __init__(self, J: float) -> None:
        self.lo, self.hi = 1.0 - J, 1.0 + J

    def p_le(self, x: float) -> float:
        if self.hi == self.lo:
            return float(self.lo <= x)
        return float(np.clip((x - self.lo) / (self.hi - self.lo), 0.0, 1.0))

    def p_between(self, a: float, b: float) -> float:
        return max(0.0, self.p_le(b) - self.p_le(a))

    def mean_between(self, a: float, b: float) -> float:
        lo, hi = max(a, self.lo), min(b, self.hi)
        return 0.5 * (lo + hi) if hi >= lo else float("nan")


def _p_over(J: _Jitter, a: float, b: float, cap: float, lo=-np.inf, hi=np.inf) -> float:
    """P(a + b * jit > cap | lo <= jit <= hi) for b >= 0."""
    pin = J.p_between(lo, hi)
    if pin <= 0:
        return 0.0
    if b == 0:
        return float(a > cap)
    return J.p_between(max(lo, (cap - a) / b), hi) / pin


# ----------------------------------------------------------------- channel

def level_rates_mbps(radio) -> np.ndarray:
    """Goodput of channel level c = 0 (outage), 1..M (MCS c-1)."""
    phy = np.asarray(radio.phy_mbps.value, dtype=float) * radio.mac_efficiency.value
    return np.concatenate([[0.0], phy])


def station_level_probs(world: World) -> np.ndarray:
    """(n_seed, n_station_phase, M + 1): P(channel level) at each station.

    rx = max over APs of mu_ap + sigma_t * Z_ap, Z_ap iid N(0, 1) (the
    stationary marginal of the temporal AR(1)), mu_ap including the seed's
    spatial shadowing. Level c >= 1 means rx >= sens[c - 1] and < sens[c].
    """
    r = world.radio
    n_st = int(world.env.route_len_m // world.env.station_spacing_m)
    period = 2 * n_st
    xs = world.item_x[:period]
    xi = np.clip(np.rint(xs / X_STEP_M).astype(np.int64), 0, world.nx - 1)
    d = world._distance(xs)                                         # (period, n_ap)
    mu = (r.tx_dbm.value + r.gains_db.value - path_loss_for(d, r))[None]  # (1, period, n_ap)
    mu = mu + r.sigma_db.value * world._ws * np.transpose(world.S[:, :, xi], (0, 2, 1))  # (S, period, n_ap)
    sig_t = r.sigma_db.value * world._wt
    sens = np.asarray(r.sens_dbm.value, dtype=float)
    z = (sens[None, None, None, :] - mu[..., None])                 # (S, period, n_ap, M)
    if sig_t > 0:
        below = norm.cdf(z / sig_t)
    else:
        below = (z > 0).astype(float)
    F = below.prod(axis=2)                                          # P(rx < sens_m), (S, period, M)
    F = np.maximum.accumulate(F, axis=-1)
    probs = np.diff(np.concatenate([np.zeros(F.shape[:2] + (1,)), F, np.ones(F.shape[:2] + (1,))], axis=-1), axis=-1)
    return np.clip(probs, 0.0, 1.0)


# ------------------------------------------------------------ attempt model

@dataclass
class AttemptModel:
    """Expected outcome of every (GPU state w, action a, channel level c, branch b).

    Branch 0 is the attempt as planned (for offload: the upload finished in
    time), branch 1 is the offload fallback to light-local. Arrays have
    shape (W, 3, C, 2) unless noted.
    """
    w_values: np.ndarray        # (W,) remaining GPU awake time at decision, s
    prob: np.ndarray
    dt: np.ndarray              # attempt duration (perception + motion), s
    energy: np.ndarray          # J
    over: np.ndarray            # P(perception latency > cap)
    psucc: np.ndarray
    w_next: np.ndarray          # int index into w_values after the attempt
    travel_s: float
    travel_e: np.ndarray        # (W,) energy of a travel leg started in state w
    travel_next: np.ndarray     # (W,) state index after travel
    d_max: float                # longest possible attempt
    n_levels: int


def attempt_model(scn) -> AttemptModel:
    pr, ob, tk, rd = scn.profile, scn.objects, scn.task, scn.radio
    J = _Jitter(tk.latency_jitter.value)
    motion, travel = tk.motion_s.value, tk.travel_s.value
    cap, t_out = tk.latency_cap_s.value, tk.offload_timeout_s.value
    bits, L_edge, rtt = tk.frame_bits.value, tk.lat_edge_s.value, tk.rtt_s.value
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    P_mv = pr.p_arm_move_w.value
    inc_l, inc_h, inc_r = pr.p_light_inc_w.value, pr.p_heavy_inc_w.value, pr.p_radio_inc_w.value
    gating = bool(pr.gpu_gating.value)
    P_gi, P_gs = pr.p_gpu_idle_w.value, pr.p_gpu_sleep_w.value
    wake_s, g_to = pr.gpu_wake_s.value, pr.gpu_idle_timeout_s.value
    L_l, L_h = pr.lat_light_s.value, pr.lat_heavy_s.value
    p_l, p_h = ob.p_light.value, ob.p_heavy.value
    p_o = p_h - ob.offload_penalty.value
    rates = level_rates_mbps(rd)
    C = len(rates)

    def gpu_e(w, dt_lo, dt_mean, dt_hi, heavy):
        if not gating:
            return 0.0
        if heavy:
            return P_gi * dt_mean
        if w <= dt_lo:            # awake part ends inside the attempt: linear in dt
            return P_gi * w + P_gs * (dt_mean - w)
        if w >= dt_hi:
            return P_gi * dt_mean
        raise NotImplementedError("GPU timeout falls inside the jitter range of an attempt")

    def outcomes(w, a, c):
        """List of (branch, prob, dt, energy, over, psucc, w_after) for one decision."""
        out = []
        awake = w > 0
        fb_lat_mean, fb_lat_hi = t_out + L_l, t_out + L_l * J.hi

        def fallback(prob):
            dt = fb_lat_mean + motion
            e = P_bg * dt + P_mv * motion + inc_l * L_l + inc_r * t_out \
                + gpu_e(w, t_out + L_l * J.lo + motion, dt, fb_lat_hi + motion, False)
            return (1, prob, dt, e, _p_over(J, t_out, L_l, cap), p_l, max(0.0, w - (fb_lat_hi + motion)))

        if a == A_LIGHT:
            dt = L_l + motion
            e = P_bg * dt + P_mv * motion + inc_l * L_l + gpu_e(w, L_l * J.lo + motion, dt, L_l * J.hi + motion, False)
            out.append((0, 1.0, dt, e, _p_over(J, 0.0, L_l, cap), p_l, max(0.0, w - (L_l * J.hi + motion))))
        elif a == A_HEAVY:
            wk = 0.0 if (awake or not gating) else wake_s
            dt = wk + L_h + motion
            e = P_bg * dt + P_mv * motion + inc_h * L_h + gpu_e(w, 0, dt, 0, True)
            w_after = (g_to - motion) if gating else 0.0
            out.append((0, 1.0, dt, e, _p_over(J, wk, L_h, cap), p_h, max(0.0, w_after)))
        else:
            rate = rates[c]
            q = 0.0
            if rate > 0:
                tx = bits / (rate * 1e6)
                jstar = (t_out - tx - rtt) / L_edge
                q = J.p_le(jstar)
                if q > 0:
                    jm = J.mean_between(-np.inf, jstar)
                    dt = tx + rtt + L_edge * jm + motion
                    lat_hi = tx + rtt + L_edge * min(jstar, J.hi)
                    e = P_bg * dt + P_mv * motion + inc_r * tx \
                        + gpu_e(w, tx + rtt + L_edge * J.lo + motion, dt, lat_hi + motion, False)
                    ov = _p_over(J, tx + rtt, L_edge, cap, hi=jstar)
                    out.append((0, q, dt, e, ov, p_o, max(0.0, w - (lat_hi + motion))))
            if q < 1:
                out.append(fallback(1.0 - q))
        return out

    # Closure of reachable GPU states. Offload-ok branches share the smallest
    # remaining awake time over all levels (longest upload): that only lowers
    # later idle energy, so the bound stays valid with fewer states.
    def w_ok_min(w):
        v = [o[6] for c in range(C) for o in outcomes(w, A_OFFLOAD, c) if o[0] == 0]
        return min(v) if v else None

    def successors(w):
        out = set()
        for a in (A_LIGHT, A_HEAVY, A_OFFLOAD):
            for c in range(C):
                for o in outcomes(w, a, c):
                    out.add(w_ok_min(w) if (a == A_OFFLOAD and o[0] == 0) else o[6])
        out.add(max(0.0, w - travel))
        return out

    w_list, todo = [], [0.0]
    while todo:
        w = todo.pop()
        if any(abs(w - v) < 1e-6 for v in w_list):
            continue
        w_list.append(w)
        todo.extend(successors(w))
        if len(w_list) > 64:
            raise RuntimeError("GPU state closure did not terminate")
    w_values = np.array(sorted(w_list))
    W = len(w_values)

    def widx(v):
        k = int(np.argmin(np.abs(w_values - v)))
        if abs(w_values[k] - v) > 1e-6:
            raise KeyError(v)
        return k

    shape = (W, 3, C, 2)
    prob, dt, en, ov, ps = (np.zeros(shape) for _ in range(5))
    wn = np.zeros(shape, dtype=np.int64)
    for i, w in enumerate(w_values):
        w_ok = w_ok_min(w)
        for a in (A_LIGHT, A_HEAVY, A_OFFLOAD):
            for c in range(C):
                for b, p_, d_, e_, o_, s_, wa in outcomes(w, a, c):
                    if a == A_OFFLOAD and b == 0:
                        wa = w_ok
                    prob[i, a, c, b], dt[i, a, c, b], en[i, a, c, b] = p_, d_, e_
                    ov[i, a, c, b], ps[i, a, c, b] = o_, s_
                    wn[i, a, c, b] = widx(wa)
    tr_e = np.array([P_bg * travel + ((P_gi * min(w, travel) + P_gs * (travel - min(w, travel))) if gating else 0.0)
                     for w in w_values])
    tr_n = np.array([widx(max(0.0, w - travel)) for w in w_values])
    d_max = motion + max(wake_s * gating + L_h * J.hi, t_out + L_l * J.hi, L_l * J.hi)
    assert np.allclose(prob.sum(axis=-1), 1.0)
    return AttemptModel(w_values, prob, dt, en, ov, ps, wn, travel, tr_e, tr_n, d_max, C)


# ---------------------------------------------------------------- relaxed DP

@dataclass
class Relaxed:
    value: np.ndarray            # (n_seed,) V at item 0, attempt 0, GPU asleep
    q: np.ndarray | None         # (n_items, K, n_seed, W, 3, C) action values, if kept


def relaxed_value(m: AttemptModel, level_p: np.ndarray, n_items: int, K: int,
                  lam: float, nu: float, kap: float, keep_q: bool = False) -> Relaxed:
    """Backward induction of the relaxed problem for every seed at once."""
    S, period, C = level_p.shape
    W = len(m.w_values)
    r = m.psucc - lam * m.energy - nu * m.dt - kap * (m.over - CAP_SHARE)     # (W,3,C,2)
    R = (m.prob * r).sum(axis=-1)                                           # (W,3,C)
    alpha = m.prob * m.psucc                                                # success weight
    beta = m.prob * (1.0 - m.psucc)
    tr_r = -lam * m.travel_e - nu * m.travel_s                              # (W,)
    U_next = np.zeros((S, W))                                               # item j+1, attempt 0
    q_all = np.zeros((n_items, K, S, W, 3, C), dtype=np.float32) if keep_q else None
    for j in range(n_items - 1, -1, -1):
        done = np.maximum(0.0, tr_r[None, :] + U_next[:, m.travel_next])    # (S, W): finish item, travel on
        pj = level_p[:, j % period, :]                                      # (S, C)
        U_k1 = None
        for k in range(K - 1, -1, -1):
            fail = done if k + 1 >= K else U_k1
            q = R[None] + (alpha[None] * done[:, m.w_next] + beta[None] * fail[:, m.w_next]).sum(axis=-1)
            if keep_q:
                q_all[j, k] = q
            best = q.max(axis=2)                                            # (S, W, C)
            U_k1 = np.maximum(0.0, (best * pj[:, None, :]).sum(axis=-1))    # (S, W)
        U_next = U_k1
    return Relaxed(U_next[:, 0], q_all)


# -------------------------------------------------------------------- bound

@dataclass
class DPBound:
    scenario_id: str
    seeds: list[int]
    bound: np.ndarray            # (n_seed,) upper bound on E[N_delivered | seed]
    lam: float
    nu: float
    kap: float
    with_cap: bool
    n_evals: int
    w_values: np.ndarray

    @property
    def mean(self) -> float:
        return float(self.bound.mean())


def _refs(scn) -> tuple[float, float]:
    tk, pr = scn.task, scn.profile
    t_ref = tk.motion_s.value + tk.travel_s.value
    P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
    e_ref = P_bg * t_ref + pr.p_arm_move_w.value * tk.motion_s.value
    return e_ref, t_ref


def dual_bound(scn, world: World, actions=(A_LIGHT, A_HEAVY, A_OFFLOAD),
               with_cap: bool = True, starts=None) -> DPBound:
    """Minimise the Lagrangian bound over (lam, nu[, kap]) for one scenario.

    The multipliers are shared across seeds, so the per-seed values are each
    a valid bound for that seed and their mean bounds the mean over seeds.
    `actions` restricts the action set (tests: a single action gives the
    bound for that fixed path).
    """
    m = attempt_model(scn)
    if set(actions) != {0, 1, 2}:
        m = _restrict(m, actions)
    level_p = station_level_probs(world)
    n_items, K = world.n_items, world.max_attempts
    E0, T = scn.energy_budget_j, scn.shift_s
    e_ref, t_ref = _refs(scn)
    evals = [0]

    def unpack(x):
        lam = x[0] ** 2 / e_ref
        nu = x[1] ** 2 / t_ref
        kap = x[2] ** 2 if with_cap else 0.0
        return lam, nu, kap

    def f(x, per_seed=False):
        lam, nu, kap = unpack(x)
        evals[0] += 1
        v = relaxed_value(m, level_p, n_items, K, lam, nu, kap).value
        b = lam * E0 + nu * (T + m.d_max) + kap * CAP_SHARE + v
        return b if per_seed else float(b.mean())

    if starts is None:
        starts = [(0.0, 1.0, 0.0), (1.0, 0.0, 0.0), (0.7, 0.7, 0.0), (0.3, 1.0, 0.5)]
    best = None
    for s0 in starts:
        x0 = np.asarray(s0, dtype=float)
        if not with_cap:
            x0[2] = 0.0
        res = minimize(f, x0, method="Nelder-Mead",
                       options={"xatol": 1e-4, "fatol": 1e-3, "maxfev": 400, "initial_simplex":
                                np.vstack([x0, x0 + np.diag([0.2, 0.2, 0.5 if with_cap else 0.0])])})
        if best is None or res.fun < best.fun:
            best = res
    lam, nu, kap = unpack(best.x)
    return DPBound(scn.scenario_id, list(world.seeds), f(best.x, per_seed=True), lam, nu, kap,
                   with_cap, evals[0], m.w_values)


def _restrict(m: AttemptModel, actions) -> AttemptModel:
    """Make excluded actions worthless (zero success, huge cost)."""
    import copy
    m2 = copy.deepcopy(m)
    for a in (A_LIGHT, A_HEAVY, A_OFFLOAD):
        if a not in actions:
            m2.psucc[:, a] = 0.0
            m2.energy[:, a] = 1e12
            m2.dt[:, a] = 1e9
    return m2


# --------------------------------------------------- forward pass (diagnostics)

def relaxed_usage(m: AttemptModel, level_p: np.ndarray, n_items: int, K: int,
                  lam: float, nu: float, kap: float) -> dict:
    """Expected deliveries, energy, time, attempts and over-cap attempts of the
    relaxed-optimal policy at these multipliers (per seed). Used to check
    complementary slackness: at the minimising multipliers the usage should
    sit at the budgets that bind."""
    rel = relaxed_value(m, level_p, n_items, K, lam, nu, kap, keep_q=True)
    S, period, C = level_p.shape
    W = len(m.w_values)
    occ = np.zeros((K, S, W))
    occ[0, :, 0] = 1.0
    tot = {k: np.zeros(S) for k in ("delivered", "energy", "time", "attempts", "over")}
    tr_r = -lam * m.travel_e - nu * m.travel_s
    U0 = np.zeros((S, W))
    # values of attempt 0 at every item, to know when the relaxed policy stops
    for j in range(n_items):
        pj = level_p[:, j % period, :]
        nxt0 = np.zeros((S, W))
        for k in range(K):
            q = rel.q[j, k].astype(float)                       # (S, W, 3, C)
            a = q.argmax(axis=2)                                # (S, W, C)
            qbest = q.max(axis=2)
            go = (qbest * pj[:, None, :]).sum(-1) > 0           # continue (else stop)
            mass = occ[k] * go                                  # (S, W)
            if not mass.any():
                continue
            for c in range(C):
                w_c = mass * pj[:, None, c]                     # (S, W)
                ac = a[:, :, c]
                idx = (np.arange(W)[None, :].repeat(S, 0), ac)
                for b in range(2):
                    pb = m.prob[idx[0], ac, c, b]
                    wb = w_c * pb
                    if not wb.any():
                        continue
                    ps = m.psucc[idx[0], ac, c, b]
                    tot["delivered"] += (wb * ps).sum(1)
                    tot["energy"] += (wb * m.energy[idx[0], ac, c, b]).sum(1)
                    tot["time"] += (wb * m.dt[idx[0], ac, c, b]).sum(1)
                    tot["attempts"] += wb.sum(1)
                    tot["over"] += (wb * m.over[idx[0], ac, c, b]).sum(1)
                    wn = m.w_next[idx[0], ac, c, b]
                    fin_mass = wb * ps
                    fail_mass = wb * (1 - ps)
                    if k + 1 < K:
                        for s in range(S):
                            np.add.at(occ[k + 1][s], wn[s], fail_mass[s])
                    else:
                        fin_mass = fin_mass + fail_mass
                    # finished: travel (the relaxed policy travels only if worth it; it always is
                    # before the end, and stopping happens at the next decision)
                    for s in range(S):
                        np.add.at(nxt0[s], wn[s], fin_mass[s])
        # travel legs
        tot["energy"] += (nxt0 * m.travel_e[None]).sum(1)
        tot["time"] += nxt0.sum(1) * m.travel_s
        new0 = np.zeros((S, W))
        for s in range(S):
            np.add.at(new0[s], m.travel_next, nxt0[s])
        occ = np.zeros((K, S, W))
        occ[0] = new0
    return tot
