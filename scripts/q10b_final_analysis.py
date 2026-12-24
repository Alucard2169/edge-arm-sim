"""FINAL EXPERIMENT analysis (owner-approved 2026-12-24; docs/phase2/final_preregistration.md). Run ONCE on the
main trials. `--fake` builds made-up trials with the same schema and runs everything on them (pre-run check).

Shift model (renewal-reward over attempt starts; exact for this model):
- state at an attempt start = (attempt k = 1..3, link up/down); a policy gives the method (or stop) per state and a
  GPU mode; attempt outcome types [success, not lifted, dropped in bin A, lost, timeout] with this experiment's rates
  per arm and attempt (error rows count as lost). [A] a method used after another method's failure has its own
  measured rate at that attempt (mixed items are not run; only the rule comparison uses them).
- durations by outcome type: this experiment's median attempt and arm-moving times, scaled so that a success takes
  the pilot's 12 s (the pilot's duration model); 8 s travel between items.
- link: two-state Markov process in time (availability A, mean outage D); main tests at A = 0.991 (the pilot's
  frozen radio scenario), D = 5 s [A].
- power: sim/params.py. Perception per attempt: the pilot's network latencies (GPU figures), the upload for O
  (frame = this experiment's mean JPEG-20 size, 10 Mbps goodput [A as q4], RTT and edge latency from params), plus
  the CPU work timed on a quiet CPU (timing.json) x the robot factor (light NUC x1, industrial Xavier NX x5) at the
  CPU increment (light 20 W, industrial 2 W).
- light robot GPU modes: 'awake' (7 W all the time); 'asleep' (1.1 W; no on-robot GR-ConvNet); 'ondemand' (asleep;
  a GR-ConvNet attempt on the robot waits 3.5 s for the wake, awake power during wake, inference and sleep entry);
  'prewake' (owner, 2026-12-24: asleep after each perception and woken 3.5 s before the next one while the arm or
  base moves; awake power during wake, inference and sleep entry; a wait only if the motion before the perception is
  shorter than 3.5 s + sleep entry). Sleep entry [A]: 0.5 s at awake power (varied 0, 0.5, 2 s). The 7 W, 1.1 W and
  3.5 s values come from forum posts (sim/params.py sources); awake 4/7/10 W x asleep 0.5/1.1/3 W are varied.
- items per 8 h shift = delivery rate x min(shift, battery / power); abandoned = lost + 3rd failure + stop.
Tests (owner, 2026-12-24): one Holm family of 3, coverage-corrected (pilot holm()):
  T1-light, T1-industrial: e vs a, conditional on the 48 objects (placements resampled within objects); the
  object-resampled interval beside it. T2-light: O vs e AND O vs L (intersection-union), objects resampled.
  T2-industrial: descriptive. Beside T2-light everywhere: O vs e with pre-wake (light).
"""
from __future__ import annotations

import argparse
import json
import os
from collections import defaultdict

import numpy as np

OUT = "results/q10-final"
TYPES = ("success", "not_lifted", "dropped_in_bin_a", "lost", "timeout")
ARMS = ("a", "e", "O", "L")
B_MAIN, B_SEC, CHUNK = 50_000, 2_000, 1_000
BOOT_SEED = 20261224
A_MAIN, D_MAIN = 0.991, 5.0
AVAILS = (0.25, 0.35, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95)
GUARD = 0.01
TRAVEL = 8.0
SLEEP_ENTRY = 0.5
FACTORS = {"light": 1.0, "industrial": 5.0}


# ------------------------------------------------------------------ data

def load_rows(path):
    return [json.loads(ln) for ln in open(path)]


def tensor(rows):
    """C[s, arm, k, type] in {0, 1}; scenes sorted; object per scene; extra per-arm descriptors."""
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.get("kind", "final") != "final":
            continue
        by[(r["object"], int(r["ps"]))][r["arm"]].append(r)
    scenes = sorted(by)
    C = np.zeros((len(scenes), len(ARMS), 3, len(TYPES)))
    for s, sc in enumerate(scenes):
        for ai, arm in enumerate(ARMS):
            for r in sorted(by[sc].get(arm, []), key=lambda r: r.get("attempt", 0)):
                o = r["outcome"]
                o = "lost" if o == "error" else o
                C[s, ai, r.get("attempt", 0), TYPES.index(o)] += 1
    return scenes, np.array([o for o, _ in scenes]), C


