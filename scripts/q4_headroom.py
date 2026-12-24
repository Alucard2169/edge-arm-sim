"""EXPLORATORY headroom check for direction (i), offloading for battery-limited robots (owner, 2026-12-24).
No grasp trial and no third-party code: the pilot's measured scene tree (frozen functions of scripts.q3_pilot_shift
and sim.scene_tree, unchanged) and the shift model's cost figures (sim/params.py, light robot).

Question: how much can the best adaptive rule add over the best fixed rule "offload GR-ConvNet when the link is up,
one fixed on-robot policy when it is down"?

Model ([A] = assumption without data):
- Link: a two-state Markov process in time [A], availability `avail` and mean outage `outage_s` (short 5 s, long
  120 s [A]), independent of position. When up, an upload takes edge latency 0.02 s + frame / goodput + RTT 0.01 s;
  goodput 10 Mbps [A] unless a loss case sets it. An upload that would pass the 1 s timeout falls back to GG-CNN2
  after 1 s (as in the shift model).
- Attempts: the pilot's node rows (success and the four failure types) for the option used at that history, averaged
  over the scenes of the half in use with the weights of the failures that led there (the same rows the frozen
  closed form uses). Durations and arm motion by outcome type: the frozen duration model. 'lost' ends the item.
- Robot: the light profile (add-on GPU); base draw and GPU awake power are scenario inputs. Waking takes 3.5 s at
  base plus awake power; awake p_gpu_idle_w, asleep p_gpu_sleep_w; heavy inference adds p_heavy_inc_w x 0.05 s.
  After every action a table says whether the GPU stays awake; going to sleep is instant [A, favours adaptive rules].
- Latency limit as in the plan: at most 5% of attempts over 1 s. A wake makes a GR-ConvNet attempt 3.55 s.
- Actions: offload (link up), GR-ConvNet on the robot, GG-CNN2, the 20 mm masked variants at attempts 2-3, wait for
  the link (link down; expected remaining outage = mean outage), give up the item. Travel 8 s between items.
- Shift: long-run (fluid) rates; a table's items = delivery rate x min(shift, battery / power). No recharging.

Rules are tables over attempt history x link state x GPU state.
- Fixed rule: one offload sequence when up (7) x one on-robot sequence when down (the 42 R sequences) x one GPU
  setting (sleep after each use, or stay awake) = 588 rules. One table, used all shift.
- Adaptive rule: a mix of tables, used in fixed time shares while the robot runs until its battery or the shift ends
  (it knows link state, GPU state, the mean outage, and battery and time left through the shares). Candidates: all
  fixed rules plus every table that is optimal for some multipliers (lam per J, kap per over-cap attempt, mu per item
  for abandonment) on a grid; policy iteration on the semi-Markov chain. The shares solve a linear programme on the
  selection half: maximise deliveries subject to shift time, battery energy, the latency limit and (main results) the
  abandonment cap. A linear programme over tables needs at most one more table than binding constraints.
- Upper limit: the Lagrangian dual bound min over (lam, kap, mu) >= 0 of max(g*, 0) T + lam E0, where g* is the best
  long-run rate of [delivered - lam energy + kap (0.05 attempts - over-cap attempts) + mu (cap delivered -
  (1 - cap) abandoned)] per second over all tables. For every rule meeting the caps, the added terms sum to >= 0, so
  the bound holds for all of them; any multipliers give a valid bound (grid, then coordinate refinement). Reported
  with the primal value (the best mix found on the evaluation half itself) to show how tight it is.

Abandonment guardrail (owner's correction, 2026-12-24; main results): every rule may abandon at most 1 percentage
point more items than HHH (GR-ConvNet on the robot for all three attempts, GPU awake) in the same scenario: on the
selection half when choosing, reported again on the evaluation half and on fresh shift seeds. The adaptive rule meets
it through the linear programme's abandonment constraint (equivalently, a penalty mu per abandoned item adjusted
until the cap is met). Equal abandonment: the adaptive rule re-chosen with the cap set to the chosen fixed rule's own
abandonment. Uncapped versions are a sensitivity only.

Selection on the selection-half placements, evaluation on the evaluation half; intervals: cond bootstrap over the
evaluation half (objects, then placements; rules fixed). A Monte Carlo run on fresh shift seeds checks the model.
"""
from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import replace

import numpy as np
from scipy.optimize import linprog

from scripts import q3_pilot_shift as F
from sim.params import with_values
from sim.scene_tree import OUT_TYPES, STOP, base_code, code, node_rows, r_family, shift_success

OPTS = ["O:H", "O:Hm20", "H", "Hm20", "L", "Lm20"]
FIRST = ["O:H", "H", "L"]
REMOTE = {"O:H", "O:Hm20"}
HEAVY = {"H", "Hm20"}
LIGHT_OF = {"O:H": "L", "O:Hm20": "Lm20"}           # upload timeout falls back to the light network
CAP_SHARE = 0.05
ABAND_MARGIN = 0.01
LEAK = 1e-7                      # GPU-awake -> asleep leak per transition (keeps chains unichain); --leak changes it


# ------------------------------------------------------------------ scene-tree nodes
def build_nodes():
    nodes = [(0, None, None)]
    child = {}
    for f in FIRST:
        child[(0, f)] = len(nodes)
        nodes.append((1, f, None))
    for f in FIRST:
        for s in OPTS:
            child[(child[(0, f)], s)] = len(nodes)
            nodes.append((2, f, s))
    return nodes, child


NODES, CHILD = build_nodes()
NN = len(NODES)


def allowed(n):
    return FIRST if NODES[n][0] == 0 else OPTS


KEYS = [(n, o) for n in range(NN) for o in allowed(n)]
KEY_IX = {k: i for i, k in enumerate(KEYS)}


