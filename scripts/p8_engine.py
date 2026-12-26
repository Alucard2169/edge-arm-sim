"""Phase 8 engine: the frozen q10b shift model with a workload axis (calculation only).

What is reused unchanged (imported from scripts/q10b_final_analysis.py): robot_costs (cost dict), link_up_next, the
renewal-reward chain of evaluate (re-stated here in vectorised form and checked against evaluate to 1e-9), TRAVEL,
SLEEP_ENTRY, the frozen attempt rates and durations (tensor, durations). sim/experiment.fluid_regime is used to check
the LP bound.

What is added (docs/phase8/part1_inputs.md sections 1, 6 and 12, approved 2026-12-26):
  attempt_cost8  = q10b.attempt_cost (+ perception_terms) with
    - workload: lat_h, inc_h (= E / t), tx (= S / R), lat_up (= edge + tx + RTT) set in the cost dict;
    - GPU modes beyond the frozen awake / asleep / ondemand / prewake: 'spec' (speculative wake before a non-final
      attempt ends, back to sleep if the item ends; owner's main cap-meeting 'not foreseen' variant), 'hold' (GPU kept
      awake through the attempt until the outcome is known), 'nfwait' (retries wake on demand; fails the cap),
      'oracle' (the ideal's perfect pre-wake, every on-robot call foreseen, link-down fallbacks included);
    - perception duty tau (None = one call per attempt, the frozen case; a period in s; 'cont' = back to back at the
      on-robot inference time): n = ceil(motion duration / tau) calls per attempt, the first call blocks, GPU gaps
      cost min(gap, wake + sleep entry) at awake power; a path whose call latency exceeds tau cannot keep up;
    - on-robot GR-ConvNet as a link-down fallback is not foreseen: it waits for the wake unless the GPU is awake.
  With tau = None and the frozen modes it equals q10b.attempt_cost exactly (checked in check()).
"""
from __future__ import annotations

import json
import math
import os
from functools import lru_cache
from itertools import product

import numpy as np

import scripts.q10b_final_analysis as N

RETRY = (1, 2, 4)            # not lifted, dropped in bin A, timeout -> a retry follows (attempts 1-2)
ENDS = (0, 3)                # success, lost -> the item ends
LOCAL_MODES = ("awake", "ondemand", "prewake", "spec", "hold", "nfwait")
FIXED_EXCLUDED = ("prewake", "nfwait")   # prewake foresees failures; nfwait fails the cap (owner 2026-12-26)
RTT = 0.010
EDGE = 0.020
# Committed cap applied per perception (owner 2026-12-26, part1 §17; off by default so Part 2 is unchanged): a
# perception slower than the duty does not make the path infeasible; calls run at the slower of the duty and their
# own latency (late perceptions reuse the previous estimate; only the first perception of an attempt blocks, as
# frozen), and at most 5% of perceptions may exceed 1 s.
PERCEPTION_CAP = False
# Time model (POST HOC, owner 2026-12-26, after phase 8 was closed). "A" = the frozen q10b durations (x2.571 stretch;
# every phase 8 result before results/phase8/time_B1/). "B1" = the final corrected model of branch phase2-time-check
# (ff6c20e): B(k) at k = 1 (scripts/q11b_model_B_full.py durations_k) with its sleep-only-if-worthwhile pre-wake
# controller (scripts/q11e_prewake_fix.py: no perception waits for a wake). Set by the environment, before import.
TIME_MODEL = os.environ.get("P8_TIME_MODEL", "A")
assert TIME_MODEL in ("A", "B1"), TIME_MODEL
DRIVE = 8.0                  # B(k): the s8 delivery drive, 8 s at base power, on successes only
# B1 only, a bracket for the controller's gap charge (the exact charge needs the previous attempt's outcome, which the
# chain state does not carry): "full" = wake + sleep entry (4 s at awake power) before every foreseen on-robot
# perception, as frozen (upper); "short" = min(4 s, shortest failed attempt) before every foreseen retry (lower).
GAP_CHARGE = os.environ.get("P8_GAP", "full")
assert GAP_CHARGE in ("full", "short"), GAP_CHARGE


