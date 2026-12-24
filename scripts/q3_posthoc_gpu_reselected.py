"""POST HOC, descriptive (fifth set, owner 2026-12-24). In the third and fourth sets, policies were held at the
frozen selection (O|H-Hm20, L-L-L, H-H-H). In three of those runs the frozen rule would pick a different R on
the tuning half: the GPU inputs least favourable to O against HHH (R = H-L-Hm20), the 4 h shift (H-L-Hm20) and
the doubled battery (H-H-L). This runs the frozen procedure (analyse_profile: re-selection, cond bootstrap,
closed-form check on 300 extra seeds; ceiling edge model) at those inputs, with O against HHH added as in the
third set, so O can be compared with the R the rule would actually pick.

Usage: python -m scripts.q3_posthoc_gpu_reselected --trials results/q3-pilot/trials \
           --third results/q3-posthoc-offload-e0 --fourth results/q3-posthoc-light-battery \
           --out results/q3-posthoc-gpu-reselected
"""
import argparse
import json
import os

from scripts import q3_pilot_shift as F
from scripts.q3_posthoc_offload_e0 import summ, scn_with     # also adds O_vs_HHH to the comparisons
from scripts.q3_posthoc_light_battery import scn_light

RUNS = [("third", "all least favourable to O (O_vs_HHH)"), ("fourth", "shift x0.5"), ("fourth", "battery x2")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--third", required=True)
    ap.add_argument("--fourth", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    src = {"third": json.load(open(os.path.join(a.third, "posthoc3.json")))["gpu"]["runs"],
           "fourth": json.load(open(os.path.join(a.fourth, "posthoc4.json")))["A"]}
    df = F.load_rows(a.trials, "pilot")
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    out = {"note": "POST HOC, descriptive (fifth set); the frozen analysis 9f8628b is the main result", "runs": {}}
    for which, tag in RUNS:
        vals = dict(src[which][tag]["values"])
        scn = scn_with("light", **vals) if which == "third" else scn_light(vals.pop("shift_h", 8.0), **vals)
        F.pause()
        r = F.analyse_profile("light", td_sel, td_ev, F.E_CEIL, B=F.BOOT_B, full_B=0, be_B=0, scn=scn,
                              cf_check="extra300", log=print)
        s = summ(r)
        s["values"] = src[which][tag]["values"]
        s["from"] = which
        out["runs"][tag] = s
        json.dump(out, open(os.path.join(a.out, "posthoc5.json"), "w"), indent=1, default=float)
    print("post hoc checks (fifth set) written")


if __name__ == "__main__":
    main()
