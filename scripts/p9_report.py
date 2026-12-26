"""PHASE 9, Part 2: readings, leave-one-object-out flags, tables and figures from results/p9-part2 (no new computation
beyond reading the saved bootstrap summaries). Usage: python -m scripts.p9_report [--recheck-list]
Q1 readings follow the owner's abandonment rule (docs/phase9/part1_plan.md section 11, post hoc): a comparison holds at a
target only if its gain at equal abandonment (a side above the cap mixed down to it) meets its bar.
Output: results/p9-part2/summary.json, tables.md, fig_q1.png, fig_q2.png
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import numpy as np

from scripts.p9_part1 import TARGETS

D = "results/p9-part2"
MODELS = ("B1", "A", "B0.64", "B2.571")
MLAB = {"B1": "B(1), main", "A": "A (frozen)", "B0.64": "B(0.64)", "B2.571": "B(2.571)"}
AV = ("0.5", "0.75", "0.95")
PAIRS = {"light: offload vs always awake (O vs e)": ("bar", "light:O_vs_e"),
         "light: offload vs GG-CNN2 (O vs L)": ("bar", "light:O_vs_L"),
         "light: offload vs pre-wake, cap-compliant": ("bar", "light:O_vs_e_prewake_spec"),
         "light: offload vs pre-wake, retries foreseen": ("bar", "light:O_vs_e_prewake"),
         "light: pre-wake (cap-compliant) vs always awake": ("bar", "light:e_prewake_spec_vs_e_awake"),
         "industrial: offload vs on-robot (O vs e)": ("null", "industrial:O_vs_e")}


def ec(x):
    return x["estimate"], x["ci95_objects_resampled"][0], x["ci95_objects_resampled"][1]


def comparisons(ra):
    """name -> dict(kind, gain, eq (equal-abandonment gain), abx, aby, cap, exx, exy, mixx, mixy) from a q1_aband file."""
    out = {}
    blocks = [(n, k, ra["main"], key) for n, (k, key) in PAIRS.items()]
    rb = dict(ra["rule"])
    rb.update(ra.get("rule_gr_convnet_only", {}))
    for rn in ("light", "industrial"):
        for A in AV:
            key = f"{rn}:{A}:rule_vs_best_gr_convnet_only"
            if f"{key}:gain" in rb:
                blocks.append((f"{rn}: rule vs best GR-ConvNet-only fixed, availability {A}", "rule", rb, key))
    for rn in ("light", "industrial"):
        for A in AV:
            key = f"{rn}:{A}:rule_vs_best_fixed"
            if f"{key}:gain" in rb:
                blocks.append((f"{rn}: SENSITIVITY rule vs best fixed incl. switch to GG-CNN2 (assumes GG-CNN2 after a "
                               f"GR-ConvNet failure performs as after its own failures, unmeasured), availability {A}", "rule", rb, key))
    for n, k, b, key in blocks:
        out[n] = {"kind": k, "gain": ec(b[f"{key}:gain"]), "eq": ec(b[f"{key}:gain_equal_abandonment"]),
                  "abx": ec(b[f"{key}:aband_x"]), "aby": ec(b[f"{key}:aband_y"]), "cap": ec(b[f"{key}:cap"]),
                  "exx": ec(b[f"{key}:excess_x"]), "exy": ec(b[f"{key}:excess_y"]),
                  "mixx": b[f"{key}:mix_share_x"]["estimate"], "mixy": b[f"{key}:mix_share_y"]["estimate"]}
    return out


def category(kind, e):
    est, lo, hi = e
    if kind == "bar":
        if est >= 0.03 and lo > 0:
            return "holds: 3% or more at equal abandonment"
        if lo > 0:
            return "gain below the bar"
        return "loss" if hi < 0 else "no clear difference"
    if lo > 0:
        return "gain"
    return "loss" if hi < 0 else "no clear difference"


def fmt(e):
    return f"{100 * e[0]:+.1f}% ({100 * e[1]:+.1f}, {100 * e[2]:+.1f})"


def fpt(e):
    return f"{100 * e[0]:+.2f} pt ({100 * e[1]:+.2f}, {100 * e[2]:+.2f})"


def load(kind):
    res = {}
    for m in MODELS:
        for t in TARGETS:
            f = os.path.join(D, kind, f"{m}_{t}.json")
            if os.path.exists(f):
                res[(m, t)] = json.load(open(f))
    return res


def readings(ab):
    rd = {}
    for (m, t), r in ab.items():
        c = comparisons(r)
        for n, v in c.items():
            v["cat"] = category(v["kind"], v["eq"])
            v["cat_unmixed"] = category(v["kind"], v["gain"])
            exceeds = [s for s in ("x", "y") if v[f"ex{s}"][0] > 0]
            v["exceeds"] = exceeds
            v["flip_robust"] = {s: ("holds with its interval" if v[f"ex{s}"][1] > 0 else "not established (interval includes 0)")
                                for s in exceeds}
        rd[(m, t)] = c
    changes = {}
    for m in MODELS:
        if (m, 0.8) not in rd:
            continue
        for n, v in rd[(m, 0.8)].items():
            ch = [{"target": t, "category": rd[(m, t)][n]["cat"], "eq": rd[(m, t)][n]["eq"][0],
                   "sign_change": bool(np.sign(rd[(m, t)][n]["eq"][0]) != np.sign(v["eq"][0]))}
                  for t in TARGETS if (m, t) in rd and n in rd[(m, t)]
                  and (rd[(m, t)][n]["cat"] != v["cat"] or np.sign(rd[(m, t)][n]["eq"][0]) != np.sign(v["eq"][0]))]
            changes[f"{m} | {n}"] = {"at_0.80": v["cat"], "changes": ch}
    return rd, changes


def loo(rd):
    """Leave-one-object-out flips (B(1)). Rule rows use B = 2,000 in the screen and in the main run alike, so their screen
    result is final. Rows from the main bootstrap (B = 50,000 in the main run) are rechecked at full B where the category
    changes; near-boundary cases without a change are not rechecked (screen Monte Carlo error about +-0.2 points)."""
    out, recheck, n_files = {}, [], 0
    for f in sorted(glob.glob(os.path.join(D, "q1_aband", "loo", "B1_*.json"))):
        n_files += 1
        r = json.load(open(f))
        t, o = r["target"], r["left_out"]
        rc = os.path.join(D, "q1_aband", "loo_recheck", f"B1_{t}_{o}.json")
        src = json.load(open(rc)) if os.path.exists(rc) else r
        for n, v in comparisons(src).items():
            full = rd.get(("B1", t), {}).get(n)
            if full is None:
                continue
            cat = category(v["kind"], v["eq"])
            if cat != full["cat"]:
                if v["kind"] != "rule" and not os.path.exists(rc):
                    recheck.append(f"{t}:{o}")
                out.setdefault(f"{t} | {n}", []).append({"object": o, "category": cat, "eq": v["eq"],
                                                          "B": ("2,000 (as the main run)" if v["kind"] == "rule"
                                                                else "50,000 (rechecked)" if os.path.exists(rc) else "screen 2,000")})
    return out, sorted(set(recheck)), n_files


def load_q2():
    f = os.path.join(D, "q2", "q2.json")
    return json.load(open(f)) if os.path.exists(f) else None


def fig_q1(rd, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = ["light: offload vs always awake (O vs e)", "light: offload vs GG-CNN2 (O vs L)", "light: offload vs pre-wake, cap-compliant",
             "light: offload vs pre-wake, retries foreseen", "light: pre-wake (cap-compliant) vs always awake",
             "light: rule vs best GR-ConvNet-only fixed, availability 0.75", "industrial: offload vs on-robot (O vs e)",
             "industrial: rule vs best GR-ConvNet-only fixed, availability 0.75"]
    col = {"B1": "#257de0", "A": "#f47230", "B0.64": "#00b894", "B2.571": "#6a4ce2"}
    fig, axs = plt.subplots(2, 4, figsize=(16, 6.8), sharex=True)
    for ax, n in zip(axs.flat, names):
        for m in MODELS:
            pts = [(rd[(m, t)][n], t) for t in TARGETS if (m, t) in rd and n in rd[(m, t)]]
            if not pts:
                continue
            x = [t for _, t in pts]
            y = [100 * v["eq"][0] for v, _ in pts]
            if m == "B1":
                ax.fill_between(x, [100 * v["eq"][1] for v, _ in pts], [100 * v["eq"][2] for v, _ in pts], color=col[m], alpha=0.15, lw=0)
                ax.plot(x, y, color=col[m], lw=2, marker="o", ms=4, label=MLAB[m] + ", equal abandonment", zorder=3)
                yu = [100 * v["gain"][0] for v, _ in pts]
                if any(abs(a - b) > 1e-9 for a, b in zip(y, yu)):
                    ax.plot(x, yu, color=col[m], lw=1, ls="--", label="B(1), before equalising abandonment", zorder=2)
            else:
                ax.plot(x, y, color=col[m], lw=1.2, marker="o", ms=3, label=MLAB[m] + ", equal abandonment", alpha=0.9)
        ax.axhline(0, color="#666666", lw=0.8)
        if "rule" not in n and "industrial" not in n:
            ax.axhline(3, color="#666666", lw=0.8, ls=":")
            ax.text(0.99, 3, " 3% bar", fontsize=7, color="#666666", ha="right", va="bottom", transform=ax.get_yaxis_transform())
        ax.set_title(n.replace("light: ", "Light: ").replace("industrial: ", "Industrial: ")
                     .replace("best GR-ConvNet-only fixed, availability", "best GR-ConvNet-only, availability"), fontsize=9, loc="left")
        ax.grid(axis="y", color="#e6e6e6", lw=0.6)
        for s_ in ("top", "right"):
            ax.spines[s_].set_visible(False)
        ax.tick_params(labelsize=8)
    for ax in axs[1]:
        ax.set_xlabel("Target mean first-grasp success (GR-ConvNet)", fontsize=8)
    for ax in axs[:, 0]:
        ax.set_ylabel("Gain in items per shift (%)", fontsize=8)
    axs[0, 0].invert_xaxis()
    hl = {}
    for ax in axs.flat:
        for h, l_ in zip(*ax.get_legend_handles_labels()):
            hl.setdefault(l_, h)
    fig.legend(list(hl.values()), list(hl.keys()), loc="lower center", ncol=5, fontsize=8, frameon=False)
    fig.suptitle("Q1: phase-2 comparisons as the object mix gets harder, at equal abandonment "
                 "(band: 95% interval for B(1), objects resampled)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 1, 0.96))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def fig_q2(q2, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ts = [float(t) for t in q2["targets"]]
    T = list(q2["targets"].values())
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    ax = axs[0]
    for key, lab, c, lw, dx in (("light:bound_vs_best_fixed_capped:gain", "Light robot", "#257de0", 2, 0.004),
                                ("industrial:bound_vs_best_fixed_capped:gain", "Industrial robot", "#f47230", 1.2, -0.004)):
        y = np.array([100 * v["estimates"][key]["estimate"] for v in T])
        lo = np.array([100 * v["estimates"][key]["ci95"][0] for v in T])
        hi = np.array([100 * v["estimates"][key]["ci95"][1] for v in T])
        ax.errorbar(np.add(ts, dx), y, yerr=[y - lo, hi - y], color=c, lw=lw, marker="o", ms=5, capsize=3, label=lab)
    ax.axhline(0, color="#666666", lw=0.8)
    ax.axhline(5, color="#666666", lw=0.8, ls=":")
    ax.text(0.95, 5.3, "5%", fontsize=7, color="#666666")
    ax.set_title("UPPER BOUND: perfect retry vs best fixed rule (within the cap)", fontsize=9, loc="left")
    ax.set_ylabel("Gain in items per shift (%)", fontsize=8)
    ax.legend(fontsize=7, frameon=False, loc="upper left")
    ax = axs[1]
    for key, lab, c, lw, dx in (("e:attempt2_success", "Attempt 2 after a first failure", "#257de0", 2, 0.004),
                                ("e:attempt3_success", "Attempt 3 after two failures", "#00b894", 1.2, -0.004)):
        y = np.array([100 * v["estimates"][key]["estimate"] for v in T])
        lo = np.array([100 * v["estimates"][key]["ci95"][0] for v in T])
        hi = np.array([100 * v["estimates"][key]["ci95"][1] for v in T])
        ax.errorbar(np.add(ts, dx), y, yerr=[y - lo, hi - y], color=c, lw=lw, marker="o", ms=5, capsize=3, label=lab)
    ax.set_ylim(0, 100)
    ax.set_title("Clustering check: GR-ConvNet retry success (weighted)", fontsize=9, loc="left")
    ax.set_ylabel("Success (%)", fontsize=8)
    ax.legend(fontsize=7, frameon=False, loc="upper right")
    for ax in axs:
        ax.invert_xaxis()
        ax.set_xlabel("Target mean first-grasp success (GR-ConvNet)", fontsize=8)
        ax.grid(axis="y", color="#e6e6e6", lw=0.6)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=8)
    fig.suptitle("Q2, descriptive only (B(1); 95% intervals, objects resampled, B = 2,000)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=130)
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--recheck-list", action="store_true", help="print the Q1 leave-one-out cases to recheck at full B")
    a = ap.parse_args()
    q1 = load("q1")
    ab = load("q1_aband")
    rd, changes = readings(ab)
    lo_, recheck, nloo = loo(rd)
    if a.recheck_list:
        print(",".join(recheck))
        return
    q2 = load_q2()
    flips = {f"{m} | {t} | {n}": {"side": s, "excess": rd[(m, t)][n][f"ex{s}"], "reading": rd[(m, t)][n]["flip_robust"][s]}
             for (m, t), c in rd.items() for n, v in c.items() for s in v["exceeds"]}
    summ = {"q1_changes_vs_0.80": changes, "q1_cap_exceedances": flips, "q1_loo_flips": lo_,
            "q1_loo_recheck_pending": recheck, "q1_loo_files": nloo}
    json.dump(summ, open(os.path.join(D, "summary.json"), "w"), indent=1, default=float)
    L = ["# Phase 9 Part 2 tables (generated by scripts/p9_report.py)", "",
         "Q1 readings use the gain at equal abandonment (owner's rule, post hoc): a side above the cap is mixed in time "
         "shares with the policy that defines the cap just enough to meet it.", ""]
    for m in MODELS:
        if not any((m, t) in rd for t in TARGETS):
            continue
        L += [f"## Q1, model {MLAB[m]}: gain at equal abandonment (before equalising, where different)", "",
              "| Comparison | " + " | ".join(f"{t:.2f}" for t in TARGETS) + " |", "|---|" + "---|" * len(TARGETS)]
        for n in rd[(m, 0.8)]:
            cells = []
            for t in TARGETS:
                v = rd.get((m, t), {}).get(n)
                if not v:
                    cells.append("—")
                    continue
                extra = f" [before: {fmt(v['gain'])}]" if abs(v["gain"][0] - v["eq"][0]) > 1e-12 else ""
                cells.append(f"{fmt(v['eq'])}; {v['cat']}{extra}")
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        r0 = [q1[(m, t)] for t in TARGETS if (m, t) in q1]
        L.append("| θ_rule (light / industrial) | " + " | ".join(f"{r['rule']['light']['theta']} / {r['rule']['industrial']['theta']}" for r in r0) + " |")
        L.append("| best fixed, light, 0.75 (GR-ConvNet only / incl. GG-CNN2 switch) | " + " | ".join(
            f"{ab[(m, t)].get('rule_best_fixed', {}).get('light:0.75:rule_vs_best_gr_convnet_only', '?')} / {q1[(m, t)]['rule']['light']['outage 5 s, 8 h']['0.75']['best_fixed']}"
            for t in TARGETS if (m, t) in q1 and (m, t) in ab) + " |")
        L += [""]
    for m in MODELS:
        if (m, 0.8) not in rd:
            continue
        L += [f"## Abandonment against the cap, model {MLAB[m]}", "",
              "Each cell: X / Y abandonment; cap; excess of X over the cap (95% interval); share of time mixed to meet it.", "",
              "| Comparison | " + " | ".join(f"{t:.2f}" for t in TARGETS) + " |", "|---|" + "---|" * len(TARGETS)]
        for n in rd[(m, 0.8)]:
            cells = []
            for t in TARGETS:
                v = rd.get((m, t), {}).get(n)
                if not v:
                    cells.append("—")
                    continue
                cell = (f"{100 * v['abx'][0]:.1f}% / {100 * v['aby'][0]:.1f}%; cap {100 * v['cap'][0]:.1f}%; "
                        f"excess X {fpt(v['exx'])}")
                if v["kind"] == "rule":
                    cell += f"; excess Y {fpt(v['exy'])}"
                if v["mixx"] > 0 or v["mixy"] > 0:
                    cell += f"; mixed {100 * max(v['mixx'], v['mixy']):.0f}%"
                cells.append(cell)
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        L += [""]
    if ("B1", 0.8) in ab:
        L += ["## What drives abandonment (weighted share of items abandoned, each arm on its own rows, 3 attempts)", "",
              "| Target | Arm | Lost at attempt 1 | Lost at attempt 2 | Lost at attempt 3 | Three failures | Total |", "|---|---|---|---|---|---|---|"]
        for t in TARGETS:
            dv = ab[("B1", t)]["drivers"]
            for arm in ("e", "O", "L"):
                x = dv[arm]
                L.append(f"| {t:.2f} | {arm} | {100 * x['lost_attempt1']:.1f}% | {100 * x['lost_attempt2']:.1f}% | "
                         f"{100 * x['lost_attempt3']:.1f}% | {100 * x['three_failures']:.1f}% | {100 * x['total']:.1f}% |")
        L += ["", "| Target | Objects contributing most to O − e abandonment (points of total) | to O − L |", "|---|---|---|"]
        for t in TARGETS:
            dv = ab[("B1", t)]["drivers"]
            L.append(f"| {t:.2f} | " + ", ".join(f"{o} {100 * x:+.2f}" for o, x in dv["top_contributors_O_minus_e"]) + " | "
                     + ", ".join(f"{o} {100 * x:+.2f}" for o, x in dv["top_contributors_O_minus_L"]) + " |")
        L += [""]
    if ("B1", 0.8) in q1:
        L += ["## Clustering check (arm e; does not depend on the time model)", "",
              "| Target | Attempt-2 success after a first failure | Attempt-3 success after two failures |", "|---|---|---|"]
        for t in TARGETS:
            if ("B1", t) in q1:
                m_ = q1[("B1", t)]["main"]
                pc = lambda e: f"{100 * e[0]:.1f}% ({100 * e[1]:.1f}, {100 * e[2]:.1f})"     # noqa: E731
                L.append(f"| {t:.2f} | {pc(ec(m_['cluster:e_attempt2_success']))} | {pc(ec(m_['cluster:e_attempt3_success']))} |")
        L += [""]
    if q2:
        g = lambda d: f"{100 * d['estimate']:+.1f}% ({100 * d['ci95'][0]:+.1f}, {100 * d['ci95'][1]:+.1f})"   # noqa: E731
        p = lambda d: f"{100 * d['estimate']:.1f}% ({100 * d['ci95'][0]:.1f}, {100 * d['ci95'][1]:.1f})"     # noqa: E731
        L += ["## Q2, descriptive only", "",
              "| Target | Effective objects | Items reaching attempt 2 | Attempt-2 success | Attempt-3 success | UPPER BOUND vs best fixed (light) | UPPER BOUND vs e-e-e (light) | UPPER BOUND vs best fixed (industrial) | Best fixed rule (light, point estimate) |",
              "|---|---|---|---|---|---|---|---|---|"]
        for t, v in q2["targets"].items():
            E = v["estimates"]
            L.append(f"| {t} | {v['n_eff_objects']:.1f} | {p(E['e:share_items_reaching_attempt2'])} | {p(E['e:attempt2_success'])} | "
                     f"{p(E['e:attempt3_success'])} | {g(E['light:bound_vs_best_fixed_capped:gain'])} | {g(E['light:bound_vs_eee:gain'])} | "
                     f"{g(E['industrial:bound_vs_best_fixed_capped:gain'])} | {['e', 'e-e', 'e-e-e'][int(E['light:best_fixed_n']['estimate']) - 1]} |")
        L += ["", "| Target | Weighted attempt-2 states (attempt-3) | Effective objects supplying them | Top-5 objects' share | Objects (top 5) | State-weighted attempt-2 success, 10th / 50th / 90th percentile | States on objects never recovering | States on objects with attempt-2 success at most 0.27 |",
              "|---|---|---|---|---|---|---|---|"]
        for t, v in q2["targets"].items():
            s_, c_ = v["states"], v["clustering"]
            qq = " / ".join(f"{x:.2f}" for x in c_["state_weighted_p2_quantiles_10_50_90"])
            L.append(f"| {t} | {s_['attempt2_states_weighted_total']:.0f} ({s_['attempt3_states_weighted_total']:.0f}) | "
                     f"{s_['n_eff_objects_supplying_attempt2_states']:.1f} | {100 * s_['top5_objects_share_of_attempt2_states']:.0f}% | "
                     f"{', '.join(s_['top5_objects'])} | {qq} | {100 * c_['share_of_states_on_objects_never_recovering']:.0f}% | "
                     f"{100 * c_['share_of_states_on_objects_with_p2_at_most_0.27']:.0f}% |")
        h, sr = q2["homogeneity_attempt2_unweighted"], q2["spearman_p1_vs_p2_objects_with_3plus_states"]
        L += ["", f"Homogeneity of attempt-2 success across {h['objects']} objects ({h['states']} states, unweighted): "
                  f"chi-square {h['chi2']:.1f}, permutation p = {h['p_permutation']:.4f} ({h['permutations']:,} permutations).",
              f"Spearman correlation of first-attempt with attempt-2 success, {sr['objects']} objects with at least 3 states: "
              f"{sr['rho']:+.2f}.", "", "| Object | First-attempt success | Attempt-2 states | Attempt-2 successes | Attempt-3 states | Attempt-3 successes | Weight at 0.61 |",
              "|---|---|---|---|---|---|---|"]
        w61 = q2["targets"]["0.61"]["clustering"]["weights"]
        for o, d in sorted(q2["per_object"].items(), key=lambda kv: kv[1]["p1"]):
            L.append(f"| {o} | {d['p1']:.2f} | {d['n2']} | {d['s2']} | {d['n3']} | {d['s3']} | {w61[o]:.2f} |")
        L += [""]
    open(os.path.join(D, "tables.md"), "w").write("\n".join(L))
    if rd:
        fig_q1(rd, os.path.join(D, "fig_q1.png"))
    if q2:
        fig_q2(q2, os.path.join(D, "fig_q2.png"))
    print(json.dumps({"changes": {k: v for k, v in changes.items() if v["changes"]}, "cap_exceedances": flips,
                      "loo_flips": lo_, "recheck": recheck, "loo_files": nloo}, indent=1, default=float)[:8000])


if __name__ == "__main__":
    main()