# ------------------------------------------------------------------ inputs

@lru_cache(maxsize=1)
def frozen_inputs():
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    t_type, mv_type, _ = N.durations(rows)
    if TIME_MODEL == "B1":
        t_type, mv_type = durations_k(rows, 1.0)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    pooled = C.sum(0)
    P0 = {a: pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300) for i, a in enumerate(N.ARMS)}
    return {"timing": timing, "checks": checks, "fb": fb, "t_type": t_type, "mv_type": mv_type, "P0": P0,
            "C": C, "objs": objs, "scenes": scenes}


def durations_k(rows, k):
    """B(k) attempt-time and arm-moving-time vectors, copied from phase2-time-check ff6c20e
    scripts/q11b_model_B_full.py durations_k: per outcome type, (median duration - median moving) + k x median moving,
    plus the 8 s delivery drive on a success; moving time k x median moving."""
    from collections import defaultdict
    d, m = defaultdict(list), defaultdict(list)
    for r in rows:
        if r.get("kind", "final") != "final" or r["outcome"] == "error" or "duration_s" not in r:
            continue
        o = "dropped_in_bin_a" if r["outcome"] == "lost" else r["outcome"]
        d[o].append(r["duration_s"])
        m[o].append(r.get("moving_s", r["duration_s"]))
    tt, mt = [], []
    for o in N.TYPES:
        key = "dropped_in_bin_a" if o == "lost" else o
        D, M = float(np.median(d[key])), float(np.median(m[key]))
        tt.append((D - M) + k * M + (DRIVE if o == "success" else 0.0))
        mt.append(k * M)
    return np.array(tt), np.array(mt)


def arm_time(t_type, y):
    """Arm attempt time of outcome y: under B1 a success's delivery drive is left out (the outcome is known when the
    arm attempt ends, and perception does not run during the drive) [A]; under A, the frozen attempt time."""
    return float(t_type[y]) - (DRIVE if TIME_MODEL == "B1" and y == 0 else 0.0)


def costs(robot, E=None, t=None, S_bits=None, R_mbps=10.0, edge=EDGE, tau=None, awake=None, asleep=None,
          wake=None, P_robot=None, E0=None):
    """q10b cost dict with the workload set. E, t: per on-robot call (energy beyond background, time); S_bits: upload
    per call; R_mbps: goodput while the link is up. Defaults = the frozen values."""
    fi = frozen_inputs()
    c = dict(N.robot_costs(robot, fi["timing"], fi["checks"], fi["fb"], awake=awake, asleep=asleep))
    if t is not None:
        c["lat_h"] = float(t)
    if E is not None:
        c["inc_h"] = float(E) / c["lat_h"]
    bits = 8.0 * fi["fb"] if S_bits is None else float(S_bits)
    c["tx"] = bits / (R_mbps * 1e6)
    c["lat_up"] = edge + c["tx"] + RTT
    if wake is not None:
        c["wake"] = float(wake)
    if P_robot is not None:
        from sim.params import PROFILES
        c["P_bg"] = float(P_robot) + PROFILES[robot].p_compute_standby_w.value
        c["P_mv"] = 0.0
    if E0 is not None:
        c["E0"] = float(E0)
    c["tau"] = tau
    return c


# ------------------------------------------------------------------ per-attempt cost

def call_terms(m, c):
    """(latency, energy beyond background) of one call of method m (q10b.perception_terms without the GPU part)."""
    if m == "O":
        return c["lat_up"] + c["cpu"]["O"], c["inc_r"] * c["tx"] + c["p_cpu"] * c["cpu"]["O"]
    if m == "L":
        return c["lat_l"] + c["cpu"]["L"], c["inc_l"] * c["lat_l"] + c["p_cpu"] * c["cpu"]["L"]
    return c["lat_h"] + c["cpu"][m], c["inc_h"] * c["lat_h"] + c["p_cpu"] * c["cpu"][m]