def durations(rows):
    """Pilot duration model: medians by type, scaled so that a success takes 12 s; dropped and lost pooled."""
    d = defaultdict(list)
    m = defaultdict(list)
    for r in rows:
        if r.get("kind", "final") != "final" or r["outcome"] == "error" or "duration_s" not in r:
            continue
        o = "dropped_in_bin_a" if r["outcome"] == "lost" else r["outcome"]
        d[o].append(r["duration_s"])
        m[o].append(r.get("moving_s", r["duration_s"]))
    scale = 12.0 / np.median(d["success"])
    t = {o: (12.0 if o == "success" else scale * np.median(d[o if o != "lost" else "dropped_in_bin_a"]) if d[o if o != "lost" else "dropped_in_bin_a"] else 12.0) for o in TYPES}
    mv = {o: (12.0 if o == "success" else scale * np.median(m[o if o != "lost" else "dropped_in_bin_a"]) if m[o if o != "lost" else "dropped_in_bin_a"] else 12.0) for o in TYPES}
    return np.array([t[o] for o in TYPES]), np.array([mv[o] for o in TYPES]), float(scale)


def mean_checks(rows):
    c = defaultdict(list)
    for r in rows:
        if r.get("kind", "final") == "final" and "wall_checks" in r:
            c[r["arm"]].append(r["wall_checks"])
    return {k: float(np.mean(v)) for k, v in c.items()}


# ------------------------------------------------------------------ costs

def robot_costs(name, timing, checks, frame_bytes, factor=None, awake=None, asleep=None):
    from sim.params import PROFILES, TaskParams
    pr = PROFILES[name]
    tk = TaskParams()
    f = FACTORS[name] if factor is None else factor
    g = lambda k: timing[k]["mean_s"]                    # noqa: E731
    wall = lambda k, arm: timing[k]["fixed_s"] + timing[k]["per_check_s"] * checks.get(arm, timing[k]["checks_mean"])  # noqa: E731
    cpu = {"a": g("pre_a") + g("post_H"), "e": g("pre_e") + g("post_H") + wall("wall_e", "e"),
           "O": g("enc_O") + wall("wall_e", "O"), "L": g("pre_L") + g("post_L") + wall("wall_L", "L")}
    cpu = {k: f * v for k, v in cpu.items()}
    tx = 8.0 * frame_bytes / 10e6
    c = {"name": name, "P_bg": pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value,
         "P_mv": pr.p_arm_move_w.value, "E0": pr.capacity_j.value, "T": 8 * 3600.0,
         "lat_h": pr.lat_heavy_s.value, "lat_l": pr.lat_light_s.value, "inc_h": pr.p_heavy_inc_w.value,
         "inc_l": pr.p_light_inc_w.value, "inc_r": pr.p_radio_inc_w.value, "p_cpu": pr.p_light_inc_w.value,
         "gating": bool(pr.gpu_gating.value), "P_gi": pr.p_gpu_idle_w.value if awake is None else awake,
         "P_gs": pr.p_gpu_sleep_w.value if asleep is None else asleep, "wake": pr.gpu_wake_s.value,
         "lat_up": tk.lat_edge_s.value + tx + tk.rtt_s.value, "tx": tx, "cpu": cpu, "factor": f,
         "sleep_entry": SLEEP_ENTRY}
    return c


# ------------------------------------------------------------------ shift model

def link_up_next(A, D, up, dt):
    r = 1.0 / (D * A)
    e = np.exp(-r * dt)
    return np.where(up, A + (1 - A) * e, A * (1 - e))


def gpu_base(c, gpu):
    if not c["gating"]:
        return 0.0
    return {"awake": c["P_gi"], "asleep": c["P_gs"], "ondemand": c["P_gs"], "prewake": c["P_gs"]}[gpu]


def perception_terms(m, gpu, c, t_type):
    """(latency incl. any wake wait, perception energy beyond the background power) for one attempt of method m."""
    if m == "O":
        return c["lat_up"] + c["cpu"]["O"], c["inc_r"] * c["tx"] + c["p_cpu"] * c["cpu"]["O"]
    if m == "L":
        return c["lat_l"] + c["cpu"]["L"], c["inc_l"] * c["lat_l"] + c["p_cpu"] * c["cpu"]["L"]
    lat = c["lat_h"] + c["cpu"][m]
    e_p = c["inc_h"] * c["lat_h"] + c["p_cpu"] * c["cpu"][m]
    if c["gating"] and gpu in ("ondemand", "prewake"):
        e_p += (c["P_gi"] - c["P_gs"]) * (c["wake"] + c["lat_h"] + c["sleep_entry"])
        if gpu == "ondemand":
            lat += c["wake"]
        else:
            avail_min = min(TRAVEL, float(min(t_type[1:])))     # shortest motion before a perception
            lat += max(0.0, c["wake"] + c["sleep_entry"] - avail_min)
    return lat, e_p


