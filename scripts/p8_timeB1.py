"""Phase 8 under the corrected time model B(1) (POST HOC; owner request 2026-12-26, after phase 8 was closed).

Phase 8 was computed under the frozen time model A (q10b durations, x2.571 stretch). The final corrected model is that of
branch phase2-time-check (ff6c20e): B(k) at k = 1 with the sleep-only-if-worthwhile pre-wake controller. p8_engine
selects it with P8_TIME_MODEL=B1 (see p8_engine.TIME_MODEL, durations_k, arm_time, GAP_CHARGE). The Part 2, D7,
corrected-cap and robustness runners are rerun unchanged with P8_OUT=results/phase8/time_B1; the model A record in
results/phase8/ is untouched.

Subcommands:
  thesis    offloading vs on-robot at the thesis workload (GR-ConvNet [A], 19.2 kbit [M], 10 Mbps [A], once per
            attempt): best offload vs best on-robot fixed policy, 1 s cap, objects resampled (seed 20261226, B = 1,000),
            as computed for model A (results/phase8/offload_value_thesis_workload.json). Writes
            <P8_OUT>/offload_value_thesis_workload.json.
  planners  the 3D planners at constant rate, once per attempt (energy 10-100% of the Xavier NX bound x payload grid x
            8.45 / 10 / 42.25 Mbps). Writes <P8_OUT>/planners_constant_once<_A>.csv.gz.
  fallback  outage fallback like for like (same offload sequence, fallback vs waiting for the link), D7 test chain.
            Writes <P8_OUT>/d7_outage_fallback.json.
  compare   model A (results/phase8) against B1 (results/phase8/time_B1), every figure the headline table and the
            thesis paragraph quote. Writes results/phase8/time_B1/comparison_A_vs_B1.json.
Usage: P8_TIME_MODEL=B1 P8_OUT=results/phase8/time_B1 python -m scripts.p8_timeB1 thesis|planners
       python -m scripts.p8_timeB1 compare
"""
from __future__ import annotations

import csv
import gzip
import json
import os
import sys

import numpy as np
import pandas as pd

import scripts.p8_engine as G

DIR_A, DIR_B = "results/phase8", "results/phase8/time_B1"
OUT = os.environ.get("P8_OUT", DIR_A)
PLANNERS = ("E3GNet (Xavier NX)", "GraspNet-baseline (Xavier NX)", "HGGD (Xavier NX)")


def thesis():
    import scripts.q10b_final_analysis as N
    from scripts.q8_crop_wall_trials import pace
    out = {"time_model": G.TIME_MODEL, "gap_charge": G.GAP_CHARGE}
    fi = G.frozen_inputs()
    C, objs = fi["C"], fi["objs"]
    pooled = C.sum(0)
    fb = pooled / np.maximum(pooled.sum(-1, keepdims=True), 1e-300)
    for robot in ("light", "industrial"):
        c = G.costs(robot)
        fam = G.fixed_family(c["gating"])
        names = list(fam)
        mode = np.array([n.rsplit("[", 1)[1][:-1] for n in names])
        allowed = ~np.isin(mode, G.FIXED_EXCLUDED)
        has_o = np.array(["O" in n.split("|")[0] for n in names])

        def val(tb):
            ev = tb.evaluate([fam[n] for n in names])
            feas = allowed & (ev["no_keep"] == 0) & (ev["over_1s"] <= 0.05 + 1e-12)
            io = np.where(feas & has_o, ev["items"], -np.inf)
            il = np.where(feas & ~has_o, ev["items"], -np.inf)
            return float(io.max()), float(il.max()), names[int(io.argmax())], names[int(il.argmax())]

        bo, bl, no, nl = val(G.Tables(c))
        rng = np.random.default_rng(20261226)
        g = []
        for _ in range(0, 1000, 100):
            pace()
            W = N.weights(objs, rng, 100, True)
            Nb = np.einsum("bs,sakt->bakt", W, C)
            for b in range(100):
                P = {arm: N.probs(Nb[b:b + 1, ai], fb[ai])[0] for ai, arm in enumerate(N.ARMS)}
                o, l, _, _ = val(G.Tables(c, P=P))
                g.append(o / l - 1)
        g = np.array(g)
        out[robot] = {"best_offload": bo, "best_offload_name": no, "best_local": bl, "best_local_name": nl,
                      "value_pct": 100 * (bo / bl - 1),
                      "ci95_pct": [float(100 * np.percentile(g, 2.5)), float(100 * np.percentile(g, 97.5))],
                      "B": len(g)}
        print(robot, json.dumps(out[robot]), flush=True)
    json.dump(out, open(os.path.join(OUT, "offload_value_thesis_workload.json"), "w"), indent=1)