def tau_eff(c):
    if c.get("tau") is None:
        return None
    if c["tau"] == "cont":
        return call_terms("e", c)[0]
    return float(c["tau"])


def gpu_base8(c, mode):
    if not c["gating"]:
        return 0.0
    return c["P_gi"] if mode == "awake" else c["P_gs"]


def attempt_cost8(m, mode, c, t_type, mv_type, k, y, sched=True, nxt_e=False):
    """(attempt time incl. travel if the item ends, energy, first-call latency, keeps up with the duty)."""
    return attempt_cost8n(m, mode, c, t_type, mv_type, k, y, sched, nxt_e)[:4]


def attempt_cost8n(m, mode, c, t_type, mv_type, k, y, sched=True, nxt_e=False):
    """As attempt_cost8, plus the number of perceptions in the attempt."""
    lat1, eps = call_terms(m, c)
    te = tau_eff(c)
    n, keep = 1, True
    pe = te
    ta = arm_time(t_type, y)
    if te is not None:
        if PERCEPTION_CAP:
            pe = max(te, lat1)
            n = max(1, math.ceil(ta / pe - 1e-12))
        else:
            keep = lat1 <= te + 1e-12
            n = max(1, math.ceil(ta / te - 1e-12))
    e_p = n * eps
    lat = lat1
    gating = c["gating"]
    if gating and m == "e" and mode != "awake":
        dG, W, SE = c["P_gi"] - c["P_gs"], c["wake"], c["sleep_entry"]
        periodic = te is not None                       # calls on a clock: every call is foreseen
        unforeseen = (not sched) or mode == "ondemand" or (mode == "nfwait" and k > 0 and not periodic)
        gap0 = W + SE
        if TIME_MODEL == "B1" and GAP_CHARGE == "short" and k > 0 and not unforeseen:
            gap0 = min(W + SE, float(min(t_type[r] for r in RETRY)))
        A = gap0 + n * c["lat_h"]
        if n > 1:
            A += (n - 1) * min(pe - c["lat_h"], W + SE)
        e_p += dG * A
        if unforeseen:
            lat += W
        elif TIME_MODEL == "A":
            avail_min = min(N.TRAVEL, float(min(t_type[1:])))
            lat += max(0.0, W + SE - avail_min)          # frozen pre-wake wait (0 at the frozen values)
        # B1: the controller sleeps only if the gap allows sleep entry + wake, else stays awake; no perception waits
    if gating and mode in ("spec", "hold") and nxt_e and k < 2 and te is None:
        dG, W, SE = c["P_gi"] - c["P_gs"], c["wake"], c["sleep_entry"]
        t_min = float(min(t_type[r] for r in RETRY))
        if mode == "hold" and m == "e":
            extra = ta - SE - W if y in RETRY else ta
        else:                                            # speculative wake (also hold after a non-GPU attempt)
            Ts = max(0.0, t_min - W)
            if y in RETRY:
                extra = ta - t_min
            else:
                extra = (ta - Ts + SE) if ta > Ts else 0.0
        e_p += dG * extra
    Pbg = c["P_bg"] + gpu_base8(c, mode)
    t = lat + t_type[y]
    e = Pbg * t + c["P_mv"] * mv_type[y] + e_p
    if y in ENDS or k == 2:
        t += N.TRAVEL
        e += Pbg * N.TRAVEL
    return t, e, lat, keep, n


# ------------------------------------------------------------------ chain tables (q10b.evaluate, vectorised)