def attempt_cost(m, gpu, c, t_type, mv_type, k, y):
    """(time, energy) of one attempt with outcome type y at attempt k (travel added when the item ends)."""
    lat, e_p = perception_terms(m, gpu, c, t_type)
    Pbg = c["P_bg"] + gpu_base(c, gpu)
    t = lat + t_type[y]
    e = Pbg * t + c["P_mv"] * mv_type[y] + e_p
    if y in (0, 3) or k == 2:
        t += TRAVEL
        e += Pbg * TRAVEL
    return t, e, lat


def evaluate(pol, P, c, t_type, mv_type, A=A_MAIN, D=D_MAIN, T=None):
    """pol: {'act': {(k, up): method or None}, 'gpu': mode}. P: arm -> (B, 3, 5). Returns arrays (B,)."""
    Bn = next(iter(P.values())).shape[0]
    gpu = pol["gpu"]
    Pbg = c["P_bg"] + gpu_base(c, gpu)
    M = np.zeros((Bn, 6, 6))
    R = {k: np.zeros((Bn, 6)) for k in ("t", "e", "d", "a", "att", "over")}
    for k in range(3):
        for up in (0, 1):
            i = 2 * k + up
            m = pol["act"].get((k, up))
            if m is None:
                pu = link_up_next(A, D, bool(up), TRAVEL)
                R["t"][:, i] += TRAVEL
                R["e"][:, i] += Pbg * TRAVEL
                R["a"][:, i] += 1.0
                M[:, i, 1] += pu
                M[:, i, 0] += 1 - pu
                continue
            Pk = P[m][:, k, :]
            lat = 0.0
            for y in range(5):
                p = Pk[:, y]
                t, e, lat = attempt_cost(m, gpu, c, t_type, mv_type, k, y)
                end = y in (0, 3) or k == 2
                pu = link_up_next(A, D, bool(up), t)
                nk = 0 if end else k + 1
                M[:, i, 2 * nk + 1] += p * pu
                M[:, i, 2 * nk] += p * (1 - pu)
                R["t"][:, i] += p * t
                R["e"][:, i] += p * e
                R["d"][:, i] += p * (y == 0)
                R["a"][:, i] += p * (end and y != 0)
            R["att"][:, i] += 1.0
            R["over"][:, i] += float(lat > 1.0)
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


def seq_policy(up, down, gpu, n=3):
    """up / down: method per attempt (tuples, None = stop)."""
    act = {}
    for k in range(3):
        act[(k, 1)] = up[k] if k < len(up) and k < n else None
        act[(k, 0)] = down[k] if k < len(down) and k < n else None
    return {"act": act, "gpu": gpu}


def main_policies():
    return {"aaa": seq_policy(("a",) * 3, ("a",) * 3, "awake"), "eee": seq_policy(("e",) * 3, ("e",) * 3, "awake"),
            "eee_prewake": seq_policy(("e",) * 3, ("e",) * 3, "prewake"), "LLL": seq_policy(("L",) * 3, ("L",) * 3, "asleep"),
            "O": seq_policy(("O",) * 3, ("e",) * 3, "ondemand")}


# ------------------------------------------------------------------ bootstrap

def probs(N, fallback):
    tot = N.sum(-1, keepdims=True)
    return np.where(tot > 0, N / np.maximum(tot, 1e-300), fallback[None])


def weights(objs, rng, Bn, resample_objects):
    uo = sorted(set(objs.tolist()))
    idx = {o: np.where(objs == o)[0] for o in uo}
    W = np.zeros((Bn, len(objs)))
    for b in range(Bn):
        chosen = rng.integers(len(uo), size=len(uo)) if resample_objects else np.arange(len(uo))
        for j in chosen:
            ii = idx[uo[j]]
            np.add.at(W[b], ii[rng.integers(len(ii), size=len(ii))], 1.0)
    return W


def boot(C, objs, fn, Bn, seed, resample_objects):
    """fn(P) -> dict of (B,) arrays; P: arm -> (B, 3, 5). Point estimate and draws."""
    pooled = C.sum(0)
    fb = pooled / np.maximum(pooled.sum(-1, keepdims=True), 1e-300)
    P0 = {arm: fb[ai][None] for ai, arm in enumerate(ARMS)}
    est = {k: float(v[0]) for k, v in fn(P0).items()}
    rng = np.random.default_rng(seed)
    draws = defaultdict(list)
    for s in range(0, Bn, CHUNK):
        W = weights(objs, rng, min(CHUNK, Bn - s), resample_objects)
        N = np.einsum("bs,sakt->bakt", W, C)
        P = {arm: probs(N[:, ai], fb[ai]) for ai, arm in enumerate(ARMS)}
        for k, v in fn(P).items():
            draws[k].append(v)
    return est, {k: np.concatenate(v) for k, v in draws.items()}


def ci(d, lo=2.5, hi=97.5):
    return [float(np.percentile(d, lo)), float(np.percentile(d, hi))]


# ------------------------------------------------------------------ analysis