def tree_rows(td, o_penalty=0.0):
    """Per (node, option): the (S, 5) rows, and the path factor of each node (product of retry-failure shares)."""
    if o_penalty:
        td = replace(td, p1o=shift_success(td.p1o, o_penalty, td.pooled_fail_mix), o_delta=td.o_delta + o_penalty)
    S = len(td.scenes)
    sc = np.arange(S)
    R, P = {}, {0: np.ones(S)}
    for n, (d, f, s) in enumerate(NODES):
        h0 = STOP if d == 0 else int(base_code(code(f)))
        h1 = STOP if d < 2 else int(base_code(code(s)))
        for o in allowed(n):
            R[(n, o)] = node_rows(td, sc, d, h0, h1, np.full(S, code(o)), F.E_CEIL)
            if d < 2:
                P[CHILD[(n, o)]] = P[n] * R[(n, o)][:, 2:].sum(1)
    Rk = np.stack([R[k] for k in KEYS])                  # (K, S, 5)
    Pk = np.stack([P[n] for n, _ in KEYS])               # (K, S)
    return Rk, Pk


def stats(Rk, Pk, w):
    """(K, 5) outcome probabilities per (node, option) under scene weights w (S,)."""
    wn = Pk * w[None, :]
    tot = wn.sum(1, keepdims=True)
    agg = np.einsum("ks,ksj->kj", wn, Rk) / np.maximum(tot, 1e-300)
    return np.where(tot > 0, agg, Rk.mean(1))


# ------------------------------------------------------------------ scenario costs
def scenario(base_w=43.2, idle_w=7.0, shift_h=8.0, avail=0.95, outage_s=5.0, goodput_mbps=10.0, rtt_s=None,
             up_extra_j=0.0, o_penalty=0.0):
    s = F.scenario("light", shift_h=shift_h)
    pr = with_values(s.profile, p_base_w=base_w, p_gpu_idle_w=idle_w)
    s = replace(s, profile=pr)
    tk = s.task
    tx = tk.frame_bits.value / (goodput_mbps * 1e6)
    rtt = tk.rtt_s.value if rtt_s is None else rtt_s
    return {"P_bg": pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value,
            "P_mv": pr.p_arm_move_w.value, "lat_l": pr.lat_light_s.value, "lat_h": pr.lat_heavy_s.value,
            "wake": pr.gpu_wake_s.value, "P_gi": pr.p_gpu_idle_w.value, "P_gs": pr.p_gpu_sleep_w.value,
            "inc_h": pr.p_heavy_inc_w.value, "inc_l": pr.p_light_inc_w.value, "inc_r": pr.p_radio_inc_w.value,
            "tx": tx, "lat_up": tk.lat_edge_s.value + tx + rtt, "timeout": tk.offload_timeout_s.value,
            "cap": tk.latency_cap_s.value, "travel": tk.travel_s.value, "T": s.shift_s, "E0": s.energy_budget_j,
            "avail": avail, "outage_s": outage_s, "up_extra_j": up_extra_j, "o_penalty": o_penalty}


def link_up_prob(c, up_now, d):
    a, D = c["avail"], c["outage_s"]
    if a >= 1.0:
        return 1.0
    U = D * a / (1 - a)
    tau = 1.0 / (1.0 / U + 1.0 / D)
    e = np.exp(-d / tau)
    return a + (1 - a) * e if up_now else a * (1 - e)


# ------------------------------------------------------------------ semi-Markov decision process
def actions_for(n, link):
    acts = []
    for o in allowed(n):
        if o in REMOTE and not link:
            continue
        for keep in (0, 1):
            acts.append(("att", o, keep))
    if not link:
        acts += [("wait", None, 0), ("wait", None, 1)]
    acts += [("give", None, 0), ("give", None, 1)]
    return acts


ACTS = {(n, l): actions_for(n, l) for n in range(NN) for l in (0, 1)}
AMAX = max(len(v) for v in ACTS.values())
NS = NN * 4


def sidx(n, link, gpu):
    return n * 4 + link * 2 + gpu


