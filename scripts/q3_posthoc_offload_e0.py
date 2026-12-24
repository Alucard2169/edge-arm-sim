"""POST HOC, descriptive checks, third set (owner, 2026-12-24, after the frozen analysis 9f8628b and two post hoc
sets had been seen). Not pre-registered; the frozen result stays the main one.

Part O_HHH  O against HHH (as well as against R), both robots, with the frozen cond-bootstrap intervals. The
            comparison is added at run time by wrapping q3_pilot_shift.comparisons; the bootstrap weights do
            not depend on the list of comparisons, so every frozen interval is reproduced (checked).
Part CAUSE  O's gain by cause, policies fixed at the frozen selection, simulator point estimates on the
            evaluation shift seeds, switching causes off one at a time (cumulative): O's grasp success set
            to H's; GPU wake time 0; GPU powers 0 (awake, sleep, inference). Both orders of the two GPU steps.
Part GPU    Light robot: O against R and against HHH with each GPU input at half and double (wake time,
            idle timeout, awake power, sleep power, inference power), then all together at the values least
            favourable to offloading (chosen from the one-at-a-time runs). Policies are held at the frozen
            selection (O|H-Hm20, L-L-L, H-H-H) plus O|H-H-H (HHH's own sequence offloaded), with the frozen
            cond bootstrap rebuilt for these fixed policies (checked against the frozen O_vs_R interval at the
            base values). Re-selection through analyse_profile is not used here: with the idle timeout halved,
            the frozen selection code finds no on-robot policy within the latency limit and stops (no index for
            R_cons, a TypeError). Each run reports the policies' 95th-percentile latency and which R the tuning half would pick.
Part NO_E0  The main comparisons without EGAD E0 (dropped from every row, both halves): gate at the
            ceiling (with full bootstrap and break-even), gate with 0.842-type first attempts and 0.612-type
            attempts 2-3 recomputed without E0, H2, O vs R, O vs HHH, E_after vs O, retry decomposition.

Imports scripts.q3_pilot_shift and sim.* unchanged. Usage:
  python -m scripts.q3_posthoc_offload_e0 --trials results/q3-pilot/trials --frozen results/q3-analysis-9f8628b \
      --out results/q3-posthoc-offload-e0
"""
import argparse
import json
import os
from dataclasses import replace

import numpy as np

from scripts import q3_pilot_shift as F
from sim.params import with_values
from sim.scene_tree import find

GPU_INPUTS = ("gpu_wake_s", "gpu_idle_timeout_s", "p_gpu_idle_w", "p_gpu_sleep_w", "p_heavy_inc_w")
_frozen_comparisons = F.comparisons


def _comparisons_plus(ch):
    c = _frozen_comparisons(ch)
    if ch.get("O") is not None and ch.get("HHH") is not None:
        c["O_vs_HHH"] = ("O", "HHH")
    return c


F.comparisons = _comparisons_plus          # run-time wrapper only; the frozen file is unchanged


def summ(r):
    ctx = r["_ctx"]
    pols, rep, pos, m_e = ctx["pols"], ctx["rep"], ctx["pos"], ctx["m_e"]
    out = {k: r[k] for k in ("chosen", "items_eval", "abandon_eval", "energy_per_delivered_j", "p95_latency_s")}
    out["excluded_by_latency_n"] = len(r["excluded_by_latency"])
    out["closed_form_ok"] = r["closed_form"]["ok"]
    out["comparisons"] = {k: {kk: v.get(kk) for kk in ("estimate", "ci95_corrected", "ci95_uncorrected", "policy", "against",
                                                       "abandon_diff")} for k, v in r["comparisons"].items()}
    out["per_policy"] = {pols[i].name: {k: float(m_e[k][pos[i]]) for k in ("n_delivered", "n_abandoned", "n_attempts",
                                                                           "n_wake", "gpu_awake_s", "end_time_s", "energy_j",
                                                                           "n_offload_requests", "n_heavy_local")}
                         for i in rep}
    for k in ("full_bootstrap", "break_even"):
        if k in r:
            out[k] = r[k] if k == "full_bootstrap" else {f: v["targets"] for f, v in r[k].items()}
    return out


def gate_block(pm):
    g = F.gate(pm)
    return {"gate": g, "decision": F.decision(g, F.h2(pm)), "H2": F.h2(pm), "profiles": {p: summ(r) for p, r in pm.items()}}


def scn_with(profile, **vals):
    s = F.scenario(profile)
    return replace(s, profile=with_values(s.profile, **vals)) if vals else s


