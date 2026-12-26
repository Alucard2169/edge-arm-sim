"""Phase 8, D7: time-varying upload rate (owner request 2026-12-26; POST HOC, added after Part 2 output was seen).

Calculation only. What is reused unchanged:
  - sim/radio.py World.rate_mbps: the frozen Phase I 3GPP TR 38.901 InF / 802.11ac VHT20 1SS link (path loss, 7.2 dB
    shadowing, spatial AR(1) along the aisle with 10 m correlation distance, temporal AR(1) with tau 5 s and a 0.3
    variance share, goodput = PHY x 0.65), ping-pong route over the 25 pick stations of the 100 m aisle, as World.item_x;
  - scripts/p8_engine.py attempt_cost8, the fixed policy family and the ideal's actions (Part 2 engine);
  - the frozen q10b outcome rates, durations, TRAVEL.

What is added:
  - The link state is the goodput level at the start of each attempt: 0 (outage) or one of the 9 MCS goodputs
    (4.225 ... 50.7 Mbps). The rate takes only these 10 values in the Phase I model, so no rate is rounded.
  - Level transitions are measured from the Phase I trace: for a retry, same station, after the attempt's duration;
    for the next item, next station on the ping-pong route, after the attempt's duration plus travel. Lags are on the
    World's 0.5 s grid up to 40 s (the temporal part has decorrelated by then: exp(-40/5) = 3e-4); longer lags use 40 s.
    Starting points: every station position on the route x every 10 s of the 8 h shift x seed, equally weighted.
  - The chain over (attempt 1-3, level) is first-order Markov in the level. Position on the route is not in the state;
    a trace-driven check (check_trace) measures what that costs.
  - Every call within an attempt uploads at the attempt-start rate.
  - Seeds 0-14 tune the threshold rule; seeds 15-29 test. All reported items are on the test chain.

Policies (owner, D7 item 2):
  - best fixed: the Part 2 fixed family. It learns only that the link is down (rate 0), as frozen, never the rate.
    Chosen as the best on the test chain that meets the cap (the committed definition); the best chosen on the
    tuning chain is also reported.
  - threshold rule: any fixed offload policy, plus one threshold: offload only if the current goodput >= theta,
    otherwise run that policy's link-down fallback (GR-ConvNet or GG-CNN2) on the robot. The policy and theta are
    tuned on the tuning chain under the cap and reported on the test chain. theta = the lowest level is the fixed
    policy itself.
  - ideal adaptive: the LP of p8_engine.ideal_lp over (attempt, level) states (upper bound within this chain).

Usage: python -m scripts.p8_d7 --chains | --waits | --grid | --check [--quick]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import os
import time

import numpy as np

import scripts.p8_engine as G
import scripts.q10b_final_analysis as N

OUT = os.environ.get("P8_OUT", "results/phase8")
CHAIN_DIR = "results/phase8"       # link chains and waits: time-model independent (tabulated by lag)
NL = 10
LAG_MAX_S = 40.0
T_STEP = 0.5
NLAG = int(round(LAG_MAX_S / T_STEP)) + 1
TUNE, TEST = tuple(range(15)), tuple(range(15, 30))
ENVS = ("mid-ap", "end-ap")


def levels():
    from sim.params import RadioParams
    r = RadioParams()
    g = sorted(set((np.asarray(r.phy_mbps.value) * r.mac_efficiency.value).round(6).tolist()))
    return np.array([0.0] + g)


LEVELS = levels()


def lev(rate):
    return np.searchsorted(LEVELS, np.asarray(rate) - 1e-6)


# ------------------------------------------------------------------ chains from the Phase I trace

def build_chain(env_name, seeds, shift_s=8 * 3600.0, t0_step=10.0):
    from scripts.q8_crop_wall_trials import pace
    from sim.params import ENVIRONMENTS, RadioParams
    from sim.radio import World
    env = ENVIRONMENTS[env_name]
    n_st = int(env.route_len_m // env.station_spacing_m)
    st = env.station_spacing_m / 2 + env.station_spacing_m * np.arange(n_st)
    cycle = np.concatenate([st, st[::-1]])            # World.item_x: ping-pong
    nxt = np.roll(cycle, -1)
    w = World(env, RadioParams(), list(seeds), shift_s + LAG_MAX_S + 600.0, 4, 3, tag="")
    t0 = np.arange(0.0, shift_s, t0_step)
    S, Pp, T0 = np.meshgrid(np.arange(len(seeds)), np.arange(len(cycle)), t0, indexing="ij")
    s, x0, x1, tt = S.ravel().astype(np.int64), cycle[Pp.ravel()], nxt[Pp.ravel()], T0.ravel()
    l0 = lev(w.rate_mbps(s, x0, tt))
    share = np.bincount(l0, minlength=NL) / l0.size
    Pr, Pn = np.zeros((NLAG, NL, NL)), np.zeros((NLAG, NL, NL))
    for L in range(NLAG):
        if L % 10 == 0:
            pace()
        for P, x in ((Pr, x0), (Pn, x1)):
            l1 = lev(w.rate_mbps(s, x, tt + L * T_STEP))
            P[L] = np.bincount(l0 * NL + l1, minlength=NL * NL).reshape(NL, NL)
    for P in (Pr, Pn):
        tot = P.sum(-1, keepdims=True)
        P[:] = np.where(tot > 0, P / np.maximum(tot, 1), share[None, None, :])
    return {"retry": Pr, "next": Pn, "share": share, "n": int(l0.size)}


W_EDGES = np.concatenate([np.arange(0.25, 60.0, 0.5), [90.0, 120.0, 180.0, 300.0, 600.0, 1200.0, 1800.0, 3600.0, 1e9]])


def build_wait(env_name, seeds, shift_s=8 * 3600.0, t0_step=10.0, extra_s=3600.0):
    """For attempt starts in outage (same sampling as build_chain): joint distribution of the wait until the rate at
    the same station is above zero again, and the level then. No exit within the shift plus one hour: the wait runs
    to the end of the series (share recorded)."""
    from scripts.q8_crop_wall_trials import pace
    from sim.params import ENVIRONMENTS, RadioParams
    from sim.radio import World
    env = ENVIRONMENTS[env_name]
    n_st = int(env.route_len_m // env.station_spacing_m)
    st = env.station_spacing_m / 2 + env.station_spacing_m * np.arange(n_st)   # each appears twice in the cycle
    w = World(env, RadioParams(), list(seeds), shift_s + extra_s + 600.0, 4, 3, tag="")
    tg = np.arange(0.0, shift_s + extra_s, T_STEP)
    n = tg.size
    starts = np.arange(0, int(shift_s / T_STEP), int(round(t0_step / T_STEP)))
    nb = len(W_EDGES) - 1
    P, Wsum = np.zeros((nb, NL)), np.zeros(nb)
    never = 0
    for si in range(len(seeds)):
        pace()
        for x in st:
            lv = lev(w.rate_mbps(np.full(n, si, dtype=np.int64), np.full(n, x), tg))
            idx = np.where(lv > 0, np.arange(n), n)
            nxt = np.minimum.accumulate(idx[::-1])[::-1]
            s0 = starts[lv[starts] == 0]
            j = nxt[s0]
            ok = j < n
            never += int((~ok).sum())
            wt = np.where(ok, (j - s0) * T_STEP, (n - s0) * T_STEP)
            l1 = np.where(ok, lv[np.minimum(j, n - 1)], 1)
            b = np.clip(np.searchsorted(W_EDGES, wt, side="right") - 1, 0, nb - 1)
            np.add.at(P, (b, l1), 1.0)
            np.add.at(Wsum, b, wt)
    cnt = P.sum(1)
    Wm = np.where(cnt > 0, Wsum / np.maximum(cnt, 1), 0.5 * (W_EDGES[:-1] + np.minimum(W_EDGES[1:], 7200.0)))
    tot = P.sum()
    P /= max(tot, 1.0)
    return {"wait_s": Wm, "wait_p": P, "n_outage_starts": int(tot), "share_never_within_series": never / max(tot, 1.0),
            "mean_wait_s": float((P.sum(1) * Wm).sum()), "p_wait_le_1s": float(P[Wm <= 1.0].sum())}


def save_waits():
    d, summ = {}, {}
    for env in ENVS:
        for tag, seeds in (("tune", TUNE), ("test", TEST)):
            wv = build_wait(env, seeds)
            d[f"{env}|{tag}|wait_s"], d[f"{env}|{tag}|wait_p"] = wv["wait_s"], wv["wait_p"]
            summ[f"{env}|{tag}"] = {k: v for k, v in wv.items() if k not in ("wait_s", "wait_p")}
            pw = wv["wait_p"].sum(1)
            summ[f"{env}|{tag}"]["wait_quantiles_s"] = {q: float(wv["wait_s"][np.searchsorted(np.cumsum(pw), q)])
                                                       for q in (0.5, 0.9, 0.99)}
            print(env, tag, json.dumps(summ[f"{env}|{tag}"]), flush=True)
    np.savez_compressed(os.path.join(OUT, "d7_waits.npz"), **d)
    json.dump(summ, open(os.path.join(OUT, "d7_waits_summary.json"), "w"), indent=1)


def chains_path():
    return os.path.join(CHAIN_DIR, "d7_chains.npz")


def save_chains():
    d = {}
    summ = {}
    for env in ENVS:
        for tag, seeds in (("tune", TUNE), ("test", TEST)):
            ch = build_chain(env, seeds)
            for k in ("retry", "next", "share"):
                d[f"{env}|{tag}|{k}"] = ch[k]
            summ[f"{env}|{tag}"] = {"share_by_level": dict(zip([f"{v:g}" for v in LEVELS], ch["share"].round(5).tolist())),
                                    "share_zero": float(ch["share"][0]),
                                    "share_below_10": float(ch["share"][LEVELS < 10].sum()),
                                    "median_mbps": float(LEVELS[np.searchsorted(np.cumsum(ch["share"]), 0.5)]),
                                    "p_same_level_retry_12s": float(np.trace(ch["retry"][24] * ch["share"][:, None])),
                                    "p_same_level_next_20s": float(np.trace(ch["next"][40] * ch["share"][:, None])),
                                    "samples": ch["n"]}
            print(env, tag, json.dumps(summ[f"{env}|{tag}"]), flush=True)
    np.savez_compressed(chains_path(), **d)
    json.dump(summ, open(os.path.join(OUT, "d7_chains_summary.json"), "w"), indent=1)


_CH = {}


def chain(env, tag):
    if not _CH:
        z = np.load(chains_path())
        for k in z.files:
            _CH[k] = z[k]
        wp = os.path.join(CHAIN_DIR, "d7_waits.npz")
        if os.path.exists(wp):
            z = np.load(wp)
            for k in z.files:
                _CH[k] = z[k]
    out = {k: _CH[f"{env}|{tag}|{k}"] for k in ("retry", "next", "share")}
    if f"{env}|{tag}|wait_s" in _CH:
        out["wait_s"], out["wait_p"] = _CH[f"{env}|{tag}|wait_s"], _CH[f"{env}|{tag}|wait_p"]
    return out


# ------------------------------------------------------------------ chain over (attempt, level)

class VTables:
    def __init__(self, robot, ch, **kw):
        fi = G.frozen_inputs()
        self.cs = [G.costs(robot, R_mbps=float(LEVELS[max(l, 1)]), **kw) for l in range(NL)]
        self.c = self.cs[1]
        self.P, self.t_type, self.mv_type = fi["P0"], fi["t_type"], fi["mv_type"]
        self.Pr, self.Pn = ch["retry"], ch["next"]
        self.wait = (ch.get("wait_s"), ch.get("wait_p"))
        self.cache = {}

    @staticmethod
    def lag(t):
        return min(int(round(t / T_STEP)), NLAG - 1)

    def row(self, i, key):
        ck = (i, key)
        if ck in self.cache:
            return self.cache[ck]
        k, l = divmod(i, NL)
        R, M = np.zeros(7), np.zeros(3 * NL)
        if key is None or key[0] is None:
            mode = key[1] if key is not None else "asleep"
            c = self.c
            R[0] = N.TRAVEL
            R[1] = (c["P_bg"] + G.gpu_base8(c, mode)) * N.TRAVEL
            R[3] = 1.0
            M[:NL] += self.Pn[self.lag(N.TRAVEL)][l]
        elif key[0] == "Owait":
            m, mode, sched, nxt_e = key
            okey = ("O", mode, True, False)
            if l > 0:
                R, M = self.row(i, okey)
            else:                                       # wait at the station for the link, then offload
                Wm, Wp = self.wait
                c = self.c
                Pbg = c["P_bg"] + G.gpu_base8(c, mode)
                over, nk = 0.0, 0.0
                for l2 in range(1, NL):
                    q = Wp[:, l2]
                    tot = q.sum()
                    if tot <= 0:
                        continue
                    Ro, Mo = self.row(k * NL + l2, okey)
                    wmean = float(q @ Wm) / tot
                    R = R + tot * Ro
                    R[0] += tot * wmean
                    R[1] += tot * Pbg * wmean
                    M = M + tot * Mo
                    lat2 = self.cs[l2]["lat_up"] + self.cs[l2]["cpu"]["O"]
                    over += float(q[(lat2 + Wm) > 1.0].sum())
                    nk = max(nk, Ro[6])
                R[4], R[5], R[6] = 1.0, over, nk
        else:
            m, mode, sched, nxt_e = key
            assert not (m == "O" and l == 0)
            c = self.cs[l]
            Pk = self.P[m][k]
            lat, keep, nper = 0.0, True, 0.0
            for y in range(5):
                p = Pk[y]
                t, e, lat, keep, n = G.attempt_cost8n(m, mode, c, self.t_type, self.mv_type, k, y, sched, nxt_e)
                end = y in G.ENDS or k == 2
                nk = 0 if end else k + 1
                M[nk * NL:(nk + 1) * NL] += p * (self.Pn if end else self.Pr)[self.lag(t)][l]
                R[0] += p * t
                R[1] += p * e
                R[2] += p * (y == 0)
                R[3] += p * (end and y != 0)
                nper += p * n
            R[4] = nper if G.PERCEPTION_CAP else 1.0
            R[5] = R[4] * float(lat > 1.0)
            R[6] = float(not keep)
        self.cache[ck] = (R, M)
        return R, M

    def evaluate(self, pols):
        n = 3 * NL
        R = np.array([[self.row(i, p[i])[0] for i in range(n)] for p in pols])
        M = np.array([[self.row(i, p[i])[1] for i in range(n)] for p in pols])
        Am = np.transpose(M, (0, 2, 1)) - np.eye(n)[None]
        Am[:, -1, :] = 1.0
        b = np.zeros((len(pols), n, 1))
        b[:, -1, 0] = 1.0
        pi = np.linalg.solve(Am, b)[..., 0]
        s = np.einsum("pi,pij->pj", pi, R)
        T, E0 = self.c["T"], self.c["E0"]
        with np.errstate(divide="ignore", invalid="ignore"):
            d_rate, e_rate = s[:, 2] / s[:, 0], s[:, 1] / s[:, 0]
            return {"items": d_rate * np.minimum(T, E0 / e_rate), "over_1s": s[:, 5] / s[:, 4],
                    "no_keep": s[:, 6] / s[:, 4], "abandoned": s[:, 3] / (s[:, 2] + s[:, 3]),
                    "offload_share": None}

    def ideal(self, cap=True, no_L=False):
        from scipy.optimize import linprog
        acts6 = G.ideal_actions(self.c["gating"], no_L=no_L)
        n = 3 * NL
        var = [(i, a) for i in range(n) for a in acts6[2 * (i // NL) + int(i % NL > 0)]]
        Rv = np.array([self.row(i, a)[0] for i, a in var])
        Mv = np.array([self.row(i, a)[1] for i, a in var])
        keep = Rv[:, 6] == 0
        Aeq = np.zeros((n, len(var)))
        for j, (i, a) in enumerate(var):
            Aeq[i, j] += 1.0
            Aeq[:, j] -= Mv[j]
        Aub, bub = [Rv[:, 0], Rv[:, 1]], [self.c["T"], self.c["E0"]]
        if cap:
            Aub.append(Rv[:, 5] + (Rv[:, 6] if KEEP_TOL else 0.0) - 0.05 * Rv[:, 4])
            bub.append(0.0)
        res = linprog(-Rv[:, 2], A_ub=np.array(Aub), b_ub=bub, A_eq=Aeq, b_eq=np.zeros(n),
                      bounds=[(0, None) if (kp or KEEP_TOL) else (0, 0) for kp in keep], method="highs")
        if res.status != 0:
            return {"items": float("nan"), "used": f"status {res.status}"}
        x = res.x
        used = {}
        for j, (i, a) in enumerate(var):
            if x[j] > 1e-6 * max(x.max(), 1e-12):
                used.setdefault(a[0] or "skip", []).append(i)
        o_lv = sorted({i % NL for i in used.get("O", [])})
        return {"items": float(x @ Rv[:, 2]), "O_levels": o_lv,
                "O_min_mbps": float(LEVELS[o_lv[0]]) if o_lv else float("nan")}


def to30(keys6):
    return tuple(keys6[2 * (i // NL) + int(i % NL > 0)] for i in range(3 * NL))


def no_L_name(name):
    return "L" not in name.rsplit(" [", 1)[0]


def rule_family(gating, no_L=False):
    """Every fixed policy that offloads, plus one rate threshold: offload only if the current goodput >= theta,
    otherwise do what the policy does when the link is down (its fallback, wake not foreseen). theta = the lowest
    level is the fixed policy itself, so the family nests the fixed offload policies."""
    fam = {}
    for name, k6 in G.fixed_family(gating).items():
        if "O" not in name.split("|")[0] or name.rsplit("[", 1)[1][:-1] in G.FIXED_EXCLUDED:
            continue
        if no_L and not no_L_name(name):
            continue
        for j in range(1, NL):
            keys = tuple(k6[2 * (i // NL) + int(i % NL >= j)] for i in range(3 * NL))
            fam[f"{name} + offload only if >= {LEVELS[j]:g} Mbps"] = keys
    return fam


def wait_family(gating):
    """Sensitivity only (owner 2026-12-26): always offload, waiting for the link to return; 1-3 attempts."""
    mode = "asleep" if gating else "awake"
    return {f"{'-'.join(['O'] * n)}, wait for the link [{mode}]":
            tuple(("Owait", mode, True, False) if i // NL < n else (None, mode, True, False) for i in range(3 * NL))
            for n in (1, 2, 3)}


KEEP_TOL = False   # sensitivity: attempts that cannot keep up with the duty share the 5% budget with the 1 s cap


def pick(ev, names, allowed=None):
    if KEEP_TOL:
        feas = ev["over_1s"] + ev["no_keep"] <= 0.05 + 1e-12
    else:
        feas = (ev["no_keep"] == 0) & (ev["over_1s"] <= 0.05 + 1e-12)
    if allowed is not None:
        feas &= allowed
    if not feas.any():
        return None
    j = int(np.argmax(np.where(feas, ev["items"], -np.inf)))
    return j


def point(robot, env, E, t, S, duty, no_L=False, **extra):
    """no_L (context run for VLA workloads, owner 2026-12-26): no GG-CNN2 anywhere; the fallback is the heavy model
    on the robot. extra: further G.costs arguments (awake, asleep, wake)."""
    kw = dict(E=E, t=t, S_bits=S, tau=duty, **extra)
    tb_tu, tb_te = VTables(robot, chain(env, "tune"), **kw), VTables(robot, chain(env, "test"), **kw)
    gating = tb_te.c["gating"]
    fam = G.fixed_family(gating)
    fn = [n for n in fam if (not no_L) or no_L_name(n)]
    mode = np.array([n.rsplit("[", 1)[1][:-1] for n in fn])
    allowed = ~np.isin(mode, G.FIXED_EXCLUDED)
    fk = [to30(fam[n]) for n in fn]
    ev_te, ev_tu = tb_te.evaluate(fk), tb_tu.evaluate(fk)
    rf = rule_family(gating, no_L=no_L)
    rn = list(rf)
    rv_tu, rv_te = tb_tu.evaluate([rf[n] for n in rn]), tb_te.evaluate([rf[n] for n in rn])
    row = {"robot": robot, "env": env, "E": E, "t": tb_te.c["lat_h"], "S": S, "duty": "once" if duty is None else duty}
    j = pick(ev_te, fn, allowed)
    row["fixed_name"] = fn[j] if j is not None else ""
    row["fixed_items"] = float(ev_te["items"][j]) if j is not None else float("nan")
    jt = pick(ev_tu, fn, allowed)
    row["fixed_tuned_name"] = fn[jt] if jt is not None else ""
    row["fixed_tuned_items_test"] = float(ev_te["items"][jt]) if jt is not None else float("nan")
    row["fixed_tuned_over_test"] = float(ev_te["over_1s"][jt]) if jt is not None else float("nan")
    r = pick(rv_tu, rn)
    row["rule_name"] = rn[r] if r is not None else ""
    for k, v in (("items", "items"), ("over", "over_1s"), ("nokeep", "no_keep")):
        row[f"rule_{k}"] = float(rv_te[v][r]) if r is not None else float("nan")
    row["rule_meets_cap_test"] = bool(r is not None and (
        (rv_te["over_1s"][r] + rv_te["no_keep"][r] <= 0.05 + 1e-12) if KEEP_TOL
        else (rv_te["over_1s"][r] <= 0.05 + 1e-12 and rv_te["no_keep"][r] == 0)))
    rb = pick(rv_te, rn)
    row["rule_best_on_test_items"] = float(rv_te["items"][rb]) if rb is not None else float("nan")
    if tb_te.wait[0] is not None:
        wf = wait_family(gating)
        wn = list(wf)
        wv = tb_te.evaluate([wf[n] for n in wn])
        jw = int(np.nanargmax(wv["items"]))
        row["wait_name"], row["wait_items_nocap"], row["wait_over"] = wn[jw], float(wv["items"][jw]), float(wv["over_1s"][jw])
        jc = pick(wv, wn)
        row["wait_items_cap"] = float(wv["items"][jc]) if jc is not None else float("nan")
        for n_ in (1, 3):
            row[f"wait_n{n_}_items"] = float(wv["items"][n_ - 1])
    idl = tb_te.ideal(cap=True, no_L=no_L)
    row["ideal_items"], row["ideal_O_min_mbps"] = idl["items"], idl.get("O_min_mbps", float("nan"))
    bf = row["fixed_items"]
    row["gain_ideal"] = row["ideal_items"] / bf - 1
    row["gain_rule"] = (row["rule_items"] / bf - 1) if row["rule_meets_cap_test"] else float("nan")
    row["rule_gap_to_ideal_pts"] = row["gain_ideal"] - row["gain_rule"]
    room = row["ideal_items"] - bf
    row["rule_capture"] = (row["rule_items"] - bf) / room if (room > 1e-9 and row["rule_meets_cap_test"]) else float("nan")
    return row


def grid(quick=False):
    from scripts.p8_part2 import E_GRID, S_GRID, DUTY, E_TODAY
    from scripts.q8_crop_wall_trials import pace
    path = os.path.join(OUT, f"d7_grid{'_quick' if quick else ''}.csv.gz")
    if os.path.exists(path):
        os.remove(path)
    header = None
    t0, n = time.time(), 0
    Eg = E_GRID[::4] if quick else E_GRID
    for robot in ("light", "industrial"):
        inc = G.costs(robot)["inc_h"]
        Es = sorted(set(Eg + [E_TODAY[robot]]))
        for env in ENVS:
            for duty in DUTY:
                rows = []
                for i, (E, S) in enumerate([(E, S) for E in Es for S in S_GRID]):
                    if i % 20 == 0:
                        pace()
                    rows.append(point(robot, env, E, E / inc, S, duty))
                with gzip.open(path, "at", newline="") as f:
                    header = header or list(rows[0])
                    w = csv.DictWriter(f, fieldnames=header)
                    if n == 0:
                        w.writeheader()
                    w.writerows(rows)
                n += len(rows)
                print(f"{time.strftime('%H:%M:%S')} {robot} {env} duty {duty}: {n} points, {time.time() - t0:.0f} s",
                      flush=True)


# ------------------------------------------------------------------ D3-style bound test at the sourced latencies

WORKLOADS = {   # name: (robot whose module runs it, sourced latency s, module datasheet max W, source) - part1 §4
    "pi0.5 (Orin)": ("light", 0.440, 60.0, "S-pre Pohland 5.2.4"),
    "GR00T N1.6 (Orin, RTTmax)": ("light", 0.2068, 60.0, "S-pub accepted, ASPLOS '27 Table 7"),
    "OpenVLA-OFT (Orin, RTTmax)": ("light", 0.5282, 60.0, "same"),
    "Cosmos-Policy (Orin, RTTmax)": ("light", 2.5584, 60.0, "same"),
    "pi0 (Orin)": ("light", 0.9206, 60.0, "S-pre 2604.24447 Table 1"),
    "OpenVLA (Orin, 1.20 Hz)": ("light", 1 / 1.20, 60.0, "S-pub Asilomar 2025"),
    "E3GNet (Xavier NX)": ("industrial", 0.1267, 20.0, "S-pub ISCAS 2025"),
    "GraspNet-baseline (Xavier NX)": ("industrial", 0.3631, 20.0, "same, Table II"),
    "HGGD (Xavier NX)": ("industrial", 0.4181, 20.0, "same"),
}


def bounds_run(out_name="d7_workload_bounds.csv.gz", only=None, no_L=False):
    """Each deciding workload at its sourced latency; its NR energy swept over 10-100% of the module-maximum bound
    and its NR payload over the grid; perception once per attempt and continuous; both AP placements."""
    from scripts.p8_part2 import S_GRID
    from scripts.q8_crop_wall_trials import pace
    path = os.path.join(OUT, out_name)
    if os.path.exists(path):
        os.remove(path)
    rows = []
    for name, (robot, t, pmax, src) in WORKLOADS.items():
        if only is not None and name not in only:
            continue
        for env in ENVS:
            for duty in (None, "cont"):
                for f in (0.1, 0.25, 0.5, 1.0):
                    for S in S_GRID:
                        if len(rows) % 20 == 0:
                            pace()
                        rows.append(point(robot, env, f * pmax * t, t, S, duty, no_L=no_L)
                                    | {"workload": name, "E_frac_of_bound": f, "source": src, "no_L": no_L})
        print(f"{time.strftime('%H:%M:%S')} {name}: {len(rows)} points", flush=True)
    with gzip.open(path, "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def keeptol_run():
    """Sensitivity: keep-up shortfalls share the 5% budget (duties 1 s and continuous)."""
    global KEEP_TOL
    from scripts.p8_part2 import E_GRID, S_GRID, E_TODAY
    from scripts.q8_crop_wall_trials import pace
    KEEP_TOL = True
    rows = []
    for robot in ("light", "industrial"):
        inc = G.costs(robot)["inc_h"]
        for env in ENVS:
            for duty in (1.0, "cont"):
                for E in sorted(set(E_GRID + [E_TODAY[robot]])):
                    for S in S_GRID:
                        if len(rows) % 20 == 0:
                            pace()
                        rows.append(point(robot, env, E, E / inc, S, duty))
                print(f"{time.strftime('%H:%M:%S')} keeptol {robot} {env} {duty}: {len(rows)} points", flush=True)
    KEEP_TOL = False
    with gzip.open(os.path.join(OUT, "d7_keeptol.csv.gz"), "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def corrected_run():
    """Continuous perception under the committed cap applied per perception (part1 §17): D7 grid, the deciding
    workloads at their sourced latencies, VLA context (with and without GG-CNN2), and the constant-rate grid at the
    Phase I rates."""
    import scripts.p8_part2 as Q
    from scripts.p8_part2 import E_GRID, S_GRID, E_TODAY
    from scripts.q8_crop_wall_trials import pace
    G.PERCEPTION_CAP = True
    G.fixed_family.cache_clear()
    out = {"grid": [], "workloads": [], "constant": []}
    i = 0
    for robot in ("light", "industrial"):
        inc = G.costs(robot)["inc_h"]
        for env in ENVS:
            for E in sorted(set(E_GRID + [E_TODAY[robot]])):
                for S in S_GRID:
                    if i % 20 == 0:
                        pace()
                    i += 1
                    out["grid"].append(point(robot, env, E, E / inc, S, "cont"))
        print(f"{time.strftime('%H:%M:%S')} corrected grid {robot}: {len(out['grid'])}", flush=True)
    for name, (robot, t, pmax, src) in WORKLOADS.items():
        for no_L in ((False, True) if robot == "light" else (False,)):
            for env in ENVS:
                for f in (0.1, 0.25, 0.5, 1.0):
                    for S in S_GRID:
                        if i % 20 == 0:
                            pace()
                        i += 1
                        out["workloads"].append(point(robot, env, f * pmax * t, t, S, "cont", no_L=no_L)
                                                | {"workload": name, "E_frac_of_bound": f, "no_L": no_L})
        print(f"{time.strftime('%H:%M:%S')} corrected {name}: {len(out['workloads'])}", flush=True)
    for R in (8.45, 10.0, 42.25):
        for robot in ("light", "industrial"):
            inc = G.costs(robot)["inc_h"]
            for E in sorted(set(E_GRID + [E_TODAY[robot]])):
                for S in S_GRID:
                    if i % 25 == 0:
                        pace()
                    i += 1
                    out["constant"].append(Q.point(robot, E, E / inc, S, R, "cont") | {"workload": "grid"})
        for name, (robot, t, pmax, src) in WORKLOADS.items():
            if robot != "industrial":
                continue
            for f in (0.1, 0.25, 0.5, 1.0):
                for S in S_GRID:
                    out["constant"].append(Q.point(robot, f * pmax * t, t, S, R, "cont")
                                           | {"workload": name, "E_frac_of_bound": f})
        print(f"{time.strftime('%H:%M:%S')} corrected constant R={R}: {len(out['constant'])}", flush=True)
    G.PERCEPTION_CAP = False
    for k, rows in out.items():
        keys = sorted({kk for r in rows for kk in r})
        with gzip.open(os.path.join(OUT, f"d7_corrected_{k}.csv.gz"), "wt", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=keys, restval="")
            w.writeheader()
            w.writerows(rows)


def deciding_robustness():
    """Deciding workloads, once per attempt (part1 §17):
    (a) 3D planners at their sourced latency and the energy bound: ideal at the smallest payload vs the best fixed
        policy that never offloads. A larger payload only raises offload costs, so this bounds their gain at any
        payload, including above the grid's 20 Mbit.
    (b) 2D networks at the measured 19.2 kbit payload: latency at module maximum (t = E / 53 W or 15.96 W) and, for the
        light robot, the GPU sweep (awake 4/7/10 W x asleep 0.5/1.1/3 W x wake 1/3.5/10/30 s), both AP placements."""
    from scripts.p8_part2 import E_GRID, E_TODAY, INC_MAX
    from scripts.q8_crop_wall_trials import pace
    rows = []
    for name, (robot, t, pmax, src) in WORKLOADS.items():
        if robot != "industrial":
            continue
        for env in ENVS:
            pace()
            tb = VTables(robot, chain(env, "test"), E=pmax * t, t=t, S_bits=19152.0, tau=None)
            fam = G.fixed_family(tb.c["gating"])
            loc = [n for n in fam if "O" not in n.split("|")[0] and n.rsplit("[", 1)[1][:-1] not in G.FIXED_EXCLUDED]
            ev = tb.evaluate([to30(fam[n]) for n in loc])
            j = pick(ev, loc)
            idl = tb.ideal(cap=True)["items"]
            rows.append({"part": "planner_room", "workload": name, "env": env, "E": pmax * t, "t": t,
                         "best_local_name": loc[j], "best_local_items": float(ev["items"][j]), "ideal_19k": idl,
                         "room_bound": idl / float(ev["items"][j]) - 1})
    for robot in ("light", "industrial"):
        for env in ENVS:
            for E in sorted(set(E_GRID + [E_TODAY[robot]])):
                rows.append(point(robot, env, E, E / INC_MAX[robot], 19152.0, None) | {"part": "2d_tmax"})
            pace()
    for aw in (4.0, 7.0, 10.0):
        for sl in (0.5, 1.1, 3.0):
            for wk in (1.0, 3.5, 10.0, 30.0):
                for env in ENVS:
                    pace()
                    for E in sorted(set(E_GRID + [E_TODAY["light"]])):
                        rows.append(point("light", env, E, E / G.costs("light")["inc_h"], 19152.0, None,
                                          awake=aw, asleep=sl, wake=wk) | {"part": "2d_gpu", "awake": aw,
                                                                            "asleep": sl, "wake": wk})
        print(f"{time.strftime('%H:%M:%S')} gpu awake {aw}: {len(rows)}", flush=True)
    keys = sorted({k for r in rows for k in r})
    with gzip.open(os.path.join(OUT, "d7_deciding_robustness.csv.gz"), "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, restval="")
        w.writeheader()
        w.writerows(rows)


# ------------------------------------------------------------------ trace-driven check of the Markov approximation

def check_trace(points, reps=4, seeds=TEST):
    """Run the chosen fixed policy and the tuned rule along the actual Phase I trace (test seeds), sampling outcomes
    from the frozen rates; compare with the chain's items."""
    from scripts.q8_crop_wall_trials import pace
    from sim.params import ENVIRONMENTS, RadioParams
    from sim.radio import World
    out = []
    for (robot, env, E, S, duty) in points:
        pace()
        inc = G.costs(robot)["inc_h"]
        row = point(robot, env, E, E / inc, S, duty)
        tb = VTables(robot, chain(env, "test"), E=E, t=E / inc, S_bits=S, tau=duty)
        fam = G.fixed_family(tb.c["gating"])
        rf = rule_family(tb.c["gating"])
        pols = {"fixed": to30(fam[row["fixed_name"]]) if row["fixed_name"] else None,
                "rule": rf.get(row["rule_name"])}
        envo = ENVIRONMENTS[env]
        n_st = int(envo.route_len_m // envo.station_spacing_m)
        st = envo.station_spacing_m / 2 + envo.station_spacing_m * np.arange(n_st)
        cycle = np.concatenate([st, st[::-1]])
        w = World(envo, RadioParams(), list(seeds), tb.c["T"] + 600.0, 4, 3, tag="")
        rng = np.random.default_rng(20261226)
        res = {"robot": robot, "env": env, "E": E, "S": S, "duty": "once" if duty is None else duty}
        for name, pol in pols.items():
            if pol is None:
                continue
            # outcome draws per (state, action): t, e, outcome probabilities
            items = []
            for si in range(len(seeds)):
                for _ in range(reps):
                    t = e = 0.0
                    d, item, k = 0, 0, 0
                    while True:
                        x = cycle[item % len(cycle)]
                        l = int(lev(w.rate_mbps(np.array([si]), np.array([x]), np.array([t])))[0])
                        key = pol[k * NL + l]
                        if key is None or key[0] is None:
                            dt, de, end, succ = N.TRAVEL, tb.row(k * NL + l, key)[0][1], True, False
                        else:
                            m, mode, sched, nxt_e = key
                            y = rng.choice(5, p=tb.P[m][k] / tb.P[m][k].sum())
                            dt, de, _, _ = G.attempt_cost8(m, mode, tb.cs[l], tb.t_type, tb.mv_type, k, y, sched, nxt_e)
                            end, succ = (y in G.ENDS or k == 2), y == 0
                        if t + dt > tb.c["T"] or e + de > tb.c["E0"]:
                            frac = min((tb.c["T"] - t) / dt, (tb.c["E0"] - e) / de)
                            d += frac * succ
                            break
                        t, e = t + dt, e + de
                        d += succ
                        if end:
                            item, k = item + 1, 0
                        else:
                            k += 1
                    items.append(d)
            res[f"{name}_trace"] = float(np.mean(items))
            res[f"{name}_trace_se"] = float(np.std(items) / math.sqrt(len(items)))
            res[f"{name}_chain"] = row["fixed_items" if name == "fixed" else "rule_items"]
        out.append(res)
        print(json.dumps(res), flush=True)
    json.dump(out, open(os.path.join(OUT, "d7_trace_check.json"), "w"), indent=1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chains", action="store_true")
    ap.add_argument("--waits", action="store_true")
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--bounds", action="store_true")
    ap.add_argument("--keeptol", action="store_true")
    ap.add_argument("--vla-noL", action="store_true")
    ap.add_argument("--corrected", action="store_true")
    ap.add_argument("--robust", action="store_true")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if a.chains:
        save_chains()
    if a.waits:
        save_waits()
    if a.grid:
        grid(a.quick)
    if a.bounds:
        bounds_run()
    if a.keeptol:
        keeptol_run()
    if a.vla_noL:      # context only (owner 2026-12-26): VLAs are not deciding; no GG-CNN2 backup
        bounds_run("d7_vla_noL.csv.gz", only=[k for k, v in WORKLOADS.items() if v[0] == "light"], no_L=True)
    if a.corrected:
        corrected_run()
    if a.robust:
        deciding_robustness()
    if a.check:
        today = {"light": 1.15, "industrial": 0.931}
        pts = [(r, env, E, S, None) for r in ("light", "industrial") for env in ENVS
               for E, S in ((today[r], 19152.0), (20.8733, 20.0e6))]
        check_trace(pts, reps=1 if a.quick else 4)


if __name__ == "__main__":
    main()
