"""EXPLORATORY (owner, 2026-12-24): analysis of scripts/q8_crop_wall_trials.py. Pilot seeds only.

Step 2 (fixes a-e on post-failure states). For each variant: success on the 152 near-wall and 152 away states,
the near-wall drop (near minus away), and the drop against the object's other placements (the q6 metric).
  a  = the pilot's own GR-ConvNet attempt-2 rows from the same state with the same noise seeds (reps 0-1 near,
       rep 0 away); 20 of them re-run as a determinism check
  hand-placed = the pilot's hand-placed grasp from the same state (1 trial; no camera, no wall check)
MAIN MEASURE (owner, 2026-12-24 18:21 IST): for each fix, the paired change in near-wall success on the same 152 states
against a, with its 95% interval, always beside the same paired change on the 152 away states. The split into crop,
wall check and camera uses changes in near-wall success: crop b - a and d - c; wall check c - a and d - b; camera
e - d. Share of the drop recovered = near-wall gain / original drop of a (away - near of a); lower away success earns
no credit. Also: the near-wall gap left against a's away success, with the hand-placed grasp as reference.
SECONDARY: the decomposition of the near-wall drop (near minus away), paired by state (order-dependent):
  crop part    = drop(c) - drop(d)  [with the wall check]   and  drop(a) - drop(b)  [without]
  wall part    = drop(b) - drop(d)  [centred crop]          and  drop(a) - drop(c)  [central crop]
  camera part  = drop(d) - drop(e)  (only this order was run)
  remainder    = drop(e)
First attempts (100 scenes, H node-0 noise seeds reps 0-1): a (pilot rows), d, e.

Best setup for step 3, a rule fixed before the step-2 results were read (only stage fix's first rows had been
printed, for a smoke check): among the variants measured on first attempts (a, d, e), the one with the most
expected successes per item over attempts 1 and 2:
  S = p1 + (1 - p1_pilot) * (s * near + (1 - s) * away),  p1_pilot = 0.731, s = 0.401 (pilot near-wall share)

Step 3 (owner's replaced rule, 2026-12-24 17:53 IST, recorded before any step-3 result): the first runs (10
candidates x 2) only choose a grasp: picker = most successes of 2, ties by the network's ranking; baseline = the
top-ranked grasp. Scored on 4 new runs each (stage confirm), plain success per run. Go only if picker - baseline
>= 10 points and its lower 95% bound > 0. Random-choice reference = mean success of all candidates in the first
runs; the old "any of 10" number is shown only as a luck example.
Intervals: two-stage bootstrap (objects, then states or scenes), B = 2,000.
"""
import argparse
import json
import os
from collections import defaultdict

import numpy as np

import scripts.q8_crop_wall_trials as Q

P1_PILOT, S_PILOT = 0.73125, 0.40105540897097625