def fixed_compare(scn, td_sel, td_ev, names, pairs, B=F.BOOT_B):
    """Frozen cond bootstrap (analyse_profile's closed-form path) for a fixed list of policies: evaluation-half
    simulator point estimates and shift-seed SE, closed form checked against 300 extra shift seeds, objects
    then placements resampled with the frozen seed, O penalty resampled, 97.5% (corrected) and 95% bounds."""
    from sim.scene_tree import uses_offload_after_first, items_from_means, gpu_terms_from_sim, radio_summary, scene_values
    pols, idx = F.families()
    rp = [pols[find(pols, n)] for n in names]
    tde, tds = F.with_o(td_ev, "measured"), F.with_o(td_sel, "measured")
    ev = list(F.EVAL_SHIFT[:30])
    w_e = F.make_world(scn, ev)
    res_e, m_e = F.run_sim(scn, tde, rp, ev, F.E_CEIL, w_e)
    p95 = F.latency_p95(res_e, len(rp))
    per_seed = [res_e["n_delivered"][res_e["policy_index"] == k].astype(float) for k in range(len(rp))]
    visited = float((m_e["n_delivered"] + m_e["n_abandoned"]).max())
    rs = radio_summary(scn, w_e, int(1.1 * visited) + 1, scn.shift_s / max(1.0, visited))
    gpu_e = gpu_terms_from_sim(m_e)
    V = scene_values(scn, tde, rp, F.E_CEIL, rs)
    cf_items, _, _ = items_from_means(scn, V.mean(0), gpu_e)
    w_x = F.make_world(scn, list(F.EXTRA_SHIFT))
    _, m_x = F.run_sim(scn, tde, rp, F.EXTRA_SHIFT, F.E_CEIL, w_x)
    it_x, _, _ = items_from_means(scn, V.mean(0), gpu_terms_from_sim(m_x))
    gap_x = it_x / m_x["n_delivered"] - 1
    ocols = [k for k, p in enumerate(rp) if uses_offload_after_first(p)]
    og = F.OGrid(scn, tde, rp, ocols, F.E_CEIL, rs, tde.o_delta)
    rng = np.random.default_rng(F.BOOT_SEED)
    _, sobj = tde.scene_objects()
    draws = {k: [] for k in pairs}
    done = 0
    while done < B:
        F.pause()
        nb = min(5000, B - done)
        W = F.two_stage_weights(rng, sobj, nb)
        it_b, _, _ = items_from_means(scn, og.means(W, V, F.o_penalty(tde, W)), gpu_e)
        for k, (a, b) in pairs.items():
            draws[k].append(it_b[:, a] / it_b[:, b] - 1)
        done += nb
    comps = {}
    for k, (a, b) in pairs.items():
        est = float(m_e["n_delivered"][a] / m_e["n_delivered"][b] - 1)
        g = per_seed[a] / per_seed[b] - 1
        se = float(g.std(ddof=1) / np.sqrt(len(g)))
        cent = np.concatenate(draws[k]) - (cf_items[a] / cf_items[b] - 1) + est
        comps[k] = {"estimate": est, "policy": names[a], "against": names[b],
                    "ci95_corrected": [F.one_sided_bound(est, cent, se, F.A1, "lo"), F.one_sided_bound(est, cent, se, F.A1, "hi")],
                    "ci95_uncorrected": [F.one_sided_bound(est, cent, se, 0.025, "lo"), F.one_sided_bound(est, cent, se, 0.025, "hi")]}
    # which R the tuning half would pick under these inputs (frozen rule; None if no R passes)
    tune = list(F.TUNE_SHIFT[:30])
    Rp = [pols[i] for i in idx["R"]]
    res_t, m_t = F.run_sim(scn, tds, Rp, tune, F.E_CEIL, F.make_world(scn, tune))
    p95_t = F.latency_p95(res_t, len(Rp))
    ok_t = p95_t <= F.LAT_LIMIT + 1e-9
    ab_t = F.abandonment(m_t)
    ref = [p.name for p in Rp].index("H-H-H")
    r = F.choose(m_t["n_delivered"], ab_t, list(range(len(Rp))), ab_t[ref], ok_t)
    return {"comparisons": comps,
            "per_policy": {n: {"items": float(m_e["n_delivered"][k]), "abandoned": float(F.abandonment(m_e)[k]),
                               "energy_per_delivered_j": float(m_e["energy_j"][k] / m_e["n_delivered"][k]),
                               "end_time_h": float(m_e["end_time_s"][k] / 3600), "wakes": float(m_e["n_wake"][k]),
                               "gpu_awake_h": float(m_e["gpu_awake_s"][k] / 3600), "p95_latency_s": float(p95[k])}
                           for k, n in enumerate(names)},
            "closed_form_gap_extra300": {n: float(gap_x[k]) for k, n in enumerate(names)},
            "closed_form_ok": bool(np.all(np.abs(gap_x) <= F.CF_TOL)),
            "tuning_half_R_policies_within_latency": int(ok_t.sum()), "tuning_half_HHH_within_latency": bool(ok_t[ref]),
            "tuning_half_selected_R": Rp[r].name if r is not None else None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "posthoc3.json")
    frozen = json.load(open(os.path.join(a.frozen, "report.json")))
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    out = {"note": "POST HOC, descriptive (third set); the frozen analysis 9f8628b is the main result"}

    def save():
        json.dump(out, open(path, "w"), indent=1, default=float)

    # ---- O_HHH: ceiling, frozen settings except full bootstrap and break-even (not needed here)
    base = {}
    out["O_vs_HHH"] = {}
    for p in ("industrial", "light"):
        F.pause()
        r = F.analyse_profile(p, td_sel, td_ev, F.E_CEIL, B=F.BOOT_B, full_B=0, be_B=0, cf_check="extra300", log=print)
        fz = frozen["profiles"][p]["comparisons"]
        for k in fz:                         # every frozen estimate and interval reproduced
            assert np.isclose(r["comparisons"][k]["estimate"], fz[k]["estimate"]), (p, k)
            if "ci95_corrected" in fz[k]:
                assert np.allclose(r["comparisons"][k]["ci95_corrected"], fz[k]["ci95_corrected"]), (p, k)
        base[p] = r
        out["O_vs_HHH"][p] = summ(r)
        save()
    print("part O_HHH written", flush=True)

    # ---- CAUSE: fixed policies, cumulative switches
    ev = list(F.EVAL_SHIFT[:30])
    out["cause"] = {}
    for p in ("industrial", "light"):
        ch = base[p]["chosen"]
        pols, _ = F.families()
        names = [ch["O"], ch["R"], "H-H-H", "O|H-H-H"]
        rp = [pols[find(pols, n)] for n in names]
        zero_pw = dict(p_gpu_idle_w=0.0, p_gpu_sleep_w=0.0, p_heavy_inc_w=0.0)
        steps = [("S0 as measured", {}, "measured"),
                 ("S1 O success = H", {}, "equal"),
                 ("S2 + wake time 0", dict(gpu_wake_s=0.0), "equal"),
                 ("S3 + GPU powers 0", dict(gpu_wake_s=0.0, **zero_pw), "equal"),
                 ("S2' S1 + GPU powers 0 (other order)", dict(zero_pw), "equal")]
        rows = {}
        for label, vals, om in steps:
            scn = scn_with(p, **vals)
            w = F.make_world(scn, ev)
            _, m = F.run_sim(scn, F.with_o(td_ev, om), rp, ev, F.E_CEIL, w)
            d = {n: {"items": float(m["n_delivered"][k]), "abandoned": float(F.abandonment(m)[k]),
                     "energy_per_delivered_j": float(m["energy_j"][k] / m["n_delivered"][k]),
                     "end_time_h": float(m["end_time_s"][k] / 3600), "wakes": float(m["n_wake"][k]),
                     "gpu_awake_h": float(m["gpu_awake_s"][k] / 3600), "attempts": float(m["n_attempts"][k])}
                 for k, n in enumerate(names)}
            d["O_vs_R"] = d[names[0]]["items"] / d[names[1]]["items"] - 1
            d["O_vs_HHH"] = d[names[0]]["items"] / d[names[2]]["items"] - 1
            d["OHHH_vs_HHH"] = d[names[3]]["items"] / d[names[2]]["items"] - 1
            rows[label] = d
        out["cause"][p] = {"policies": {"O": names[0], "R": names[1], "HHH": names[2]}, "steps": rows,
                           "shift_h": F.scenario(p).shift_s / 3600, "battery_j": F.scenario(p).energy_budget_j}
        save()
    print("part CAUSE written", flush=True)

    # ---- GPU: light robot sensitivity (policies re-selected per run)
    lp = F.scenario("light").profile
    basev = {k: getattr(lp, k).value for k in GPU_INPUTS}
    out["gpu"] = {"base_values": basev,
                  "sources": {k: {"label": getattr(lp, k).label, "source": getattr(lp, k).source} for k in GPU_INPUTS},
                  "runs": {}}

    def run_light(tag, vals):
        F.pause()
        scn = scn_with("light", **vals)
        # the frozen E_after and E_all are simulated too: the closed form's radio summary uses the largest
        # number of items visited by any simulated policy, so the same set reproduces the frozen intervals
        s = fixed_compare(scn, td_sel, td_ev, ["O|H-Hm20", "L-L-L", "H-H-H", "O|H-H-H", "EaOEE|H-H", "Eall2|L"],
                          {"O_vs_R": (0, 1), "O_vs_HHH": (0, 2), "OHHH_vs_HHH": (3, 2), "R_vs_HHH": (1, 2)})
        s["values"] = vals
        out["gpu"]["runs"][tag] = s
        save()
        print(f"  gpu run {tag}: O_vs_R {s['comparisons']['O_vs_R']['estimate']:+.3f}", flush=True)
        return s
    base_fixed = run_light("base values", {})
    fz = frozen["profiles"]["light"]["comparisons"]["O_vs_R"]
    assert np.isclose(base_fixed["comparisons"]["O_vs_R"]["estimate"], fz["estimate"])
    assert np.allclose(base_fixed["comparisons"]["O_vs_R"]["ci95_corrected"], fz["ci95_corrected"]), "fixed bootstrap differs"
    for k in GPU_INPUTS:
        for f in (0.5, 2.0):
            run_light(f"{k} x{f:g}", {k: basev[k] * f})
    for metric in ("O_vs_R", "O_vs_HHH"):
        worst = {}
        for k in GPU_INPUTS:
            e = {f: out["gpu"]["runs"][f"{k} x{f:g}"]["comparisons"][metric]["estimate"] for f in (0.5, 2.0)}
            worst[k] = min(e, key=e.get)
        out["gpu"][f"least_favourable_for_{metric}"] = {k: f"x{f:g}" for k, f in worst.items()}
        tag = "all least favourable to O (" + metric + ")"
        if metric == "O_vs_HHH" and worst == {k: {"x0.5": 0.5, "x2": 2.0}[v] for k, v in
                                             out["gpu"]["least_favourable_for_O_vs_R"].items()}:
            out["gpu"]["runs"][tag] = {"same_as": "all least favourable to O (O_vs_R)"}
            continue
        run_light(tag, {k: basev[k] * f for k, f in worst.items()})
    print("part GPU written", flush=True)

    # ---- NO_E0: main comparisons without EGAD E0
    df0 = df[df.object != "EgadEvalE0"]
    sel0, evl0 = F.split(df0)
    ts0, _, _ = F.build_tree(sel0, "measured", dur_from=df0)
    te0, _, _ = F.build_tree(evl0, "measured", dur_from=df0)
    o0 = df0[(df0.option == "oracle") & (df0.hist_len == 0)]
    of = df0[(df0.option == "oracle") & (df0.hist_len >= 1)]
    r0 = float((o0.otype == "success").mean())
    e_m = float((of.otype == "success").mean())
    out["no_E0"] = {"rows": int(len(df0)), "objects": int(df0.object.nunique()),
                    "hand_placed_initial": [int((o0.otype == "success").sum()), int(len(o0))],
                    "hand_placed_after_failure": [int((of.otype == "success").sum()), int(len(of))]}
    out["no_E0"]["retry"] = {m: F.retry_analysis(df0, m, F.BOOT_B, F.BOOT_SEED + (m == "L")) for m in ("H", "L")}
    save()
    pm = {p: F.analyse_profile(p, ts0, te0, F.E_CEIL, B=F.BOOT_B, full_B=F.FULL_B, be_B=10_000, cf_check="extra300",
                               log=print) for p in ("industrial", "light")}
    out["no_E0"]["ceiling"] = gate_block(pm)
    save()
    pm = {p: F.analyse_profile(p, replace(ts0, edge_first=r0), replace(te0, edge_first=r0), e_m, B=F.BOOT_B,
                               full_B=F.FULL_B, be_B=0, cf_check="extra300", log=print) for p in ("industrial", "light")}
    out["no_E0"]["measured_first_and_post_failure"] = {"edge_first": r0, "edge_e": e_m, **gate_block(pm)}
    save()
    print("post hoc checks (third set) written")


if __name__ == "__main__":
    main()
