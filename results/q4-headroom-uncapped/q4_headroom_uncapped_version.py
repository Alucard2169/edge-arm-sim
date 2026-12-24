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
- Shift: long-run (fluid) rates; items = delivery rate x min(shift, battery / power). No recharging.

Rules (tables over attempt history x link x GPU state):
- Fixed: one offload sequence when up (7) x one on-robot sequence when down (the 42 R sequences) x one GPU setting
  (sleep after each use, or stay awake) = 588 rules; the best one per scenario, within the latency limit.
- Upper limit: min over lam >= 0 (per J) and kap >= 0 (per over-cap attempt) of max(g*, 0) T + lam E0, where g* is
  the best long-run rate of [delivered - lam energy + kap (0.05 attempts - over-cap attempts)] per second over all
  tables (policy iteration on the semi-Markov chain). It knows link state, GPU state and the mean outage, and through
  lam it knows battery and time left: two tables mixed by battery and time left reach it.
- Adaptive rule actually evaluated: the two tables at the selection half's minimiser, mixed by battery and time left.

Selection on the selection-half placements, evaluation on the evaluation half; intervals: cond bootstrap over the
evaluation half (objects, then placements). A Monte Carlo run on fresh shift seeds checks the long-run model.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
import time
from dataclasses import replace

import numpy as np

from scripts import q3_pilot_shift as F
from sim.params import with_values
from sim.scene_tree import (A2, OUT_TYPES, STOP, base_code, code, node_rows, r_family, shift_success)

OPTS = ["O:H", "O:Hm20", "H", "Hm20", "L", "Lm20"]
FIRST = ["O:H", "H", "L"]
REMOTE = {"O:H", "O:Hm20"}
HEAVY = {"H", "Hm20"}
LIGHT_OF = {"O:H": "L", "O:Hm20": "Lm20"}           # upload timeout falls back to the light network
CAP_SHARE = 0.05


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


def tree_rows(td, o_penalty=0.0):
    """Per (node, option): the (S, 5) rows and the path factor of each node (product of retry-failure shares)."""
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
    return R, P


def stats(R, P, w):
    """Aggregated outcome probabilities per (node, option) under scene weights w (S,) or (B, S)."""
    out = {}
    for (n, o), r in R.items():
        wn = w * P[n]
        tot = wn.sum(-1, keepdims=True)
        out[(n, o)] = np.where(tot > 0, (wn @ r) / np.maximum(tot, 1e-300), r.mean(0))
    return out


# ------------------------------------------------------------------ scenario costs
def scenario(base_w=43.2, idle_w=7.0, shift_h=8.0, avail=0.95, outage_s=5.0, goodput_mbps=10.0, rtt_s=None,
             up_extra_j=0.0, o_penalty=0.0, capacity_wh=None):
    s = F.scenario("light", shift_h=shift_h)
    pr = with_values(s.profile, p_base_w=base_w, p_gpu_idle_w=idle_w,
                     **({"capacity_j": capacity_wh * 3600.0} if capacity_wh else {}))
    s = replace(s, profile=pr)
    tk = s.task
    tx = tk.frame_bits.value / (goodput_mbps * 1e6)
    rtt = tk.rtt_s.value if rtt_s is None else rtt_s
    return {"scn": s, "P_bg": pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value,
            "P_mv": pr.p_arm_move_w.value, "lat_l": pr.lat_light_s.value, "lat_h": pr.lat_heavy_s.value,
            "wake": pr.gpu_wake_s.value, "P_gi": pr.p_gpu_idle_w.value, "P_gs": pr.p_gpu_sleep_w.value,
            "inc_h": pr.p_heavy_inc_w.value, "inc_l": pr.p_light_inc_w.value, "inc_r": pr.p_radio_inc_w.value,
            "tx": tx, "lat_up": tk.lat_edge_s.value + tx + rtt, "timeout": tk.offload_timeout_s.value,
            "cap": tk.latency_cap_s.value, "travel": tk.travel_s.value, "T": s.shift_s, "E0": s.energy_budget_j,
            "avail": avail, "outage_s": outage_s, "up_extra_j": up_extra_j, "o_penalty": o_penalty}