def comparisons(costs, t_type, mv_type, A=A_MAIN, D=D_MAIN):
    pols = main_policies()

    def fn(P):
        out = {}
        for rn, c in costs.items():
            ev = {n: evaluate(p, P, c, t_type, mv_type, A, D) for n, p in pols.items()
                  if not (n == "eee_prewake" and not c["gating"])}
            for n, v in ev.items():
                out[f"{rn}:{n}:items"] = v["items"]
                out[f"{rn}:{n}:abandoned"] = v["abandoned"]
                out[f"{rn}:{n}:over_1s"] = v["over_1s_share"]
            pairs = [("e", "a", "eee", "aaa"), ("O", "e", "O", "eee"), ("O", "L", "O", "LLL")]
            if c["gating"]:
                pairs.append(("O", "e_prewake", "O", "eee_prewake"))
            for x, y, px, py in pairs:
                out[f"{rn}:{x}_vs_{y}:gain"] = ev[px]["items"] / ev[py]["items"] - 1
                out[f"{rn}:{x}_vs_{y}:aband_diff"] = ev[px]["abandoned"] - ev[py]["abandoned"]
        return out
    return fn


def run_tests(C, objs, costs, t_type, mv_type, Bmain):
    from scripts.q3_pilot_shift import holm, one_sided_bound
    fn = comparisons(costs, t_type, mv_type)
    est_c, dr_c = boot(C, objs, fn, Bmain, BOOT_SEED, resample_objects=False)
    est_o, dr_o = boot(C, objs, fn, Bmain, BOOT_SEED + 1, resample_objects=True)
    A1 = 0.5 * 0.05 / 2
    fam = {"T1-light": (est_c["light:e_vs_a:gain"], dr_c["light:e_vs_a:gain"], 0.0),
           "T1-industrial": (est_c["industrial:e_vs_a:gain"], dr_c["industrial:e_vs_a:gain"], 0.0)}
    # T2-light: intersection-union of O vs e and O vs L; its p-value is the larger of the two
    from scripts.q3_pilot_shift import p_one_sided
    pe = p_one_sided(est_o["light:O_vs_e:gain"], dr_o["light:O_vs_e:gain"], 0.0, 0.0, "lo")
    pl = p_one_sided(est_o["light:O_vs_L:gain"], dr_o["light:O_vs_L:gain"], 0.0, 0.0, "lo")
    t2_key = "light:O_vs_e:gain" if pe >= pl else "light:O_vs_L:gain"
    fam["T2-light"] = (est_o[t2_key], dr_o[t2_key], 0.0)
    H = holm(fam, 0.0, "lo", A1)
    tests = {}
    for name, h in H.items():
        if name.startswith("T1"):
            rn = name.split("-")[1]
            g, gd, ab = est_c[f"{rn}:e_vs_a:gain"], dr_c[f"{rn}:e_vs_a:gain"], est_c[f"{rn}:e_vs_a:aband_diff"]
            tests[name] = {"comparison": "e vs a (effect of correcting our own setup; not a new method)",
                           "estimate": g, "inference": "conditional on the 48 objects",
                           "ci95_conditional": ci(gd), "ci95_objects_resampled": ci(dr_o[f"{rn}:e_vs_a:gain"]),
                           "holm": h, "abandon_diff": ab,
                           "upper_bound_holm_level": one_sided_bound(g, gd, 0.0, h["level"], "hi"),
                           "passes_3pct_test": bool(g >= 0.03 and h["rejected"] and ab <= GUARD + 1e-12)}
        else:
            parts = {}
            for y in ("e", "L"):
                k = f"light:O_vs_{y}"
                lvl = h["level"]
                parts[f"O vs {y}"] = {"estimate": est_o[k + ":gain"], "ci95_objects_resampled": ci(dr_o[k + ":gain"]),
                                      "holm_bound": one_sided_bound(est_o[k + ":gain"], dr_o[k + ":gain"], 0.0, lvl, "lo"),
                                      "abandon_diff": est_o[k + ":aband_diff"]}
            ok = all(v["estimate"] >= 0.03 and v["holm_bound"] > 0 and v["abandon_diff"] <= GUARD + 1e-12 for v in parts.values())
            tests[name] = {"comparison": "O vs the best on-robot arm (intersection-union over e and L), objects resampled",
                           "parts": parts, "holm": h, "passes_3pct_test": bool(ok and h["rejected"])}
    pw = {"estimate": est_o["light:O_vs_e_prewake:gain"], "ci95_objects_resampled": ci(dr_o["light:O_vs_e_prewake:gain"]),
          "ci95_conditional": ci(dr_c["light:O_vs_e_prewake:gain"]), "abandon_diff": est_o["light:O_vs_e_prewake:aband_diff"]}
    pw["reading"] = ("offloading's gain depends on the on-robot GPU staying awake"
                     if (pw["estimate"] < 0.03 or pw["ci95_objects_resampled"][0] <= 0) else
                     "offloading gains at least 3% over e with pre-wake, with an interval above 0")
    ind = {}
    for y in ("e", "L"):
        k = f"industrial:O_vs_{y}"
        ind[f"O vs {y}"] = {"estimate": est_o[k + ":gain"], "ci95_objects_resampled": ci(dr_o[k + ":gain"]),
                            "abandon_diff": est_o[k + ":aband_diff"]}
    levels = {}
    for rn in costs:
        for n in main_policies():
            k = f"{rn}:{n}:items"
            if k in est_o:
                levels[f"{rn}:{n}"] = {"items": est_o[k], "items_ci95_objects": ci(dr_o[k]), "items_ci95_conditional": ci(dr_c[k]),
                                       "abandoned": est_o[f"{rn}:{n}:abandoned"], "over_1s_share": est_o[f"{rn}:{n}:over_1s"]}
    return {"tests": tests, "O_vs_e_prewake_light": pw, "T2_industrial_descriptive": ind, "levels": levels,
            "B": Bmain, "family": "Holm over T1-light, T1-industrial, T2-light; coverage correction (bounds at alpha/2)"}


