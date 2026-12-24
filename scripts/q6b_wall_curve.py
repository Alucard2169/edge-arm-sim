"""EXPLORATORY follow-up to scripts/q6_wall_effect.py (owner, 2026-12-24). Raw pilot rows only; no trial, no simulation.

1. Two separate quantities:
   (a) how much success drops when a failure leaves the object near a wall: post-failure success against the same
       scene's own first-attempt success (same method: k/(n-1), which conditions on the failing seed; other method:
       its first-attempt success on the scene; hand-placed: node 53), near (< 50 mm, centre) against away;
   (b) how often failures end near a wall (share of post-failure states), which depends on bin size relative to
       object size and on how far a failed grasp moves the object.
2. Items per shift for each post-failure option, as a curve against the share s of failures ending near a wall
   (0-60%), with the measured success rates (primary GR-ConvNet, up to 3 attempts, renewal-reward per item), light and
   industrial robots, 8 h shifts, with the abandonment limit (HHH + 1 point; HHH = option (a) at the same s).
   Options after a failure: (a) retry GR-ConvNet; (b) switch to GG-CNN2; (c) the hand-placed grasp (stand-in for a
   stronger model); (d) push the object towards the centre, then retry GR-ConvNet; (e) best case: relocation to the
   centre at no cost, then retry. Success and lost shares are measured per option and category (near / away) at attempt
   2 (state after the GR-ConvNet failure) and at attempt 3 (state after the attempt-2 failure, same option chain:
   H-H for retry and push, H-L for switch); the hand-placed grasp has no attempt-3 trials and keeps its attempt-2 rates
   [A]. Assumptions [A]: a push always
   leaves the object 'away' and takes 8 s of arm motion (sensitivity 4 and 16 s); near-wall states are detected
   without error; failure-type mix and durations are the pilot's pooled ones.
3. A simple geometric ESTIMATE of the near-wall share for a 60 x 40 cm bin: initial centre uniform in the spawn region
   (margin = half extent + 40 mm), a measured failure displacement magnitude with a uniform random direction, stopped
   at wall contact (centre at half the object's smallest-side... here: the measured minimum, 20 mm); calibrated by
   computing the same estimate for the 30 x 30 cm bin and comparing it with the measured share.
"""
import argparse
import glob
import json
import os
import random

import numpy as np

BIN_C = (1.5, 0.0)


def dmin(x, y, L=0.30, W=0.30):
    return min(x - (BIN_C[0] - L / 2), (BIN_C[0] + L / 2) - x, y - (BIN_C[1] - W / 2), (BIN_C[1] + W / 2) - y)