def boot(units, stat, B=2000, seed=3):
    """units: list of dicts with 'object'; stat(list) -> float. Two-stage: objects, then units within object."""
    by = defaultdict(list)
    for u in units:
        by[u["object"]].append(u)
    objs = sorted(by)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        smp = []
        for i in rng.integers(len(objs), size=len(objs)):
            L = by[objs[i]]
            smp += [L[j] for j in rng.integers(len(L), size=len(L))]
        v = stat(smp)
        if v is not None and np.isfinite(v):
            vals.append(v)
    est = stat(units)
    return {"est": est, "ci95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if vals else None, "n": len(units)}


# ------------------------------------------------------------------ items per shift (owner, 2026-12-24 18:10 IST)
# Renewal-reward model of scripts/q6b_wall_curve.py: primary method, up to 3 attempts, item abandoned on loss; 8 h
# shift ending by battery or time; no recharging. Durations and power: the pilot's (frozen report; sim/params.py);
# NO compute time recorded in this run is used (the CPU was shared with other work). [A] attempt 3 reuses each
# setup's attempt-2 rates; the pilot's near-wall share s = 0.401 for every setup; the fixes' perception time equals
# the pilot's.
T_S = MV_S = 12.0
TRAVEL = 8.0
ROBOTS = {"light": dict(P=43.2 + 7.0, Pm=0.0, E0=216 * 3600.0),
          "industrial": dict(P=125.38 + 8.4 + 4.04, Pm=191.6, E0=0.9 * 1.63e3 * 3600)}


def rate(outs):
    """(success share, lost share among failures) from a list of outcome strings; error counts as lost."""
    n = len(outs)
    if n == 0:
        return None
    s = sum(o == "success" for o in outs)
    f = n - s
    lost = sum(o in ("lost", "error") for o in outs)
    return (s / n, lost / f if f else 0.0)


def items_per_shift(first, near, away, rob, s, t_f, mv_f):
    P, Pm, E0 = rob["P"], rob["Pm"], rob["E0"]
    e = lambda t, m: P * t + Pm * m          # noqa: E731
    p1, l1 = first
    tm = TRAVEL + p1 * T_S + (1 - p1) * t_f
    en = P * TRAVEL + p1 * e(T_S, MV_S) + (1 - p1) * e(t_f, mv_f)
    D, alive = p1, (1 - p1) * (1 - l1)
    for _ in range(2):
        ps = pl = 0.0
        for (p, l), w in ((near, s), (away, 1 - s)):
            ps += w * p
            pl += w * (1 - p) * l
            tm += alive * w * (p * T_S + (1 - p) * t_f)
            en += alive * w * (p * e(T_S, MV_S) + (1 - p) * e(t_f, mv_f))
        D += alive * ps
        alive *= 1 - ps - pl
    return D * min(8 * 3600 / tm, E0 / en), 1 - D


def shift_room(first_units, post_units, best, t_f, mv_f, B=1000, seed=11):
    """Items per shift for: each setup everywhere (fixes alone), each fix on retries only, and the hand-placed
    reference on the first attempt / retries / near-wall retries / every attempt, against the pilot setup (a) and
    the best fixed setup. Intervals: objects resampled, then scenes and states within objects."""
    def metrics(fu, pu):
        R1 = {v: rate([o for u in fu for o in u.get(v, [])]) for v in ("a", "d", "e", "hand")}
        RN = {v: rate([o for u in pu if u["near"] for o in u.get(v, [])]) for v in ("a", "b", "c", "d", "e", "hand")}
        RA = {v: rate([o for u in pu if not u["near"] for o in u.get(v, [])]) for v in ("a", "b", "c", "d", "e", "hand")}
        res = {}
        for rn, rob in ROBOTS.items():
            f = lambda x1, xn, xa: items_per_shift(R1[x1], RN[xn], RA[xa], rob, S_PILOT, t_f, mv_f)   # noqa: E731
            base_a, ab_a = f("a", "a", "a")
            r = {"pilot setup a, items": base_a, "pilot setup a, abandoned": ab_a, "cap (a + 1 point)": ab_a + 0.01}
            for v in ("d", "e"):
                if R1[v] and RN[v] and RA[v]:
                    it, ab = f(v, v, v)
                    r[f"fix {v} everywhere: gain vs a"] = it / base_a - 1
                    r[f"fix {v} everywhere: abandoned"] = ab
            for v in ("b", "c", "d", "e"):
                if RN[v] and RA[v]:
                    it, ab = f("a", v, v)
                    r[f"fix {v} on retries only: gain vs a"] = it / base_a - 1
                    r[f"fix {v} on retries only: abandoned"] = ab
            for z in ("a", best):
                if not (R1.get(z) and RN.get(z) and RA.get(z)):
                    continue
                bz, abz = f(z, z, z)
                for lab, args in (("first attempt only", ("hand", z, z)), ("retries only", (z, "hand", "hand")),
                                  ("near-wall retries only", (z, "hand", z)), ("every attempt", ("hand", "hand", "hand"))):
                    it, ab = f(*args)
                    r[f"room vs {z}: hand-placed on {lab}"] = it / bz - 1
                    r[f"room vs {z}: hand-placed on {lab}, abandoned"] = ab
            res[rn] = r
        return res
    est = metrics(first_units, post_units)
    objs = sorted({u["object"] for u in first_units + post_units})
    byf = defaultdict(list)
    byp = defaultdict(list)
    for u in first_units:
        byf[u["object"]].append(u)
    for u in post_units:
        byp[u["object"]].append(u)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(B):
        fu, pu = [], []
        for i in rng.integers(len(objs), size=len(objs)):
            o = objs[i]
            if byf[o]:
                fu += [byf[o][j] for j in rng.integers(len(byf[o]), size=len(byf[o]))]
            if byp[o]:
                pu += [byp[o][j] for j in rng.integers(len(byp[o]), size=len(byp[o]))]
        try:
            draws.append(metrics(fu, pu))
        except (TypeError, ZeroDivisionError):
            continue
    out = {}
    for rn in est:
        out[rn] = {}
        for k, v in est[rn].items():
            vals = [d[rn][k] for d in draws if k in d[rn]]
            out[rn][k] = {"est": v, "ci95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))] if vals else None}
    out["n_boot"] = len(draws)
    out["assumptions"] = ["attempt 3 reuses each setup's attempt-2 rates", "near-wall share 0.401 (pilot) for every setup",
                          "pilot durations and power; no compute time from this run", "hand-placed = reference, not a strict upper limit",
                          "first attempts: the 100 step-3 scenes (a = pilot H reps 0-1; hand-placed = pilot node 53, 1 try)",
                          "retries: 152 near + 152 away pilot post-failure states (a = pilot H reps 0-1 near / 0 away; hand-placed = pilot, 1 try)"]
    return out


def step3_items(conf_units, post_units, t_f, mv_f, B=1000, seed=17):
    """POST HOC: added 2026-12-24 ~20:50 IST, after the step-3 result was seen; NOT part of the go/no-go rule.
    Items per shift with setup e on retries and, on the first attempt, either the top-ranked grasp (baseline) or the
    picker's choice, scored on the 4 new runs per scene. Same model and assumptions as shift_room. Intervals: objects
    resampled, then scenes and states within objects."""
    def metrics(cu, pu):
        RN = rate([o for u in pu if u["near"] for o in u.get("e", [])])
        RA = rate([o for u in pu if not u["near"] for o in u.get("e", [])])
        res = {}
        for rn, rob in ROBOTS.items():
            b, abb = items_per_shift(rate([o for u in cu for o in u["baseline"]]), RN, RA, rob, S_PILOT, t_f, mv_f)
            p, abp = items_per_shift(rate([o for u in cu for o in u["picker"]]), RN, RA, rob, S_PILOT, t_f, mv_f)
            res[rn] = {"baseline (top-ranked) items": b, "baseline abandoned": abb,
                       "picker items": p, "picker abandoned": abp, "picker gain vs baseline": p / b - 1}
        return res
    est = metrics(conf_units, post_units)
    objs = sorted({u["object"] for u in conf_units})
    byc, byp = defaultdict(list), defaultdict(list)
    for u in conf_units:
        byc[u["object"]].append(u)
    for u in post_units:
        byp[u["object"]].append(u)
    rng = np.random.default_rng(seed)
    draws = []
    for _ in range(B):
        cu, pu = [], []
        for i in rng.integers(len(objs), size=len(objs)):
            o = objs[i]
            cu += [byc[o][j] for j in rng.integers(len(byc[o]), size=len(byc[o]))]
            if byp[o]:
                pu += [byp[o][j] for j in rng.integers(len(byp[o]), size=len(byp[o]))]
        try:
            draws.append(metrics(cu, pu))
        except (TypeError, ZeroDivisionError):
            continue
    out = {rn: {k: {"est": v, "ci95": [float(np.percentile([d[rn][k] for d in draws], 2.5)),
                                       float(np.percentile([d[rn][k] for d in draws], 97.5))]}
                for k, v in est[rn].items()} for rn in est}
    out["n_boot"] = len(draws)
    out["note"] = ("POST HOC, added after the step-3 result was seen; not part of the go/no-go rule. Retries: setup e on the "
                   "152 near + 152 away states; near-wall share 0.401; pilot durations and power; no compute time from this run; "
                   "the picker's choice is a reference for a better grasp choice, not a method (it needs 2 physics runs per candidate).")
    return out


def load(path):
    return [json.loads(ln) for ln in open(path)] if os.path.exists(path) else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", default="results/q3-pilot/trials")
    ap.add_argument("--out", default="results/q8-crop-wall")
    a = ap.parse_args()
    rows = Q.pilot_rows(a.trials)
    near, away = Q.pick_states(rows)
    out = {"note": "EXPLORATORY; pilot seeds only", "camera_height_e_m": Q.H_E, "typical_top_z_m": Q.TOP_Z}
    S = lambda r: r["outcome"] == "success"      # noqa: E731
    fix = load(os.path.join(a.out, "fix_trials.jsonl")) + load(os.path.join(a.out, "fixe_trials.jsonl"))
    out["errors"] = {"fix_rows": len(fix), "error_rows": sum(r["outcome"] == "error" for r in fix),
                     "replay_errors": sum(r["variant"] == "replay" and r["outcome"] == "error" for r in fix)}
    # per-state outcomes
    key = lambda o, s, m: (o, s, m)              # noqa: E731
    pil = defaultdict(dict)
    for r in rows:
        if len(r["history"]) == 1 and r["option"] in ("H", "oracle"):
            pil[key(r["object"], r["placement_seed"], r["history"][0])][(r["option"], r["rep"])] = r
    first_other = defaultdict(list)
    for r in rows:
        if not r["history"] and r["option"] == "H":
            first_other[r["object"]].append((r["placement_seed"], S(r)))
    var = defaultdict(lambda: defaultdict(list))
    det = []
    for r in fix:
        if r["variant"] in ("a", "b", "c", "d", "e") and r["outcome"] != "error":
            k = key(r["object"], r["ps"], r["first"])
            var[k][r["variant"]].append(S(r))
            if r["variant"] == "a":
                pr = pil[k].get(("H", r["rep"]))
                det.append({"same_outcome": pr is not None and pr["outcome"] == r["outcome"], "pilot": pr and pr["outcome"], "rerun": r["outcome"]})
    out["determinism_check_a"] = {"n": len(det), "same_outcome": sum(d["same_outcome"] for d in det), "rows": det}
    units = []
    for s in near + away:
        k = key(s["object"], s["ps"], s["first"])
        reps = (0, 1) if s["near"] else (0,)
        u = {"object": s["object"], "near": s["near"], "first": s["first"], "d_mm": s["d_mm"]}
        a_ = [S(pil[k][("H", r)]) for r in reps if ("H", r) in pil[k]]
        u["a"] = float(np.mean(a_)) if a_ else None
        a4 = [S(pil[k][("H", r)]) for r in range(4) if ("H", r) in pil[k]]
        u["a4"] = float(np.mean(a4)) if a4 else None
        u["hand"] = float(S(pil[k][("oracle", 0)])) if ("oracle", 0) in pil[k] else None
        for v in "bcde":
            u[v] = float(np.mean(var[k][v])) if var[k][v] else None
        oth = [x for ps, x in first_other[s["object"]] if ps != s["ps"]]
        u["base"] = float(np.mean(oth)) if oth else None
        units.append(u)
    V = ["a", "b", "c", "d", "e", "hand", "a4"]

    def mean_of(z, v, near_):
        x = [u[v] for u in z if u["near"] == near_ and u[v] is not None]
        return float(np.mean(x)) if x else np.nan

    def drop(z, v):
        return mean_of(z, v, True) - mean_of(z, v, False)

    def eff(z, v, near_):
        x = [u[v] - u["base"] for u in z if u["near"] == near_ and u[v] is not None and u["base"] is not None]
        return float(np.mean(x)) if x else np.nan
    res = {}
    for v in V:
        res[v] = {"near": boot(units, lambda z: mean_of(z, v, True)), "away": boot(units, lambda z: mean_of(z, v, False)),
                  "drop_near_minus_away": boot(units, lambda z: drop(z, v)),
                  "near_vs_object_other_placements": boot(units, lambda z: eff(z, v, True)),
                  "away_vs_object_other_placements": boot(units, lambda z: eff(z, v, False))}
        res[v]["drop_remaining_share_of_a"] = res[v]["drop_near_minus_away"]["est"] / res["a"]["drop_near_minus_away"]["est"] if v != "a" else 1.0
    out["step2"] = res
    parts = {"crop (with wall check): drop c - drop d": ("c", "d"), "crop (no wall check): drop a - drop b": ("a", "b"),
             "wall check (centred crop): drop b - drop d": ("b", "d"), "wall check (central crop): drop a - drop c": ("a", "c"),
             "camera view: drop d - drop e": ("d", "e")}
    out["decomposition"] = {k: boot(units, lambda z, x=x, y=y: drop(z, x) - drop(z, y)) for k, (x, y) in parts.items()}
    out["decomposition"]["remainder: drop e"] = res["e"]["drop_near_minus_away"]
    out["decomposition"]["reference: hand-placed drop"] = res["hand"]["drop_near_minus_away"]
    out["decomposition"]["total: drop a"] = res["a"]["drop_near_minus_away"]
    out["near_paired_vs_a"] = {v: boot([u for u in units if u["near"] and u[v] is not None and u["a"] is not None],
                                       lambda z, v=v: float(np.mean([u[v] - u["a"] for u in z]))) for v in "bcde"}
    # owner, 2026-12-24 18:21 IST: main measure = paired change in success on the same states, near and away separately;
    # split by changes in near-wall success; share recovered = near gain / original drop of a; no credit for lower away
    def paired(near_, x, y):
        z0 = [u for u in units if u["near"] == near_ and u[x] is not None and u[y] is not None]
        return boot(z0, lambda z: float(np.mean([u[x] - u[y] for u in z])))
    out["away_paired_vs_a"] = {v: paired(False, v, "a") for v in "bcde"}
    for side in ("near", "away"):
        for v in "bcde":
            b_ = out[f"{side}_paired_vs_a"][v]
            ci = b_["ci95"]
            b_["reading"] = ("lowers success (interval below 0)" if ci and ci[1] < 0 else "raises success (interval above 0)" if ci and ci[0] > 0
                             else "the data can't tell (interval includes 0, width %.0f points)" % (100 * (ci[1] - ci[0])) if ci else "no data")
    split = {"crop: b - a": ("b", "a"), "crop: d - c": ("d", "c"), "wall check: c - a": ("c", "a"), "wall check: d - b": ("d", "b"),
             "camera: e - d": ("e", "d")}
    out["split_by_near_success"] = {k: {"near": paired(True, x, y), "away": paired(False, x, y)} for k, (x, y) in split.items()}
    drop_a = res["a"]["away"]["est"] - res["a"]["near"]["est"]
    out["share_of_drop_recovered"] = {"original_drop_a (away - near)": drop_a,
                                      **{v: out["near_paired_vs_a"][v]["est"] / drop_a for v in "bcde"},
                                      "note": "gain in near-wall success (paired, vs a) / original drop of a; lower away success earns no credit"}
    out["gap_left_vs_original_away_a"] = {**{v: boot([u for u in units if u[v] is not None and u["a"] is not None],
                                                     lambda z, v=v: mean_of(z, "a", False) - mean_of(z, v, True)) for v in ("a", "b", "c", "d", "e", "hand")},
                                          "note": "away success of a minus near-wall success of each setup; hand = the hand-placed grasp (reference, no camera)"}
    out["wall_check_fallbacks"] = {v: {"no_feasible": sum(1 for r in fix if r["variant"] == v and r.get("no_feasible")),
                                       "trials": sum(1 for r in fix if r["variant"] == v)} for v in "cde"}
    out["robot_seen_by_raised_camera"] = sum(1 for r in fix if r["variant"] == "replay" and r.get("robot_seen_e"))
    # first attempts
    first = load(os.path.join(a.out, "first_trials.jsonl"))
    fa = defaultdict(dict)
    for r in rows:
        if not r["history"] and r["option"] == "H" and r["rep"] in (0, 1):
            fa[(r["object"], r["placement_seed"])][("a", r["rep"])] = S(r)
    for r in first:
        if r["outcome"] != "error":
            fa[(r["object"], r["ps"])][(r["variant"], r["rep"])] = S(r)
    sc = [{"object": o, **{v: float(np.mean([d[(v, r)] for r in (0, 1) if (v, r) in d])) if any((v, r) in d for r in (0, 1)) else None
                         for v in ("a", "d", "e")}}
          for (o, ps), d in fa.items() if any(k[0] in ("d", "e") for k in d)]
    fr = {}
    for v in ("a", "d", "e"):
        fr[v] = boot([u for u in sc if u[v] is not None], lambda z, v=v: float(np.mean([u[v] for u in z])))
    for x, y in (("d", "a"), ("e", "a"), ("e", "d")):
        fr[f"{x} - {y}"] = boot([u for u in sc if u[x] is not None and u[y] is not None], lambda z, x=x, y=y: float(np.mean([u[x] - u[y] for u in z])))
    fr["scenes"] = len(sc)
    fr["errors"] = sum(r["outcome"] == "error" for r in first)
    out["first_attempts"] = fr
    # best setup (rule in the docstring)
    best = {}
    for v in ("a", "d", "e"):
        if fr.get(v, {}).get("est") is None or not np.isfinite(res[v]["near"]["est"]):
            continue
        best[v] = fr[v]["est"] + (1 - P1_PILOT) * (S_PILOT * res[v]["near"]["est"] + (1 - S_PILOT) * res[v]["away"]["est"])
    out["best_setup"] = {"score": best, "chosen": max(best, key=best.get) if best else None}
    # items per shift: room for a better grasp against the pilot setup and the best fixed setup; fixes alone
    fz = json.load(open("results/q3-analysis-9f8628b/report.json"))
    ft, tc, mc = fz["failure_types"], fz["attempt_costs"]["t_type"], fz["attempt_costs"]["mv_type"]
    nf = sum(ft.values())
    t_f = sum(ft[k] * tc[k if k != "error" else "lost"] for k in ft) / nf
    mv_f = sum(ft[k] * mc[k if k != "error" else "lost"] for k in ft) / nf
    first_units = []
    fo = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if not r["history"] and r["option"] == "H" and r["rep"] in (0, 1):
            fo[(r["object"], r["placement_seed"])]["a"].append(r["outcome"])
        if not r["history"] and r["option"] == "oracle":
            fo[(r["object"], r["placement_seed"])]["hand"].append(r["outcome"])
    for r in first:
        fo[(r["object"], r["ps"])][r["variant"]].append(r["outcome"])
    for o, oi, ps in Q.scenes_100(rows):
        first_units.append(dict(object=o, **fo[(o, ps)]))
    post_units = []
    po = defaultdict(lambda: defaultdict(list))
    for r in fix:
        if r["variant"] in ("b", "c", "d", "e"):
            po[(r["object"], r["ps"], r["first"])][r["variant"]].append(r["outcome"])
    for s in near + away:
        k = (s["object"], s["ps"], s["first"])
        d = po[k]
        for rr in ((0, 1) if s["near"] else (0,)):
            if ("H", rr) in pil[k]:
                d["a"].append(pil[k][("H", rr)]["outcome"])
        if ("oracle", 0) in pil[k]:
            d["hand"].append(pil[k][("oracle", 0)]["outcome"])
        post_units.append(dict(object=s["object"], near=s["near"], **d))
    if first and out["best_setup"]["chosen"]:
        out["items"] = shift_room(first_units, post_units, out["best_setup"]["chosen"], t_f, mv_f)
    # step 3: the owner's replaced rule (2026-12-24 17:53 IST, docs/phase2/crop_wall_checks_plan.md)
    cand = load(os.path.join(a.out, "cand_trials.jsonl"))
    if cand:
        g = defaultdict(lambda: defaultdict(list))
        for r in cand:
            if r["outcome"] != "error":
                g[(r["object"], r["ps"])][r["cand"]].append(r["outcome"] == "success")
        scen = []
        for k, cs in g.items():
            p_single = float(np.mean([x for v in cs.values() for x in v]))
            both = [all(v) and len(v) == 2 for _, v in sorted(cs.items())]
            scen.append({"object": k[0], "random_ref": p_single, "n_cands": len(cs),
                         "any_of_10_both": float(any(both)),
                         "any_of_10_if_all_equal": 1 - (1 - p_single ** 2) ** len(cs)})
        first_runs = {m: boot(scen, lambda z, m=m: float(np.mean([u[m] for u in z]))) for m in ("random_ref", "any_of_10_both", "any_of_10_if_all_equal")}
        first_runs["scenes"] = len(scen)
        first_runs["scenes_with_fewer_than_10"] = sum(u["n_cands"] < 10 for u in scen)
        first_runs["errors"] = sum(r["outcome"] == "error" for r in cand)
        first_runs["variant"] = cand[0]["variant"]
        first_runs["note"] = ("random_ref = mean success of all candidates in the first runs (random-choice reference). any_of_10_both is "
                              "shown ONLY as an example of the luck effect (any_of_10_if_all_equal: the same number if every candidate "
                              "were equally good), never as room for learning.")
        out["step3_first_runs"] = first_runs
    conf = load(os.path.join(a.out, "confirm_trials.jsonl"))
    if conf:
        sc = defaultdict(lambda: {"baseline": [], "picker": []})
        meta = {}
        for r in conf:
            if r["outcome"] == "error":
                continue
            k = (r["object"], r["ps"])
            sc[k][r["role"]].append(r["outcome"] == "success")
            meta[k] = r
        units = []
        for k, d in sc.items():
            same = meta[k]["same_grasp"]
            pk = d["baseline"] if same else d["picker"]
            if not d["baseline"] or not pk:
                continue
            units.append({"object": k[0], "baseline": float(np.mean(d["baseline"])), "picker": float(np.mean(pk)),
                          "same": same, "runs": len(d["baseline"]), "reproduced": meta[k]["candidates_reproduced"]})
        st = {m: boot(units, lambda z, m=m: float(np.mean([u[m] for u in z]))) for m in ("baseline", "picker")}
        st["gap"] = boot(units, lambda z: float(np.mean([u["picker"] - u["baseline"] for u in z])))
        st["scenes"] = len(units)
        st["same_grasp_scenes"] = sum(u["same"] for u in units)
        st["candidates_not_reproduced"] = sum(not u["reproduced"] for u in units)
        st["errors"] = sum(r["outcome"] == "error" for r in conf)
        st["trials"] = len(conf)
        per_obj = defaultdict(list)
        for u in units:
            per_obj[u["object"]].append(u)
        st["per_object"] = {o: {"scenes": len(v), "picker": float(np.mean([u["picker"] for u in v])),
                                "baseline": float(np.mean([u["baseline"] for u in v])),
                                "gap": float(np.mean([u["picker"] - u["baseline"] for u in v]))} for o, v in sorted(per_obj.items())}
        st["go"] = bool(st["gap"]["est"] >= 0.10 and st["gap"]["ci95"] is not None and st["gap"]["ci95"][0] > 0)
        st["rule"] = "go only if gap >= 10 points and its lower 95% bound > 0 (owner, 2026-12-24 17:53 IST)"
        st["caveat"] = ("the picker is not perfect: with 2 first runs per candidate it sometimes chooses wrongly, so the true room "
                        "could be larger; not used to overturn a no-go")
        out["step3"] = st
        # POST HOC (added 2026-12-24 ~20:50 IST after the result was seen; not part of the rule): how fragile the
        # >= 10-point part is, where the gap comes from, and items per shift.
        rob = {}
        diff = [u for u in units if not u["same"]]
        rob["net_runs_won_by_picker_of_400"] = round(sum(u["picker"] - u["baseline"] for u in units) * 4)
        rob["runs_needed_for_10_points"] = 40
        rob["differing_scenes"] = {"n": len(diff), "picker_better": sum(u["picker"] > u["baseline"] for u in diff),
                                   "picker_worse": sum(u["picker"] < u["baseline"] for u in diff),
                                   "tie": sum(u["picker"] == u["baseline"] for u in diff)}
        loo = {}
        for o in per_obj:
            rest = [u["picker"] - u["baseline"] for u in units if u["object"] != o]
            loo[o] = float(np.mean(rest))
        lo_o, hi_o = min(loo, key=loo.get), max(loo, key=loo.get)
        rob["leave_one_object_out_gap"] = {"min": [lo_o, loo[lo_o]], "max": [hi_o, loo[hi_o]],
                                           "objects_whose_removal_drops_gap_below_10": sorted(o for o, v in loo.items() if v < 0.10)}
        rob["object_weighted_gap"] = float(np.mean([np.mean([u["picker"] - u["baseline"] for u in v]) for v in per_obj.values()]))
        fr1 = defaultdict(lambda: defaultdict(int))
        for r in cand:
            fr1[(r["object"], r["ps"])][r["cand"]] += r["outcome"] == "success"
        pk = {k: meta[k]["pick"] for k in meta}
        rob["first_runs_vs_new_runs"] = {
            "picker_choice_first_runs": float(np.mean([fr1[k][pk[k]] / 2 for k in pk])),
            "picker_choice_new_runs": st["picker"]["est"],
            "top_ranked_first_runs": float(np.mean([fr1[k][0] / 2 for k in pk])),
            "top_ranked_new_runs": st["baseline"]["est"],
            "reading": "the drop from first to new runs for the picker's choice is the luck effect of choosing on 2 runs"}
        out["step3_robustness_post_hoc"] = rob
        cu = defaultdict(lambda: {"baseline": [], "picker": []})
        for r in conf:
            cu[(r["object"], r["ps"])][r["role"]].append(r["outcome"])
        conf_units = []
        for k, d in cu.items():
            conf_units.append({"object": k[0], "baseline": d["baseline"],
                               "picker": d["baseline"] if meta[k]["same_grasp"] else d["picker"]})
        out["step3_items_post_hoc"] = step3_items(conf_units, post_units, t_f, mv_f)
    json.dump(out, open(os.path.join(a.out, "analysis.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    show = {k: out[k] for k in ("errors", "best_setup", "first_attempts") if k in out}
    show["determinism"] = {k: out["determinism_check_a"][k] for k in ("n", "same_outcome")}
    show["step2"] = {v: {k: (round(x["est"], 3), [round(c, 3) for c in x["ci95"]] if x["ci95"] else None) for k, x in d.items() if isinstance(x, dict)}
                     for v, d in res.items()}
    show["decomposition (secondary: gap version)"] = {k: (round(x["est"], 3), [round(c, 3) for c in x["ci95"]] if x["ci95"] else None) for k, x in out["decomposition"].items()}
    r3 = lambda x: (round(x["est"], 3), [round(c, 3) for c in x["ci95"]] if x["ci95"] else None, x.get("reading"))   # noqa: E731
    show["near_paired_vs_a (main)"] = {v: r3(x) for v, x in out["near_paired_vs_a"].items()}
    show["away_paired_vs_a"] = {v: r3(x) for v, x in out["away_paired_vs_a"].items()}
    show["split_by_near_success"] = {k: {s: r3(x) for s, x in d.items()} for k, d in out["split_by_near_success"].items()}
    show["share_of_drop_recovered"] = out["share_of_drop_recovered"]
    show["gap_left_vs_original_away_a"] = {k: r3(x) for k, x in out["gap_left_vs_original_away_a"].items() if isinstance(x, dict)}
    if "items" in out:
        show["items"] = {rn: {k: (round(v["est"], 4), [round(c, 4) for c in v["ci95"]] if v["ci95"] else None)
                              for k, v in d.items()} for rn, d in out["items"].items() if isinstance(d, dict)}
    for k in ("step3_first_runs", "step3"):
        if k in out:
            show[k] = {kk: vv for kk, vv in out[k].items() if kk != "per_object"}
    print(json.dumps(show, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x)))


if __name__ == "__main__":
    main()
