"""Choose and predict the energy- and network-aware rule from EXISTING pilot data only (owner, 2026-12-24).
No grasp trial; the pilot's measured tree (frozen functions, unchanged) and the shift model of scripts/q4_headroom.py.

The rule (owner's specification), per attempt, by the link state at that attempt and the mode at the item start:
- link up: offload GR-ConvNet
- link down, time-limited mode: GR-ConvNet on the robot (GPU awake)
- link down, battery-limited mode, measured link availability >= theta: GG-CNN2, GPU asleep
- link down, battery-limited mode, availability < theta: GR-ConvNet on the robot, GPU awake
Mode: battery-limited if the battery would run out before the shift ends under the time-limited table (fluid version
of the measured projection). Retry steps are chosen here from the candidate variants below.

Choice (selection half, with a safety margin): theta is the smallest availability on the grid at which the
GG-CNN2 branch's abandonment is at most HHH + 1 point - margin on the selection half, at every availability >= theta,
for 8 h shifts with base figures; margin = 2 x the bootstrap SE (eval half) of (branch - HHH) abandonment,
at least 1 point. Retry variant: the one with the most items on the selection half averaged over the availability
grid with its theta applied (ties: lower theta). A first version chose by items at 95% availability alone; it picked
theta 0.9 over 0.75 on a 0.3% difference, so the criterion was changed before anything was frozen (both reported).
Predictions: on the evaluation half, with cond-bootstrap intervals; plus the version without the availability
condition (comparison only), awake power 3.5-12 W, base 30 W, outages 120 s, loss cases, and the industrial robot.
"""
import argparse
import json
import os

import numpy as np

from scripts import q3_pilot_shift as F
from scripts import q4_headroom as H

UP = {"U1 O-O-O": ("O:H", "O:H", "O:H"), "U3 O-Om-Om": ("O:H", "O:Hm20", "O:Hm20"), "U4 O-O": ("O:H", "O:H", None)}
DL = {"D1 L-L-L": ("L", "L", "L"), "D3 L-Lm-Lm": ("L", "Lm20", "Lm20"), "D4 L-L": ("L", "L", None)}
DH = ("H", "H", "H")
AVAILS = (0.25, 0.35, 0.45, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95)


def setup(td, c):
    R, P = H.tree_rows(td, c["o_penalty"])
    S = H.structure(c, td)
    return R, P, S


def metrics(pol, Q, Pm, c):
    return H.mix_metrics([H.evaluate(pol, Q, Pm)], [1], c)


def rule_tables(up, dl):
    return {"TL": H.fixed_table(up, DH, 1), "BL_L": H.fixed_table(up, dl, 0), "BL_H": H.fixed_table(up, DH, 1)}


def rule_items(tabs, Q, Pm, c, avail, theta):
    """Fluid version of the rule: time-limited table if it lasts the shift, else the battery-limited branch."""
    tl = metrics(tabs["TL"], Q, Pm, c)
    if tl["ends_by"] == "time":
        return tl, "time-limited"
    br = "BL_L" if (theta is None or avail >= theta) else "BL_H"
    return metrics(tabs[br], Q, Pm, c), "battery-limited, " + ("GG-CNN2" if br == "BL_L" else "GR-ConvNet awake")


