"""PHASE 9, Part 2: readings, leave-one-object-out flags, tables and figures from results/p9-part2 (no new computation
beyond reading the saved bootstrap summaries). Usage: python -m scripts.p9_report [--recheck-list]
Output: results/p9-part2/summary.json, results/p9-part2/tables.md, results/p9-part2/fig_q1.png, fig_q2.png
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
NEAR = 0.003            # interval end within 0.3 points of 0: rechecked at full B


def ec(x):
    return x["estimate"], x["ci95_objects_resampled"][0], x["ci95_objects_resampled"][1]


def comparisons(r):
    """name -> (kind, (est, lo, hi), abandonment difference or None)."""
    m, s = r["main"], r["spec_prewake"]
    out = {
        "light: offload vs always awake (O vs e)": ("bar", ec(m["light:O_vs_e:gain"]), m["light:O_vs_e:aband_diff"]["estimate"]),
        "light: offload vs GG-CNN2 (O vs L)": ("bar", ec(m["light:O_vs_L:gain"]), m["light:O_vs_L:aband_diff"]["estimate"]),
        "light: offload vs pre-wake, cap-compliant": ("bar", ec(s["O_vs_e_prewake_spec:gain"]),
                                                       s["O:abandoned"]["estimate"] - s["eee_prewake_spec:abandoned"]["estimate"]),
        "light: offload vs pre-wake, retries foreseen": ("bar", ec(m["light:O_vs_e_prewake:gain"]), m["light:O_vs_e_prewake:aband_diff"]["estimate"]),
        "light: pre-wake (cap-compliant) vs always awake": ("bar", ec(s["e_prewake_spec_vs_e_awake:gain"]),
                                                             s["eee_prewake_spec:abandoned"]["estimate"] - s["eee:abandoned"]["estimate"]),
        "industrial: offload vs on-robot (O vs e)": ("null", ec(m["industrial:O_vs_e:gain"]), m["industrial:O_vs_e:aband_diff"]["estimate"]),
    }
    for rn in ("light", "industrial"):
        iv = r["rule"][rn].get("intervals_8h_5s", {})
        for A in AV:
            k = f"{A}:rule_vs_best_fixed"
            if k in iv:
                out[f"{rn}: rule vs best fixed, availability {A}"] = ("rule", ec(iv[k]), None)
    return out


def category(kind, e, ab):
    est, lo, hi = e
    if kind == "bar":
        if est >= 0.03 and lo > 0 and (ab is None or ab <= 0.01 + 1e-12):
            return "passes the 3% bar"
        if est >= 0.03 and lo > 0:
            return "gain of 3% or more, abandonment guard fails"
        if lo > 0:
            return "gain below the bar"
        return "loss" if hi < 0 else "no clear difference"
    if lo > 0:
        return "gain"
    return "loss" if hi < 0 else "no clear difference"


def fmt(e):
    return f"{100 * e[0]:+.1f}% ({100 * e[1]:+.1f}, {100 * e[2]:+.1f})"


def load_q1():
    res = {}
    for m in MODELS:
        for t in TARGETS:
            f = os.path.join(D, "q1", f"{m}_{t}.json")
            if os.path.exists(f):
                res[(m, t)] = json.load(open(f))
    return res


def q1_readings(res):
    rd = {}
    for (m, t), r in res.items():
        rd[(m, t)] = {n: {"kind": k, "e": e, "ab": ab, "cat": category(k, e, ab)} for n, (k, e, ab) in comparisons(r).items()}
    changes = {}
    for m in MODELS:
        if (m, 0.8) not in rd:
            continue
        ref = rd[(m, 0.8)]
        for n, v in ref.items():
            ch = []
            for t in TARGETS:
                if (m, t) in rd and n in rd[(m, t)]:
                    w = rd[(m, t)][n]
                    if w["cat"] != v["cat"] or np.sign(w["e"][0]) != np.sign(v["e"][0]):
                        ch.append({"target": t, "category": w["cat"], "estimate": w["e"][0], "sign_change": bool(np.sign(w["e"][0]) != np.sign(v["e"][0]))})
            changes[f"{m} | {n}"] = {"at_0.80": v["cat"], "changes": ch}
    return rd, changes


def q1_loo(rd):
    out, recheck = {}, []
    for f in sorted(glob.glob(os.path.join(D, "q1", "loo", "B1_*.json"))):
        r = json.load(open(f))
        t, o = r["target"], r["left_out"]
        rc = os.path.join(D, "q1", "loo_recheck", f"B1_{t}_{o}.json")
        src = json.load(open(rc)) if os.path.exists(rc) else r
        for n, (k, e, ab) in comparisons(src).items():
            full = rd.get(("B1", t), {}).get(n)
            if full is None:
                continue
            cat = category(k, e, ab)
            near = abs(e[1]) < NEAR or abs(e[2]) < NEAR
            if (cat != full["cat"] or near) and not os.path.exists(rc):
                recheck.append(f"{t}:{o}")
            if cat != full["cat"]:
                out.setdefault(f"{t} | {n}", []).append({"object": o, "category": cat, "e": e,
                                                          "B": "full" if os.path.exists(rc) else "screen 2,000"})
    return out, sorted(set(recheck))


def load_q2():
    f = os.path.join(D, "q2", "q2.json")
    return json.load(open(f)) if os.path.exists(f) else None


def fig_q1(rd, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    names = ["light: offload vs always awake (O vs e)", "light: offload vs pre-wake, cap-compliant",
             "light: offload vs pre-wake, retries foreseen", "light: pre-wake (cap-compliant) vs always awake",
             "light: rule vs best fixed, availability 0.75", "industrial: offload vs on-robot (O vs e)"]
    col = {"B1": "#257de0", "A": "#f47230", "B0.64": "#00b894", "B2.571": "#6a4ce2"}
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.6), sharex=True)
    for ax, n in zip(axs.flat, names):
        for m in MODELS:
            pts = [(rd[(m, t)][n]["e"], t) for t in TARGETS if (m, t) in rd and n in rd[(m, t)]]
            if not pts:
                continue
            x = [t for _, t in pts]
            y = [100 * e[0] for e, _ in pts]
            if m == "B1":
                ax.fill_between(x, [100 * e[1] for e, _ in pts], [100 * e[2] for e, _ in pts], color=col[m], alpha=0.15, lw=0)
                ax.plot(x, y, color=col[m], lw=2, marker="o", ms=4, label=MLAB[m], zorder=3)
            else:
                ax.plot(x, y, color=col[m], lw=1.2, marker="o", ms=3, label=MLAB[m], alpha=0.9)
        ax.axhline(0, color="#666666", lw=0.8)
        if "rule" not in n and "industrial" not in n:
            ax.axhline(3, color="#666666", lw=0.8, ls="--")
            ax.text(0.99, 3, " 3% bar", fontsize=7, color="#666666", ha="right", va="bottom", transform=ax.get_yaxis_transform())
        ax.set_title(n.replace("light: ", "Light: ").replace("industrial: ", "Industrial: "), fontsize=9, loc="left")
        ax.grid(axis="y", color="#e6e6e6", lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(labelsize=8)
    for ax in axs[1]:
        ax.set_xlabel("Target mean first-grasp success (GR-ConvNet)", fontsize=8)
    for ax in axs[:, 0]:
        ax.set_ylabel("Gain in items per shift (%)", fontsize=8)
    axs[0, 0].invert_xaxis()
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=4, fontsize=8, frameon=False)
    fig.suptitle("Q1: phase-2 comparisons as the object mix gets harder (band: 95% interval, B(1); objects resampled)", fontsize=10, x=0.01, ha="left")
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
    res = load_q1()
    rd, changes = q1_readings(res)
    loo, recheck = q1_loo(rd)
    if a.recheck_list:
        print(",".join(recheck))
        return
    q2 = load_q2()
    summ = {"q1_changes_vs_0.80": changes, "q1_loo_flips": loo, "q1_loo_recheck_pending": recheck,
            "q1_loo_files": len(glob.glob(os.path.join(D, "q1", "loo", "B1_*.json")))}
    json.dump(summ, open(os.path.join(D, "summary.json"), "w"), indent=1, default=float)
    L = ["# Phase 9 Part 2 tables (generated by scripts/p9_report.py)", ""]
    for m in MODELS:
        if not any((m, t) in rd for t in TARGETS):
            continue
        L += [f"## Q1, model {MLAB[m]}", "", "| Comparison | " + " | ".join(f"{t:.2f}" for t in TARGETS) + " |",
              "|---|" + "---|" * len(TARGETS)]
        names = list(next(v for (mm, _), v in rd.items() if mm == m).keys())
        for n in names:
            cells = []
            for t in TARGETS:
                v = rd.get((m, t), {}).get(n)
                ab = f"; abandonment {100 * v['ab']:+.1f} pt" if v and v["ab"] is not None else ""
                cells.append(f"{fmt(v['e'])}{ab}; {v['cat']}" if v else "—")
            L.append(f"| {n} | " + " | ".join(cells) + " |")
        r0 = [res[(m, t)] for t in TARGETS if (m, t) in res]
        L.append("| θ_rule (light / industrial) | " + " | ".join(f"{r['rule']['light']['theta']} / {r['rule']['industrial']['theta']}" for r in r0) + " |")
        L.append("| best fixed, light, 0.75 | " + " | ".join(str(r["rule"]["light"]["outage 5 s, 8 h"]["0.75"]["best_fixed"]) for r in r0) + " |")
        L += [""]
    if ("B1", 0.8) in res:
        L += ["## Clustering check (arm e; does not depend on the time model)", "",
              "| Target | Attempt-2 success after a first failure | Attempt-3 success after two failures |", "|---|---|---|"]
        for t in TARGETS:
            if ("B1", t) in res:
                m_ = res[("B1", t)]["main"]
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
    print(json.dumps({k: (v if k != "q1_changes_vs_0.80" else {kk: vv for kk, vv in v.items() if vv["changes"]}) for k, v in summ.items()},
                     indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
