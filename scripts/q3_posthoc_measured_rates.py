"""POST HOC, descriptive checks, second set (owner, 2026-12-24, after the frozen analysis 9f8628b and the first
post hoc set had been seen). Not pre-registered; the frozen result stays the main one.

A. Gate with the edge model at the two measured hand-placed rates: first attempts at the initial-scene rate
   (404/480) and attempts 2-3 at the post-failure rate (232/379), for (a) and (b), both robots. Frozen
   functions and settings (B = 50,000 cond bootstrap, full bootstrap 2,000, closed-form check on 300 extra
   seeds); policies are re-selected at these rates, as in the frozen measured-rate version. The frozen
   61% version sets edge_e only, and sim/scene_tree.node_rows gives every edge attempt edge_e unless
   TreeData.edge_first is set, so that version also applies 0.612 to first attempts.
B. The hand-placed grasp against the networks from the same states: initial scenes (node 53 against the
   first attempts of H, L and O) and post-failure states (nodes 10/19 against the 8 network options of the
   same parent node). YCB and EGAD separately, and per object.
C. Retry decomposition with intervals for every term: first-attempt success, post-failure success and the
   rate predicted from scene difficulty alone, for the same network (frozen estimator), for switching
   (other network; prediction = the other network's first-attempt success on the same scenes, weighted by
   the failing network's estimated failure probability) and for masking (prediction = the base network's).
   Bootstrap: the frozen two-stage weights with the frozen retry seeds, B = 50,000, so the post-failure
   intervals equal the frozen per_option_ci95.

Imports scripts.q3_pilot_shift and sim.scene_tree unchanged. Usage:
  python -m scripts.q3_posthoc_measured_rates --trials results/q3-pilot/trials --frozen results/q3-analysis-9f8628b \
      --out results/q3-posthoc-measured-rates
"""
import argparse
import json
import os
from dataclasses import replace

import numpy as np

from scripts import q3_pilot_shift as F
from scripts.q3_posthoc_hand_placed import wilson, cluster_interval
from sim.scene_tree import ROBOT_OPTS

NET_OPTS = [o for o in ROBOT_OPTS if o != "oracle"]
q = lambda a: [float(x) for x in np.percentile(a, [2.5, 97.5])]   # noqa: E731


def group_of(o):
    return "YCB" if o.startswith("Ycb") else "EGAD"


def part_b(df):
    """Per state: hand-placed outcome and network outcomes from the same state."""
    states = []
    init = df[df.hist_len == 0]
    for (o, ps), g in init.groupby(["object", "placement_seed"]):
        hp = g[g.option == "oracle"]
        if len(hp) == 0:
            continue
        nets = g[g.option.isin(["H", "L", "O"])]
        states.append({"kind": "initial", "object": o, "placement_seed": int(ps), "node": 53,
                       "hp_success": bool((hp.otype == "success").all()), "hp_error": bool((hp.outcome == "error").any()),
                       "net_trials": int(len(nets)), "net_success": int((nets.otype == "success").sum()),
                       "H": [int((nets[nets.option == "H"].otype == "success").sum()), int((nets.option == "H").sum())],
                       "L": [int((nets[nets.option == "L"].otype == "success").sum()), int((nets.option == "L").sum())],
                       "O": [int((nets[nets.option == "O"].otype == "success").sum()), int((nets.option == "O").sum())]})
    hpf = df[(df.option == "oracle") & (df.hist_len >= 1)]
    for e in hpf.itertuples():
        base = int(e.node) - ROBOT_OPTS.index("oracle")
        same = df[(df.object == e.object) & (df.placement_seed == e.placement_seed)
                  & df.node.between(base, base + len(NET_OPTS) - 1)]
        assert set(same.option) <= set(NET_OPTS) and same.history.apply(lambda h: h == e.history).all()
        states.append({"kind": "post_failure", "object": e.object, "placement_seed": int(e.placement_seed),
                       "node": int(e.node), "hp_success": e.otype == "success", "hp_error": e.outcome == "error",
                       "net_trials": int(len(same)), "net_success": int((same.otype == "success").sum()),
                       "H": [int((same[same.option == "H"].otype == "success").sum()), int((same.option == "H").sum())],
                       "L": [int((same[same.option == "L"].otype == "success").sum()), int((same.option == "L").sum())]})
    return states


