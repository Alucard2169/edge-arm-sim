"""PHASE 9, Part 2, Q1 abandonment flags (owner, 2026-12-26, requested after the Q1 output was seen: POST HOC;
docs/phase9/part1_plan.md section 11). Follow-on, outside the frozen thesis.

For every Q1 comparison X vs Y: abandonment shares of both, the cap, the excess (abandonment - cap) with a 95% interval
(objects resampled), and the gain at equal abandonment: in each draw, a side above the cap is mixed in time shares with
the policy that defines the cap (Y for the offloading / pre-wake comparisons; e-e-e awake for the rule) just enough to
meet it (q4_headroom mix_metrics on the frozen evaluate rates: items = mixed delivery rate x min(shift, battery / mixed
power)). Same weights and bootstrap as the Q1 main run (seed 20261225, B = 50,000; rule: evaluation half, seed 20261237,
B = 2,000), so the unmixed gains reproduce results/p9-part2/q1 exactly (checked). Drivers: weighted per-item share
abandoned by a loss at attempt 1 / 2 / 3 or by three failures, per arm, and the objects contributing most.
Modes: (default) models x targets -> results/p9-part2/q1_aband/<model>_<target>.json
       --loo  B(1), each target x object left out (theta re-solved), B = 2,000; rule best-fixed names read from the
              leave-one-out screen files -> results/p9-part2/q1_aband/loo/
       --recheck target:object,...  the same at --B (full) -> results/p9-part2/q1_aband/loo_recheck/
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import scripts.q10b_final_analysis as N
import scripts.q11b_model_B_full as Q
from scripts.p9_part1 import TARGETS, solve_theta
from scripts.p9_q1 import MODELS, load, p_obj, weighted

OUT = "results/p9-part2/q1_aband"
AV = ("0.5", "0.75", "0.95")
CONT = (1, 2, 4)


def ev(pol, P, c, tt, mt, A=N.A_MAIN, D=N.D_MAIN, spec=False):
    Q.SPEC["on"] = spec
    try:
        return N.evaluate(pol, P, c, tt, mt, A, D)
    finally:
        Q.SPEC["on"] = False


def rates(v):
    d, p, a = v["d_rate"], v["e_rate"], v["abandoned"]
    return d, p, d * a / (1 - a)


def mixed_items(vx, vref, cap, c):
    """vx mixed in time shares with vref just enough to bring abandonment to cap (no mixing if already within)."""
    dx, px, bx = rates(vx)
    dr, pr, br = rates(vref)
    gx = bx - cap * (bx + dx)
    gr = br - cap * (br + dr)
    s = np.where(gx > 0, np.clip(gx / np.maximum(gx - gr, 1e-300), 0, 1), 0.0)
    d = (1 - s) * dx + s * dr
    p = (1 - s) * px + s * pr
    return d * np.minimum(c["T"], c["E0"] / p), s


def pair_out(o, key, vx, vy, c, ref=None, capref=None):
    """X vs Y; cap = abandonment(capref, default Y) + 1 point; a side above it is mixed with ref (default Y)."""
    ref = vy if ref is None else ref
    capref = vy if capref is None else capref
    cap = capref["abandoned"] + N.GUARD
    ix, sx = mixed_items(vx, ref, cap, c)
    iy, sy = mixed_items(vy, ref, cap, c)
    o[f"{key}:gain"] = vx["items"] / vy["items"] - 1
    o[f"{key}:gain_equal_abandonment"] = ix / iy - 1
    o[f"{key}:aband_x"], o[f"{key}:aband_y"], o[f"{key}:cap"] = vx["abandoned"], vy["abandoned"], cap
    o[f"{key}:excess_x"], o[f"{key}:excess_y"] = vx["abandoned"] - cap, vy["abandoned"] - cap
    o[f"{key}:mix_share_x"], o[f"{key}:mix_share_y"] = sx, sy


def main_fn(costs, tt, mt):
    mp = N.main_policies()

    def fn(P):
        o = {}
        cl = costs["light"]
        v = {n: ev(mp[n], P, cl, tt, mt) for n in ("O", "eee", "LLL", "eee_prewake")}
        v["eee_prewake_spec"] = ev(mp["eee_prewake"], P, cl, tt, mt, spec=True)
        pair_out(o, "light:O_vs_e", v["O"], v["eee"], cl)
        pair_out(o, "light:O_vs_L", v["O"], v["LLL"], cl)
        pair_out(o, "light:O_vs_e_prewake_spec", v["O"], v["eee_prewake_spec"], cl)
        pair_out(o, "light:O_vs_e_prewake", v["O"], v["eee_prewake"], cl)
        pair_out(o, "light:e_prewake_spec_vs_e_awake", v["eee_prewake_spec"], v["eee"], cl)
        ci_ = costs["industrial"]
        vi = {n: ev(mp[n], P, ci_, tt, mt) for n in ("O", "eee")}
        pair_out(o, "industrial:O_vs_e", vi["O"], vi["eee"], ci_)
        return o
    return fn


def rule_fn(costs, tt, mt, rule_out):
    sp = N.seq_policy
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    TL, BL = sp(("O",) * 3, ("e",) * 3, "awake"), sp(("O",) * 3, ("L",) * 3, "asleep")
    plan = {}
    for rn, c in costs.items():
        cands = N.fixed_candidates(c["gating"])
        rows = rule_out[rn]["outage 5 s, 8 h"]
        for A in AV:
            tab = TL if rows[A]["rule_mode"] in ("time-limited", "battery-limited TL") else BL
            bn = rows[A]["best_fixed"]
            if bn:
                plan[(rn, A, "rule_vs_best_fixed")] = (tab, cands[bn], bn)
            be = rows[A].get("best_fixed_gr_convnet_only")
            if be:
                plan[(rn, A, "rule_vs_best_gr_convnet_only")] = (tab, cands[be], be)

    def fn(P):
        o = {}
        for (rn, A, lab), (tab, bf, _) in plan.items():
            c = costs[rn]
            vr = ev(tab, P, c, tt, mt, float(A), 5.0)
            vb = ev(bf, P, c, tt, mt, float(A), 5.0)
            ve = ev(eee, P, c, tt, mt, float(A), 5.0)
            pair_out(o, f"{rn}:{A}:{lab}", vr, vb, c, ref=ve, capref=ve)
        return o
    return fn, {f"{rn}:{A}:{lab}": v[2] for (rn, A, lab), v in plan.items()}


def select_rule(Cw, objs, scenes, costs, tt, mt):
    """The part of the frozen q10b rule_comparison that the intervals use, for 8 h and 5 s outages only: theta on the
    selection half (same 200-draw bootstrap, seed 20261235) and, at availability 0.5 / 0.75 / 0.95, the rule's mode and
    the best fixed candidate (cap e-e-e awake + 1 point, latency limit) on the selection half. Must equal the frozen
    function's output (checked against every Q1 file)."""
    ps = np.array([p for _, p in scenes])
    sel, evh = ps % 2 == 0, ps % 2 == 1

    def pooled_P(mask):
        Nn = Cw[mask].sum(0)
        return {arm: (Nn[ai] / np.maximum(Nn[ai].sum(-1, keepdims=True), 1e-300))[None] for ai, arm in enumerate(N.ARMS)}
    Ps, Pe = pooled_P(sel), pooled_P(evh)
    sp = N.seq_policy
    eee = sp(("e",) * 3, ("e",) * 3, "awake")
    out = {}
    for rn, c in costs.items():
        cands = N.fixed_candidates(c["gating"])
        TL, BL = sp(("O",) * 3, ("e",) * 3, "awake"), sp(("O",) * 3, ("L",) * 3, "asleep")
        ref = {A: N.evaluate(eee, Ps, c, tt, mt, A, 5.0) for A in N.AVAILS}
        rng = np.random.default_rng(N.BOOT_SEED + 11)
        idx = np.where(sel)[0]
        Wb = np.zeros((200, len(objs)))
        for b in range(200):
            np.add.at(Wb[b], idx[rng.integers(len(idx), size=len(idx))], 1.0)
        Nb = np.einsum("bs,sakt->bakt", Wb, Cw)
        fb = Cw[sel].sum(0)
        fb = fb / np.maximum(fb.sum(-1, keepdims=True), 1e-300)
        Pb = {arm: N.probs(Nb[:, ai], fb[ai]) for ai, arm in enumerate(N.ARMS)}
        ok_at = {}
        for A in N.AVAILS:
            br = N.evaluate(BL, Ps, c, tt, mt, A, 5.0)["abandoned"][0]
            se = float(np.std(N.evaluate(BL, Pb, c, tt, mt, A, 5.0)["abandoned"] - N.evaluate(eee, Pb, c, tt, mt, A, 5.0)["abandoned"]))
            ok_at[A] = br <= ref[A]["abandoned"][0] + N.GUARD - max(0.01, 2 * se)
        theta = next((A for A in N.AVAILS if all(ok_at[x] for x in N.AVAILS if x >= A)), None)
        rows = {}
        for A in (0.5, 0.75, 0.95):
            tl = N.evaluate(TL, Pe, c, tt, mt, A, 5.0, 8 * 3600.0)
            if bool(np.all(tl["ends_by_time"])):
                mode = "time-limited"
            else:
                mode = "battery-limited " + ("BL_L" if (theta is not None and A >= theta) else "TL")
            cap = N.evaluate(eee, Ps, c, tt, mt, A, 5.0, 8 * 3600.0)["abandoned"][0] + N.GUARD
            best, best_n = None, None
            for n, p_ in cands.items():
                v = N.evaluate(p_, Ps, c, tt, mt, A, 5.0, 8 * 3600.0)
                if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (best is None or v["items"][0] > best):
                    best, best_n = float(v["items"][0]), n
            best_e, best_en = None, None
            for n, p_ in eonly(cands).items():
                v = N.evaluate(p_, Ps, c, tt, mt, A, 5.0, 8 * 3600.0)
                if v["abandoned"][0] <= cap + 1e-12 and v["over_1s_share"][0] <= 0.05 and (best_e is None or v["items"][0] > best_e):
                    best_e, best_en = float(v["items"][0]), n
            rows[str(A)] = {"rule_mode": mode, "best_fixed": best_n, "best_fixed_gr_convnet_only": best_en}
        out[rn] = {"theta": theta, "outage 5 s, 8 h": rows}
    return out