def structure(c, td):
    """Everything about (state, action, outcome) that does not depend on the outcome probabilities."""
    t_out = np.concatenate([[td.t_type["success"]], [td.t_type[k] for k in OUT_TYPES]])
    mv_out = np.concatenate([[td.mv_type["success"]], [td.mv_type[k] for k in OUT_TYPES]])
    U = {k: np.zeros((NS, AMAX, 5)) for k in ("dur", "energy", "deliv", "aband")}
    PU = np.zeros((NS, AMAX, 5, NS))
    key = np.full((NS, AMAX), -1)                         # -1: deterministic action (outcome 0 with probability 1)
    oc = np.zeros((NS, AMAX))
    att = np.zeros((NS, AMAX))
    valid = np.zeros((NS, AMAX), bool)
    for n in range(NN):
        depth = NODES[n][0]
        for link in (0, 1):
            for gpu in (0, 1):
                s = sidx(n, link, gpu)
                for ai, (kind, o, keep) in enumerate(ACTS[(n, link)]):
                    valid[s, ai] = True
                    if kind in ("wait", "give"):
                        g_next = int(gpu and keep)
                        P_g = c["P_gi"] if g_next else c["P_gs"]
                        if kind == "wait":
                            d = c["outage_s"]
                            U["dur"][s, ai, 0] = d
                            U["energy"][s, ai, 0] = (c["P_bg"] + P_g) * d
                            PU[s, ai, 0, sidx(n, 1, g_next)] = 1.0
                        else:
                            d = c["travel"]
                            U["dur"][s, ai, 0] = d
                            U["energy"][s, ai, 0] = (c["P_bg"] + P_g) * d
                            U["aband"][s, ai, 0] = 1.0
                            pu = link_up_prob(c, link, d)
                            PU[s, ai, 0, sidx(0, 1, g_next)] += pu
                            PU[s, ai, 0, sidx(0, 0, g_next)] += 1 - pu
                        continue
                    eff, w = o, 0.0
                    einf = erad = 0.0
                    if o in REMOTE:
                        if c["lat_up"] > c["timeout"]:
                            eff = LIGHT_OF[o] if depth > 0 else "L"
                            lat = c["timeout"] + c["lat_l"]
                            erad = c["inc_r"] * c["timeout"] + c["up_extra_j"]
                            einf = c["inc_l"] * c["lat_l"]
                        else:
                            lat = c["lat_up"]
                            erad = c["inc_r"] * c["tx"] + c["up_extra_j"]
                    elif o in HEAVY:
                        w = 0.0 if gpu else c["wake"]
                        lat = c["lat_h"] + w
                        einf = c["inc_h"] * c["lat_h"]
                    else:
                        lat = c["lat_l"]
                        einf = c["inc_l"] * c["lat_l"]
                    key[s, ai] = KEY_IX[(n, eff)]
                    att[s, ai] = 1.0
                    oc[s, ai] = float(lat > c["cap"] + 1e-12)
                    for k in range(5):
                        d_att = lat + t_out[k]
                        if o in HEAVY:
                            g_next = keep
                            e_g = c["P_gi"] * (w + c["lat_h"]) + (c["P_gi"] if keep else c["P_gs"]) * (d_att - w - c["lat_h"])
                        else:
                            g_next = int(gpu and keep)
                            e_g = (c["P_gi"] if g_next else c["P_gs"]) * d_att
                        e = c["P_bg"] * d_att + c["P_mv"] * mv_out[k] + einf + erad + e_g
                        if k in (0, 1) or depth == 2:
                            e += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * c["travel"]
                            dd, nxt = d_att + c["travel"], 0
                            U["deliv"][s, ai, k] = float(k == 0)
                            U["aband"][s, ai, k] = float(k != 0)
                        else:
                            dd, nxt = d_att, CHILD[(n, eff)]
                        U["dur"][s, ai, k] = dd
                        U["energy"][s, ai, k] = e
                        pu = link_up_prob(c, link, dd)
                        PU[s, ai, k, sidx(nxt, 1, g_next)] += pu
                        PU[s, ai, k, sidx(nxt, 0, g_next)] += 1 - pu
    return {"U": U, "PU": PU, "key": key, "oc": oc, "att": att, "valid": valid}


def fill(st_k, S):
    """Expected quantities and transitions for outcome probabilities st_k (K, 5)."""
    Pp = np.zeros((NS, AMAX, 5))
    det = S["key"] < 0
    Pp[det, 0] = 1.0
    Pp[~det] = st_k[S["key"][~det]]
    Q = {k: (Pp * v).sum(2) for k, v in S["U"].items()}
    Q["oc"], Q["att"] = S["oc"], S["att"]
    Pm = np.einsum("sak,sakt->sat", Pp, S["PU"])
    awake = np.arange(1, NS, 2)
    leak = LEAK * Pm[:, :, awake]
    Pm[:, :, awake] -= leak
    Pm[:, :, awake - 1] += leak
    return Q, Pm


def reward(Q, lam, kap, mu=0.0, cab=0.0):
    return (Q["deliv"] - lam * Q["energy"] + kap * (CAP_SHARE * Q["att"] - Q["oc"])
            + mu * (cab * Q["deliv"] - (1 - cab) * Q["aband"]))


IX = np.arange(NS)


def evaluate(pol, Q, Pm):
    """Long-run rates per second of one table: delivered d, power p, abandoned b, attempts a, over-cap attempts o."""
    Pp = Pm[IX, pol]
    A = np.vstack([(Pp.T - np.eye(NS)), np.ones((1, NS))])
    b = np.zeros(NS + 1)
    b[-1] = 1
    pi = np.clip(np.linalg.lstsq(A, b, rcond=None)[0], 0, None)
    pi /= pi.sum()
    q = {k: float(pi @ Q[k][IX, pol]) for k in ("deliv", "energy", "dur", "oc", "att", "aband")}
    T = q["dur"]
    return {"d": q["deliv"] / T, "p": q["energy"] / T, "b": q["aband"] / T, "a": q["att"] / T, "o": q["oc"] / T}


def policy_iteration(Q, Pm, valid, lam, kap, mu=0.0, cab=0.0, init=None):
    r = np.where(valid, reward(Q, lam, kap, mu, cab), -np.inf)
    tau = Q["dur"]
    pol = init.copy() if init is not None else np.argmax(valid, 1)
    for _ in range(200):
        M = np.eye(NS) - Pm[IX, pol]
        M[:, 0] = tau[IX, pol]
        x = np.linalg.solve(M, r[IX, pol])
        g, h = x[0], x.copy()
        h[0] = 0.0
        Qv = np.where(valid, r - g * tau + Pm @ h, -np.inf)
        best = Qv.max(1)
        new = np.where(Qv[IX, pol] >= best - 1e-10, pol, Qv.argmax(1))
        if np.array_equal(new, pol):
            break
        pol = new
    return g, pol


# ------------------------------------------------------------------ mixes of tables
def mix_metrics(rates, w, c):
    """Tables used in time shares w (normalised), run until the battery or the shift ends."""
    w = np.asarray(w, float) / np.sum(w)
    m = {k: float(sum(wi * r[k] for wi, r in zip(w, rates))) for k in ("d", "p", "b", "a", "o")}
    t_end = min(c["T"], c["E0"] / m["p"])
    return {"items": m["d"] * t_end, "ends_by": "battery" if c["E0"] / m["p"] < c["T"] else "time",
            "oc_share": m["o"] / max(m["a"], 1e-12), "aband_share": m["b"] / max(m["b"] + m["d"], 1e-12),
            "energy_per_delivered_j": m["p"] / max(m["d"], 1e-12), "_m": m}