def extent(obj, root):
    v = np.array([list(map(float, ln.split()[1:4])) for ln in open(os.path.join(root, obj, "collision_vhacd.obj")) if ln.startswith("v ")])
    return float(np.ptp(v, 0).max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--objects-root", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = [json.loads(l) for fn in sorted(glob.glob(os.path.join(a.trials, "*.jsonl"))) if "clutter" not in fn for l in open(fn)]
    rows = [r for r in rows if "outcome" in r and r.get("kind") == "pilot"]
    S = lambda r: r["outcome"] == "success"         # noqa: E731
    first = {}
    for r in rows:
        if not r["history"] and r["option"] in ("H", "L", "oracle"):
            first.setdefault((r["object"], r["placement_seed"], r["option"]), []).append(S(r))
    states = {}
    for r in rows:
        if r.get("state_saved") and not r["history"] and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in states or r["rep"] < states[k]["rep"]:
                states[k] = r
    att2 = {}
    for r in rows:
        if len(r["history"]) == 1 and r["history"][0] in ("H", "L"):
            att2.setdefault((r["object"], r["placement_seed"], r["history"][0], r["option"]), []).append(S(r))
    base = {"H": "H", "Hm20": "H", "L": "L", "Lm20": "L", "oracle": "oracle"}
    out = {"note": "EXPLORATORY; raw pilot rows; no trial", "decomposition": {}, "share": {}, "rates": {}, "curves": {}, "geometry": {}}

    # ---- 1a. drop near a wall, against the same scene's own first attempt
    recs = []
    for (o, s, m), st in states.items():
        near = dmin(*st["final_pose"][:2]) < 0.05
        for opt in ("H", "L", "Hm20", "Lm20", "oracle"):
            v = att2.get((o, s, m, opt))
            if not v:
                continue
            f = first.get((o, s, base[opt]), [])
            if not f:
                continue
            k, n = sum(f), len(f)
            same_scene = k / (n - 1) if base[opt] == m and n > 1 else k / n
            recs.append({"object": o, "near": near, "first": m, "option": opt, "succ": float(np.mean(v)), "scene_first": same_scene})
    objs = sorted({r["object"] for r in recs})
    rng = np.random.default_rng(5)

    def bstat(sub, fn, B=4000):
        by = {o: [r for r in sub if r["object"] == o] for o in objs}
        by = {o: v for o, v in by.items() if v}
        ks = sorted(by)
        vals = []
        for _ in range(B):
            pick = rng.integers(len(ks), size=len(ks))
            smp = [x for i in pick for x in (lambda L: [L[j] for j in rng.integers(len(L), size=len(L))])(by[ks[i]])]
            vals.append(fn(smp))
        return float(fn(sub)), [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]
    eff = lambda sub: float(np.mean([r["succ"] - r["scene_first"] for r in sub]))    # noqa: E731
    for lab, flt in (("all options", lambda r: True), ("same network", lambda r: base[r["option"]] == r["first"]),
                     ("other network", lambda r: base[r["option"]] not in (r["first"], "oracle")), ("hand-placed", lambda r: r["option"] == "oracle")):
        near = [r for r in recs if r["near"] and flt(r)]
        away = [r for r in recs if not r["near"] and flt(r)]
        en, cin = bstat(near, eff)
        ea, cia = bstat(away, eff)
        both = near + away
        diff = lambda sub: eff([r for r in sub if r["near"]]) - eff([r for r in sub if not r["near"]])   # noqa: E731
        dd, cid = bstat(both, diff)
        out["decomposition"][lab] = {"near_minus_own_scene": en, "near_ci95": cin, "away_minus_own_scene": ea, "away_ci95": cia,
                                     "wall_effect_near_minus_away": dd, "wall_ci95": cid,
                                     "near_scene_first": float(np.mean([r["scene_first"] for r in near])),
                                     "away_scene_first": float(np.mean([r["scene_first"] for r in away])),
                                     "near_post": float(np.mean([r["succ"] for r in near])), "away_post": float(np.mean([r["succ"] for r in away]))}
    # ---- 1a'. same-network scene-difficulty prediction (pilot plan sec. 6, k/(n-1)) inside near / away, with intervals
    canc_recs = []
    for (o, s, m), st in states.items():
        f = first.get((o, s, m), [])
        v = att2.get((o, s, m, m))
        k, n = sum(f), len(f)
        if not v or n < 2 or k == n:
            continue
        canc_recs.append({"object": o, "m": m, "near": dmin(*st["final_pose"][:2]) < 0.05, "w": 1 - k / n,
                          "meas": float(np.mean(v)), "pred": k / (n - 1)})
    out["cancellation"] = {}
    wavg = lambda z, key: float(np.sum([r["w"] * r[key] for r in z]) / np.sum([r["w"] for r in z]))   # noqa: E731
    for m in ("H", "L"):
        for lab, flt in (("all", lambda r: True), ("near", lambda r: r["near"]), ("away", lambda r: not r["near"])):
            sub = [r for r in canc_recs if r["m"] == m and flt(r)]
            d, ci = bstat(sub, lambda z: wavg(z, "meas") - wavg(z, "pred"))
            out["cancellation"][f"{m} after {m}, {lab}"] = {"measured": wavg(sub, "meas"), "predicted": wavg(sub, "pred"),
                                                           "difference": d, "ci95": ci, "states": len(sub)}
    # share near a wall after the SECOND failure (state saved by the first failing seed of attempt 2, chain H-H / L-L)
    st2all = {}
    for r in rows:
        if r.get("state_saved") and len(r["history"]) == 1 and r["option"] == r["history"][0] and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in st2all or r["rep"] < st2all[k]["rep"]:
                st2all[k] = r
    nn = [dmin(*v["final_pose"][:2]) < 0.05 for v in st2all.values()]
    first_near = {k: dmin(*v["final_pose"][:2]) < 0.05 for k, v in states.items()}
    stay = [dmin(*v["final_pose"][:2]) < 0.05 for k, v in st2all.items() if first_near.get(k)]
    move_in = [dmin(*v["final_pose"][:2]) < 0.05 for k, v in st2all.items() if first_near.get(k) is False]
    out["share_after_second_failure"] = {"near_share": float(np.mean(nn)), "states": len(nn),
                                         "near_after_near": float(np.mean(stay)) if stay else None, "n_near_before": len(stay),
                                         "near_after_away": float(np.mean(move_in)) if move_in else None, "n_away_before": len(move_in)}

    # ---- 1b. how often failures end near a wall
    st_list = [{"object": o, "near": dmin(*st["final_pose"][:2]) < 0.05, "first": m} for (o, s, m), st in states.items()]
    for lab, flt in (("all", lambda r: True), ("after GR-ConvNet", lambda r: r["first"] == "H"), ("after GG-CNN2", lambda r: r["first"] == "L")):
        sub = [r for r in st_list if flt(r)]
        share, ci = bstat(sub, lambda z: float(np.mean([r["near"] for r in z])))
        out["share"][lab] = {"near_share": share, "ci95": ci, "states": len(sub), "near_states": int(sum(r["near"] for r in sub))}

    # ---- 2. items per shift against the near-wall share s
    fz = json.load(open(os.path.join(a.frozen, "report.json")))
    ft = fz["failure_types"]
    tc, mc = fz["attempt_costs"]["t_type"], fz["attempt_costs"]["mv_type"]
    n_f = sum(ft.values())
    q_lost = (ft.get("lost", 0) + ft.get("error", 0)) / n_f
    t_fail = sum(ft.get(k, 0) * tc[k if k != "error" else "lost"] for k in ft) / n_f
    mv_fail = sum(ft.get(k, 0) * mc[k if k != "error" else "lost"] for k in ft) / n_f
    p1 = float(np.mean([x for (o, s, m), v in first.items() if m == "H" for x in v]))
    # attempt 2: success and lost share per option and category, after a GR-ConvNet failure (per trial)
    def tally(rws):
        n = len(rws)
        return (sum(r["outcome"] == "success" for r in rws) / n, sum(r["outcome"] in ("lost", "error") for r in rws) / max(1, sum(r["outcome"] != "success" for r in rws))) if n else (np.nan, np.nan)
    st_near = {k: dmin(*v["final_pose"][:2]) < 0.05 for k, v in states.items()}
    rates, lost = {}, {}
    for opt in ("H", "L", "oracle"):
        for near in (True, False):
            rw = [r for r in rows if r["history"] == ["H"] and r["option"] == opt and st_near.get((r["object"], r["placement_seed"], "H")) == near]
            rates[(opt, near)], lost[(opt, near)] = tally(rw)
    # attempt 3: states after the attempt-2 failure (first failing seed of that attempt-2 option), chain H-opt-opt
    st2 = {}
    for r in rows:
        if r.get("state_saved") and r["history"] == ["H"] and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in st2 or r["rep"] < st2[k]["rep"]:
                st2[k] = r
    rates3, lost3 = {}, {}
    for opt in ("H", "L"):
        for near in (True, False):
            rw = [r for r in rows if r["history"] == ["H", opt] and r["option"] == opt and (r["object"], r["placement_seed"], opt) in st2
                  and (dmin(*st2[(r["object"], r["placement_seed"], opt)]["final_pose"][:2]) < 0.05) == near]
            rates3[(opt, near)], lost3[(opt, near)] = tally(rw)
            rates3[(opt, near, "n")] = len(rw)
    for near in (True, False):
        rates3[("oracle", near)], lost3[("oracle", near)] = rates[("oracle", near)], lost[("oracle", near)]
    p1_lost = sum(1 for r in rows if not r["history"] and r["option"] == "H" and r["outcome"] in ("lost", "error")) / max(1, sum(1 for r in rows if not r["history"] and r["option"] == "H" and r["outcome"] != "success"))
    out["rates"] = {"p1_GR-ConvNet": p1, "p1_lost_share_of_failures": p1_lost, "failure_time_s": t_fail, "failure_moving_s": mv_fail,
                    "attempt2_after_GR-ConvNet": {f"{o} {'near' if n else 'away'}": [rates[(o, n)], lost[(o, n)]] for (o, n) in rates},
                    "attempt3_chain": {f"{k[0]} {'near' if k[1] else 'away'}": ([rates3[k], lost3[k], rates3.get((k[0], k[1], 'n'))]) for k in rates3 if len(k) == 2}}
    robots = {"light": dict(P_bg=43.2, P_mv=0.0, P_gpu=7.0, E0=216 * 3600.0), "industrial": dict(P_bg=125.38 + 8.4 + 4.04, P_mv=191.6, P_gpu=0.0, E0=0.9 * 1.63e3 * 3600),
              # light robot while offloading with the GPU asleep (upload energy not charged [A]); for the rule in sec. 5
              "light, GPU asleep": dict(P_bg=43.2, P_mv=0.0, P_gpu=0.0, E0=216 * 3600.0)}
    T, travel, t_s, mv_s = 8 * 3600.0, 8.0, tc["success"], mc["success"]    # travel_s = 8 s: sim/params.py

    def per_item(s, option, R, t_push=8.0, free=False):
        """Expected delivered, time, energy per item; primary GR-ConvNet; option applied at attempts 2 and 3."""
        e_att = lambda t, mv: (R["P_bg"] + R["P_gpu"]) * t + R["P_mv"] * mv          # noqa: E731
        D = 0.0
        tm = travel
        en = (R["P_bg"] + R["P_gpu"]) * travel
        tm += t_s * p1 + t_fail * (1 - p1)
        en += p1 * e_att(t_s, mv_s) + (1 - p1) * e_att(t_fail, mv_fail)
        D += p1
        alive = (1 - p1) * (1 - p1_lost)
        for at, (RT, LT) in enumerate(((rates, lost), (rates3, lost3))):      # attempts 2 and 3
            ps = pl = 0.0
            for near, w in ((True, s), (False, 1 - s)):
                if option == "giveup" and near:          # abandon a near-wall item at once: no attempt, no time
                    pl += w
                    continue
                if option == "push" and near:
                    if not free:
                        tm += alive * w * t_push
                        en += alive * w * e_att(t_push, t_push)
                    p, l = RT[("H", False)], LT[("H", False)]
                else:
                    opt = {"retry": "H", "switch": "L", "hand": "oracle", "push": "H", "giveup": "H"}[option]
                    p, l = RT[(opt, near)], LT[(opt, near)]
                ps += w * p
                pl += w * (1 - p) * l
                tm += alive * w * (p * t_s + (1 - p) * t_fail)
                en += alive * w * (p * e_att(t_s, mv_s) + (1 - p) * e_att(t_fail, mv_fail))
            D += alive * ps
            alive = alive * (1 - ps - pl)
        return D, tm, en

    def items(s, option, R, **kw):
        D, tm, en = per_item(s, option, R, **kw)
        return D * min(T / tm, R["E0"] / en), 1 - D, ("battery" if R["E0"] / en < T / tm else "time")
    grid = np.round(np.arange(0.0, 0.6001, 0.05), 2)
    fine = np.round(np.linspace(0.0, 1.0, 1001), 3)          # threshold search; the model is linear in s, so > 60% is the same model
    s_bin = out["share"]["all"]["near_share"]
    OPTS = {"retry": ("retry", {}), "switch": ("switch", {}), "hand-placed": ("hand", {}), "push 4 s": ("push", {"t_push": 4.0}),
            "push 8 s": ("push", {"t_push": 8.0}), "push 16 s": ("push", {"t_push": 16.0}), "best case (free relocation)": ("push", {"free": True}), "give up near a wall": ("giveup", {})}

    def row(s, opt, R, **extra):
        o, kw = OPTS[opt]
        return dict(zip(("items", "abandoned", "ends_by"), items(s, o, R, **{**kw, **extra})))

    def best_real(s, R):
        return max(row(s, "retry", R)["items"], row(s, "switch", R)["items"])
    for rn, R in robots.items():
        cur = {opt: [row(s, opt, R) for s in grid] for opt in OPTS}
        res = {"share_grid": grid.tolist(), "options": cur, "abandon_ok": {}, "gain_vs_best_real": {}, "share_for_3pct_gain": {}}
        for opt in OPTS:
            res["abandon_ok"][opt] = [bool(c["abandoned"] <= h["abandoned"] + 0.01 + 1e-12) for c, h in zip(cur[opt], cur["retry"])]
            res["gain_vs_best_real"][opt] = [c["items"] / max(r_["items"], w_["items"]) - 1 for c, r_, w_ in zip(cur[opt], cur["retry"], cur["switch"])]
            gf = np.array([row(s, opt, R)["items"] / best_real(s, R) - 1 for s in fine])
            hit = np.nonzero(gf >= 0.03)[0]
            res["share_for_3pct_gain"][opt] = float(fine[hit[0]]) if len(hit) else None
        # push time at which pushing breaks even (gain 0) and gains 3%, at the measured 30 x 30 share
        def t_for(gain):
            f = lambda tp: row(s_bin, "push 8 s", R, t_push=tp)["items"] / best_real(s_bin, R) - 1 - gain   # noqa: E731
            if f(0.0) < 0:
                return None
            lo, hi = 0.0, 60.0
            for _ in range(60):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if f(mid) >= 0 else (lo, mid)
            return lo
        res["push_time_break_even_s_at_30x30"] = t_for(0.0)
        res["push_time_for_3pct_at_30x30"] = t_for(0.03)
        res["at_30x30_bin"] = {"share": s_bin, **{opt: {**row(s_bin, opt, R), "gain_vs_best_real": row(s_bin, opt, R)["items"] / best_real(s_bin, R) - 1} for opt in OPTS}}
        out["curves"][rn] = res
    out["curve_assumptions"] = ["primary GR-ConvNet; post-failure option applied at attempts 2 and 3; up to 3 attempts; item abandoned on loss",
                                "attempt-2 and attempt-3 success and lost shares measured per option and near/away category (pilot)",
                                "hand-placed grasp: no attempt-3 trials, attempt-2 rates reused [A]",
                                "push: always leaves the object away from the walls; then the 'away' retry rates [A]; time 4/8/16 s of arm motion [A]",
                                "near-wall states detected without error [A]; 8 h shift, ends by battery or time; no recharging",
                                "cap: abandonment at most retry (HHH) + 1 point at the same share"]
    # ---- 3. geometric estimate of the near-wall share: calibrate on 30 x 30, apply to 60 x 40 (ESTIMATE)
    ext = {o: extent(o, a.objects_root) for o in objs}
    moves = np.array([st["move_mm"] / 1000 for st in states.values() if st.get("move_mm") is not None])
    exts = np.array([ext[o] for (o, s, m) in states])
    rr = np.random.default_rng(9)

    def est_share(L, W, n=200000, d_contact=0.020):
        idx = rr.integers(len(moves), size=n)
        e = exts[rr.integers(len(exts), size=n)]
        mg = np.minimum(e / 2 + 0.04, 0.13)
        x0 = rr.uniform(-L / 2 + mg, L / 2 - mg)
        y0 = rr.uniform(-W / 2 + mg, W / 2 - mg)
        ang = rr.uniform(0, 2 * np.pi, n)
        x = np.clip(x0 + moves[idx] * np.cos(ang), -L / 2 + d_contact, L / 2 - d_contact)
        y = np.clip(y0 + moves[idx] * np.sin(ang), -W / 2 + d_contact, W / 2 - d_contact)
        d = np.minimum.reduce([x + L / 2, L / 2 - x, y + W / 2, W / 2 - y])
        return float(np.mean(d < 0.05))
    e30 = est_share(0.30, 0.30)
    e6040 = est_share(0.60, 0.40)
    out["geometry"] = {"LABEL": "ESTIMATE, not a result", "measured_share_30x30": s_bin, "estimate_30x30": e30,
                       "estimate_60x40": e6040, "calibrated_60x40": e6040 * s_bin / e30 if e30 > 0 else None,
                       "method": "initial centre uniform in the spawn region; measured failure displacement magnitude "
                                 "(post-failure states; median %.0f mm) in a uniform random direction; stopped at 20 mm "
                                 "from a wall; 'near' = centre within 50 mm. Calibrated = estimate_60x40 x measured / estimate_30x30."
                                 % (1000 * np.median(moves)),
                       "assumptions": ["displacement magnitudes measured in the 30 x 30 bin, where walls cut long moves short",
                                       "direction uniform; no dependence on the grasp or the object",
                                       "same objects and spawn margin; one object per bin"]}
    json.dump(out, open(os.path.join(a.out, "wall_curve.json"), "w"), indent=1, default=float)
    print(json.dumps({"share": out["share"], "second": out["share_after_second_failure"], "geometry": out["geometry"],
                      "3pct": {k: v["share_for_3pct_gain"] for k, v in out["curves"].items()},
                      "t_push": {k: [v["push_time_break_even_s_at_30x30"], v["push_time_for_3pct_at_30x30"]] for k, v in out["curves"].items()}},
                     indent=1, default=float))


if __name__ == "__main__":
    main()