def sa_row(key, k, up, c, P, t_type, mv_type, A, D):
    """One (state, action) row: R = [t, e, d, a, att, over_1s, not_keep_up], M = next-state probabilities (6)."""
    R = np.zeros(7)
    M = np.zeros(6)
    if key is None or key[0] is None:
        mode = key[1] if key is not None else "asleep"
        pu = N.link_up_next(A, D, bool(up), N.TRAVEL)
        R[0] = N.TRAVEL
        R[1] = (c["P_bg"] + gpu_base8(c, mode)) * N.TRAVEL
        R[3] = 1.0
        M[1] += pu
        M[0] += 1 - pu
        return R, M
    m, mode, sched, nxt_e = key
    Pk = P[m][k]
    lat, keep, nper = 0.0, True, 0.0
    for y in range(5):
        p = Pk[y]
        t, e, lat, keep, n = attempt_cost8n(m, mode, c, t_type, mv_type, k, y, sched, nxt_e)
        end = y in ENDS or k == 2
        pu = N.link_up_next(A, D, bool(up), t)
        nk = 0 if end else k + 1
        M[2 * nk + 1] += p * pu
        M[2 * nk] += p * (1 - pu)
        R[0] += p * t
        R[1] += p * e
        R[2] += p * (y == 0)
        R[3] += p * (end and y != 0)
        nper += p * n
    R[4] = nper if PERCEPTION_CAP else 1.0          # per perception under the committed cap, else per attempt
    R[5] = R[4] * float(lat > 1.0)
    R[6] = float(not keep)
    return R, M


