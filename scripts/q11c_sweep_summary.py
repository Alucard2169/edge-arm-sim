"""POST HOC: headline table across the arm-speed sweep B(k), k = 0.64, 1, 1.5, 2, 2.571, beside frozen model A.
Reads results/q11-time-check/model_<name>.json (written by scripts/q11b_model_B_full.py; the first run's combined
model_B_full.json is split into model_A.json and model_B1.json). Writes sweep_summary.json and sweep_tables.md.
For each headline it applies the frozen reading (the pre-registered test or wording rule) at every k and states
whether that reading holds across the whole range."""
from __future__ import annotations

import json
import os

OUT = "results/q11-time-check"
MODELS = ["A", "B0.64", "B1", "B1.5", "B2", "B2.571"]
SWEEP = MODELS[1:]
P2KEY = "main (7 W awake, 1.1 W asleep, 3.5 s wake, 0.5 s sleep entry)"
AVS = ("0.5", "0.75", "0.95")


def split_first_run():
    f = os.path.join(OUT, "model_B_full.json")
    if os.path.exists(f) and not os.path.exists(os.path.join(OUT, "model_A.json")):
        r = json.load(open(f))
        a = dict(r["models"]["A"], k=None, scale=r["scale"], reproduces_frozen=r["model_A_reproduces_frozen"],
                 reproduces_frozen_all=r["model_A_reproduces_frozen_all"])
        b = dict(r["models"]["B"], k=1.0, scale=r["scale"],
                 definition="SUPERSEDED: earlier B(1), whole attempt duration / 2.571, success arm-moving = duration")
        json.dump(a, open(os.path.join(OUT, "model_A.json"), "w"), indent=1)
        json.dump(b, open(os.path.join(OUT, "model_B1_superseded.json"), "w"), indent=1)
        os.remove(f)


def g(est, ci):
    return {"estimate": est, "ci95": ci}


def headlines(r):
    t = r["main"]["tests"]
    h = {}
    for rn in ("light", "industrial"):
        x = t[f"T1-{rn}"]
        h[f"camera fix e vs a, {rn}"] = dict(g(x["estimate"], x["ci95_objects_resampled"]), passes=x["passes_3pct_test"],
                                              ci95_conditional=x["ci95_conditional"], holm_rejected=x["holm"]["rejected"])
    p = t["T2-light"]["parts"]
    h["offload vs awake, light"] = dict(g(p["O vs e"]["estimate"], p["O vs e"]["ci95_objects_resampled"]),
                                        passes=t["T2-light"]["passes_3pct_test"])
    h["offload vs L, light"] = g(p["O vs L"]["estimate"], p["O vs L"]["ci95_objects_resampled"])
    ind = r["main"]["T2_industrial_descriptive"]["O vs e"]
    h["offload vs awake, industrial"] = g(ind["estimate"], ind["ci95_objects_resampled"])
    pw = r["main"]["O_vs_e_prewake_light"]
    h["offload vs pre-wake (frozen foresight), light"] = dict(g(pw["estimate"], pw["ci95_objects_resampled"]), reading=pw["reading"])
    s = r["spec_prewake"]["O_vs_e_prewake_spec:gain"]
    h["offload vs pre-wake (cap-compliant retries), light"] = dict(g(s["estimate"], s["ci95_objects_resampled"]),
                                                                   reading=reading(s["estimate"], s["ci95_objects_resampled"]))
    p2 = r["posthoc"]["P2_prewake_vs_awake"][P2KEY]
    h["pre-wake (frozen foresight) vs awake, light"] = g(p2["estimate"], p2["ci95_objects_resampled"])
    s2 = r["spec_prewake"]["e_prewake_spec_vs_e_awake:gain"]
    h["pre-wake (cap-compliant retries) vs awake, light"] = g(s2["estimate"], s2["ci95_objects_resampled"])
    for rn in ("light", "industrial"):
        ru = r["rule"][rn]
        for A in AVS:
            iv = ru["intervals_8h_5s"][f"{A}:rule_vs_best_fixed"]
            h[f"rule vs best fixed, {rn}, availability {A}"] = dict(g(iv["estimate"], iv["ci95_objects_resampled"]),
                                                                    best_fixed=ru["outage 5 s, 8 h"][A]["best_fixed"], theta=ru["theta"])
    return h