def _f(m):
    return {"items": m["items"], "abandoned_pct": 100 * m["aband_share"], "energy_per_delivered_j": m["energy_per_delivered_j"],
            "ends_by": m["ends_by"], "latency_over_cap_pct": 100 * m["oc_share"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=400)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_s = F.with_o(F.build_tree(sel, "measured", dur_from=df)[0], "measured")
    td_e = F.with_o(F.build_tree(evl, "measured", dur_from=df)[0], "measured")
    _, sobj = td_e.scene_objects()
    W = F.two_stage_weights(np.random.default_rng(F.BOOT_SEED + 501), sobj, a.boot)
    out = {"note": "EXPLORATORY, from existing pilot data only (no trial): choice of theta and retry steps, and predictions",
           "choice": {}, "predictions": [], "industrial": [], "loss_cases": []}

    # ---- 1. choice on the selection half (8 h, base figures, short outages), margin from the eval-half bootstrap SE
    def at(avail, td, R, P, kw):
        c = H.scenario(avail=avail, **kw)
        S = H.structure(c, td)
        Q, Pm = H.fill(H.stats(R, P, np.ones(len(td.scenes))), S)
        return c, S, Q, Pm
    base = dict(base_w=43.2, idle_w=7.0, shift_h=8.0, outage_s=5.0)
    Rs, Ps = H.tree_rows(td_s)
    Re, Pe = H.tree_rows(td_e)
    ab = {}
    for un, up in UP.items():
        for dn, dl in DL.items():
            for half, td, R, P in (("sel", td_s, Rs, Ps), ("eval", td_e, Re, Pe)):
                for av in AVAILS:
                    c, S, Q, Pm = at(av, td, R, P, base)
                    hhh = metrics(H.HHH_TABLE, Q, Pm, c)
                    m = metrics(H.fixed_table(up, dl, 0), Q, Pm, c)
                    ab[(un, dn, half, av)] = (100 * (m["aband_share"] - hhh["aband_share"]), m["items"], hhh["items"])
    # bootstrap SE of (GG-CNN2 branch - HHH) abandonment on the eval half, at 0.75 availability, per variant
    se = {}
    for un, up in UP.items():
        for dn, dl in DL.items():
            c = H.scenario(avail=0.75, **base)
            S = H.structure(c, td_e)
            d = []
            for w in W:
                Q, Pm = H.fill(H.stats(Re, Pe, w), S)
                d.append(100 * (metrics(H.fixed_table(up, dl, 0), Q, Pm, c)["aband_share"] - metrics(H.HHH_TABLE, Q, Pm, c)["aband_share"]))
            se[(un, dn)] = float(np.std(d, ddof=1))
    cands = []
    for un in UP:
        for dn in DL:
            margin = max(1.0, 2 * se[(un, dn)])
            ok = [av for av in AVAILS if ab[(un, dn, "sel", av)][0] <= 1.0 - margin]
            # theta = smallest grid availability such that every availability >= theta is ok
            theta = None
            for av in AVAILS:
                if all(x in ok for x in AVAILS if x >= av):
                    theta = av
                    break
            items95 = ab[(un, dn, "sel", 0.95)][1]
            mean_items = None
            if theta is not None:
                tabs_c = rule_tables(UP[un], DL[dn])
                vals = []
                for av in AVAILS:
                    c, S, Q, Pm = at(av, td_s, Rs, Ps, base)
                    vals.append(rule_items(tabs_c, Q, Pm, c, av, theta)[0]["items"])
                mean_items = float(np.mean(vals))
            cands.append({"up": un, "down": dn, "margin_pts": margin, "se_pts": se[(un, dn)], "theta": theta,
                          "items_sel_at_95": items95, "mean_items_sel_over_grid": mean_items,
                          "aband_minus_hhh_sel": {str(av): ab[(un, dn, "sel", av)][0] for av in AVAILS},
                          "aband_minus_hhh_eval": {str(av): ab[(un, dn, "eval", av)][0] for av in AVAILS},
                          "no_condition_breaks_cap_below_eval": max([av for av in AVAILS if ab[(un, dn, "eval", av)][0] > 1.0] or [None]) if any(ab[(un, dn, "eval", av)][0] > 1.0 for av in AVAILS) else None})
    feas = [x for x in cands if x["theta"] is not None]
    first = max(feas, key=lambda x: (x["items_sel_at_95"], -x["theta"])) if feas else None
    best = max(feas, key=lambda x: (round(x["mean_items_sel_over_grid"], 1), -x["theta"])) if feas else None
    out["choice"] = {"candidates": cands, "chosen": best, "first_criterion_choice (items at 95% only; superseded)": first}
    json.dump(out, open(os.path.join(a.out, "rule_predictions.json"), "w"), indent=1, default=float)
    if best is None:
        print("no retry variant has a safe availability threshold on the selection half")
        return
    up, dl, theta = UP[best["up"]], DL[best["down"]], best["theta"]
    tabs = rule_tables(up, dl)
    print(f"chosen: up {best['up']}, down {best['down']}, theta {theta}, margin {best['margin_pts']:.2f} pts (SE {best['se_pts']:.2f})", flush=True)

    # ---- 2. predictions on the evaluation half (light robot), with bootstrap intervals for the gain over HHH
    grid = []
    for bw in (43.2, 30.0):
        for iw in (3.5, 7.0, 12.0):
            for sh in (8.0, 4.0):
                for D in (5.0, 120.0):
                    for av in (0.25, 0.50, 0.75, 0.95):
                        grid.append(dict(base_w=bw, idle_w=iw, shift_h=sh, outage_s=D, avail=av))
    for kw in grid:
        F.pause()
        c = H.scenario(**kw)
        S = H.structure(c, td_e)
        Q, Pm = H.fill(H.stats(Re, Pe, np.ones(len(td_e.scenes))), S)
        hhh = metrics(H.HHH_TABLE, Q, Pm, c)
        rm, mode = rule_items(tabs, Q, Pm, c, kw["avail"], theta)
        nm, nmode = rule_items(tabs, Q, Pm, c, kw["avail"], None)          # without the availability condition
        g = []
        for w in W[:200]:
            Qb, Pmb = H.fill(H.stats(Re, Pe, w), S)
            hb = metrics(H.HHH_TABLE, Qb, Pmb, c)["items"]
            g.append(rule_items(tabs, Qb, Pmb, c, kw["avail"], theta)[0]["items"] / hb - 1)
        cap = 100 * hhh["aband_share"] + 1.0
        out["predictions"].append({"scenario": kw, "HHH": _f(hhh), "abandon_cap_pct": cap,
                                   "rule": _f(rm), "rule_mode": mode, "rule_gain_vs_HHH": rm["items"] / hhh["items"] - 1,
                                   "rule_gain_ci95": [float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))],
                                   "rule_meets_cap": bool(100 * rm["aband_share"] <= cap + 1e-9),
                                   "no_condition": _f(nm), "no_condition_mode": nmode,
                                   "no_condition_gain_vs_HHH": nm["items"] / hhh["items"] - 1,
                                   "no_condition_meets_cap": bool(100 * nm["aband_share"] <= cap + 1e-9)})
        json.dump(out, open(os.path.join(a.out, "rule_predictions.json"), "w"), indent=1, default=float)
    print("light predictions written", flush=True)

    # ---- 3. industrial robot (secondary): its GPU cannot sleep; the same tables in the industrial profile
    for sh in (8.0, 4.0):
        for av in (0.25, 0.50, 0.75, 0.95):
            c = H.scenario(avail=av, shift_h=sh)
            s = F.scenario("industrial", shift_h=sh)
            pr = s.profile
            c.update({"P_bg": pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value, "P_mv": pr.p_arm_move_w.value,
                      "lat_l": pr.lat_light_s.value, "lat_h": pr.lat_heavy_s.value, "wake": 0.0, "P_gi": 0.0, "P_gs": 0.0,
                      "inc_h": pr.p_heavy_inc_w.value, "inc_l": pr.p_light_inc_w.value, "inc_r": pr.p_radio_inc_w.value,
                      "E0": s.energy_budget_j, "T": s.shift_s})
            S = H.structure(c, td_e)
            Q, Pm = H.fill(H.stats(Re, Pe, np.ones(len(td_e.scenes))), S)
            hhh = metrics(H.HHH_TABLE, Q, Pm, c)
            rm, mode = rule_items(tabs, Q, Pm, c, av, theta)
            out["industrial"].append({"shift_h": sh, "avail": av, "HHH": _f(hhh), "rule": _f(rm), "rule_mode": mode,
                                      "rule_gain_vs_HHH": rm["items"] / hhh["items"] - 1,
                                      "rule_meets_cap": bool(rm["aband_share"] <= hhh["aband_share"] + 0.01 + 1e-9)})
    # ---- 4. loss cases (light, 8 h and 4 h, availability 0.95 and 0.50)
    loss = {"congested link (upload 1.5 s)": dict(goodput_mbps=0.0185, rtt_s=0.3), "slow link (0.1 Mbps, RTT 0.1 s)": dict(goodput_mbps=0.1, rtt_s=0.1),
            "200 J per upload": dict(up_extra_j=200.0), "50 J per upload": dict(up_extra_j=50.0),
            "compression: O success -5 points": dict(o_penalty=0.05), "compression: O success -10 points": dict(o_penalty=0.10)}
    for name, kw in loss.items():
        for sh in (8.0, 4.0):
            for av in (0.50, 0.95):
                c = H.scenario(avail=av, shift_h=sh, outage_s=5.0, **kw)
                R2, P2 = H.tree_rows(td_e, c["o_penalty"])
                S = H.structure(c, td_e)
                Q, Pm = H.fill(H.stats(R2, P2, np.ones(len(td_e.scenes))), S)
                hhh = metrics(H.HHH_TABLE, Q, Pm, c)
                rm, mode = rule_items(tabs, Q, Pm, c, av, theta)
                out["loss_cases"].append({"case": name, "shift_h": sh, "avail": av, "rule": _f(rm), "rule_mode": mode,
                                          "rule_gain_vs_HHH": rm["items"] / hhh["items"] - 1,
                                          "rule_meets_cap": bool(rm["aband_share"] <= hhh["aband_share"] + 0.01 + 1e-9),
                                          "rule_meets_latency": bool(rm["oc_share"] <= H.CAP_SHARE + 1e-9)})
    json.dump(out, open(os.path.join(a.out, "rule_predictions.json"), "w"), indent=1, default=float)
    print("rule predictions written")


if __name__ == "__main__":
    main()
