"""Phase 8, D7 analysis (POST HOC; part1 §16): varying-rate case vs the constant-rate grid at the Phase I rates.

Reads results/phase8/d7_grid.csv.gz (scripts/p8_d7.py) and results/phase8/part2_main.csv.gz (via
p8_part2_analysis.load); writes results/phase8/d7_summary.json, d7_thresholds.csv, fig_d7_gain_vs_payload.png/pdf.
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

import scripts.p8_part2_analysis as A

OUT = os.environ.get("P8_OUT", "results/phase8")
BLUE, ORANGE, GREY, INK, INK2 = "#257de0", "#f47230", "#9c9c9c", "#191919", "#666666"
E_REF = {"light": 1.15, "industrial": 0.931}


def load():
    d = pd.read_csv(os.path.join(OUT, "d7_grid.csv.gz"))
    d["duty"] = d["duty"].astype(str)
    return d


def thresholds(d):
    rows = []
    for k, sl in d.groupby(["robot", "env", "S", "duty"]):
        sl = sl.sort_values("E")
        r = dict(zip(["robot", "env", "S", "duty"], k))
        for thr in (0.02, 0.05, 0.10):
            hit = sl[sl.gain_ideal >= thr]
            r[f"E_star_{int(thr * 100)}pct"] = float(hit.E.iloc[0]) if len(hit) else None
            r[f"falls_back_{int(thr * 100)}pct"] = bool(len(hit) and (sl[sl.E > hit.E.iloc[0]].gain_ideal < thr).any())
            hr = sl[sl.gain_rule >= thr]
            r[f"rule_E_star_{int(thr * 100)}pct"] = float(hr.E.iloc[0]) if len(hr) else None
        r["max_gain_ideal"], r["max_gain_rule"] = float(sl.gain_ideal.max()), float(sl.gain_rule.max())
        rows.append(r)
    return pd.DataFrame(rows)


def fig(d, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2), sharex=True, sharey=True)
    for ri, robot in enumerate(("light", "industrial")):
        for ci, env in enumerate(("mid-ap", "end-ap")):
            ax = axes[ri, ci]
            sub = d[(d.robot == robot) & (d.env == env)]
            env_all = sub.groupby("S").gain_ideal.max()
            ax.plot(env_all.index, 100 * env_all.values, color=GREY, lw=1.0, ls=":",
                    label="ideal, max over every energy and duty (fast duties: keep-up band)")
            env_once = sub[sub.duty == "once"].groupby("S").gain_ideal.max()
            ax.plot(env_once.index, 100 * env_once.values, color=GREY, lw=1.8,
                    label="ideal, max over every energy (0.5-600 J), once per attempt")
            for E, col, lab in ((E_REF[robot], BLUE, f"{E_REF[robot]:g} J (today's GR-ConvNet [A])"),
                                (20.8733, ORANGE, "20.9 J")):
                sl = sub[(sub.duty == "once") & np.isclose(sub.E, E)].sort_values("S")
                ax.plot(sl.S, 100 * sl.gain_ideal, color=col, lw=2, marker="o", ms=3.5, label=f"ideal, {lab}")
                ax.plot(sl.S, 100 * sl.gain_rule, color=col, lw=1.6, ls="--", marker="s", ms=3,
                        label=f"threshold rule, {lab}")
            ax.axhline(5, color=INK2, lw=1, ls="--")
            ax.text(2.2e4, 5.4, "5% threshold", color=INK2, fontsize=8)
            ax.axvline(19152, color=GREY, lw=0.8, ls="-.")
            ax.set_xscale("log")
            ax.grid(True, color="#e6e6e6", lw=0.6)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.set_title(f"{robot} robot, AP {'mid-floor' if env == 'mid-ap' else 'at the end of the floor'}",
                         fontsize=10, color=INK, loc="left")
            if ri == 1:
                ax.set_xlabel("upload per call, bits (log)  [grid; frozen depth frame 19.2 kbit dash-dot]",
                              fontsize=9, color=INK2)
            if ci == 0:
                ax.set_ylabel("gain over best fixed, % items / 8 h", fontsize=9, color=INK2)
    axes[0, 0].legend(fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.92))
    fig.suptitle("Time-varying upload rate (Phase I 3GPP InF / 802.11ac trace along the route), 1 s cap, perception "
                 "once per attempt [CALCULATED; POST HOC]", fontsize=10, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")
    plt.close(fig)


def main():
    d = load()
    th = thresholds(d)
    th.to_csv(os.path.join(OUT, "d7_thresholds.csv"), index=False)
    S = {"points": len(d)}
    for (robot, env), sl in d.groupby(["robot", "env"]):
        g = sl.dropna(subset=["gain_ideal"])
        hit = g[g.gain_ideal >= 0.05]
        rhit = g[g.gain_rule >= 0.05]
        m = g[g.gain_ideal >= 0.05]
        S[f"{robot}|{env}"] = {
            "max_gain_ideal": float(g.gain_ideal.max()), "max_gain_rule": float(g.gain_rule.max()),
            "points_ideal_ge_5pct": int(len(hit)), "points_rule_ge_5pct": int(len(rhit)),
            "smallest_S_ideal_ge_5pct": float(hit.S.min()) if len(hit) else None,
            "smallest_S_rule_ge_5pct": float(rhit.S.min()) if len(rhit) else None,
            "E_range_ideal_ge_5pct": [float(hit.E.min()), float(hit.E.max())] if len(hit) else None,
            "rule_meets_cap_on_test_share": float(sl.rule_meets_cap_test.mean()),
            "rule_within_1pt_of_ideal_share_all": float((g.rule_gap_to_ideal_pts <= 0.01).mean()),
            "rule_within_1pt_of_ideal_share_where_ideal_ge_5pct": float((m.rule_gap_to_ideal_pts <= 0.01).mean()) if len(m) else None,
            "rule_capture_median_where_ideal_ge_5pct": float(m.rule_capture.median()) if len(m) else None,
            "rule_capture_min_where_ideal_ge_5pct": float(m.rule_capture.min()) if len(m) else None,
            "max_rule_gap_pts_where_ideal_ge_5pct": float(m.rule_gap_to_ideal_pts.max()) if len(m) else None,
            "fixed_tuned_vs_test_best_max_shortfall": float((1 - sl.fixed_tuned_items_test / sl.fixed_items).max()),
            "ideal_O_min_mbps_where_ge_5pct": sorted(m.ideal_O_min_mbps.dropna().unique().tolist()) if len(m) else None,
            "rule_thresholds_where_ge_5pct": m.rule_name.str.extract(r">= ([\d.]+) Mbps")[0].astype(float).value_counts().to_dict() if len(m) else None,
        }
        if "wait_items_nocap" in sl:
            w = sl.dropna(subset=["wait_items_nocap", "fixed_items"])
            worth = w.fixed_items / w.wait_items_nocap - 1
            td = w[np.isclose(w.E, E_REF[robot]) & np.isclose(w.S, 19152.0) & (w.duty == "once")]
            S[f"{robot}|{env}"]["outage_fallback"] = {
                "note": "sensitivity only: best fixed (falls back when down) vs always offload, waiting for the link (no cap)",
                "worth_median_pct": float(100 * worth.median()), "worth_min_pct": float(100 * worth.min()),
                "worth_max_pct": float(100 * worth.max()),
                "wait_policy_over_1s_median": float(w.wait_over.median()),
                "wait_policy_meets_cap_share": float(w.wait_items_cap.notna().mean()),
                "today": td[["fixed_name", "fixed_items", "wait_name", "wait_items_nocap", "wait_over"]].to_dict("records")}
    # constant-rate grid at the Phase I rates (committed Part 2 grid, A = 0.991)
    mn = A.load("main")
    for R in (8.45, 42.25):
        sl = mn[np.isclose(mn.R, R)]
        S[f"constant_{R}"] = {r: {"max_gain_1s": float(sl[sl.robot == r].gain_1s.max()),
                                  "points_ge_5pct": int((sl[sl.robot == r].gain_1s >= 0.05).sum())}
                              for r in ("light", "industrial")}
    tc = os.path.join(OUT, "d7_trace_check.json")
    if os.path.exists(tc):
        S["trace_check"] = json.load(open(tc))
    fig(d, os.path.join(OUT, "fig_d7_gain_vs_payload"))
    json.dump(S, open(os.path.join(OUT, "d7_summary.json"), "w"), indent=1, default=str)
    print(json.dumps(S, indent=1, default=str))


if __name__ == "__main__":
    main()
