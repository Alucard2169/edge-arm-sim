"""POST HOC, descriptive checks, fourth set (owner, 2026-12-24; extends item 3 of the third set). Not pre-registered;
the frozen analysis 9f8628b stays the main result.

Light robot, policies fixed at the frozen selection (O|H-Hm20, L-L-L, H-H-H) plus O|H-H-H; ceiling edge model
(the four policies do not use it).
A. One at a time, half and double, with the frozen cond-bootstrap intervals (fixed_compare from the third set):
   base draw (p_base_w, 43.2 W), battery capacity (216 Wh), shift length (8 h), and the GG-CNN2 burst
   (p_light_inc_w, 20 W). For each run and policy: the share of evaluation shifts that end because the battery
   is empty, and the share that end at the shift limit.
B. Where O's gain over HHH, and over R (L-L-L), crosses 3% as base draw, battery capacity and shift length vary:
   simulator point estimates on the 30 evaluation shift seeds over a grid, then bisection (8 steps) at each
   grid interval where the gain crosses 3%.
The shift model has one battery charge per shift: no recharging during the shift (sim/scene_tree.py:335 ends a
run when time reaches the shift or energy reaches the budget; the closed form uses min(T / time, E0 / energy)).

Usage: python -m scripts.q3_posthoc_light_battery --trials results/q3-pilot/trials --frozen results/q3-analysis-9f8628b \
           --out results/q3-posthoc-light-battery
"""
import argparse
import json
import os
from dataclasses import replace

import numpy as np

from scripts import q3_pilot_shift as F
from scripts.q3_posthoc_offload_e0 import fixed_compare
from sim.params import with_values
from sim.scene_tree import find

WH = 3600.0
FIXED = ["O|H-Hm20", "L-L-L", "H-H-H", "O|H-H-H"]
SIM_SET = FIXED + ["EaOEE|H-H", "Eall2|L"]          # same simulated set as the third set's GPU part
PAIRS = {"O_vs_R": (0, 1), "O_vs_HHH": (0, 2), "OHHH_vs_HHH": (3, 2), "R_vs_HHH": (1, 2)}


def scn_light(shift_h=8.0, **vals):
    s = F.scenario("light", shift_h=shift_h)
    return replace(s, profile=with_values(s.profile, **vals)) if vals else s