def link_up_prob(c, up_now, d):
    a, D = c["avail"], c["outage_s"]
    if a >= 1.0:
        return np.ones_like(np.asarray(d, float))
    U = D * a / (1 - a)
    tau = 1.0 / (1.0 / U + 1.0 / D)
    e = np.exp(-np.asarray(d, float) / tau)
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


def build(c, st, t_s, t_f, mv_s, mv_f):
    """Arrays over (state, action): expected delivered, energy, duration, over-cap, attempts, abandoned; P (NS, AMAX, NS)."""
    Q = {k: np.zeros((NS, AMAX)) for k in ("deliv", "energy", "dur", "oc", "att", "aband")}
    Pm = np.zeros((NS, AMAX, NS))
    valid = np.zeros((NS, AMAX), bool)
    t_out = np.concatenate([[t_s], t_f])
    mv_out = np.concatenate([[mv_s], mv_f])
    for n in range(NN):
        depth = NODES[n][0]
        for link in (0, 1):
            for gpu in (0, 1):
                s = sidx(n, link, gpu)
                for ai, (kind, o, keep) in enumerate(ACTS[(n, link)]):
                    valid[s, ai] = True
                    if kind == "wait":
                        D = c["outage_s"]
                        g_next = gpu and keep
                        Q["dur"][s, ai] = D
                        Q["energy"][s, ai] = (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * D
                        Pm[s, ai, sidx(n, 1, int(g_next))] = 1.0
                        continue
                    if kind == "give":
                        g_next = gpu and keep
                        d = c["travel"]
                        Q["dur"][s, ai] = d
                        Q["energy"][s, ai] = (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * d
                        Q["aband"][s, ai] = 1.0
                        pu = link_up_prob(c, link, d)
                        Pm[s, ai, sidx(0, 1, int(g_next))] += pu
                        Pm[s, ai, sidx(0, 0, int(g_next))] += 1 - pu
                        continue
                    eff, w, oc = o, 0.0, 0.0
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
                    if eff == "Lm20" and depth == 0:
                        eff = "L"
                    oc = float(lat > c["cap"] + 1e-12)
                    p = st[(n, eff)]
                    Q["att"][s, ai] = 1.0
                    Q["oc"][s, ai] = oc
                    for k in range(5):
                        if p[k] <= 0:
                            continue
                        d_att = lat + t_out[k]
                        if o in HEAVY:
                            g_next = keep
                            e_g = c["P_gi"] * (w + c["lat_h"]) + (c["P_gi"] if keep else c["P_gs"]) * (d_att - w - c["lat_h"])
                        else:
                            g_next = int(gpu and keep)
                            e_g = (c["P_gi"] if g_next else c["P_gs"]) * d_att
                        e = c["P_bg"] * d_att + c["P_mv"] * mv_out[k] + einf + erad + e_g
                        ends = k in (0, 1) or depth == 2
                        if ends:
                            d_tr = c["travel"]
                            e += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * d_tr
                            dd, nxt = d_att + d_tr, 0
                            Q["deliv"][s, ai] += p[k] * (k == 0)
                            Q["aband"][s, ai] += p[k] * (k != 0)
                        else:
                            dd, nxt = d_att, CHILD[(n, eff)]
                        Q["dur"][s, ai] += p[k] * dd
                        Q["energy"][s, ai] += p[k] * e
                        pu = link_up_prob(c, link, dd)
                        Pm[s, ai, sidx(nxt, 1, int(g_next))] += p[k] * pu
                        Pm[s, ai, sidx(nxt, 0, int(g_next))] += p[k] * (1 - pu)
    # a 1e-7 leak from GPU-awake to GPU-asleep states keeps every table's chain unichain (a table that never wakes
    # the GPU but keeps it awake would otherwise have two closed classes); its effect on rates is negligible
    awake = np.arange(1, NS, 2)
    leak = 1e-7 * Pm[:, :, awake]
    Pm[:, :, awake] -= leak
    Pm[:, :, awake - 1] += leak
    return Q, Pm, valid


def reward(Q, lam, kap):
    return Q["deliv"] - lam * Q["energy"] + kap * (CAP_SHARE * Q["att"] - Q["oc"])


def evaluate(pol, Q, Pm):
    """Long-run rates of a table (array of action indices per state): stationary distribution of the embedded chain."""
    ix = np.arange(NS)
    Pp = Pm[ix, pol]
    A = np.vstack([(Pp.T - np.eye(NS)), np.ones((1, NS))])
    b = np.zeros(NS + 1)
    b[-1] = 1
    pi = np.linalg.lstsq(A, b, rcond=None)[0]
    pi = np.clip(pi, 0, None)
    pi /= pi.sum()
    q = {k: float(pi @ v[ix, pol]) for k, v in Q.items()}
    T = q["dur"]
    return {"d": q["deliv"] / T, "p": q["energy"] / T, "oc_share": q["oc"] / max(q["att"], 1e-12),
            "aband_share": q["aband"] / max(q["aband"] + q["deliv"], 1e-12), "att_per_item": q["att"] / max(q["aband"] + q["deliv"], 1e-12)}


def items(rates, c):
    t_end = min(c["T"], c["E0"] / rates["p"])
    return rates["d"] * t_end, ("battery" if c["E0"] / rates["p"] < c["T"] else "time")


def policy_iteration(Q, Pm, valid, lam, kap, init=None):
    r = reward(Q, lam, kap)
    r = np.where(valid, r, -np.inf)
    tau = Q["dur"]
    pol = init.copy() if init is not None else np.argmax(valid, 1)
    ix = np.arange(NS)
    for _ in range(200):
        Pp = Pm[ix, pol]
        M = np.eye(NS) - Pp
        M[:, 0] = tau[ix, pol]
        x = np.linalg.solve(M, r[ix, pol])
        g, h = x[0], x.copy()
        h[0] = 0.0
        Qv = r - g * tau + Pm @ h
        Qv = np.where(valid, Qv, -np.inf)
        best = Qv.max(1)
        new = np.where(Qv[ix, pol] >= best - 1e-10, pol, Qv.argmax(1))
        if np.array_equal(new, pol):
            return g, pol
        pol = new
    return g, pol


KAPS = (0.0, 0.01, 0.03, 0.1, 0.3, 1.0, 3.0)


def upper_limit(Q, Pm, valid, c, lam_max=4e-3):
    """min over (lam, kap) of max(g*, 0) T + lam E0; returns value, minimiser and the two tables around it."""
    best = (np.inf, None, None)
    for kap in KAPS:
        cache = {}

        def f(lam):
            if lam not in cache:
                g, pol = policy_iteration(Q, Pm, valid, lam, kap)
                cache[lam] = (max(g, 0.0) * c["T"] + lam * c["E0"], pol)
            return cache[lam][0]
        a, b = 0.0, lam_max
        gr = (np.sqrt(5) - 1) / 2
        x1, x2 = b - gr * (b - a), a + gr * (b - a)
        for _ in range(40):
            if f(x1) <= f(x2):
                b, x2 = x2, x1
                x1 = b - gr * (b - a)
            else:
                a, x1 = x1, x2
                x2 = a + gr * (b - a)
        cand = [0.0, (a + b) / 2]
        for lam in cand:
            v = f(lam)
            if v < best[0]:
                best = (v, lam, kap)
    v, lam, kap = best
    eps = max(lam * 0.01, 1e-7)
    _, p_lo = policy_iteration(Q, Pm, valid, max(lam - eps, 0.0), kap)
    _, p_hi = policy_iteration(Q, Pm, valid, lam + eps, kap)
    return {"value": float(v), "lam": float(lam), "kap": float(kap), "pol_fast": p_lo, "pol_lean": p_hi}


def mix_items(r1, r2, c, theta):
    d = theta * r1["d"] + (1 - theta) * r2["d"]
    p = theta * r1["p"] + (1 - theta) * r2["p"]
    t_end = min(c["T"], c["E0"] / p)
    return d * t_end, ("battery" if c["E0"] / p < c["T"] else "time"), theta * r1["oc_share"] + (1 - theta) * r2["oc_share"]


def theta_for(r1, r2, c):
    """Time share of the faster table so that power matches battery / shift (pacing); 1 if the faster one fits."""
    target = c["E0"] / c["T"]
    if r1["p"] <= target:
        return 1.0
    if abs(r1["p"] - r2["p"]) < 1e-12:
        return 0.0
    return float(np.clip((target - r2["p"]) / (r1["p"] - r2["p"]), 0.0, 1.0))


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
            seq = up if link else down
            o = seq[depth]
            acts = ACTS[(n, link)]
            want = ("att", o, keep) if o is not None else ("give", None, keep)
            ai = acts.index(want) if want in acts else acts.index(("give", None, keep))
            for gpu in (0, 1):
                pol[sidx(n, link, gpu)] = ai
    return pol


FIXED = [(u, p.seq, k) for u in up_seqs() for p in r_family() for k in (0, 1)]
FIXED_TABLES = [fixed_table(u, d, k) for u, d, k in FIXED]


def fixed_name(u, d, k):
    f = lambda s: "-".join(x for x in s if x is not None)       # noqa: E731
    return f"up {f(u)} | down {f(d)} | GPU {'stays awake' if k else 'sleeps after use'}"


def best_fixed(Q, Pm, c):
    best = None
    for i, pol in enumerate(FIXED_TABLES):
        r = evaluate(pol, Q, Pm)
        if r["oc_share"] > CAP_SHARE + 1e-9:
            continue
        n, _ = items(r, c)
        if best is None or n > best[0]:
            best = (n, i, r)
    return best


# ------------------------------------------------------------------ one scenario
def run_scenario(tag, c, trees, boot_W, log=print):
    t0 = time.time()
    td_sel, td_ev = trees
    Rs, Ps = tree_rows(td_sel, c["o_penalty"])
    Re, Pe = tree_rows(td_ev, c["o_penalty"])
    costs = (td_ev.t_type["success"], np.array([td_ev.t_type[k] for k in OUT_TYPES]),
             td_ev.mv_type["success"], np.array([td_ev.mv_type[k] for k in OUT_TYPES]))
    st_s = stats(Rs, Ps, np.ones(len(td_sel.scenes)))
    st_e = stats(Re, Pe, np.ones(len(td_ev.scenes)))
    Qs, Pms, vs = build(c, st_s, *costs)
    Qe, Pme, ve = build(c, st_e, *costs)
    # selection half: best fixed rule and the adaptive pair
    nf_s, fi, rf_s = best_fixed(Qs, Pms, c)
    ul_s = upper_limit(Qs, Pms, vs, c)
    r1s, r2s = evaluate(ul_s["pol_fast"], Qs, Pms), evaluate(ul_s["pol_lean"], Qs, Pms)
    th = theta_for(r1s, r2s, c)
    # evaluation half
    rf_e = evaluate(FIXED_TABLES[fi], Qe, Pme)
    nf_e, end_f = items(rf_e, c)
    r1e, r2e = evaluate(ul_s["pol_fast"], Qe, Pme), evaluate(ul_s["pol_lean"], Qe, Pme)
    na_e, end_a, oc_a = mix_items(r1e, r2e, c, th)
    ul_e = upper_limit(Qe, Pme, ve, c)
    # bootstrap over the evaluation half (policies fixed)
    gains = []
    for W in boot_W:
        st_b = stats(Re, Pe, W)
        Qb, Pmb, _ = build(c, st_b, *costs)
        nf_b, _ = items(evaluate(FIXED_TABLES[fi], Qb, Pmb), c)
        na_b, _, _ = mix_items(evaluate(ul_s["pol_fast"], Qb, Pmb), evaluate(ul_s["pol_lean"], Qb, Pmb), c, th)
        gains.append(na_b / nf_b - 1)
    gains = np.array(gains)
    out = {"tag": tag, "inputs": {k: c[k] for k in ("avail", "outage_s", "T", "E0", "P_bg", "P_gi", "lat_up", "tx",
                                                     "up_extra_j", "o_penalty")},
           "fixed_rule": fixed_name(*FIXED[fi]), "fixed_items_eval": nf_e, "fixed_ends_by": end_f,
           "fixed_oc_share_eval": rf_e["oc_share"], "fixed_aband_eval": rf_e["aband_share"],
           "adaptive_items_eval": na_e, "adaptive_ends_by": end_a, "adaptive_oc_share_eval": oc_a,
           "adaptive_lam_kap_sel": [ul_s["lam"], ul_s["kap"]], "adaptive_theta": th,
           "adaptive_aband_eval": th * r1e["aband_share"] + (1 - th) * r2e["aband_share"],
           "gain_adaptive": na_e / nf_e - 1,
           "gain_adaptive_ci95": [float(np.percentile(gains, 2.5)), float(np.percentile(gains, 97.5))],
           "upper_limit_items_eval": ul_e["value"], "gain_upper_limit": ul_e["value"] / nf_e - 1,
           "seconds": time.time() - t0}
    out["_tables"] = {"fixed": FIXED_TABLES[fi], "fast": ul_s["pol_fast"], "lean": ul_s["pol_lean"],
                      "rates_sel": (r1s, r2s), "theta": th}
    log(f"  {tag}: fixed {nf_e:.0f} ({end_f}), adaptive {na_e:.0f} ({end_a}) {100 * out['gain_adaptive']:+.1f}% "
        f"[{100 * out['gain_adaptive_ci95'][0]:+.1f}, {100 * out['gain_adaptive_ci95'][1]:+.1f}], "
        f"upper limit {100 * out['gain_upper_limit']:+.1f}%  ({out['seconds']:.0f}s)")
    return out


# ------------------------------------------------------------------ Monte Carlo check on fresh shift seeds
def simulate(c, td, R_rows, tables, seeds, theta=1.0, rates_sel=None):
    """Monte Carlo of table policies with a sampled Markov link, sampled scenes and outcomes, battery and shift
    limits. tables: one table, or (fast, lean) mixed by pacing: the faster table while remaining energy per
    remaining time covers its selection-half power, else the leaner one."""
    S = len(td.scenes)
    n_run = len(seeds)
    rng = [np.random.default_rng(int(s)) for s in seeds]
    a, D = c["avail"], c["outage_s"]
    U = D * a / (1 - a) if a < 1 else np.inf
    t = np.zeros(n_run)
    E = np.zeros(n_run)
    link = np.array([g.random() < a for g in rng])
    nxt = np.array([g.exponential(U if l else D) for g, l in zip(rng, link)])
    gpu = np.zeros(n_run, dtype=int)
    node = np.zeros(n_run, dtype=int)
    scene = np.array([g.integers(S) for g in rng])
    deliv = np.zeros(n_run)
    att = np.zeros(n_run)
    oc = np.zeros(n_run)
    which = np.zeros(n_run, dtype=int)
    done = np.zeros(n_run, bool)
    t_out = np.concatenate([[td.t_type["success"]], [td.t_type[k] for k in OUT_TYPES]])
    single = not isinstance(tables, tuple)
    tabs = (tables,) if single else tables

    def advance(i, dt):
        t[i] += dt
        while True:
            m = nxt[i] <= t[i]
            if not m.any():
                break
            j = i[m]
            link[j] = ~link[j]
            nxt[j] += np.array([rng[k].exponential(U if link[k] else D) for k in j])

    def new_item(i):
        node[i] = 0
        scene[i] = [rng[k].integers(S) for k in i]
        if not single:
            rem = (c["E0"] - E[i]) / np.maximum(c["T"] - t[i], 1e-9)
            which[i] = np.where(rem >= rates_sel[0]["p"], 0, 1)

    new_item(np.arange(n_run))
    steps = 0
    while True:
        done |= (t >= c["T"]) | (E >= c["E0"])
        idx = np.nonzero(~done)[0]
        if idx.size == 0 or steps > 200000:
            break
        steps += 1
        for i in idx:
            pol = tabs[which[i]]
            n, l, g_ = node[i], int(link[i]), gpu[i]
            kind, o, keep = ACTS[(n, l)][pol[sidx(n, l, g_)]]
            if kind == "wait":
                dt = nxt[i] - t[i]
                g_next = int(g_ and keep)
                E[i] += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * dt
                gpu[i] = g_next
                advance(np.array([i]), dt)
                continue
            if kind == "give":
                g_next = int(g_ and keep)
                E[i] += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * c["travel"]
                gpu[i] = g_next
                advance(np.array([i]), c["travel"])
                new_item(np.array([i]))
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
            row = R_rows[(n, eff)][scene[i]]
            k = int(np.searchsorted(np.cumsum(row), rng[i].random() * row.sum()))
            k = min(k, 4)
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
            advance(np.array([i]), d_att)
            if k == 0 and E[i] <= c["E0"] and t[i] <= c["T"] + d_att:
                deliv[i] += 1
            if k in (0, 1) or depth == 2:
                E[i] += (c["P_bg"] + (c["P_gi"] if g_next else c["P_gs"])) * c["travel"]
                advance(np.array([i]), c["travel"])
                new_item(np.array([i]))
            else:
                node[i] = CHILD[(n, eff)]
    return {"items": deliv, "oc_share": oc.sum() / max(att.sum(), 1)}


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
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=400)
    ap.add_argument("--mc-seeds", type=int, default=40)
    ap.add_argument("--only", default=None, help="run only scenarios whose tag contains this text")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "headroom.json")
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel = F.with_o(F.build_tree(sel, "measured", dur_from=df)[0], "measured")
    td_ev = F.with_o(F.build_tree(evl, "measured", dur_from=df)[0], "measured")
    _, sobj = td_ev.scene_objects()
    boot_W = F.two_stage_weights(np.random.default_rng(F.BOOT_SEED + 401), sobj, a.boot)
    out = {"note": "EXPLORATORY; post hoc; the frozen analysis 9f8628b is unchanged", "scenarios": [], "validation": {},
           "monte_carlo": []}

    # validation against the frozen shift simulator (eval half, link up ~99%): fixed tables vs items_eval
    c = scenario(avail=0.99, outage_s=5.0)
    Re, Pe = tree_rows(td_ev)
    costs = (td_ev.t_type["success"], np.array([td_ev.t_type[k] for k in OUT_TYPES]),
             td_ev.mv_type["success"], np.array([td_ev.mv_type[k] for k in OUT_TYPES]))
    Qe, Pme, _ = build(c, stats(Re, Pe, np.ones(len(td_ev.scenes))), *costs)
    for name, (u, d, k), frozen in ((["O|H-Hm20", (("O:H", "O:Hm20", None), ("H", "Hm20", None), 0), 666.7]),
                                    (["L-L-L", (("L", "L", "L"), ("L", "L", "L"), 0), 547.7]),
                                    (["H-H-H", (("H", "H", "H"), ("H", "H", "H"), 1), 570.4])):
        n_, end = items(evaluate(fixed_table(u, d, k), Qe, Pme), c)
        out["validation"][name] = {"model_items": n_, "frozen_simulator_items": frozen, "ratio": n_ / frozen, "ends_by": end}
        print(f"  validation {name}: model {n_:.1f} vs frozen simulator {frozen} ({100 * (n_ / frozen - 1):+.1f}%)", flush=True)
    json.dump(out, open(path, "w"), indent=1, default=float)

    mc_tags = []
    for tag, kw in grid():
        if a.only and a.only not in tag:
            continue
        F.pause()
        c = scenario(**kw)
        res = run_scenario(tag, c, (td_sel, td_ev), boot_W)
        tables = res.pop("_tables")
        out["scenarios"].append(res)
        # Monte Carlo on fresh shift seeds for a spread of base-value scenarios
        if ("base 43.2 W, awake 7.0 W" in tag and "link 50%" in tag) or ("base 43.2 W, awake 7.0 W" in tag and "link 95%" in tag
                                                                       and "outage 120" in tag):
            seeds = list(range(9000, 9000 + a.mc_seeds))
            Rr, _ = tree_rows(td_ev, c["o_penalty"])
            mf = simulate(c, td_ev, Rr, tables["fixed"], seeds)
            ma = simulate(c, td_ev, Rr, (tables["fast"], tables["lean"]), seeds, tables["theta"], tables["rates_sel"])
            g = ma["items"] / mf["items"] - 1
            se = g.std(ddof=1) / np.sqrt(len(g))
            out["monte_carlo"].append({"tag": tag, "fixed_items_mean": float(mf["items"].mean()),
                                       "adaptive_items_mean": float(ma["items"].mean()),
                                       "gain_mean": float(ma["items"].mean() / mf["items"].mean() - 1),
                                       "gain_paired_ci95": [float(g.mean() - 1.96 * se), float(g.mean() + 1.96 * se)],
                                       "model_fixed_items": res["fixed_items_eval"], "model_adaptive_items": res["adaptive_items_eval"],
                                       "oc_share_fixed": mf["oc_share"], "oc_share_adaptive": ma["oc_share"], "seeds": [seeds[0], seeds[-1]]})
            print(f"    MC {len(seeds)} fresh seeds: fixed {mf['items'].mean():.0f}, adaptive {ma['items'].mean():.0f} "
                  f"({100 * out['monte_carlo'][-1]['gain_mean']:+.1f}%)", flush=True)
        json.dump(out, open(path, "w"), indent=1, default=float)
    print("headroom check written")


if __name__ == "__main__":
    main()