def eonly(cands):
    """Frozen candidates that never use GG-CNN2 (L): GR-ConvNet on the robot (e) or on the edge (O) only."""
    return {n: p for n, p in cands.items() if "L" not in [v for v in p["act"].values() if v is not None]}


def same_selection(a, b):
    return all(a[rn]["theta"] == b[rn]["theta"] and all(a[rn]["outage 5 s, 8 h"][A][k] == b[rn]["outage 5 s, 8 h"][A][k]
                                                        for A in AV for k in ("rule_mode", "best_fixed")) for rn in ("light", "industrial"))


def drivers(Cw, objs):
    """Weighted per-item abandonment decomposition by arm (3 attempts on the arm's own rows) and top contributors."""
    uo = sorted(set(objs.tolist()))
    out = {}
    pooled = Cw.sum(0)
    for ai, arm in enumerate(N.ARMS):
        n_items = pooled[ai, 0].sum()
        out[arm] = {"lost_attempt1": float(pooled[ai, 0, 3] / n_items), "lost_attempt2": float(pooled[ai, 1, 3] / n_items),
                    "lost_attempt3": float(pooled[ai, 2, 3] / n_items),
                    "three_failures": float(pooled[ai, 2, list(CONT)].sum() / n_items)}
        out[arm]["total"] = float(sum(out[arm].values()))
    per = {}
    tot_items = pooled[0, 0].sum()
    for o in uo:
        m = objs == o
        X = Cw[m].sum(0)
        ab = {arm: X[ai, :, 3].sum() + X[ai, 2, list(CONT)].sum() for ai, arm in enumerate(N.ARMS)}
        per[o] = {f"{a}_minus_{b}": float((ab[a] - ab[b]) / tot_items) for a, b in (("O", "e"), ("L", "O"), ("O", "L"))}
    out["top_contributors_O_minus_e"] = sorted(((o, v["O_minus_e"]) for o, v in per.items()), key=lambda x: -x[1])[:3]
    out["top_contributors_O_minus_L"] = sorted(((o, v["O_minus_L"]) for o, v in per.items()), key=lambda x: -x[1])[:3]
    return out


