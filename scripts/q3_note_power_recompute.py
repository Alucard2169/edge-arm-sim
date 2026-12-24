"""POST HOC, descriptive (decision note, owner 2026-12-24): O against HHH and against L-L-L on the light robot,
recomputed with the best-sourced Jetson AGX Orin figures found in the note's search (docs/phase2/decision_note.md),
and with the bounds of what the sources allow. Policies held at the frozen selection (fixed_compare, third set),
plus the R the tuning half would pick. No trial is run.

Figures (W, s): sleep 1.1 (NVIDIA staff forum reply: 64 GB module about 0.35 W, module + carrier about 1.1 W);
awake idle 7 (forum user measurement; one unsourced blog gives 12); inference: total draw in the 30 W mode under
full load measured at 15 W and 23 W by two forum users, so the increment over a 7 W idle is 8 to 16 W (the
model's 23 W is the 30 W budget minus idle); wake 3.5 (Orin Nano forum user, entry plus exit; no AGX figure).

Usage: python -m scripts.q3_note_power_recompute --trials results/q3-pilot/trials --out results/q3-note-power
"""
import argparse
import json
import os

from scripts import q3_pilot_shift as F
from scripts.q3_posthoc_offload_e0 import fixed_compare, scn_with

SIM_SET = ["O|H-Hm20", "L-L-L", "H-H-H", "O|H-H-H", "EaOEE|H-H", "Eall2|L"]
PAIRS = {"O_vs_R": (0, 1), "O_vs_HHH": (0, 2), "OHHH_vs_HHH": (3, 2), "R_vs_HHH": (1, 2)}
RUNS = {
    "model values (23 W inference)": {},
    "best-sourced: idle 7, sleep 1.1, inference +16, wake 3.5": dict(p_heavy_inc_w=16.0),
    "low inference: idle 7, inference +8": dict(p_heavy_inc_w=8.0),
    "high idle (unsourced blog): idle 12, inference +16": dict(p_gpu_idle_w=12.0, p_heavy_inc_w=16.0),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    out = {"note": "POST HOC, descriptive; decision-note power recompute; the frozen analysis 9f8628b is the main result",
           "runs": {}}
    for tag, vals in RUNS.items():
        F.pause()
        s = fixed_compare(scn_with("light", **vals), td_sel, td_ev, SIM_SET, PAIRS)
        s["values"] = vals
        out["runs"][tag] = s
        json.dump(out, open(os.path.join(a.out, "power_recompute.json"), "w"), indent=1, default=float)
        print(f"  {tag}: O_vs_HHH {s['comparisons']['O_vs_HHH']['estimate']:+.3f} O_vs_R {s['comparisons']['O_vs_R']['estimate']:+.3f} "
              f"R picked {s['tuning_half_selected_R']}", flush=True)
    print("power recompute written")


if __name__ == "__main__":
    main()