def planners():
    import scripts.p8_d7 as D
    import scripts.p8_part2 as Q
    from scripts.q8_crop_wall_trials import pace
    rows = []
    for name in PLANNERS:
        robot, t, pmax, src = D.WORKLOADS[name]
        for R in (8.45, 10.0, 42.25):
            pace()
            for f in (0.1, 0.25, 0.5, 1.0):
                for S in Q.S_GRID:
                    rows.append(Q.point(robot, f * pmax * t, t, S, R, None) | {"workload": name, "E_frac_of_bound": f})
    sfx = "" if G.TIME_MODEL == "B1" else "_A"
    keys = sorted({k for r in rows for k in r})
    with gzip.open(os.path.join(DIR_B, f"planners_constant_once{sfx}.csv.gz"), "wt", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keys, restval="")
        w.writeheader()
        w.writerows(rows)
    print(f"planners ({G.TIME_MODEL}): {len(rows)} points, max gain_1s {max(r['gain_1s'] for r in rows):.4%}")


def fallback():
    """Outage fallback like for like (as results/phase8/d7_outage_fallback.json under model A): the same offload sequence
    with its on-robot fallback vs always offloading, waiting at the station for the link (no cap), D7 test chain."""
    import scripts.p8_d7 as D
    out = []
    for robot, seq, fb, mode in (("light", "O-O", "L", "asleep"), ("industrial", "O", "e", "awake")):
        inc = G.costs(robot)["inc_h"]
        for env in D.ENVS:
            for E, S in (({"light": 1.15, "industrial": 0.931}[robot], 19152.0), (20.8733, 20e6)):
                tb = D.VTables(robot, D.chain(env, "test"), E=E, t=E / inc, S_bits=S, tau=None)
                fam, wf = G.fixed_family(tb.c["gating"]), D.wait_family(tb.c["gating"])
                fname = f"{seq}|down {fb} [{mode}]"
                wname = [k for k in wf if k.startswith(seq + ",")][0]
                ev = tb.evaluate([D.to30(fam[fname]), wf[wname]])
                r = {"robot": robot, "env": env, "E": E, "S": S, "fallback": fname,
                     "fallback_items": round(float(ev["items"][0]), 1), "fallback_over": round(float(ev["over_1s"][0]), 4),
                     "wait": wname, "wait_items": round(float(ev["items"][1]), 1),
                     "wait_over": round(float(ev["over_1s"][1]), 4),
                     "fallback_worth_pct": round(100 * (ev["items"][0] / ev["items"][1] - 1), 1)}
                out.append(r)
                print(json.dumps(r), flush=True)
    json.dump(out, open(os.path.join(OUT, "d7_outage_fallback.json"), "w"), indent=1)


# ------------------------------------------------------------------ comparison

def _rd(d, name):
    p = os.path.join(d, name)
    if not os.path.exists(p):
        return None
    x = pd.read_csv(p)
    if "duty" in x:
        x["duty"] = x["duty"].astype(str)
    return x


def _mx(s):
    s = pd.Series(s).dropna()
    return float(s.max()) if len(s) else None