def lp_mix(rates, c, cab=None):
    """Best time shares over candidate tables: max deliveries s.t. time <= T, energy <= E0, over-cap attempts
    <= 5% of attempts, and (if cab) abandoned <= cab of items ended. Returns (support indices, shares) or None."""
    d = np.array([r["d"] for r in rates])
    p = np.array([r["p"] for r in rates])
    A = [np.ones(len(rates)), p, np.array([r["o"] - CAP_SHARE * r["a"] for r in rates])]
    bnd = [c["T"], c["E0"], 0.0]
    if cab is not None:
        A.append(np.array([r["b"] - cab * (r["b"] + r["d"]) for r in rates]))
        bnd.append(0.0)
    res = linprog(-d, A_ub=np.array(A), b_ub=np.array(bnd), bounds=(0, None), method="highs")
    if res.status != 0 or res.x is None or res.x.sum() <= 0:
        return None
    x = res.x
    sup = np.nonzero(x > 1e-6 * x.max())[0]
    return sup, x[sup], -res.fun


# ------------------------------------------------------------------ fixed rules
def up_seqs():
    out = [("O:H", None, None)]
    for a2 in ("O:H", "O:Hm20"):
        out.append(("O:H", a2, None))
        for a3 in ("O:H", "O:Hm20"):
            out.append(("O:H", a2, a3))
    return out


def fixed_table(up, down, keep):
    pol = np.zeros(NS, dtype=int)
    for n in range(NN):
        depth = NODES[n][0]
        for link in (0, 1):
            o = (up if link else down)[depth]
            acts = ACTS[(n, link)]
            want = ("att", o, keep) if o is not None else ("give", None, keep)
            ai = acts.index(want) if want in acts else acts.index(("give", None, keep))
            for gpu in (0, 1):
                pol[sidx(n, link, gpu)] = ai
    return pol


FIXED = [(u, p.seq, k) for u in up_seqs() for p in r_family() for k in (0, 1)]
FIXED_TABLES = [fixed_table(u, d, k) for u, d, k in FIXED]
HHH_TABLE = fixed_table(("H", "H", "H"), ("H", "H", "H"), 1)
ONROBOT = [(p.seq, k) for p in r_family() for k in (0, 1)]        # no offloading at all: reference for loss cases
ONROBOT_TABLES = [fixed_table(s, s, k) for s, k in ONROBOT]


def fixed_name(u, d, k):
    f = lambda s: "-".join(x for x in s if x is not None)       # noqa: E731
    return f"up {f(u)} | down {f(d)} | GPU {'stays awake' if k else 'sleeps after use'}"


def best_fixed(rates_fixed, c, cab=None):
    best = None
    for i, r in enumerate(rates_fixed):
        m = mix_metrics([r], [1.0], c)
        if m["oc_share"] > CAP_SHARE + 1e-9 or (cab is not None and m["aband_share"] > cab + 1e-9):
            continue
        if best is None or m["items"] > best[1]["items"]:
            best = (i, m)
    return best


# ------------------------------------------------------------------ multiplier grid, candidates, dual bound
LAMS = (0.0, 2e-4, 4e-4, 5e-4, 6e-4, 7e-4, 7.5e-4, 8e-4, 8.5e-4, 9e-4, 1e-3, 1.2e-3, 1.5e-3, 2e-3, 3e-3)
KAPS = (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0)
MUS = (0.0, 0.03, 0.1, 0.3, 1.0, 3.0, 10.0)


def candidates(Q, Pm, valid, cab_list):
    """Tables optimal for some multipliers on the grid (deduplicated), for each abandonment cap in cab_list."""
    seen, out = set(), []
    for cab in cab_list:
        for mu in (MUS if cab is not None else (0.0,)):
            for kap in KAPS:
                pol = None
                for lam in LAMS:
                    _, pol = policy_iteration(Q, Pm, valid, lam, kap, mu, cab or 0.0, init=pol)
                    k = pol.tobytes()
                    if k not in seen:
                        seen.add(k)
                        out.append(pol.copy())
    return out


def dual_bound(Q, Pm, valid, c, cab=None):
    """min over (lam, kap, mu) >= 0 of max(g*, 0) T + lam E0: grid, then coordinate golden-section refinement."""
    def f(lam, kap, mu):
        g, _ = policy_iteration(Q, Pm, valid, lam, kap, mu, cab or 0.0)
        return max(g, 0.0) * c["T"] + lam * c["E0"]
    best = (np.inf, 0, 0, 0)
    for kap in KAPS:
        for mu in (MUS if cab is not None else (0.0,)):
            for lam in LAMS:
                v = f(lam, kap, mu)
                if v < best[0]:
                    best = (v, lam, kap, mu)
    v, lam, kap, mu = best
    gr = (np.sqrt(5) - 1) / 2

    def golden(fun, lo, hi, n=18):
        a, b = lo, hi
        x1, x2 = b - gr * (b - a), a + gr * (b - a)
        f1, f2 = fun(x1), fun(x2)
        for _ in range(n):
            if f1 <= f2:
                b, x2, f2 = x2, x1, f1
                x1 = b - gr * (b - a)
                f1 = fun(x1)
            else:
                a, x1, f1 = x1, x2, f2
                x2 = a + gr * (b - a)
                f2 = fun(x2)
        return (x1, f1) if f1 <= f2 else (x2, f2)
    for _ in range(3):
        x, fx = golden(lambda z: f(z, kap, mu), 0.0, max(2 * lam, 1e-4))
        if fx < v:
            v, lam = fx, x
        x, fx = golden(lambda z: f(lam, z, mu), 0.0, max(2 * kap, 0.05))
        if fx < v:
            v, kap = fx, x
        if cab is not None:
            x, fx = golden(lambda z: f(lam, kap, z), 0.0, max(2 * mu, 0.2))
            if fx < v:
                v, mu = fx, x
    return {"value": float(v), "lam": float(lam), "kap": float(kap), "mu": float(mu)}


# ------------------------------------------------------------------ one scenario
def _fmt(m):
    return {"items": m["items"], "abandoned_pct": 100 * m["aband_share"], "energy_per_delivered_j": m["energy_per_delivered_j"],
            "ends_by": m["ends_by"], "latency_over_cap_pct": 100 * m["oc_share"]}