def summarise_b(states, kind, objects):
    sel = [s for s in states if s["kind"] == kind and s["object"] in objects]
    k = sum(s["hp_success"] for s in sel)
    n = len(sel)
    failed = [s for s in sel if not s["hp_success"]]
    rescued = [s for s in failed if s["net_success"] > 0]
    hk = sum(s["H"][0] for s in failed)
    hn = sum(s["H"][1] for s in failed)
    nk = sum(s["net_success"] for s in failed)
    nn = sum(s["net_trials"] for s in failed)
    return {"states": n, "hp_success": k, "hp_rate": k / n if n else None, "hp_wilson95": wilson(k, n),
            "hp_failed": len(failed), "hp_failed_errors": sum(s["hp_error"] for s in failed),
            "hp_failed_network_succeeded": len(rescued), "share_rescued": len(rescued) / len(failed) if failed else None,
            "share_rescued_wilson95": wilson(len(rescued), len(failed)),
            "network_success_at_hp_failed_states": [nk, nn], "H_success_at_hp_failed_states": [hk, hn]}


def part_c(df, frozen):
    out = {}
    for m in ("H", "L"):
        other = "L" if m == "H" else "H"
        scenes, sobj, k, n, r = F.scene_stats(df, m)
        sc2, _, ko, no, _ = F.scene_stats(df, other)
        assert sc2 == scenes
        kh, nh = _hp_initial(df, scenes)
        W = F.two_stage_weights(np.random.default_rng(F.BOOT_SEED + (m == "L")), sobj, F.BOOT_B)
        est = {key: float(v[0]) for key, v in F.retry_from_stats(k, n, r).items()}
        bt = F.retry_from_stats(k, n, r, W)
        fr = frozen[f"retry_{m}"]
        assert abs(est["r_pred"] - fr["estimates"]["r_pred"]) < 1e-12 and abs(est["p_first"] - fr["estimates"]["p_first"]) < 1e-12
        assert np.allclose(q(bt[f"r_{m}"]), fr["per_option_ci95"][m]), "bootstrap differs from the frozen run"
        have = n > 0
        w = np.where(have, 1 - k / np.maximum(n, 1), 0.0)

        def first_rate(kk, nn, Wm=None):
            hv = nn > 0
            pf = np.where(hv, kk / np.maximum(nn, 1), 0.0)
            Wm = np.full((1, len(kk)), 1.0 / len(kk)) if Wm is None else Wm
            return (Wm * hv * pf).sum(1) / np.maximum((Wm * hv).sum(1), 1e-300)

        def weighted_pred(kk, nn, ok, Wm=None):
            """Failure-weighted first-attempt success of another option's network on the same scenes."""
            pf = np.where(nn > 0, kk / np.maximum(nn, 1), 0.0)
            Wm = np.full((1, len(kk)), 1.0 / len(kk)) if Wm is None else Wm
            ww = Wm * w * ok * (nn > 0)
            return (ww * pf).sum(1) / np.maximum(ww.sum(1), 1e-300)

        rows = {}
        for o in ROBOT_OPTS:
            if f"r_{o}" not in est:
                continue
            ok = ~np.isnan(r[o])
            if o == "oracle":
                kind, base = "hand-placed", "hand-placed (initial scene)"
                pe, pb = weighted_pred(kh, nh, ok)[0], weighted_pred(kh, nh, ok, W)
                fe, fb = first_rate(kh, nh)[0], first_rate(kh, nh, W)
            elif o.startswith(m):
                kind = "same network" if o == m else f"same network, masked {o[1:]}"
                base = m
                pe, pb = est["r_pred"], bt["r_pred"]
                fe, fb = est["p_first"], bt["p_first"]
            else:
                kind = "switch" if o == other else f"switch, masked {o[1:]}"
                base = other
                pe, pb = weighted_pred(ko, no, ok)[0], weighted_pred(ko, no, ok, W)
                fe, fb = first_rate(ko, no)[0], first_rate(ko, no, W)
            re_, rb = est[f"r_{o}"], bt[f"r_{o}"]
            rows[o] = {"kind": kind, "base_network": base, "states": int(ok.sum()),
                       "first_attempt": fe, "first_attempt_ci95": q(fb),
                       "post_failure": re_, "post_failure_ci95": q(rb),
                       "predicted_scene_difficulty": pe, "predicted_ci95": q(pb),
                       "effect_of_failure": re_ - pe, "effect_ci95": q(rb - pb),
                       "post_minus_first": re_ - fe, "post_minus_first_ci95": q(rb - fb)}
        out[f"after_{m}_failure"] = rows
    return out


