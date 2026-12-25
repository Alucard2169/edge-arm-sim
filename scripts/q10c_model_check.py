"""Shift-model check, ADDED AFTER THE FINAL EXPERIMENT WAS FROZEN (owner's request received 2026-12-25 ~08:08 IST;
docs/phase2/model_check.md). No new trials. The frozen scripts (q3_pilot_shift, sim/, q10_final_trials,
q10b_final_analysis) and the main analysis are imported and never changed; this file only reads their inputs and
outputs.

Part A - the new shift model (q10b `evaluate`) on the pilot's frozen evaluation half (placements 2005-2009, the frozen
  tree built exactly as q3_pilot_shift.main does), its scene-level retry chains, its durations and no CPU time.
  Policies H-H-H, L-L-L and the pilot's chosen offloading policy O|H-Hm20, both robots. Frozen values come from
  results/q3-analysis-9f8628b/report.json; values the frozen report does not hold (L-L-L on the industrial robot) are
  computed with the frozen simulator on the same evaluation shift seeds (1000-1029) and labelled so.
  Agreement (owner, fixed before any number of this check was seen): items within 3%, gains within 2 points.
  A chain enters the new model as attempt-k rates pooled over scenes, each scene weighted by its chance of reaching
  attempt k on that chain (the pilot's own node lookup, sim.scene_tree.node_rows). Variants that move one piece at a
  time explain any gap (and the outside check's L-L-L).

Part B - the final experiment's trials through the pilot's frozen shift simulator (sim.scene_tree.simulate_tree with
  the frozen scenario of q3_pilot_shift.scenario: signal map along the route, 1 s upload timeout with fallback to
  GG-CNN2 on the robot, 30 s GPU idle timer, no CPU-time term), evaluation shift seeds 1000-1029, for a, e, O and L.
  Each scene keeps its own measured retry chain (one item per arm per scene, so the scene's node is its observed
  outcome); a node a scene never reached on that arm (used only by mixed items: link-down attempts of O, or upload
  timeouts) takes the arm's pooled rate at that attempt [A]. O's attempts 2-3 use O's own measured chain (stored in the
  tree's Hm20 slots and called as 'O:Hm20', so the frozen lookup reaches them); when the link is down O uses e (as in
  the main analysis); an upload that misses the timeout falls back to L (the pilot's rule).
  Intervals as the pilot: closed form (scene values, GPU terms from the simulator) after the pilot's 0.5% check on 300
  extra shift seeds 5000-5299; draws centred on the simulator estimate with the shift-seed SE; the same bootstrap
  weights as the main analysis (seed 20261224 conditional, 20261225 objects resampled, B = 50,000); the same Holm
  family of 3 and 3% test rules. Pre-wake exists only in the new model.

Part C - side by side with the frozen main analysis (results/q10-final/analysis.json); a test whose pass/fail differs
  between the two models is flagged and not claimed as robust.

Usage: python -m scripts.q10c_model_check [--part A|B|C|all] [--fake] [--B 50000] [--out results/q10-model-check]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

OUT = "results/q10-model-check"
PILOT_TRIALS = "results/q3-pilot/trials"
PILOT_REPORT = "results/q3-analysis-9f8628b/report.json"
FINAL = "results/q10-final"
TO_NEW = [0, 2, 3, 1, 4]          # pilot order (succ, lost, not_lifted, dropped, timeout) -> q10b TYPES order
FROM_NEW = [0, 3, 1, 2, 4]        # q10b TYPES order -> pilot order
ITEMS_TOL, GAIN_TOL = 0.03, 0.02  # owner, 2026-12-25: agreement = items within 3%, gains within 2 points
PILOT_FRAME_BYTES = 400_000 / 8   # the pilot's TaskParams.frame_bits
ZERO_TIMING = {k: {"mean_s": 0.0, "fixed_s": 0.0, "per_check_s": 0.0, "checks_mean": 0.0}
               for k in ("pre_a", "post_H", "pre_e", "enc_O", "pre_L", "post_L", "wall_e", "wall_L")}
PILOT_POLS = {"HHH": "H-H-H", "LLL": "L-L-L", "O": "O|H-Hm20"}
EXTRA_SHIFT = tuple(range(5000, 5300))


def pace():
    import scripts.q8_crop_wall_trials as Q
    Q.pace()


def jdump(o, path):
    json.dump(o, open(path, "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))


# ================================================================== Part A

def pilot_eval_tree():
    """The frozen evaluation-half tree exactly as q3_pilot_shift.main builds it (durations from all pilot rows), with
    the measured O penalty of the evaluation half (analyse_profile's with_o(..., 'measured'))."""
    from scripts.q3_pilot_shift import build_tree, load_rows, split, with_o
    df = load_rows(PILOT_TRIALS, "pilot")
    sel, evl = split(df)
    td_ev, _, _ = build_tree(evl, "measured", dur_from=df)
    td_sel, _, _ = build_tree(sel, "measured", dur_from=df)
    td_all, _, _ = build_tree(df, "measured")
    return with_o(td_ev, "measured"), with_o(td_all, "measured"), with_o(td_sel, "measured")


def chain(td, seq, edge_e, weighting="reach"):
    """(3, 5) attempt rates in q10b TYPES order for one option sequence, pooled over scenes. weighting 'reach': each
    scene weighted by its chance of reaching attempt k on this chain (exact for a fixed sequence); 'uniform': plain
    scene average of each node (ignores the chains; variant); 'first': attempt-1 rates at every attempt (variant)."""
    from sim.scene_tree import STOP, base_code, code, node_rows
    S = len(td.scenes)
    sc = np.arange(S)
    reach = np.ones(S)
    out = np.zeros((3, 5))
    h = [STOP, STOP]
    for k in range(3):
        o = seq[k] if k < len(seq) else None
        if o is None:
            continue
        rows = node_rows(td, sc, k, h[0], h[1], np.full(S, code(o)), edge_e)
        w = reach if weighting == "reach" else np.ones(S)
        out[k] = (w[:, None] * rows).sum(0) / max(w.sum(), 1e-300)
        reach = reach * rows[:, 2:].sum(1)
        hb = int(base_code(code(o)))
        if k == 0:
            h[0] = hb
        elif k == 1:
            h[1] = hb
    if weighting == "first":
        for k in range(1, 3):
            if np.any(out[k]):
                out[k] = out[0]
    return out[:, TO_NEW]


def pilot_policies_new(td, edge_e, weighting="reach", gpu_override=None):
    """The three pilot policies in the new model: (policy dict, P dict) each. Methods: 'a' = GR-ConvNet on the robot
    (heavy; CPU time 0), 'L' = GG-CNN2 on the robot, 'O' = GR-ConvNet on the edge."""
    import scripts.q10b_final_analysis as N
    g = gpu_override or {}
    hh = chain(td, ("H", "H", "H"), edge_e, weighting)
    ll = chain(td, ("L", "L", "L"), edge_e, weighting)
    o_up = chain(td, ("O:H", "O:Hm20"), edge_e, weighting)
    o_dn = chain(td, ("H", "Hm20"), edge_e, weighting)
    z = np.zeros((3, 5))
    return {"HHH": (N.seq_policy(("a",) * 3, ("a",) * 3, g.get("HHH", "awake")), {"a": hh, "L": z, "O": z}),
            "LLL": (N.seq_policy(("L",) * 3, ("L",) * 3, g.get("LLL", "asleep")), {"a": z, "L": ll, "O": z}),
            "O": (N.seq_policy(("O", "O"), ("a", "a"), g.get("O", "ondemand")), {"a": o_dn, "L": z, "O": o_up})}


def new_model_values(td, edge_e, rn, A=None, D=None, weighting="reach", gpu_override=None, time_only=False,
                     dur=None):
    import scripts.q10b_final_analysis as N
    c = N.robot_costs(rn, ZERO_TIMING, {}, PILOT_FRAME_BYTES)
    if time_only:
        c = dict(c, E0=1e18)
    if dur is None:
        t = np.array([td.t_type[k] for k in N.TYPES])
        mv = np.array([td.mv_type[k] for k in N.TYPES])
    else:
        t, mv = dur
    out = {}
    for name, (pol, P) in pilot_policies_new(td, edge_e, weighting, gpu_override).items():
        v = N.evaluate(pol, {m: x[None] for m, x in P.items()}, c, t, mv, N.A_MAIN if A is None else A,
                       N.D_MAIN if D is None else D)
        out[name] = {"items": float(v["items"][0]), "abandoned": float(v["abandoned"][0]),
                     "ends_by_time": bool(v["ends_by_time"][0]), "over_1s_share": float(v["over_1s_share"][0])}
    return out


def gains(v):
    return {"LLL_vs_HHH": v["LLL"]["items"] / v["HHH"]["items"] - 1, "O_vs_HHH": v["O"]["items"] / v["HHH"]["items"] - 1,
            "O_vs_LLL": v["O"]["items"] / v["LLL"]["items"] - 1}


def frozen_values(td_ev):
    """Frozen report values; any missing one (L-L-L, industrial) computed with the frozen simulator on the same
    evaluation shift seeds - and every policy recomputed to confirm the frozen numbers are reproduced exactly."""
    from scripts.q3_pilot_shift import E_CEIL, EVAL_SHIFT, families, run_sim, scenario
    from sim.scene_tree import abandonment, find
    from sim.shift import make_world
    rep = json.load(open(PILOT_REPORT))
    pols, _ = families()
    sub = [pols[find(pols, n)] for n in PILOT_POLS.values()]
    out = {}
    for rn in ("light", "industrial"):
        pace()
        scn = scenario(rn)
        w = make_world(scn, list(EVAL_SHIFT))
        _, m = run_sim(scn, td_ev, sub, list(EVAL_SHIFT), E_CEIL, w)
        ab = abandonment(m)
        fz = rep["profiles"][rn]
        r = {}
        for j, (k, n) in enumerate(PILOT_POLS.items()):
            rec_items, rec_ab = float(m["n_delivered"][j]), float(ab[j])
            in_rep = n in fz["items_eval"]
            r[k] = {"items": fz["items_eval"][n] if in_rep else rec_items,
                    "abandoned": fz["abandon_eval"][n] if in_rep else rec_ab,
                    "source": "frozen report" if in_rep else "frozen simulator, computed now (not in the frozen report)",
                    "recomputed_items": rec_items, "recomputed_abandoned": rec_ab,
                    "recomputed_equals_frozen": (abs(rec_items - fz["items_eval"][n]) < 1e-9) if in_rep else None}
        out[rn] = r
    return out, rep


def part_a(out_dir):
    from scripts.q3_pilot_shift import E_CEIL
    t0 = time.time()
    td_ev, td_all, td_sel = pilot_eval_tree()
    fz, rep = frozen_values(td_ev)
    res = {"frozen": fz, "frozen_gains": {rn: gains(fz[rn]) for rn in fz}, "variants": {}}
    radio_u = {rn: rep["profiles"][rn]["closed_form"]["radio"]["u_frac"] for rn in fz}
    variants = {
        "new model (main settings: A 0.991, D 5 s; reach-weighted chains)": {},
        "link-up share = the pilot's map share": {"A": "pilot"},
        "chains ignored: plain scene average per node": {"weighting": "uniform"},
        "independent retries: attempt-1 rates at every attempt": {"weighting": "first"},
        "GPU awake for L-L-L and O (no sleep)": {"gpu_override": {"LLL": "awake", "O": "awake"}},
        "GPU asleep for H-H-H between uses (on-demand)": {"gpu_override": {"HHH": "ondemand"}},
        "time-limited (no battery limit)": {"time_only": True},
        "whole pilot (both halves) instead of the evaluation half": {"td": "all"},
        "selection half instead of the evaluation half": {"td": "sel"},
        "whole pilot, chains ignored (plain scene average per node)": {"td": "all", "weighting": "uniform"},
        "whole pilot, independent retries": {"td": "all", "weighting": "first"},
    }
    for vn, kw in variants.items():
        pace()
        r = {}
        for rn in ("light", "industrial"):
            td = {"all": td_all, "sel": td_sel}.get(kw.get("td"), td_ev)
            A = radio_u[rn] if kw.get("A") == "pilot" else None
            v = new_model_values(td, E_CEIL, rn, A=A, weighting=kw.get("weighting", "reach"),
                                 gpu_override=kw.get("gpu_override"), time_only=kw.get("time_only", False))
            r[rn] = {"values": v, "gains": gains(v)}
        res["variants"][vn] = r
    main = res["variants"][next(iter(variants))]
    agree = {}
    for rn in ("light", "industrial"):
        a = {}
        for k in PILOT_POLS:
            d = main[rn]["values"][k]["items"] / fz[rn][k]["items"] - 1
            a[f"items {k}"] = {"new": main[rn]["values"][k]["items"], "frozen": fz[rn][k]["items"], "diff": d,
                               "within_3pct": bool(abs(d) <= ITEMS_TOL),
                               "abandoned_new": main[rn]["values"][k]["abandoned"], "abandoned_frozen": fz[rn][k]["abandoned"],
                               "abandoned_diff_points": 100 * (main[rn]["values"][k]["abandoned"] - fz[rn][k]["abandoned"])}
        for g, fv in res["frozen_gains"][rn].items():
            nv = main[rn]["gains"][g]
            a[f"gain {g}"] = {"new": nv, "frozen": fv, "diff_points": 100 * (nv - fv), "within_2_points": bool(abs(nv - fv) <= GAIN_TOL)}
        agree[rn] = a
    res["agreement"] = agree
    res["all_agree"] = all(v.get("within_3pct", v.get("within_2_points")) for rn in agree for v in agree[rn].values())
    res["chain_rates_eval_half"] = {k: {m: np.round(x, 4).tolist() for m, x in P.items() if np.any(x)}
                                    for k, (_, P) in pilot_policies_new(td_ev, E_CEIL).items()}
    res["note"] = ("new model = q10b evaluate with the pilot's evaluation-half chains and durations, no CPU time, frame "
                   "400 kbit at 10 Mbps, GPU modes as q10b (H-H-H awake, L-L-L asleep, O on-demand when the link is down)")
    res["seconds"] = time.time() - t0
    jdump(res, os.path.join(out_dir, "part_a_pilot_reproduction.json"))
    return res


# ================================================================== Part B

def final_trees(rows):
    """Two frozen-format trees from the final trials: H = a (td_a) or H = e (td_e); L = L; O's first attempt in p1o and
    O's attempts 2-3 in the Hm20 slots after H."""
    import scripts.q10b_final_analysis as N
    from sim.scene_tree import A2, H_GROUP, ROBOT_OPTS, TreeData, code
    scenes, objs, C = N.tensor(rows)
    t, mv, _ = N.durations(rows)
    S = len(scenes)
    pooled = C.sum(0)
    poolP = pooled / np.maximum(pooled.sum(-1, keepdims=True), 1e-300)
    reached = {}

    def node(arm, k):
        ai = N.ARMS.index(arm)
        X = C[:, ai, k]
        tot = X.sum(-1, keepdims=True)
        reached[(arm, k)] = int((tot[:, 0] > 0).sum())
        return np.where(tot > 0, X / np.maximum(tot, 1e-300), poolP[ai, k][None])[:, FROM_NEW]

    dct = lambda arr: {"success": float(arr[0]), "not_lifted": float(arr[1]), "dropped_in_bin_a": float(arr[2]),  # noqa: E731
                       "lost": float(arr[3]), "timeout": float(arr[4])}
    rob = pooled[[N.ARMS.index(a) for a in ("a", "e", "L")]].sum((0, 1))     # on-robot failures, q10b order
    mix = np.array([rob[3], rob[1], rob[2], rob[4]], float)                 # pilot order lost, not_lifted, dropped, timeout

    def make(X):
        p1 = np.zeros((S, 2, 5))
        p1[:, 0], p1[:, 1] = node(X, 0), node("L", 0)
        p2 = np.zeros((S, 2, len(ROBOT_OPTS), 5))
        p3 = np.zeros((S, 2, 4, 4, 5))
        for m in range(2):
            for j, o in enumerate(ROBOT_OPTS):
                p2[:, m, j] = node(X, 1) if code(o) in H_GROUP else node("L", 1)
            for i in range(4):
                for j, o in enumerate(A2):
                    p3[:, m, i, j] = node(X, 2) if o[0] == "H" else node("L", 2)
        p2[:, 0, ROBOT_OPTS.index("Hm20")] = node("O", 1)      # 'O:Hm20' at attempt 2 -> O's own attempt 2
        p3[:, 0, :, A2.index("Hm20")] = node("O", 2)[:, None]  # 'O:Hm20' at attempt 3 -> O's own attempt 3
        return TreeData([tuple(s) for s in scenes], p1, p2, p3, np.ones((S, 2)), np.ones((S, 2, len(ROBOT_OPTS))),
                        np.ones((S, 2, 4, 4)), dct(t), dct(mv), mix, 0.0, node("O", 0), np.ones(S))
    td_a, td_e = make("a"), make("e")
    return td_a, td_e, objs, reached


def final_policies():
    from sim.scene_tree import TreePolicy
    return {"a": TreePolicy("H-H-H", ("H", "H", "H")), "e": TreePolicy("H-H-H", ("H", "H", "H")),
            "L": TreePolicy("L-L-L", ("L", "L", "L")),
            "O": TreePolicy("O-final", ("H", "H", "H"), ("O:H", "O:Hm20", "O:Hm20"), "O")}


ORDER = ("a", "e", "L", "O")


def sim_all(scn, td_a, td_e, seeds, world):
    from scripts.q3_pilot_shift import E_CEIL, run_sim
    from sim.scene_tree import latency_p95
    pol = final_policies()
    res_a, m_a = run_sim(scn, td_a, [pol["a"]], list(seeds), E_CEIL, world)
    res_e, m_e = run_sim(scn, td_e, [pol["e"], pol["L"], pol["O"]], list(seeds), E_CEIL, world)
    m = {k: np.concatenate([m_a[k], m_e[k]]) for k in m_a}
    per_seed = {"a": res_a["n_delivered"][res_a["policy_index"] == 0].astype(float)}
    for j, n in enumerate(("e", "L", "O")):
        per_seed[n] = res_e["n_delivered"][res_e["policy_index"] == j].astype(float)
    p95 = np.concatenate([latency_p95(res_a, 1), latency_p95(res_e, 3)])
    return m, per_seed, p95


def part_b(out_dir, rows, Bn, fake=False):
    import scripts.q10b_final_analysis as N
    from scripts.q3_pilot_shift import A1, E_CEIL, EVAL_SHIFT, holm, one_sided_bound, p_one_sided, scenario
    from sim.scene_tree import GpuTerms, abandonment, gpu_terms_from_sim, items_from_means, radio_summary, scene_values
    from sim.shift import make_world
    t0 = time.time()
    td_a, td_e, objs, reached = final_trees(rows)
    pol = final_policies()
    res = {"note": ("final trials through the pilot's frozen shift simulator (signal map, 1 s upload timeout with "
                    "fallback to GG-CNN2 on the robot, 30 s GPU idle timer, no CPU-time term); pre-wake exists only in "
                    "the new model" + ("; MADE-UP DATA (pre-run check)" if fake else "")),
           "scenes": len(td_e.scenes), "nodes_reached": {f"{a} attempt {k + 1}": v for (a, k), v in reached.items()},
           "durations": {"t_type": td_e.t_type, "mv_type": td_e.mv_type}, "profiles": {}}
    for rn in ("light", "industrial"):
        pace()
        scn = scenario(rn)
        ev = list(EVAL_SHIFT)
        w_e = make_world(scn, ev)
        m, per_seed, p95 = sim_all(scn, td_a, td_e, ev, w_e)
        ab = abandonment(m)
        items = dict(zip(ORDER, m["n_delivered"].tolist()))
        abd = dict(zip(ORDER, ab.tolist()))
        visited = float((m["n_delivered"] + m["n_abandoned"]).max())
        rs = radio_summary(scn, w_e, int(1.1 * visited) + 1, scn.shift_s / max(1.0, visited))
        V = np.concatenate([scene_values(scn, td_a, [pol["a"]], E_CEIL, rs),
                            scene_values(scn, td_e, [pol["e"], pol["L"], pol["O"]], E_CEIL, rs)], axis=1)
        gpu = gpu_terms_from_sim(m)
        cf_items, cf_ab, _ = items_from_means(scn, V.mean(0), gpu)
        pace()
        w_x = make_world(scn, list(EXTRA_SHIFT))
        m_x, _, _ = sim_all(scn, td_a, td_e, EXTRA_SHIFT, w_x)
        it_x, _, _ = items_from_means(scn, V.mean(0), gpu_terms_from_sim(m_x))
        gap_x = it_x / m_x["n_delivered"] - 1
        cf_ok = bool(np.all(np.abs(gap_x) <= 0.005))
        pairs = {"e_vs_a": ("e", "a"), "O_vs_e": ("O", "e"), "O_vs_L": ("O", "L"), "L_vs_e": ("L", "e")}
        pos = {k: i for i, k in enumerate(ORDER)}
        est, se = {}, {}
        for k, (x, y) in pairs.items():
            est[k] = items[x] / items[y] - 1
            g = per_seed[x] / per_seed[y] - 1
            se[k] = float(g.std(ddof=1) / np.sqrt(len(g)))
        # bootstrap draws (closed form), the same weights as the main analysis (q10b boot: seed, chunks of 1,000)
        draws = {}
        for flag, seed in ((False, N.BOOT_SEED), (True, N.BOOT_SEED + 1)):
            rng = np.random.default_rng(seed)
            dd = {k: [] for k in pairs}
            ad = {k: [] for k in pairs}
            for s in range(0, Bn, N.CHUNK):
                pace()
                W = N.weights(objs, rng, min(N.CHUNK, Bn - s), flag)
                W = W / W.sum(1, keepdims=True)
                it_b, ab_b, _ = items_from_means(scn, np.einsum("bs,spk->bpk", W, V), gpu)
                for k, (x, y) in pairs.items():
                    dd[k].append(it_b[:, pos[x]] / it_b[:, pos[y]] - 1)
                    ad[k].append(ab_b[:, pos[x]] - ab_b[:, pos[y]])
            cf_est = {k: cf_items[pos[x]] / cf_items[pos[y]] - 1 for k, (x, y) in pairs.items()}
            draws["objects" if flag else "cond"] = {k: np.concatenate(v) - cf_est[k] + est[k] for k, v in dd.items()}
        prof ={"items": items, "abandoned": abd, "p95_latency_s": dict(zip(ORDER, p95.tolist())),
                "closed_form_items": dict(zip(ORDER, cf_items.tolist())),
                "closed_form_check_extra300": {"gap": dict(zip(ORDER, gap_x.tolist())), "within_0.5pct": cf_ok},
                "radio": rs.__dict__, "gpu_terms": {"p_wake": dict(zip(ORDER, gpu.p_wake.tolist())),
                                                     "awake_share": dict(zip(ORDER, gpu.awake.tolist()))},
                "comparisons": {}}
        for k in pairs:
            prof["comparisons"][k] = {"estimate": est[k], "se_shift": se[k],
                                      "abandon_diff": abd[pairs[k][0]] - abd[pairs[k][1]],
                                      "ci95_conditional": [one_sided_bound(est[k], draws["cond"][k], se[k], 0.025, "lo"),
                                                           one_sided_bound(est[k], draws["cond"][k], se[k], 0.025, "hi")],
                                      "ci95_objects_resampled": [one_sided_bound(est[k], draws["objects"][k], se[k], 0.025, "lo"),
                                                                 one_sided_bound(est[k], draws["objects"][k], se[k], 0.025, "hi")]}
        prof["_draws"] = draws
        prof["_se"] = se
        prof["_est"] = est
        res["profiles"][rn] = prof
    # the same Holm family of 3 and 3% test rules as the main analysis
    L_, I_ = res["profiles"]["light"], res["profiles"]["industrial"]
    fam = {"T1-light": (L_["_est"]["e_vs_a"], L_["_draws"]["cond"]["e_vs_a"], L_["_se"]["e_vs_a"]),
           "T1-industrial": (I_["_est"]["e_vs_a"], I_["_draws"]["cond"]["e_vs_a"], I_["_se"]["e_vs_a"])}
    pe = p_one_sided(L_["_est"]["O_vs_e"], L_["_draws"]["objects"]["O_vs_e"], L_["_se"]["O_vs_e"], 0.0, "lo")
    pl = p_one_sided(L_["_est"]["O_vs_L"], L_["_draws"]["objects"]["O_vs_L"], L_["_se"]["O_vs_L"], 0.0, "lo")
    k2 = "O_vs_e" if pe >= pl else "O_vs_L"
    fam["T2-light"] = (L_["_est"][k2], L_["_draws"]["objects"][k2], L_["_se"][k2])
    H = holm(fam, 0.0, "lo", A1)
    tests = {}
    for name, h in H.items():
        if name.startswith("T1"):
            P_ = L_ if name.endswith("light") else I_
            c = P_["comparisons"]["e_vs_a"]
            tests[name] = {"estimate": c["estimate"], "ci95_conditional": c["ci95_conditional"],
                           "ci95_objects_resampled": c["ci95_objects_resampled"], "holm": h, "abandon_diff": c["abandon_diff"],
                           "passes_3pct_test": bool(c["estimate"] >= 0.03 and h["rejected"] and c["abandon_diff"] <= N.GUARD + 1e-12)}
        else:
            parts = {}
            for y in ("e", "L"):
                k = f"O_vs_{y}"
                c = L_["comparisons"][k]
                parts[f"O vs {y}"] = {"estimate": c["estimate"], "ci95_objects_resampled": c["ci95_objects_resampled"],
                                      "holm_bound": one_sided_bound(c["estimate"], L_["_draws"]["objects"][k], L_["_se"][k], h["level"], "lo"),
                                      "abandon_diff": c["abandon_diff"]}
            ok = all(v["estimate"] >= 0.03 and v["holm_bound"] > 0 and v["abandon_diff"] <= N.GUARD + 1e-12 for v in parts.values())
            tests[name] = {"parts": parts, "holm": h, "passes_3pct_test": bool(ok and h["rejected"])}
    res["tests"] = tests
    res["T2_industrial_descriptive"] = {f"O vs {y}": I_["comparisons"][f"O_vs_{y}"] for y in ("e", "L")}
    for P_ in res["profiles"].values():
        for k in ("_draws", "_se", "_est"):
            P_.pop(k)
    res["B"] = Bn
    res["seconds"] = time.time() - t0
    jdump(res, os.path.join(out_dir, "part_b_final_in_pilot_simulator.json"))
    return res


# ================================================================== Part C

def part_c(out_dir, a_res, b_res, analysis_path):
    an = json.load(open(analysis_path))["main"]
    rows = {}
    for t in ("T1-light", "T1-industrial", "T2-light"):
        n_, p_ = an["tests"][t], b_res["tests"][t]
        r = {"new_passes": n_["passes_3pct_test"], "pilot_sim_passes": p_["passes_3pct_test"],
             "new_holm_rejected": n_["holm"]["rejected"], "pilot_sim_holm_rejected": p_["holm"]["rejected"]}
        if t.startswith("T1"):
            r.update(new_estimate=n_["estimate"], pilot_sim_estimate=p_["estimate"],
                     new_ci95_conditional=n_["ci95_conditional"], pilot_sim_ci95_conditional=p_["ci95_conditional"],
                     new_ci95_objects=n_["ci95_objects_resampled"], pilot_sim_ci95_objects=p_["ci95_objects_resampled"])
        else:
            r["parts"] = {k: {"new_estimate": n_["parts"][k]["estimate"], "pilot_sim_estimate": p_["parts"][k]["estimate"],
                              "new_ci95_objects": n_["parts"][k]["ci95_objects_resampled"],
                              "pilot_sim_ci95_objects": p_["parts"][k]["ci95_objects_resampled"]} for k in ("O vs e", "O vs L")}
        r["models_disagree"] = bool(r["new_passes"] != r["pilot_sim_passes"] or r["new_holm_rejected"] != r["pilot_sim_holm_rejected"])
        rows[t] = r
    ind = {k: {"new_estimate": an["T2_industrial_descriptive"][k]["estimate"],
               "pilot_sim_estimate": b_res["T2_industrial_descriptive"][k]["estimate"],
               "new_ci95_objects": an["T2_industrial_descriptive"][k]["ci95_objects_resampled"],
               "pilot_sim_ci95_objects": b_res["T2_industrial_descriptive"][k]["ci95_objects_resampled"]} for k in ("O vs e", "O vs L")}
    out = {"tests": rows, "T2_industrial_descriptive": ind, "any_disagreement": any(r["models_disagree"] for r in rows.values()),
           "O_vs_e_prewake_light_new_model_only": an["O_vs_e_prewake_light"],
           "pilot_reproduction_all_agree": a_res["all_agree"] if a_res else None,
           "note": "pre-wake exists only in the new model; the frozen main analysis remains the main result"}
    jdump(out, os.path.join(out_dir, "part_c_side_by_side.json"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", default="all", choices=["A", "B", "C", "all"])
    ap.add_argument("--fake", action="store_true", help="Part B on made-up rows (pre-run check of the code)")
    ap.add_argument("--B", type=int, default=50_000)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    a_res = b_res = None
    if a.part in ("A", "all"):
        a_res = part_a(a.out)
        print(json.dumps({"agreement": a_res["agreement"], "all_agree": a_res["all_agree"]}, indent=1, default=float))
    if a.part in ("B", "all", "C"):
        if a.part == "C" and os.path.exists(os.path.join(a.out, "part_b_final_in_pilot_simulator.json")):
            b_res = json.load(open(os.path.join(a.out, "part_b_final_in_pilot_simulator.json")))
        else:
            import scripts.q10b_final_analysis as N
            rows = N.fake_rows() if a.fake else N.load_rows(os.path.join(FINAL, "trials.jsonl"))
            b_res = part_b(a.out, rows, a.B, a.fake)
        print(json.dumps({"tests": b_res["tests"]}, indent=1, default=float))
    if a.part in ("C", "all") and not a.fake:
        if a_res is None and os.path.exists(os.path.join(a.out, "part_a_pilot_reproduction.json")):
            a_res = json.load(open(os.path.join(a.out, "part_a_pilot_reproduction.json")))
        c = part_c(a.out, a_res, b_res, os.path.join(FINAL, "analysis.json"))
        print(json.dumps(c, indent=1, default=float))


if __name__ == "__main__":
    main()