def sensitivities(C, objs, base_costs_args, t_type, mv_type, Bs):
    """GPU powers, sleep entry and timing factors: O vs e, O vs e with pre-wake, O vs L on the light robot; T1 for
    the factors. Objects resampled, B = Bs."""
    out = {"gpu": {}, "sleep_entry": {}, "timing_factor": {}}

    def summarise(costs, keys):
        fn = comparisons(costs, t_type, mv_type)
        est, dr = boot(C, objs, fn, Bs, BOOT_SEED + 7, True)
        return {k: {"estimate": est[k], "ci95_objects_resampled": ci(dr[k])} for k in keys}
    lk = ["light:O_vs_e:gain", "light:O_vs_e_prewake:gain", "light:O_vs_L:gain"]
    for aw in (4.0, 7.0, 10.0):
        for sl in (0.5, 1.1, 3.0):
            c = {"light": robot_costs("light", *base_costs_args, awake=aw, asleep=sl)}
            out["gpu"][f"awake {aw} W, asleep {sl} W"] = summarise(c, lk)
    global SLEEP_ENTRY
    keep = SLEEP_ENTRY
    for se in (0.0, 0.5, 2.0):
        SLEEP_ENTRY = se
        out["sleep_entry"][f"{se} s"] = summarise({"light": robot_costs("light", *base_costs_args)}, ["light:O_vs_e_prewake:gain"])
    SLEEP_ENTRY = keep
    for f in (1.0, 5.0, 10.0):
        c = {rn: robot_costs(rn, *base_costs_args, factor=f) for rn in ("light", "industrial")}
        out["timing_factor"][f"x{f:g}"] = summarise(c, ["light:e_vs_a:gain", "industrial:e_vs_a:gain", "light:O_vs_e:gain",
                                                        "light:O_vs_e_prewake:gain", "industrial:O_vs_e:gain"])
    out["note"] = "the 7 W, 1.1 W and 3.5 s GPU values come from forum posts (sim/params.py sources); objects resampled"
    return out


def fixed_candidates(gating):
    from itertools import product
    seqs = [s for n in (1, 2, 3) for s in product(("e", "L"), repeat=n)]
    cands = {}
    for s in seqs:
        modes = ["asleep"] if "e" not in s else (["awake", "ondemand", "prewake"] if gating else ["awake"])
        for g in modes:
            cands[f"robot {'-'.join(s)} [{g}]"] = seq_policy(s, s, g)
            if g != "prewake":
                cands[f"offload O x{len(s)} | down {'-'.join(s)} [{g}]"] = seq_policy(("O",) * len(s), s, g)
    return cands