def adaptive_from(cands_rates, fixed_rates, c, cab):
    """LP mix over all candidates (tables from the multiplier grid and all fixed rules)."""
    allr = cands_rates + fixed_rates
    r = lp_mix(allr, c, cab)
    if r is None:
        return None
    sup, x, _ = r
    return {"support": [int(i) for i in sup], "shares": (x / x.sum()).tolist()}


def run_scenario(tag, c, trees, boot_W, log=print):
    t0 = time.time()
    td_sel, td_ev = trees
    Rs, Ps = tree_rows(td_sel, c["o_penalty"])
    Re, Pe = tree_rows(td_ev, c["o_penalty"])
    Sst = structure(c, td_ev)
    Qs, Pms = fill(stats(Rs, Ps, np.ones(len(td_sel.scenes))), Sst)
    Qe, Pme = fill(stats(Re, Pe, np.ones(len(td_ev.scenes))), Sst)
    valid = Sst["valid"]
    hhh_s, hhh_e = evaluate(HHH_TABLE, Qs, Pms), evaluate(HHH_TABLE, Qe, Pme)
    a_hhh_s = mix_metrics([hhh_s], [1], c)["aband_share"]
    a_hhh_e = mix_metrics([hhh_e], [1], c)["aband_share"]
    cab_s, cab_e = a_hhh_s + ABAND_MARGIN, a_hhh_e + ABAND_MARGIN
    rf_s = [evaluate(p, Qs, Pms) for p in FIXED_TABLES]
    bf = best_fixed(rf_s, c, cab_s)
    bfu = best_fixed(rf_s, c, None)
    cab_list = [cab_s, None] + ([bf[1]["aband_share"]] if bf else [])
    cands = candidates(Qs, Pms, valid, cab_list)
    rc_s = [evaluate(p, Qs, Pms) for p in cands]
    tables = cands + FIXED_TABLES

    def eval_rule(rule, Q, Pm):
        return mix_metrics([evaluate(tables[i], Q, Pm) for i in rule["support"]], rule["shares"], c)

    out = {"tag": tag, "inputs": {k: c[k] for k in ("avail", "outage_s", "T", "E0", "P_bg", "P_gi", "lat_up", "tx",
                                                     "up_extra_j", "o_penalty")},
           "HHH_eval": _fmt(mix_metrics([hhh_e], [1], c)),
           "abandon_cap_pct": {"selection": 100 * cab_s, "evaluation": 100 * cab_e},
           "n_candidate_tables": len(cands)}
    ad = adaptive_from(rc_s, rf_s, c, cab_s)
    adu = adaptive_from(rc_s, rf_s, c, None)
    eq = adaptive_from(rc_s, rf_s, c, bf[1]["aband_share"]) if bf else None
    # evaluation-half upper limit: dual bound (capped / uncapped) and the primal value over eval candidates
    ub = dual_bound(Qe, Pme, valid, c, cab_e)
    ubu = dual_bound(Qe, Pme, valid, c, None)
    cands_e = candidates(Qe, Pme, valid, [cab_e, None])
    rc_e = [evaluate(p, Qe, Pme) for p in cands_e]
    rf_e = [evaluate(p, Qe, Pme) for p in FIXED_TABLES]
    pe, peu = lp_mix(rc_e + rf_e, c, cab_e), lp_mix(rc_e + rf_e, c, None)
    main = {"upper_limit_dual_items": ub["value"], "upper_limit_primal_items": pe[2] if pe else None,
            "multipliers": ub}
    # in-sample headroom on the evaluation half: best fixed rule meeting the evaluation-half caps, against the
    # capped upper limit (dual bound and best mix found); no selection noise, same cap on both sides
    bf_e = best_fixed(rf_e, c, cab_e)
    allr_e = rc_e + rf_e
    if bf_e is None:
        main["in_sample"] = {"note": "no fixed rule meets the caps on the evaluation half"}
    else:
        fe = mix_metrics([rf_e[bf_e[0]]], [1], c)
        ins = {"fixed_rule": fixed_name(*FIXED[bf_e[0]]), "fixed": _fmt(fe),
               "gain_upper_limit_dual": ub["value"] / fe["items"] - 1}
        if pe is not None:
            pm = mix_metrics([allr_e[i] for i in pe[0]], pe[1], c)
            ins.update({"best_mix": _fmt(pm), "best_mix_tables": len(pe[0]), "gain_upper_limit_primal": pe[2] / fe["items"] - 1})
        main["in_sample"] = ins
    bfu_e = best_fixed(rf_e, c, None)
    if bfu_e is None:
        ins_u = {"note": "no fixed rule meets the latency limit on the evaluation half"}
    else:
        feu = mix_metrics([rf_e[bfu_e[0]]], [1], c)
        ins_u = {"fixed_rule": fixed_name(*FIXED[bfu_e[0]]), "fixed": _fmt(feu), "gain_upper_limit_dual": ubu["value"] / feu["items"] - 1}
        if peu is not None:
            pmu = mix_metrics([allr_e[i] for i in peu[0]], peu[1], c)
            ins_u.update({"best_mix": _fmt(pmu), "gain_upper_limit_primal": peu[2] / feu["items"] - 1})
    # reference: the best on-robot rule (no offloading), in sample on the evaluation half, capped and uncapped
    ro_e = [evaluate(p, Qe, Pme) for p in ONROBOT_TABLES]
    for lab, cab in (("capped", cab_e), ("uncapped", None)):
        bo = best_fixed(ro_e, c, cab)
        ref = {"rule": None} if bo is None else {
            "rule": "on-robot " + "-".join(x for x in ONROBOT[bo[0]][0] if x is not None) + (" | GPU stays awake" if ONROBOT[bo[0]][1] else " | GPU sleeps after use"),
            "eval": _fmt(bo[1])}
        (main if lab == "capped" else ins_u).setdefault("best_on_robot_in_sample", ref)
    if bf is None:
        main["note"] = "no fixed rule meets the abandonment cap and the latency limit on the selection half"
    else:
        fm = mix_metrics([rf_e[bf[0]]], [1], c)
        main["fixed_rule"] = fixed_name(*FIXED[bf[0]])
        main["fixed_eval"] = _fmt(fm)
        main["fixed_meets_caps_eval"] = bool(fm["aband_share"] <= cab_e + 1e-9 and fm["oc_share"] <= CAP_SHARE + 1e-9)
    if ad is None:
        main["note_adaptive"] = "no adaptive rule meets the caps on the selection half"
    else:
        am = eval_rule(ad, Qe, Pme)
        main["adaptive_tables"] = len(ad["support"])
        main["adaptive_eval"] = _fmt(am)
        main["adaptive_meets_caps_eval"] = bool(am["aband_share"] <= cab_e + 1e-9 and am["oc_share"] <= CAP_SHARE + 1e-9)
    if eq is not None:
        main["equal_abandonment_adaptive_eval"] = _fmt(eval_rule(eq, Qe, Pme))
    if bf is not None and ad is not None:
        main["gain_adaptive"] = main["adaptive_eval"]["items"] / main["fixed_eval"]["items"] - 1
        g_m, g_e = [], []
        for W in boot_W:
            Qb, Pmb = fill(stats(Re, Pe, W), Sst)
            nf = mix_metrics([evaluate(FIXED_TABLES[bf[0]], Qb, Pmb)], [1], c)["items"]
            g_m.append(eval_rule(ad, Qb, Pmb)["items"] / nf - 1)
            if eq is not None:
                g_e.append(eval_rule(eq, Qb, Pmb)["items"] / nf - 1)
        main["gain_adaptive_ci95"] = [float(np.percentile(g_m, 2.5)), float(np.percentile(g_m, 97.5))]
        if eq is not None:
            main["gain_equal_abandonment"] = main["equal_abandonment_adaptive_eval"]["items"] / main["fixed_eval"]["items"] - 1
            main["gain_equal_abandonment_ci95"] = [float(np.percentile(g_e, 2.5)), float(np.percentile(g_e, 97.5))]
    out["capped"] = main
    out["uncapped"] = {"upper_limit_dual_items": ubu["value"], "in_sample": ins_u}
    if bfu is not None and adu is not None:
        fmu = mix_metrics([rf_e[bfu[0]]], [1], c)
        amu = eval_rule(adu, Qe, Pme)
        out["uncapped"].update({"fixed_rule": fixed_name(*FIXED[bfu[0]]), "fixed_eval": _fmt(fmu), "adaptive_eval": _fmt(amu),
                                "gain_adaptive": amu["items"] / fmu["items"] - 1})
    else:
        out["uncapped"]["note"] = "no fixed rule (or no adaptive rule) meets the latency limit on the selection half"
    out["seconds"] = time.time() - t0
    out["_rules"] = {"tables": tables, "fixed": bf[0] if bf else None, "adaptive": ad,
                     "rates_sel": {i: (rc_s + rf_s)[i] for i in (ad["support"] if ad else [])}}
    if bf is not None and ad is not None and "gain_upper_limit_primal" in main.get("in_sample", {}):
        log(f"  {tag}: fixed {main['fixed_eval']['items']:.0f} ({main['fixed_eval']['abandoned_pct']:.1f}% ab.), "
            f"adaptive {main['adaptive_eval']['items']:.0f} ({main['adaptive_eval']['abandoned_pct']:.1f}%) "
            f"{100 * main['gain_adaptive']:+.1f}% [{100 * main['gain_adaptive_ci95'][0]:+.1f}, {100 * main['gain_adaptive_ci95'][1]:+.1f}]; "
            f"in-sample limit {100 * main['in_sample'].get('gain_upper_limit_primal', float('nan')):+.1f}% (dual "
            f"{100 * main['in_sample'].get('gain_upper_limit_dual', float('nan')):+.1f}%); uncapped "
            f"{100 * out['uncapped']['in_sample'].get('gain_upper_limit_primal', float('nan')):+.1f}% ({out['seconds']:.0f}s)", flush=True)
    elif "best_on_robot_in_sample" in main:
        ro = main["best_on_robot_in_sample"]
        log(f"  {tag}: {main.get('note', '')} {main.get('note_adaptive', '')} {main.get('in_sample', {}).get('note', '')}; "
            f"best on-robot rule {ro['rule']} {ro.get('eval', {}).get('items', float('nan')):.0f} items", flush=True)
    return out