def figures(d):
    """Every number the headline table and the thesis paragraph quote, from one result folder."""
    os.environ["P8_OUT"] = d
    import scripts.p8_part2_analysis as A
    A.OUT = d                      # the loader reads A.OUT at call time
    f = {}
    main = A.load("main")
    once = main[main.duty == "once"]
    f["constant_once_max_gain"] = {r: _mx(once[once.robot == r].gain_1s) for r in ("light", "industrial")}
    f["constant_all_duties_max_gain"] = {r: _mx(main[main.robot == r].gain_1s) for r in ("light", "industrial")}
    th = A.thresholds(main, ["robot", "S", "R", "duty"])
    f["constant_slices_with_5pct_threshold"] = int(th.E_star_5pct.notna().sum())
    f["constant_slices_with_2pct_threshold"] = int(th.E_star_2pct.notna().sum())
    f["constant_fixed_within_1pct_everywhere"] = bool((main.gain_1s.dropna() <= 0.01).all())
    for sec in ("tmax", "edge", "avail", "gpu", "robot", "noL"):
        x = A.load(sec)
        if x is None:
            continue
        f[f"sens_{sec}_max_gain"] = {r: _mx(x[x.robot == r].gain_1s) for r in x.robot.unique()}
        if sec == "avail":
            f["sens_avail_by_A"] = {f"{r}|{a}": _mx(x[(x.robot == r) & (x.A == a)].gain_1s)
                                    for r in x.robot.unique() for a in sorted(x.A.unique())}
        if sec == "robot":
            reg = x[x.gain_1s >= 0.05]
            f["sens_robot_P_bg_with_ge_5pct"] = {r: sorted(reg[reg.robot == r].P_bg.round(2).unique().tolist())
                                                 for r in x.robot.unique()}
    oncem = once[np.isclose(once.S, 19152.0)].copy()
    oncem["offload_value"] = oncem.best_offload_1s_items / oncem.best_local_1s_items - 1
    f["first_E_offload_value_ge_5pct"] = {}
    for r in ("light", "industrial"):
        for R in (8.45, 10.0, 42.25):
            s = oncem[(oncem.robot == r) & np.isclose(oncem.R, R)].sort_values("E")
            hit = s[s.offload_value >= 0.05]
            f["first_E_offload_value_ge_5pct"][f"{r}|{R}"] = (
                {"E": float(hit.E.iloc[0]), "t": float(hit.t.iloc[0]), "value": float(hit.offload_value.iloc[0])}
                if len(hit) else None)
        s = oncem[(oncem.robot == r) & np.isclose(oncem.R, 10.0)].sort_values("E")
        f[f"offload_value_curve_{r}_10Mbps"] = s[["E", "t", "offload_value", "best_local_1s_name",
                                                  "best_offload_1s_name"]].round(5).to_dict("records")
    today = once[np.isclose(once.S, 19152.0) & np.isclose(once.R, 10.0)
                 & (np.isclose(once.E, 1.15) | np.isclose(once.E, 0.931))]
    f["today_constant"] = today[["robot", "E", "best_fixed_1s_name", "best_fixed_1s_items", "ideal_1s_items",
                                 "gain_1s", "best_local_1s_items", "best_offload_1s_items"]].to_dict("records")
    tv = os.path.join(d, "offload_value_thesis_workload.json")
    if os.path.exists(tv):
        f["thesis_workload"] = json.load(open(tv))
    pc = _rd(DIR_B, "planners_constant_once.csv.gz" if d == DIR_B else "planners_constant_once_A.csv.gz")
    if pc is not None:
        f["constant_once_planners_max_gain"] = {w: _mx(pc[pc.workload == w].gain_1s) for w in PLANNERS}
    # D7, once per attempt
    g7 = _rd(d, "d7_grid.csv.gz")
    if g7 is not None:
        o7 = g7[g7.duty == "once"]
        f["d7_once_max_gain_ideal"] = {f"{r}|{e}": _mx(o7[(o7.robot == r) & (o7.env == e)].gain_ideal)
                                       for r in ("light", "industrial") for e in ("mid-ap", "end-ap")}
        f["d7_once_max_gain_rule"] = {f"{r}|{e}": _mx(o7[(o7.robot == r) & (o7.env == e)].gain_rule)
                                      for r in ("light", "industrial") for e in ("mid-ap", "end-ap")}
        hit = o7[o7.gain_ideal >= 0.05]
        f["d7_once_smallest_S_ideal_ge_5pct"] = float(hit.S.min()) if len(hit) else None
        f["d7_once_E_range_ideal_ge_5pct"] = [float(hit.E.min()), float(hit.E.max())] if len(hit) else None
        hit_all = g7[g7.gain_ideal >= 0.05]
        f["d7_all_duties_rule_max_shortfall_pts_where_ideal_ge_5pct"] = {
            f"{r}|{e}": _mx(100 * hit_all[(hit_all.robot == r) & (hit_all.env == e)].rule_gap_to_ideal_pts)
            for r in ("light", "industrial") for e in ("mid-ap", "end-ap")}
        f["d7_once_2d_19k_max_gain_ideal"] = _mx(o7[np.isclose(o7.S, 19152.0)].gain_ideal)
        t7 = o7[np.isclose(o7.S, 19152.0) & (np.isclose(o7.E, 1.15) | np.isclose(o7.E, 0.931))]
        f["d7_today"] = t7[["robot", "env", "E", "fixed_name", "fixed_items", "ideal_items", "gain_ideal", "rule_items",
                            "wait_items_nocap"]].to_dict("records")
        f["d7_today_outage_fallback_worth"] = {f"{r.robot}|{r.env}": float(r.fixed_items / r.wait_items_nocap - 1)
                                               for r in t7.itertuples()}
    rb = _rd(d, "d7_deciding_robustness.csv.gz")
    if rb is not None:
        pr = rb[rb.part == "planner_room"]
        f["d7_planner_room_bound"] = {f"{r.workload}|{r.env}": float(r.room_bound) for r in pr.itertuples()}
        f["d7_2d_tmax_max_gain_ideal"] = _mx(rb[rb.part == "2d_tmax"].gain_ideal)
        f["d7_2d_gpu_max_gain_ideal"] = _mx(rb[rb.part == "2d_gpu"].gain_ideal)
    wb = _rd(d, "d7_workload_bounds.csv.gz")
    if wb is not None:
        wo = wb[wb.workload.isin(PLANNERS) & (wb.duty == "once")]
        f["d7_once_planners_grid_max_gain_ideal"] = {w: _mx(wo[wo.workload == w].gain_ideal) for w in PLANNERS}
    cc = _rd(d, "d7_corrected_constant.csv.gz")
    if cc is not None:
        f["cont_constant_2d_19k_max_gain"] = _mx(cc[(cc.workload == "grid") & np.isclose(cc.S, 19152.0)].gain_1s)
        f["cont_constant_planners_max_gain"] = {w: _mx(cc[cc.workload == w].gain_1s) for w in PLANNERS}
        f["cont_constant_grid_max_gain"] = _mx(cc[cc.workload == "grid"].gain_1s)
    cg = _rd(d, "d7_corrected_grid.csv.gz")
    if cg is not None:
        f["cont_d7_2d_19k_max_gain_ideal"] = _mx(cg[np.isclose(cg.S, 19152.0)].gain_ideal)
        f["cont_d7_grid_max_gain_ideal"] = _mx(cg.gain_ideal)
    cw = _rd(d, "d7_corrected_workloads.csv.gz")
    if cw is not None:
        f["cont_d7_planners_max_gain_ideal"] = {w: _mx(cw[cw.workload == w].gain_ideal) for w in PLANNERS}
    return f


def compare():
    res = {"note": "POST HOC: model A = phase 8 record (frozen q10b durations); B1 = phase2-time-check ff6c20e B(k) "
                   "at k = 1 with the pre-wake controller", "A": figures(DIR_A), "B1": figures(DIR_B)}
    json.dump(res, open(os.path.join(DIR_B, "comparison_A_vs_B1.json"), "w"), indent=1, default=str)
    for k in res["A"]:
        if k.startswith("offload_value_curve"):
            continue
        print(k, "\n  A :", json.dumps(res["A"].get(k), default=str)[:400], "\n  B1:",
              json.dumps(res["B1"].get(k), default=str)[:400])


if __name__ == "__main__":
    os.makedirs(DIR_B, exist_ok=True)
    {"thesis": thesis, "planners": planners, "fallback": fallback, "compare": compare}[sys.argv[1]]()