def rule_comparison(C, objs, scenes, costs, t_type, mv_type, Bs):
    """Secondary (q5 rule, owner's spec): theta on the selection half (even seeds), predictions on the other half.
    Best fixed policy (q4 style) chosen on the selection half under the cap (e-e-e awake + 1 point) and the latency
    limit (at most 5% of attempts over 1 s); e with pre-wake is among the candidates."""
    ps = np.array([p for _, p in scenes])
    sel, ev = ps % 2 == 0, ps % 2 == 1

    def pooled_P(mask):
        N = C[mask].sum(0)
        return {arm: (N[ai] / np.maximum(N[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(ARMS)}
    Ps, Pe = pooled_P(sel), pooled_P(ev)
    res = {}
    for rn, c in costs.items():
        cands = fixed_candidates(c["gating"])
        tabs = {"TL": seq_policy(("O",) * 3, ("e",) * 3, "awake"), "BL_L": seq_policy(("O",) * 3, ("L",) * 3, "asleep")}
        # theta: smallest grid availability with BL_L abandonment <= cap - margin at every availability above it (8 h)
        ref = {A: evaluate(seq_policy(("e",) * 3, ("e",) * 3, "awake"), Ps, c, t_type, mv_type, A, 5.0) for A in AVAILS}
        rng = np.random.default_rng(BOOT_SEED + 11)
        idx = np.where(sel)[0]
        Wb = np.zeros((200, len(objs)))
        for b in range(200):
            np.add.at(Wb[b], idx[rng.integers(len(idx), size=len(idx))], 1.0)
        Nb = np.einsum("bs,sakt->bakt", Wb, C)
        fb = C[sel].sum(0)
        fb = fb / np.maximum(fb.sum(-1, keepdims=True), 1e-300)
        Pb = {arm: probs(Nb[:, ai], fb[ai]) for ai, arm in enumerate(ARMS)}
        ok_at = {}
        for A in AVAILS:
            br = evaluate(tabs["BL_L"], Ps, c, t_type, mv_type, A, 5.0)["abandoned"][0]
            se = float(np.std(evaluate(tabs["BL_L"], Pb, c, t_type, mv_type, A, 5.0)["abandoned"]
                              - evaluate(seq_policy(("e",) * 3, ("e",) * 3, "awake"), Pb, c, t_type, mv_type, A, 5.0)["abandoned"]))
            margin = max(0.01, 2 * se)
            ok_at[A] = br <= ref[A]["abandoned"][0] + GUARD - margin
        theta = next((A for A in AVAILS if all(ok_at[x] for x in AVAILS if x >= A)), None)
        out = {"theta": theta}
        fixed_for_ci = {}
        for D in (5.0, 120.0):
            for T_h in (8.0, 4.0):
                rows = {}
                for A in AVAILS:
                    def rule_eval(P, A=A, D=D, T_h=T_h):
                        tl = evaluate(tabs["TL"], P, c, t_type, mv_type, A, D, T_h * 3600)
                        if bool(np.all(tl["ends_by_time"])):
                            return tl, "time-limited"
                        br = "BL_L" if (theta is not None and A >= theta) else "TL"
                        return evaluate(tabs[br], P, c, t_type, mv_type, A, D, T_h * 3600), "battery-limited " + br
                    cap = evaluate(seq_policy(("e",) * 3, ("e",) * 3, "awake"), Ps, c, t_type, mv_type, A, D, T_h * 3600)["abandoned"][0] + GUARD
                    best, best_n = None, None
                    for n, p in cands.items():
                        v = evaluate(p, Ps, c, t_type, mv_type, A, D, T_h * 3600)
                        if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (best is None or v["items"][0] > best):
                            best, best_n = float(v["items"][0]), n
                    rv, mode = rule_eval(Pe)
                    fv = evaluate(cands[best_n], Pe, c, t_type, mv_type, A, D, T_h * 3600) if best_n else None
                    pw_p = seq_policy(("e",) * 3, ("e",) * 3, "prewake" if c["gating"] else "awake")
                    pv = evaluate(pw_p, Pe, c, t_type, mv_type, A, D, T_h * 3600)
                    if D == 5.0 and T_h == 8.0 and A in (0.5, 0.75, 0.95) and best_n:
                        tab = tabs["TL"] if mode in ("time-limited", "battery-limited TL") else tabs["BL_L"]
                        fixed_for_ci[A] = (tab, cands[best_n], pw_p)
                    rows[str(A)] = {"rule_mode": mode, "rule_items": float(rv["items"][0]), "rule_abandoned": float(rv["abandoned"][0]),
                                    "best_fixed": best_n, "best_fixed_items": float(fv["items"][0]) if fv else None,
                                    "best_fixed_abandoned": float(fv["abandoned"][0]) if fv else None,
                                    "rule_vs_best_fixed": float(rv["items"][0] / fv["items"][0] - 1) if fv else None,
                                    "e_prewake_items": float(pv["items"][0]),
                                    "rule_vs_e_prewake": float(rv["items"][0] / pv["items"][0] - 1)}
                out[f"outage {D:g} s, {T_h:g} h"] = rows
        # intervals (evaluation half, objects resampled) at availability 0.5 / 0.75 / 0.95, 8 h, 5 s outages;
        # the rule's table and the best fixed policy stay as chosen on the selection half
        def fn(P, c=c):
            o = {}
            for A, (tab, bf, pw_p) in fixed_for_ci.items():
                r_ = evaluate(tab, P, c, t_type, mv_type, A, 5.0)["items"]
                o[f"{A}:rule_vs_best_fixed"] = r_ / evaluate(bf, P, c, t_type, mv_type, A, 5.0)["items"] - 1
                o[f"{A}:rule_vs_e_prewake"] = r_ / evaluate(pw_p, P, c, t_type, mv_type, A, 5.0)["items"] - 1
            return o
        if fixed_for_ci:
            est, dr = boot(C[ev], objs[ev], fn, Bs, BOOT_SEED + 13, True)
            out["intervals_8h_5s"] = {k: {"estimate": est[k], "ci95_objects_resampled": ci(dr[k])} for k in est}
        res[rn] = out
    res["note"] = ("secondary, exploratory; selection half = even placement seeds, evaluation half = odd; [A] mixed items "
                   "use each method's own measured attempt rates; cap = e-e-e (GPU awake) + 1 point; latency limit 5% "
                   "of attempts over 1 s; theta margin = max(1 point, 2 x selection-half bootstrap SE)")
    return res


def mc_check(P0, c, t_type, mv_type, pol, A, D, seeds=range(9400, 9430), items=10_000):
    """Monte Carlo of the same model with a continuous-time link (shift seeds 9400-9429): the closed form's long-run
    delivery and energy rates must agree within 0.5%."""
    gpu = pol["gpu"]
    Pbg = c["P_bg"] + gpu_base(c, gpu)
    mu, lam = 1.0 / D, (1.0 - A) / (A * D)
    tot_t = tot_e = tot_d = 0.0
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
        cum = {m: np.cumsum(P0[m][0], axis=1) for m in P0}
        for _ in range(items):
            for k in range(3):
                m = pol["act"].get((k, int(up)))
                if m is None:
                    tot_t += TRAVEL
                    tot_e += Pbg * TRAVEL
                    up = advance(up, TRAVEL)
                    break
                y = int(np.searchsorted(cum[m][k], rng.random() * cum[m][k][-1], side="right"))
                y = min(y, 4)
                t, e, _ = attempt_cost(m, gpu, c, t_type, mv_type, k, y)
                tot_t += t
                tot_e += e
                tot_d += y == 0
                up = advance(up, t)
                if y in (0, 3) or k == 2:
                    break
    cf = evaluate(pol, P0, c, t_type, mv_type, A, D)
    md, me = tot_d / tot_t, tot_e / tot_t
    cd, ce = float(cf["d_rate"][0]), float(cf["e_rate"][0])
    return {"mc_delivery_per_s": md, "cf_delivery_per_s": cd, "mc_energy_w": me, "cf_energy_w": ce,
            "within_0.5pct": bool(abs(md / cd - 1) <= 0.005 and abs(me / ce - 1) <= 0.005)}


# ------------------------------------------------------------------ made-up data

def fake_rows(seed=1):
    """Made-up trials with the schema of q10_final_trials.py (for the pre-run check only)."""
    import scripts.q8_crop_wall_trials as Q
    from scripts.q10_final_trials import MAIN_SEEDS, objects
    rng = np.random.default_rng(seed)
    objs = objects(Q.pilot_rows("results/q3-pilot/trials"))
    base = {"a": (0.72, 0.42), "e": (0.78, 0.65), "O": (0.78, 0.64), "L": (0.66, 0.50)}
    dur = {"success": 4.7, "not_lifted": 3.6, "dropped_in_bin_a": 5.4, "lost": 5.4, "timeout": 11.7}
    rows = []
    for o, oi in objs:
        diff = rng.normal(0, 0.12)
        for ps in MAIN_SEEDS:
            for arm in ARMS:
                for k in range(3):
                    p = np.clip(base[arm][0 if k == 0 else 1] + diff, 0.02, 0.98)
                    u = rng.random()
                    out = "success" if u < p else rng.choice(["not_lifted", "dropped_in_bin_a", "lost", "timeout"], p=[0.62, 0.05, 0.3, 0.03])
                    rows.append({"kind": "final", "object": o, "obj_index": oi, "ps": ps, "arm": arm, "attempt": k, "outcome": str(out),
                                 "duration_s": dur[str(out)] * rng.uniform(0.9, 1.1), "moving_s": 0.7 * dur[str(out)],
                                 "wall_checks": int(rng.integers(1, 6)) if arm != "a" else None,
                                 "encoded_bytes": 2700 if arm == "O" else None,
                                 "final_pose": [1.5 + rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0.03] if out != "success" else None})
                    if out in ("success", "lost"):
                        break
    return [{k: v for k, v in r.items() if v is not None} for r in rows]


FAKE_TIMING = {k: {"mean_s": v, "median_s": v, "p95_s": 1.5 * v} for k, v in
               {"pre_a": 0.001, "post_H": 0.004, "pre_e": 0.002, "enc_O": 0.001, "pre_L": 0.001, "post_L": 0.006,
                "wall_e": 0.02, "wall_L": 0.02}.items()}
for _k in ("wall_e", "wall_L"):
    FAKE_TIMING[_k].update(fixed_s=0.002, per_check_s=0.004, checks_mean=3.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--fake", action="store_true", help="made-up data (pre-run check); writes to --out")
    ap.add_argument("--B", type=int, default=B_MAIN)
    ap.add_argument("--quick", action="store_true", help="debugging only: small B and short Monte Carlo")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    import time as _t
    t0 = _t.time()
    if a.fake:
        rows = fake_rows()
        timing = FAKE_TIMING
    else:
        rows = load_rows(os.path.join(a.out, "trials.jsonl"))
        timing = json.load(open(os.path.join(a.out, "timing.json")))
    scenes, objs, C = tensor(rows)
    t_type, mv_type, scale = durations(rows)
    checks = mean_checks(rows)
    fb = [r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]
    frame_bytes = float(np.mean(fb))
    args = (timing, checks, frame_bytes)
    costs = {rn: robot_costs(rn, *args) for rn in ("light", "industrial")}
    out = {"note": "FINAL EXPERIMENT analysis" + (" ON MADE-UP DATA (pre-run check)" if a.fake else ""),
           "scenes": len(scenes), "objects": len(set(objs.tolist())), "items": int(C[:, :, 0, :].sum()),
           "error_rows": sum(r["outcome"] == "error" for r in rows),
           "durations": {"t_type": dict(zip(TYPES, t_type.tolist())), "mv_type": dict(zip(TYPES, mv_type.tolist())), "scale": scale},
           "mean_wall_checks": checks, "frame_bytes_mean": frame_bytes,
           "costs": {rn: {k: v for k, v in c.items()} for rn, c in costs.items()}}
    # per-arm attempt rates (descriptive)
    pooled = C.sum(0)
    out["rates"] = {arm: {f"attempt {k + 1}": {"n": int(pooled[ai, k].sum()),
                                                  **{t: float(pooled[ai, k, j] / max(1, pooled[ai, k].sum())) for j, t in enumerate(TYPES)}}
                          for k in range(3)} for ai, arm in enumerate(ARMS)}
    # descriptive: near-wall share of retriable failures (object centre within 50 mm of a wall), per-object results
    def dmin(x, y):
        return min(0.15 - abs(x - 1.5), 0.15 - abs(y - 0.0))
    nw = defaultdict(lambda: [0, 0])
    for r in rows:
        if r.get("kind", "final") == "final" and r["outcome"] not in ("success", "lost", "error") and r.get("final_pose"):
            nw[r["arm"]][0] += dmin(*r["final_pose"][:2]) < 0.05
            nw[r["arm"]][1] += 1
    out["near_wall_share_of_retriable_failures"] = {k: {"near": v[0], "n": v[1], "share": v[0] / v[1] if v[1] else None} for k, v in nw.items()}
    po = {}
    for o in sorted(set(objs.tolist())):
        msk = objs == o
        po[o] = {arm: {"first_attempt_success": float(C[msk, ai, 0, 0].sum() / max(1, C[msk, ai, 0].sum())),
                       "item_success": float(C[msk, ai, :, 0].sum() / max(1, C[msk, ai, 0].sum()))} for ai, arm in enumerate(ARMS)}
    out["per_object"] = po
    # closed form against Monte Carlo (main policies, main scenario and a long-outage scenario)
    P0 = {arm: (pooled[ai] / np.maximum(pooled[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(ARMS)}
    chk = {}
    for rn, c in costs.items():
        for n, pol in main_policies().items():
            if n == "eee_prewake" and not c["gating"]:
                continue
            for A, D in ((A_MAIN, D_MAIN), (0.5, 120.0)):
                chk[f"{rn}:{n}:A{A}:D{D}"] = mc_check(P0, c, t_type, mv_type, pol, A, D, items=1_000 if a.quick else 20_000)
    out["mc_check"] = chk
    out["mc_check_all_within_0.5pct"] = all(v["within_0.5pct"] for v in chk.values())
    out["main"] = run_tests(C, objs, costs, t_type, mv_type, 1_000 if a.quick else a.B)
    out["sensitivity"] = sensitivities(C, objs, args, t_type, mv_type, 300 if a.quick else B_SEC)
    out["rule"] = rule_comparison(C, objs, scenes, costs, t_type, mv_type, 300 if a.quick else B_SEC)
    out["analysis_s"] = _t.time() - t0
    json.dump(out, open(os.path.join(a.out, "analysis.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    m = out["main"]
    print(json.dumps({"tests": m["tests"], "O_vs_e_prewake_light": m["O_vs_e_prewake_light"],
                      "T2_industrial": m["T2_industrial_descriptive"], "analysis_s": out["analysis_s"]}, indent=1, default=float))


if __name__ == "__main__":
    main()