# ------------------------------------------------------------------ Monte Carlo check on fresh shift seeds
def simulate(c, td, Rk, tables, shares, seeds):
    """Monte Carlo: sampled Markov link, scenes and outcomes, battery and shift limits. A mix of tables is
    realised by drawing the table for each item with probabilities that give the intended time shares."""
    S = len(td.scenes)
    n_run = len(seeds)
    rng = [np.random.default_rng(int(s)) for s in seeds]
    a, D = c["avail"], c["outage_s"]
    U = D * a / (1 - a) if a < 1 else np.inf
    t_out = np.concatenate([[td.t_type["success"]], [td.t_type[k] for k in OUT_TYPES]])
    tabs = tables
    q = np.asarray(shares, float)
    t = np.zeros(n_run)
    E = np.zeros(n_run)
    link = np.array([g.random() < a for g in rng])
    nxt = np.array([g.exponential(U if l else D) for g, l in zip(rng, link)])
    gpu = np.zeros(n_run, dtype=int)
    node = np.zeros(n_run, dtype=int)
    scene = np.zeros(n_run, dtype=int)
    which = np.zeros(n_run, dtype=int)
    deliv = np.zeros(n_run)
    aband = np.zeros(n_run)
    att = np.zeros(n_run)
    oc = np.zeros(n_run)

    def advance(i, dt):
        t[i] += dt
        while nxt[i] <= t[i]:
            link[i] = not link[i]
            nxt[i] += rng[i].exponential(U if link[i] else D)

    def new_item(i):
        node[i] = 0
        scene[i] = rng[i].integers(S)
        which[i] = rng[i].choice(len(q), p=q)

    for i in range(n_run):
        new_item(i)
    for i in range(n_run):
        while t[i] < c["T"] and E[i] < c["E0"]:
            pol = tabs[which[i]]
            n, l, g_ = node[i], int(link[i]), gpu[i]
            kind, o, keep = ACTS[(n, l)][pol[sidx(n, l, g_)]]
            if kind in ("wait", "give"):
                g_next = int(g_ and keep)
                P_g = c["P_gi"] if g_next else c["P_gs"]
                dt = (nxt[i] - t[i]) if kind == "wait" else c["travel"]
                E[i] += (c["P_bg"] + P_g) * dt
                gpu[i] = g_next
                advance(i, dt)
                if kind == "give":
                    aband[i] += 1
                    new_item(i)
                continue
            depth = NODES[n][0]
            eff, w, einf, erad = o, 0.0, 0.0, 0.0
            if o in REMOTE:
                if c["lat_up"] > c["timeout"]:
                    eff = LIGHT_OF[o] if depth > 0 else "L"
                    lat = c["timeout"] + c["lat_l"]
                    erad = c["inc_r"] * c["timeout"] + c["up_extra_j"]
                    einf = c["inc_l"] * c["lat_l"]
                else:
                    lat = c["lat_up"]
                    erad = c["inc_r"] * c["tx"] + c["up_extra_j"]
            elif o in HEAVY:
                w = 0.0 if g_ else c["wake"]
                lat = c["lat_h"] + w
                einf = c["inc_h"] * c["lat_h"]
            else:
                lat = c["lat_l"]
                einf = c["inc_l"] * c["lat_l"]
            row = Rk[KEY_IX[(n, eff)], scene[i]]
            k = min(int(np.searchsorted(np.cumsum(row), rng[i].random() * row.sum())), 4)
            d_att = lat + t_out[k]
            if o in HEAVY:
                g_next = keep
                e_g = c["P_gi"] * (w + c["lat_h"]) + (c["P_gi"] if keep else c["P_gs"]) * (d_att - w - c["lat_h"])
            else:
                g_next = int(g_ and keep)
                e_g = (c["P_gi"] if g_next else c["P_gs"]) * d_att
            E[i] += c["P_bg"] * d_att + einf + erad + e_g
            att[i] += 1
            oc[i] += lat > c["cap"] + 1e-12
            gpu[i] = g_next
            advance(i, d_att)
            if k in (0, 1) or depth == 2:
                if E[i] <= c["E0"]:
                    deliv[i] += k == 0
                    aband[i] += k != 0
                E[i] += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * c["travel"]
                advance(i, c["travel"])
                new_item(i)
            else:
                node[i] = CHILD[(n, eff)]
    return {"items": deliv, "aband_share": float(aband.sum() / max(aband.sum() + deliv.sum(), 1)),
            "energy_per_delivered_j": float(E.sum() / max(deliv.sum(), 1)), "oc_share": float(oc.sum() / max(att.sum(), 1))}