def _hp_initial(df, scenes):
    ix = {s: i for i, s in enumerate(scenes)}
    kh, nh = np.zeros(len(scenes)), np.zeros(len(scenes))
    for (o, p), g in df[(df.hist_len == 0) & (df.option == "oracle")].groupby(["object", "placement_seed"]):
        i = ix[(o, int(p))]
        kh[i], nh[i] = (g.otype == "success").sum(), len(g)
    return kh, nh


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "posthoc2.json")
    frozen = json.load(open(os.path.join(a.frozen, "report.json")))
    df = F.load_rows(a.trials, "pilot")
    out = {"note": "POST HOC, descriptive (second set); the frozen analysis 9f8628b is the main result"}

    # B. hand-placed against networks
    states = part_b(df)
    objs = sorted(df.object.unique())
    out["hand_placed_vs_networks"] = {}
    for kind in ("initial", "post_failure"):
        d = {"all": summarise_b(states, kind, objs)}
        for gname in ("YCB", "EGAD"):
            sub = [o for o in objs if group_of(o) == gname]
            d[gname] = summarise_b(states, kind, sub)
            g = df[(df.option == "oracle") & ((df.hist_len == 0) if kind == "initial" else (df.hist_len >= 1))
                   & df.object.isin(sub)].copy()
            g["succ"] = (g.otype == "success").astype(int)
            d[gname]["hp_cluster95"] = cluster_interval(g)
        d["per_object"] = {o: summarise_b(states, kind, [o]) for o in objs}
        out["hand_placed_vs_networks"][kind] = d
    assert out["hand_placed_vs_networks"]["post_failure"]["all"]["hp_success"] == frozen["oracle_after_failure"]["success"]
    assert out["hand_placed_vs_networks"]["initial"]["all"]["hp_success"] == frozen["oracle_initial_scene"]["success"]
    json.dump(out, open(path, "w"), indent=1, default=float)

    # C. retry decomposition with intervals for every term; switching and masking
    out["retry"] = part_c(df, frozen)
    json.dump(out, open(path, "w"), indent=1, default=float)
    print("parts B and C written", flush=True)

    # A. gate at the measured first-attempt and post-failure hand-placed rates
    r0 = frozen["oracle_initial_scene"]["rate"]
    e_m = frozen["oracle_after_failure"]["rate"]
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    F.pause()
    pm = {p: F.analyse_profile(p, replace(td_sel, edge_first=r0), replace(td_ev, edge_first=r0), e_m, B=F.BOOT_B,
                               full_B=F.FULL_B, be_B=0, cf_check="extra300", log=print) for p in ("industrial", "light")}
    gm = F.gate(pm)
    out["gate_measured_first_and_post_failure"] = {
        "edge_first": r0, "edge_e": e_m, "gate": gm, "decision": F.decision(gm, F.h2(pm)),
        "comparisons": {p: {k: v for k, v in r["comparisons"].items()} for p, r in pm.items()},
        "chosen": {p: r["chosen"] for p, r in pm.items()},
        "full_bootstrap": {p: r.get("full_bootstrap") for p, r in pm.items()},
        "closed_form_ok": {p: r["closed_form"]["ok"] for p, r in pm.items()}}
    json.dump(out, open(path, "w"), indent=1, default=float)
    print("post hoc checks (second set) written")


if __name__ == "__main__":
    main()
