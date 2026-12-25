"""Summary tables of step c (results/phase4/c_picks_lost/results_{group}.json). Reporting only; written before the
step-c results were read.
Usage: python -m scripts.phase4.c_summary [--group position]
"""
import argparse
import json
from collections import Counter, defaultdict

import numpy as np

OUT = "results/phase4/c_picks_lost"
METHODS = ("B0", "B1", "B2", "M")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", default="position")
    a = ap.parse_args()
    res = json.load(open(f"{OUT}/results_{a.group}.json"))
    out = {}
    for sname, ps in res["per_setting"].items():
        sp = ps["splits"]
        o = {"summary": ps.get("summary"), "same_data": ps.get("same_data"), "n_splits": len(sp)}
        folds = [f for x in sp for f in x["folds"]]
        o["rival_choice"] = dict(Counter(f["rival"] for f in folds))
        o["fa_adjusted_folds"] = int(sum(f["fa_adjusted"] for f in folds))
        o["fa_scoring_before"] = {m: float(np.mean([f["fa_per_24000_scoring"][m] for f in folds])) for m in ("B1", "B2", "M")}
        o["fa_scoring_after"] = {m: float(np.mean([f["fa_after"][m] for f in folds])) for m in ("B1", "B2", "M")}
        o["fa_after_ratio_max_min"] = [float(max(f["fa_after"].values()) / max(min(f["fa_after"].values()), 1e-9)) for f in folds]
        o["mean_over_folds"] = {m: float(np.mean([f["mean"][m] for f in folds])) for m in METHODS}
        o["right_repair"] = {m: float(np.mean([f["right_repair"][m] for f in folds])) for m in METHODS}
        o["right_cause"] = {m: float(np.mean([f["right_cause"][m] for f in folds])) for m in METHODS}
        o["per_split"] = [{"split": x["split"], "M": x["M"], "rival": x["rival"], "rr_M": x["rr_M"], "rr_rival": x["rr_rival"]} for x in sp]
        cell = defaultdict(list)
        for x in sp:
            for cells in x["cells"]:
                for c in cells:
                    cell[(c["kind"], c["full"], c["ramp"], c["method"])].append(c)
        tab = {}
        for (kind, full, ramp, m), cs in sorted(cell.items(), key=lambda t: (t[0][0], t[0][1], t[0][2])):
            key = f"{kind} {full:g} R{ramp}"
            tab.setdefault(key, {})[m] = {k: float(np.mean([c[k] for c in cs])) for k in ("picks_lost", "recovered", "right_repair", "right_cause")}
        o["cells"] = tab
        by_kind = defaultdict(lambda: defaultdict(list))
        for (kind, full, ramp, m), cs in cell.items():
            by_kind[kind][m] += [c["picks_lost"] for c in cs]
        o["by_kind"] = {k: {m: float(np.mean(v)) for m, v in d.items()} for k, d in by_kind.items()}
        by_ramp = defaultdict(lambda: defaultdict(list))
        for (kind, full, ramp, m), cs in cell.items():
            if kind != "binmove":
                by_ramp[ramp][m] += [c["picks_lost"] for c in cs]
        o["by_ramp"] = {str(r): {m: float(np.mean(v)) for m, v in d.items()} for r, d in sorted(by_ramp.items())}
        out[sname] = o
    json.dump(out, open(f"{OUT}/summary_{a.group}.json", "w"), indent=1)
    for sname, o in out.items():
        print(sname, "summary", json.dumps(o["summary"]))
        print(" same-data", json.dumps(o["same_data"] and {k: o["same_data"][k] for k in ("mean", "rival", "right_repair")}))
        print(" rival choice", o["rival_choice"], "fa adjusted folds", o["fa_adjusted_folds"], "of", 2 * o["n_splits"])
        print(" fa before", {k: round(v, 2) for k, v in o["fa_scoring_before"].items()}, "after", {k: round(v, 2) for k, v in o["fa_scoring_after"].items()},
              "after max/min median", round(float(np.median(o["fa_after_ratio_max_min"])), 2), "max", round(max(o["fa_after_ratio_max_min"]), 2))
        print(" mean", {k: round(v, 1) for k, v in o["mean_over_folds"].items()}, "rr", {k: round(v, 3) for k, v in o["right_repair"].items()},
              "rc", {k: round(v, 3) for k, v in o["right_cause"].items()})
        print(" by kind", {k: {m: round(v, 1) for m, v in d.items()} for k, d in o["by_kind"].items()})
        print(" by ramp", {k: {m: round(v, 1) for m, v in d.items()} for k, d in o["by_ramp"].items()})


if __name__ == "__main__":
    main()