def item_probs(rates, shares):
    """Per-item draw probabilities that give time shares `shares`: proportional to share x items per second."""
    v = np.array([s * (r["d"] + r["b"]) for s, r in zip(shares, rates)])
    return v / v.sum()


# ------------------------------------------------------------------ main
def grid():
    out = []
    for base in (43.2, 30.0):
        for idle in (3.5, 7.0, 12.0):
            for shift in (8.0, 4.0):
                for D in (5.0, 120.0):
                    for a in (0.25, 0.5, 0.75, 0.95):
                        out.append((f"base {base} W, awake {idle} W, shift {shift:g} h, outage {D:g} s, link {a:.0%}",
                                    dict(base_w=base, idle_w=idle, shift_h=shift, outage_s=D, avail=a)))
    loss = {"slow link (0.1 Mbps goodput, RTT 0.1 s)": dict(goodput_mbps=0.1, rtt_s=0.1),
            "congested link (upload 1.5 s > 1 s timeout)": dict(goodput_mbps=0.0185, rtt_s=0.3),
            "high upload cost (50 J per upload)": dict(up_extra_j=50.0),
            "very high upload cost (200 J per upload)": dict(up_extra_j=200.0),
            "stronger compression (O success -5 points)": dict(o_penalty=0.05),
            "stronger compression (O success -10 points)": dict(o_penalty=0.10)}
    for name, kw in loss.items():
        for shift in (8.0, 4.0):
            for a in (0.5, 0.95):
                out.append((f"LOSS CASE {name}; shift {shift:g} h, link {a:.0%}, outage 5 s, base 43.2 W, awake 7 W",
                            dict(shift_h=shift, avail=a, outage_s=5.0, **kw)))
    return out