def point(scn, td_ev, names=FIXED[:3]):
    """Simulator point estimates on the evaluation shift seeds, and how each policy's shifts end."""
    pols, _ = F.families()
    rp = [pols[find(pols, n)] for n in names]
    ev = list(F.EVAL_SHIFT[:30])
    res, m = F.run_sim(scn, F.with_o(td_ev, "measured"), rp, ev, F.E_CEIL, F.make_world(scn, ev))
    out = {}
    for k, n in enumerate(names):
        sel = res["policy_index"] == k
        t, e = res["end_time_s"][sel], res["energy_j"][sel]
        out[n] = {"items": float(m["n_delivered"][k]), "end_time_h": float(t.mean() / 3600),
                  "share_battery": float(np.mean(e >= scn.energy_budget_j - 1e-6)),
                  "share_time": float(np.mean(t >= scn.shift_s - 1e-6))}
    g = {"O_vs_HHH": out[names[0]]["items"] / out[names[2]]["items"] - 1,
         "O_vs_R": out[names[0]]["items"] / out[names[1]]["items"] - 1}
    return out, g


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, "posthoc4.json")
    frozen = json.load(open(os.path.join(a.frozen, "report.json")))
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    lp = F.scenario("light").profile
    base = {"p_base_w": lp.p_base_w.value, "capacity_j": lp.capacity_j.value, "shift_h": 8.0,
            "p_light_inc_w": lp.p_light_inc_w.value}
    out = {"note": "POST HOC, descriptive (fourth set); the frozen analysis 9f8628b is the main result",
           "base_values": {**base, "capacity_wh": base["capacity_j"] / WH},
           "sources": {k: {"label": getattr(lp, k).label, "source": getattr(lp, k).source}
                       for k in ("p_base_w", "capacity_j", "p_light_inc_w")},
           "recharging": "not modelled: one battery charge per shift (sim/scene_tree.py:335, :562; sim/shift.py:28)",
           "A": {}, "B": {}}

    def save():
        json.dump(out, open(path, "w"), indent=1, default=float)

    # ---- A: half and double with intervals
    def run_a(tag, shift_h=8.0, **vals):
        F.pause()
        scn = scn_light(shift_h, **vals)
        s = fixed_compare(scn, td_sel, td_ev, SIM_SET, PAIRS)
        s["ends"], _ = point(scn, td_ev, FIXED)
        s["values"] = {"shift_h": shift_h, **vals}
        out["A"][tag] = s
        save()
        print(f"  A {tag}: O_vs_R {s['comparisons']['O_vs_R']['estimate']:+.3f} "
              f"O_vs_HHH {s['comparisons']['O_vs_HHH']['estimate']:+.3f}", flush=True)
    run_a("base values")
    fz = frozen["profiles"]["light"]["comparisons"]["O_vs_R"]
    assert np.allclose(out["A"]["base values"]["comparisons"]["O_vs_R"]["ci95_corrected"], fz["ci95_corrected"])
    for f in (0.5, 2.0):
        run_a(f"base draw x{f:g}", p_base_w=base["p_base_w"] * f)
        run_a(f"battery x{f:g}", capacity_j=base["capacity_j"] * f)
        run_a(f"shift x{f:g}", shift_h=8.0 * f)
        run_a(f"GG-CNN2 burst x{f:g}", p_light_inc_w=base["p_light_inc_w"] * f)

    # ---- B: 3% crossings
    grids = {"p_base_w": [5, 10, 15, 20, 25, 30, 35, 40, 43.2, 50, 60, 70, 80, 100, 125, 150, 200, 300, 400],
             "capacity_wh": [25, 50, 75, 100, 125, 150, 175, 216, 250, 300, 350, 400, 500, 600, 800, 1000, 1500, 2000],
             "shift_h": [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.25, 4.5, 4.75, 5, 5.5, 6, 7, 8, 10, 12, 16, 24]}

    def scn_for(param, x):
        if param == "p_base_w":
            return scn_light(p_base_w=float(x))
        if param == "capacity_wh":
            return scn_light(capacity_j=float(x) * WH)
        return scn_light(shift_h=float(x))

    for param, grid in grids.items():
        rows = []
        for x in grid:
            F.pause()
            ends, g = point(scn_for(param, x), td_ev)
            rows.append({"x": x, **g, "ends": ends})
        cross = {}
        for metric in ("O_vs_HHH", "O_vs_R"):
            cr = []
            for i in range(len(rows) - 1):
                g0, g1 = rows[i][metric] - 0.03, rows[i + 1][metric] - 0.03
                if g0 == 0 or g0 * g1 < 0:
                    lo, hi, glo = rows[i]["x"], rows[i + 1]["x"], g0
                    for _ in range(8):
                        mid = (lo + hi) / 2
                        F.pause()
                        _, gm = point(scn_for(param, mid), td_ev)
                        if (gm[metric] - 0.03) * glo > 0:
                            lo, glo = mid, gm[metric] - 0.03
                        else:
                            hi = mid
                    cr.append({"at": (lo + hi) / 2, "between_grid": [rows[i]["x"], rows[i + 1]["x"]],
                               "gain_below_3pct_side": "lower" if rows[i][metric] < 0.03 else "higher"})
            cross[metric] = cr
        out["B"][param] = {"grid": rows, "crossings_3pct": cross,
                           "range": [grid[0], grid[-1]]}
        save()
        print(f"  B {param}: {cross}", flush=True)
    print("post hoc checks (fourth set) written")


if __name__ == "__main__":
    main()