def reading(est, ci):
    return ("offloading's gain depends on the on-robot GPU staying awake" if (est < 0.03 or ci[0] <= 0) else
            "offloading gains at least 3% over e with pre-wake, with an interval above 0")


def holds(name, hA, hk):
    """The frozen reading of each headline, applied at one k."""
    if name.startswith("camera fix"):
        return hk["passes"] == hA["passes"]
    if name == "offload vs awake, light":
        return hk["passes"] == hA["passes"]
    if name.startswith("offload vs pre-wake"):
        return hk["reading"] == hA["reading"]
    if name == "offload vs awake, industrial":
        return (hk["ci95"][0] <= 0 <= hk["ci95"][1]) == (hA["ci95"][0] <= 0 <= hA["ci95"][1])
    if name.startswith("pre-wake"):
        return (hk["ci95"][0] > 0) == (hA["ci95"][0] > 0)
    if name.startswith("rule vs best fixed"):
        sign = lambda c: "below 0" if c[1] < 0 else ("above 0" if c[0] > 0 else "includes 0")   # noqa: E731
        return sign(hk["ci95"]) == sign(hA["ci95"])
    if name == "offload vs L, light":
        return (hk["ci95"][0] > 0) == (hA["ci95"][0] > 0)
    return None


def pct(x):
    return f"{100 * x:+.1f}%"


def main():
    split_first_run()
    R = {m: json.load(open(os.path.join(OUT, f"model_{m}.json"))) for m in MODELS if os.path.exists(os.path.join(OUT, f"model_{m}.json"))}
    H = {m: headlines(r) for m, r in R.items()}
    summ = {"models": list(H), "headlines": {}}
    for name, hA in H["A"].items():
        row = {"A": hA}
        for m in SWEEP:
            if m in H:
                row[m] = dict(H[m][name], holds=holds(name, hA, H[m][name]))
        row["holds_across_sweep"] = all(row[m]["holds"] for m in SWEEP if m in row)
        summ["headlines"][name] = row
    summ["holm_tests"] = {m: {n: {"estimate": v.get("estimate"), "passes": v["passes_3pct_test"], "holm": v["holm"]}
                              for n, v in R[m]["main"]["tests"].items()} for m in R}
    summ["model_A_reproduces_frozen_all"] = R["A"].get("reproduces_frozen_all")
    summ["durations"] = {m: {"t_type": r["t_type"], "mv_type": r["mv_type"]} for m, r in R.items()}
    json.dump(summ, open(os.path.join(OUT, "sweep_summary.json"), "w"), indent=1)
    cols = [m for m in MODELS if m in H]
    lines = ["| Headline | " + " | ".join("A (frozen)" if m == "A" else f"B(k = {m[1:]})" for m in cols) + " | Frozen reading holds across k? |",
             "|---|" + "---|" * (len(cols) + 1)]
    for name, row in summ["headlines"].items():
        cells = []
        for m in cols:
            v = row[m]
            cell = f"{pct(v['estimate'])} ({pct(v['ci95'][0])}, {pct(v['ci95'][1])})"
            if "passes" in v and name.startswith(("camera", "offload vs awake, light")):
                cell += " pass" if v["passes"] else " **fail**"
            if m != "A" and v.get("holds") is False:
                cell = "**" + cell + "**"
            cells.append(cell)
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {'yes' if row['holds_across_sweep'] else '**no**'} |")
    open(os.path.join(OUT, "sweep_tables.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