def main():
    global LEAK
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=400)
    ap.add_argument("--mc-seeds", type=int, default=40)
    ap.add_argument("--only", default=None, help="run only scenarios whose tag contains this text")
    ap.add_argument("--leak", type=float, default=1e-7)
    ap.add_argument("--no-mc", action="store_true")
    ap.add_argument("--add-onrobot", action="store_true",
                    help="only add the best on-robot reference to the scenarios already in --out/headroom.json")
    a = ap.parse_args()
    LEAK = a.leak
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "headroom.json")
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel = F.with_o(F.build_tree(sel, "measured", dur_from=df)[0], "measured")
    td_ev = F.with_o(F.build_tree(evl, "measured", dur_from=df)[0], "measured")
    if a.add_onrobot:
        old = json.load(open(path))
        kw_of = dict(grid())
        for sc in old["scenarios"]:
            c = scenario(**kw_of[sc["tag"]])
            Re, Pe = tree_rows(td_ev, c["o_penalty"])
            Qe, Pme = fill(stats(Re, Pe, np.ones(len(td_ev.scenes))), structure(c, td_ev))
            hhh = mix_metrics([evaluate(HHH_TABLE, Qe, Pme)], [1], c)
            ro_e = [evaluate(p, Qe, Pme) for p in ONROBOT_TABLES]
            for lab, cab in (("capped", hhh["aband_share"] + ABAND_MARGIN), ("uncapped", None)):
                bo = best_fixed(ro_e, c, cab)
                ref = {"rule": None} if bo is None else {
                    "rule": "on-robot " + "-".join(x for x in ONROBOT[bo[0]][0] if x is not None) + (" | GPU stays awake" if ONROBOT[bo[0]][1] else " | GPU sleeps after use"),
                    "eval": _fmt(bo[1])}
                tgt = sc["capped"] if lab == "capped" else sc["uncapped"]["in_sample"]
                tgt["best_on_robot_in_sample"] = ref
        json.dump(old, open(path, "w"), indent=1, default=float)
        print("on-robot reference added to", len(old["scenarios"]), "scenarios")
        return
    _, sobj = td_ev.scene_objects()
    boot_W = F.two_stage_weights(np.random.default_rng(F.BOOT_SEED + 401), sobj, a.boot)
    out = {"note": "EXPLORATORY; post hoc; the frozen analysis 9f8628b is unchanged. Main results: 'capped' (abandonment "
                   "at most HHH + 1 point); 'uncapped' is a sensitivity only.", "leak": LEAK, "scenarios": [],
           "validation": {}, "monte_carlo": []}
    # validation against the frozen shift simulator (eval half, link up ~99%)
    c = scenario(avail=0.99, outage_s=5.0)
    Re, Pe = tree_rows(td_ev)
    Qe, Pme = fill(stats(Re, Pe, np.ones(len(td_ev.scenes))), structure(c, td_ev))
    for name, (u, d, k), frozen in ((["O|H-Hm20", (("O:H", "O:Hm20", None), ("H", "Hm20", None), 0), 666.7]),
                                    (["L-L-L", (("L", "L", "L"), ("L", "L", "L"), 0), 547.7]),
                                    (["H-H-H", (("H", "H", "H"), ("H", "H", "H"), 1), 570.4])):
        m = mix_metrics([evaluate(fixed_table(u, d, k), Qe, Pme)], [1], c)
        out["validation"][name] = {"model_items": m["items"], "frozen_simulator_items": frozen,
                                   "ratio": m["items"] / frozen, "ends_by": m["ends_by"]}
        print(f"  validation {name}: model {m['items']:.1f} vs frozen simulator {frozen} ({100 * (m['items'] / frozen - 1):+.1f}%)", flush=True)
    json.dump(out, open(path, "w"), indent=1, default=float)
    for tag, kw in grid():
        if a.only and a.only not in tag:
            continue
        F.pause()
        c = scenario(**kw)
        res = run_scenario(tag, c, (td_sel, td_ev), boot_W)
        rules = res.pop("_rules")
        out["scenarios"].append(res)
        mc_pick = ("base 43.2 W, awake 7.0 W" in tag and ("link 50%" in tag or ("link 95%" in tag and "outage 120" in tag)))
        if mc_pick and not a.no_mc and rules["fixed"] is not None and rules["adaptive"] is not None:
            seeds = list(range(9000, 9000 + a.mc_seeds))
            Rr, _ = tree_rows(td_ev, c["o_penalty"])
            ad = rules["adaptive"]
            tabs = [rules["tables"][i] for i in ad["support"]]
            probs = item_probs([rules["rates_sel"][i] for i in ad["support"]], ad["shares"])
            mh = simulate(c, td_ev, Rr, [HHH_TABLE], [1.0], seeds)
            mf = simulate(c, td_ev, Rr, [FIXED_TABLES[rules["fixed"]]], [1.0], seeds)
            ma = simulate(c, td_ev, Rr, tabs, probs, seeds)
            g = ma["items"] / mf["items"] - 1
            se = g.std(ddof=1) / np.sqrt(len(g))
            cap = 100 * (mh["aband_share"] + ABAND_MARGIN)

            def fm(m):
                return {"items": float(m["items"].mean()), "abandoned_pct": 100 * m["aband_share"],
                        "energy_per_delivered_j": m["energy_per_delivered_j"], "latency_over_cap_pct": 100 * m["oc_share"],
                        "meets_cap": bool(100 * m["aband_share"] <= cap + 1e-9)}
            rec = {"tag": tag, "seeds": [seeds[0], seeds[-1]], "HHH": fm(mh), "abandon_cap_pct": cap,
                   "fixed": fm(mf), "adaptive": fm(ma), "gain_mean": float(ma["items"].mean() / mf["items"].mean() - 1),
                   "gain_paired_ci95": [float(g.mean() - 1.96 * se), float(g.mean() + 1.96 * se)],
                   "model_fixed_items": res["capped"]["fixed_eval"]["items"],
                   "model_adaptive_items": res["capped"]["adaptive_eval"]["items"]}
            out["monte_carlo"].append(rec)
            print(f"    MC {len(seeds)} fresh seeds: HHH ab. {rec['HHH']['abandoned_pct']:.1f}% (cap {cap:.1f}%); fixed "
                  f"{rec['fixed']['items']:.0f} ({rec['fixed']['abandoned_pct']:.1f}%), adaptive {rec['adaptive']['items']:.0f} "
                  f"({rec['adaptive']['abandoned_pct']:.1f}%), gain {100 * rec['gain_mean']:+.1f}%", flush=True)
        json.dump(out, open(path, "w"), indent=1, default=float)
    print("headroom check written", flush=True)


if __name__ == "__main__":
    main()