class Tables:
    """Cache of (state, action) rows for one cost dict and link."""

    def __init__(self, c, A=N.A_MAIN, D=N.D_MAIN, P=None):
        fi = frozen_inputs()
        self.c, self.A, self.D = c, A, D
        self.P = fi["P0"] if P is None else P
        self.t_type, self.mv_type = fi["t_type"], fi["mv_type"]
        self.cache = {}

    def row(self, i, key):
        ck = (i, key)
        if ck not in self.cache:
            self.cache[ck] = sa_row(key, i // 2, i % 2, self.c, self.P, self.t_type, self.mv_type, self.A, self.D)
        return self.cache[ck]

    def evaluate(self, pols, T=None):
        """pols: list of 6-tuples of keys (state i = 2k + up). Returns dict of arrays, one value per policy."""
        R = np.array([[self.row(i, p[i])[0] for i in range(6)] for p in pols])
        M = np.array([[self.row(i, p[i])[1] for i in range(6)] for p in pols])
        Am = np.transpose(M, (0, 2, 1)) - np.eye(6)[None]
        Am[:, -1, :] = 1.0
        b = np.zeros((len(pols), 6, 1))
        b[:, -1, 0] = 1.0
        pi = np.linalg.solve(Am, b)[..., 0]
        s = np.einsum("pi,pij->pj", pi, R)
        T = self.c["T"] if T is None else T
        d_rate, e_rate = s[:, 2] / s[:, 0], s[:, 1] / s[:, 0]
        life = np.minimum(T, self.c["E0"] / e_rate)
        with np.errstate(divide="ignore", invalid="ignore"):
            return {"items": d_rate * life, "abandoned": s[:, 3] / (s[:, 2] + s[:, 3]), "over_1s": s[:, 5] / s[:, 4],
                    "no_keep": s[:, 6] / s[:, 4], "ends_by_time": T <= self.c["E0"] / e_rate, "d_rate": d_rate,
                    "per_s": d_rate, "per_j": s[:, 2] / s[:, 1], "J_per_item": s[:, 1] / s[:, 2]}


# ------------------------------------------------------------------ policies

def seq_keys(seq, fb, mode, gating):
    """Fixed policy: method per attempt (O falls back to fb when the link is down); 6-tuple of keys."""
    keys = []
    for k in range(3):
        for up in (0, 1):
            if k >= len(seq):
                keys.append((None, mode, True, False))
                continue
            m = seq[k]
            sched = True
            if m == "O" and up == 0:
                m, sched = fb, False
            nxt_e = k + 1 < len(seq) and seq[k + 1] == "e"
            keys.append((m, mode, sched, nxt_e))
    return tuple(keys)


@lru_cache(maxsize=4)
def fixed_family(gating):
    """name -> keys. Sequences of 1-3 attempts over {e, O, L}; O falls back to e or L; GPU modes as approved."""
    fam = {}
    for n in (1, 2, 3):
        for seq in product("eOL", repeat=n):
            has_O, has_e = "O" in seq, "e" in seq
            for fb in (("e", "L") if has_O else (None,)):
                uses_e = has_e or fb == "e"
                if not gating:
                    modes = ("awake",)
                elif not uses_e:
                    modes = ("asleep",)
                elif has_e:
                    modes = LOCAL_MODES
                else:
                    modes = ("awake", "ondemand")
                for mode in modes:
                    name = "-".join(seq) + (f"|down {fb}" if has_O else "") + f" [{mode}]"
                    fam[name] = seq_keys(seq, fb, mode, gating)
    return fam


def ideal_actions(gating, no_L=False):
    """Per state: the ideal's actions (oracle GPU for on-robot GR-ConvNet; O only when the link is up).
    no_L (POST HOC sensitivity, added after the first Part 2 chunk was seen): GG-CNN2 not available."""
    mode_e = "oracle" if gating else "awake"
    base = "oracle" if gating else "awake"
    acts = {}
    for k in range(3):
        for up in (0, 1):
            a = [("e", mode_e, True, False), ("L", base, True, False), (None, base, True, False)]
            if up:
                a.insert(1, ("O", base, True, False))
            if no_L:
                a = [x for x in a if x[0] != "L"]
            acts[2 * k + up] = a
    return acts


def ideal_lp(tb, cap=True, guard=None, T=None, no_L=False):
    """Upper bound: LP over state-action counts (flow balance, shift time, battery, latency cap, optional
    abandonment guard). Equals fluid_regime over all deterministic tables when cap is False (checked)."""
    from scipy.optimize import linprog
    c = tb.c
    acts = ideal_actions(c["gating"], no_L)
    var = [(i, a) for i in range(6) for a in acts[i]]
    Rv = np.array([tb.row(i, a)[0] for i, a in var])
    Mv = np.array([tb.row(i, a)[1] for i, a in var])
    keep = Rv[:, 6] == 0
    nv = len(var)
    Aeq = np.zeros((6, nv))
    for j, (i, a) in enumerate(var):
        Aeq[i, j] += 1.0
        Aeq[:, j] -= Mv[j]
    T = c["T"] if T is None else T
    Aub = [Rv[:, 0], Rv[:, 1]]
    bub = [T, c["E0"]]
    if cap:
        Aub.append(Rv[:, 5] - 0.05 * Rv[:, 4])
        bub.append(0.0)
    if guard is not None:
        Aub.append(Rv[:, 3] - guard * (Rv[:, 2] + Rv[:, 3]))
        bub.append(0.0)
    bounds = [(0, None) if keep[j] else (0, 0) for j in range(nv)]
    res = linprog(-Rv[:, 2], A_ub=np.array(Aub), b_ub=bub, A_eq=Aeq, b_eq=np.zeros(6), bounds=bounds, method="highs")
    if res.status != 0:
        return {"items": float("nan"), "status": int(res.status)}
    x = res.x
    used = {f"{i}:{a[0]}": float(x[j]) for j, (i, a) in enumerate(var) if x[j] > 1e-6}
    d, ab = float(x @ Rv[:, 2]), float(x @ Rv[:, 3])
    return {"items": d, "abandoned": ab / max(d + ab, 1e-12), "used": used,
            "over_1s": float(x @ Rv[:, 5]) / max(float(x @ Rv[:, 4]), 1e-12), "status": 0}


# ------------------------------------------------------------------ checks

def check(verbose=True):
    """Reduction to the frozen model; LP against fluid_regime; nfwait against Phase 5."""
    fi = frozen_inputs()
    t_type, mv_type = fi["t_type"], fi["mv_type"]
    out = {}
    worst = 0.0
    for robot in ("light", "industrial"):
        c = costs(robot)
        c0 = N.robot_costs(robot, fi["timing"], fi["checks"], fi["fb"])
        for m, mode, k, y in product("eOL", ("awake", "ondemand", "prewake", "asleep"), range(3), range(5)):
            if m == "e" and mode == "asleep":
                continue
            a = N.attempt_cost(m, mode, c0, t_type, mv_type, k, y)
            b = attempt_cost8(m, mode, c, t_type, mv_type, k, y)[:3]
            worst = max(worst, max(abs(x - z) / max(1.0, abs(x)) for x, z in zip(a, b)))
    out["attempt_cost_max_rel_diff"] = worst
    # chain against q10b.evaluate for the frozen main policies and the frozen fixed candidates
    P1 = {a: v[None] for a, v in fi["P0"].items()}
    diffs = []
    for robot in ("light", "industrial"):
        c = costs(robot)
        c0 = N.robot_costs(robot, fi["timing"], fi["checks"], fi["fb"])
        tb = Tables(c)
        pols = dict(N.main_policies())
        pols.update(N.fixed_candidates(c0["gating"]))
        for name, pol in pols.items():
            if name == "eee_prewake" and not c0["gating"]:
                continue
            keys = []
            for k in range(3):
                for up in (0, 1):
                    m = pol["act"].get((k, up))
                    sched = not (up == 0 and pol["act"].get((k, 1)) == "O")
                    keys.append((m, pol["gpu"], sched if m is not None else True, False))
            ref = float(N.evaluate(pol, P1, c0, t_type, mv_type)["items"][0])
            # frozen ondemand also waits for scheduled calls, which equals the sched flag's effect here
            got = float(tb.evaluate([tuple(keys)])["items"][0])
            diffs.append(abs(got / ref - 1))
    out["chain_vs_q10b_evaluate_max_rel_diff"] = float(max(diffs))
    out["chain_policies_checked"] = len(diffs)
    # nfwait (retries wake on demand) against Phase 5's event model and the earlier wrapper (670.3)
    c = costs("light")
    tb = Tables(c)
    fam = fixed_family(True)
    r = tb.evaluate([fam["e-e-e [prewake]"], fam["e-e-e [nfwait]"], fam["e-e-e [spec]"], fam["e-e-e [hold]"],
                     fam["e-e-e [awake]"]])
    out["light_eee"] = {k: float(v) for k, v in zip(("prewake", "nfwait", "spec", "hold", "awake"), r["items"])}
    out["light_eee_over_1s"] = {k: float(v) for k, v in zip(("prewake", "nfwait", "spec", "hold", "awake"), r["over_1s"])}
    # LP (no cap) against fluid_regime over all deterministic ideal tables, at three points
    from sim.experiment import fluid_regime
    import pandas as pd
    lp_chk = []
    for robot, E in (("light", None), ("light", 60.0), ("industrial", 200.0)):
        cc = costs(robot, E=E, t=None if E is None else E / costs(robot)["inc_h"])
        tb = Tables(cc)
        acts = ideal_actions(cc["gating"])
        tabs = list(product(*[acts[i] for i in range(6)]))
        ev = tb.evaluate(tabs)
        df = pd.DataFrame({"per_s": ev["per_s"], "per_j": ev["per_j"]})
        best_single = float(np.max(np.minimum(cc["T"] * ev["per_s"], cc["E0"] * ev["per_j"])))
        # fluid_regime over the Pareto front only (pairs of dominated tables cannot beat the front)
        pf = df.sort_values("per_s", ascending=False)
        pf = pf[pf.per_j >= pf.per_j.cummax()].reset_index(drop=True)
        fr = fluid_regime(pf, cc["T"], cc["E0"])
        lp = ideal_lp(tb, cap=False)["items"]
        lp_chk.append({"robot": robot, "E": E, "tables": len(tabs), "front": len(pf), "fluid_best_mix": fr.o3_items,
                       "best_single": best_single, "lp": lp, "rel_diff": lp / fr.o3_items - 1})
    out["lp_vs_fluid"] = lp_chk
    if verbose:
        print(json.dumps(out, indent=1, default=float))
    return out


if __name__ == "__main__":
    os.makedirs("results/phase8", exist_ok=True)
    from scripts.q8_crop_wall_trials import pace
    pace()
    json.dump(check(), open("results/phase8/engine_check.json", "w"), indent=1, default=float)