def summarise(est, dr):
    return {k: {"estimate": float(v), "ci95_objects_resampled": N.ci(dr[k])} for k, v in est.items()}


def run(Cw, objs, scenes, costs, tt, mt, rule_out, B_main, B_rule):
    ps = np.array([p for _, p in scenes])
    evh = ps % 2 == 1
    est, dr = N.boot(Cw, objs, main_fn(costs, tt, mt), B_main, N.BOOT_SEED + 1, True)
    r = {"main": summarise(est, dr)}
    fn, names = rule_fn(costs, tt, mt, rule_out)
    est, dr = N.boot(Cw[evh], objs[evh], fn, B_rule, N.BOOT_SEED + 13, True)
    r["rule"] = summarise(est, dr)
    r["rule_best_fixed"] = names
    r["drivers"] = drivers(Cw, objs)
    return r


def check(r, q1):
    """Unmixed gains must equal the Q1 main-run values."""
    worst = 0.0
    pairs = [("light:O_vs_e:gain", q1["main"]["light:O_vs_e:gain"]), ("light:O_vs_L:gain", q1["main"]["light:O_vs_L:gain"]),
             ("light:O_vs_e_prewake:gain", q1["main"]["light:O_vs_e_prewake:gain"]),
             ("industrial:O_vs_e:gain", q1["main"]["industrial:O_vs_e:gain"]),
             ("light:O_vs_e_prewake_spec:gain", q1["spec_prewake"]["O_vs_e_prewake_spec:gain"]),
             ("light:e_prewake_spec_vs_e_awake:gain", q1["spec_prewake"]["e_prewake_spec_vs_e_awake:gain"])]
    for k, ref in pairs:
        a = r["main"][k]
        worst = max(worst, abs(a["estimate"] - ref["estimate"]), *[abs(x - y) for x, y in zip(a["ci95_objects_resampled"], ref["ci95_objects_resampled"])])
    for rn in ("light", "industrial"):
        iv = q1["rule"][rn].get("intervals_8h_5s", {})
        for A in AV:
            k = f"{A}:rule_vs_best_fixed"
            if k in iv:
                a = r["rule"][f"{rn}:{A}:rule_vs_best_fixed:gain"]
                worst = max(worst, abs(a["estimate"] - iv[k]["estimate"]),
                            *[abs(x - y) for x, y in zip(a["ci95_objects_resampled"], iv[k]["ci95_objects_resampled"])])
    return worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loo", action="store_true")
    ap.add_argument("--recheck", default="")
    ap.add_argument("--models", default=",".join(MODELS))
    ap.add_argument("--B", type=int, default=N.B_MAIN)
    ap.add_argument("--check-selection", action="store_true", help="select_rule against every Q1 file (main and screen)")
    ap.add_argument("--add-eonly", action="store_true", help="add the rule vs best GR-ConvNet-only block to the full files")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    scenes, objs, C, costs, tv = load()
    _, p = p_obj(C, objs)
    if a.add_eonly:
        for m in MODELS:
            tt, mt = tv[m]
            for tg in TARGETS:
                f = os.path.join(OUT, f"{m}_{tg}.json")
                r = json.load(open(f))
                if "rule_gr_convnet_only" in r:
                    continue
                th, _ = solve_theta(p, tg)
                Cw, _, _ = weighted(C, objs, th)
                sel_ = select_rule(Cw, objs, scenes, costs, tt, mt)
                q1 = json.load(open(f"results/p9-part2/q1/{m}_{tg}.json"))
                assert same_selection(sel_, q1["rule"]), f"selection differs from the frozen function: {m} {tg}"
                ps = np.array([p_ for _, p_ in scenes])
                evh = ps % 2 == 1
                fn, names = rule_fn(costs, tt, mt, sel_)
                est, dr = N.boot(Cw[evh], objs[evh], fn, N.B_SEC, N.BOOT_SEED + 13, True)
                sm = summarise(est, dr)
                worst = max(abs(sm[k]["estimate"] - r["rule"][k]["estimate"]) for k in r["rule"])
                r["rule_gr_convnet_only"] = {k: v for k, v in sm.items() if "gr_convnet_only" in k}
                r["rule_best_fixed"] = names
                r["rule_gr_convnet_only_check_vs_previous_rule_block"] = worst
                json.dump(Q.jnorm(r), open(f, "w"), indent=1)
                print(f"{m} {tg}: GR-ConvNet-only rule block added; previous rule block reproduced to {worst:.1e}", flush=True)
        return
    if a.check_selection:
        res = {}
        for m in MODELS:
            for tg in TARGETS:
                th, _ = solve_theta(p, tg)
                Cw, _, _ = weighted(C, objs, th)
                res[f"{m}_{tg}"] = same_selection(select_rule(Cw, objs, scenes, costs, *tv[m], ), json.load(open(f"results/p9-part2/q1/{m}_{tg}.json"))["rule"])
        import glob
        for f in sorted(glob.glob("results/p9-part2/q1/loo/B1_*.json")):
            r = json.load(open(f))
            keep = objs != r["left_out"]
            sc = [s_ for s_, k in zip(scenes, keep) if k]
            _, pk = p_obj(C[keep], objs[keep])
            th, _ = solve_theta(pk, r["target"])
            Cw, _, _ = weighted(C[keep], objs[keep], th)
            res[os.path.basename(f)] = same_selection(select_rule(Cw, objs[keep], sc, costs, *tv["B1"]), r["rule"])
        json.dump(res, open(os.path.join(OUT, "selection_check.json"), "w"), indent=1)
        print(f"selection check: {sum(res.values())} of {len(res)} match", flush=True)
        return
    if not (a.loo or a.recheck):
        for m in a.models.split(","):
            tt, mt = tv[m]
            for tg in TARGETS:
                f = os.path.join(OUT, f"{m}_{tg}.json")
                if os.path.exists(f):
                    continue
                t0 = time.time()
                q1 = json.load(open(f"results/p9-part2/q1/{m}_{tg}.json"))
                th, _ = solve_theta(p, tg)
                Cw, pm, ne = weighted(C, objs, th)
                r = run(Cw, objs, scenes, costs, tt, mt, select_rule(Cw, objs, scenes, costs, tt, mt), a.B, N.B_SEC)
                r.update({"model": m, "target": tg, "theta": th, "n_eff": ne, "reproduces_q1_max_abs_diff": check(r, q1),
                          "seconds": time.time() - t0})
                json.dump(Q.jnorm(r), open(f, "w"), indent=1)
                print(f"{m} {tg}: max diff vs Q1 {r['reproduces_q1_max_abs_diff']:.1e}, {r['seconds']:.0f} s", flush=True)
        return
    d = os.path.join(OUT, "loo_recheck" if a.recheck else "loo")
    os.makedirs(d, exist_ok=True)
    tt, mt = tv["B1"]
    uo = sorted(set(objs.tolist()))
    jobs = ([(float(x.split(":")[0]), x.split(":")[1]) for x in a.recheck.split(",")] if a.recheck
            else [(tg, o) for tg in TARGETS for o in uo])
    for tg, o in jobs:
        f = os.path.join(d, f"B1_{tg}_{o}.json")
        if os.path.exists(f):
            continue
        t0 = time.time()
        keep = objs != o
        sc = [s for s, k in zip(scenes, keep) if k]
        _, pk = p_obj(C[keep], objs[keep])
        th, _ = solve_theta(pk, tg)
        Cw, pm, ne = weighted(C[keep], objs[keep], th)
        sel_ = select_rule(Cw, objs[keep], sc, costs, tt, mt)
        scr = f"results/p9-part2/q1/loo/B1_{tg}_{o}.json"
        r = run(Cw, objs[keep], sc, costs, tt, mt, sel_, a.B if a.recheck else 2_000, N.B_SEC)
        if os.path.exists(scr):
            r["selection_matches_frozen_function"] = same_selection(sel_, json.load(open(scr))["rule"])
        r.update({"model": "B1", "target": tg, "left_out": o, "theta": th, "n_eff": ne, "seconds": time.time() - t0})
        json.dump(Q.jnorm(r), open(f, "w"))
        print(f"aband loo {tg} {o}: {r['seconds']:.0f} s", flush=True)


if __name__ == "__main__":
    main()
