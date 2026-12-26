"""Phase 8, Part 2 analysis: thresholds, sensitivities, failing pairs, robot-sweep region, figures (calculation only).

Reads results/phase8/part2_<section>.csv.gz written by scripts/p8_part2.py; writes results/phase8/part2_summary.json
and results/phase8/fig_*.png / .pdf. The decision rule is the one committed in docs/phase8/part1_inputs.md §9 with the
owner's clarification in §13 (deciding = 1 s cap or the source's response time; no cap = sensitivity only).
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

import scripts.p8_engine as G
import scripts.p8_part2 as Q

OUT = os.environ.get("P8_OUT", "results/phase8")
BLUE, ORANGE, AQUA, GREY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"


def fields(robot, no_L=False):
    """Column order point() emits for one robot (industrial rows carry fewer named-policy columns)."""
    return list(Q.point(robot, 1.0, 1.0 / G.costs(robot)["inc_h"], 19152.0, 10.0, None, no_L=no_L)) + ["section"]


def load(sec):
    """The grid runner wrote one header (the light robot's) per file, but industrial rows have fewer columns, so
    each row is parsed with its own robot's field order; every row's length is checked against it."""
    import csv
    import gzip
    p = os.path.join(OUT, f"part2_{sec}.csv.gz")
    if not os.path.exists(p):
        return None
    hdr = {r: fields(r, no_L=(sec == "noL")) for r in ("light", "industrial")}
    recs = {"light": [], "industrial": []}
    with gzip.open(p, "rt", newline="") as f:
        rd = csv.reader(f)
        head = next(rd)
        assert head == hdr["light"] or sec not in ("main", "tmax", "edge", "avail", "robot", "gpu", "noL"), \
            f"{sec}: header differs from the light field order"
        for row in rd:
            if len(row) == len(head):            # written under the file header (fixed writer, or light rows)
                recs[row[0]].append(dict(zip(head, row)))
                continue
            assert len(row) == len(hdr[row[0]]) and row[-1] == sec, f"{sec}: row length {len(row)} for {row[0]}"
            recs[row[0]].append(dict(zip(hdr[row[0]], row)))
    parts = [pd.DataFrame(v) for v in recs.values() if v]
    df = pd.concat(parts, ignore_index=True)
    for c in df.columns:
        if c.endswith("_name") or c.endswith("_used") or c in ("robot", "duty", "section"):
            continue
        df[c] = df[c].replace("", np.nan).astype(float)
    df["duty"] = df["duty"].astype(str)
    return df


def threshold(sl, thr, cap="1s"):
    """Smallest E with gain >= thr in one slice (sorted by E). Also: falls back below later? adaptive-only points."""
    sl = sl.sort_values("E")
    g = sl[f"gain_{cap}"].to_numpy()
    bf = sl[f"best_fixed_{cap}_items"].to_numpy()
    idl = sl[f"ideal_{cap}_items"].to_numpy()
    only = np.isnan(bf) & np.isfinite(idl)
    hit = np.where((g >= thr) & np.isfinite(g))[0]
    out = {"E_star": float(sl.E.iloc[hit[0]]) if hit.size else None,
           "falls_back_after": bool(hit.size and not np.all(g[hit[0]:][np.isfinite(g[hit[0]:])] >= thr)),
           "adaptive_only_from_E": float(sl.E.iloc[np.where(only)[0][0]]) if only.any() else None,
           "max_gain": float(np.nanmax(g)) if np.isfinite(g).any() else None}
    return out


def thresholds(df, keys, thr_list=(0.02, 0.05, 0.10), cap="1s"):
    rows = []
    for k, sl in df.groupby(keys):
        r = dict(zip(keys, k if isinstance(k, tuple) else (k,)))
        for thr in thr_list:
            t = threshold(sl, thr, cap)
            r[f"E_star_{int(thr * 100)}pct"] = t["E_star"]
            r[f"falls_back_{int(thr * 100)}pct"] = t["falls_back_after"]
        t = threshold(sl, 0.05, cap)
        r["max_gain"], r["adaptive_only_from_E"] = t["max_gain"], t["adaptive_only_from_E"]
        rows.append(r)
    return pd.DataFrame(rows)


def failing(df):
    """Named policy-workload pairs that fail the 1 s cap (> 5% of attempts over 1 s) or cannot keep up, per rate."""
    pols = ["eee_awake", "eee_prewakeF", "eee_spec", "eee_hold", "eee_nfwait", "LLL", "O_e_ondemand", "rule_TL"]
    out = []
    for (robot, R), sl in df.groupby(["robot", "R"]):
        for p in pols:
            if f"{p}_items" not in sl or sl[f"{p}_items"].isna().all():
                continue
            fail = (sl[f"{p}_over"] > 0.05 + 1e-12) | (sl[f"{p}_nokeep"] > 0)
            once = sl[sl.duty == "once"]
            f1 = (once[f"{p}_over"] > 0.05 + 1e-12) | (once[f"{p}_nokeep"] > 0)
            today_S = once[np.isclose(once.S, 19152.0)]
            fS = (today_S[f"{p}_over"] > 0.05 + 1e-12) | (today_S[f"{p}_nokeep"] > 0)
            low_E = once[np.isclose(once.E, once.E.min())]
            fE = (low_E[f"{p}_over"] > 0.05 + 1e-12) | (low_E[f"{p}_nokeep"] > 0)
            out.append({"robot": robot, "R": R, "policy": p, "share_failing_all_duties": float(fail.mean()),
                        "share_failing_once": float(f1.mean()),
                        "smallest_failing_E_at_today_S_once": float(today_S.E[fS].min()) if fS.any() else None,
                        "smallest_failing_S_at_lowest_E_once": float(low_E.S[fE].min()) if fE.any() else None})
    return pd.DataFrame(out)


def capture(df, cap="1s"):
    """Share of the adaptive gain over the best local fixed policy that the best offload fixed policy captures."""
    d = df.copy()
    room = d[f"ideal_{cap}_items"] - d[f"best_local_{cap}_items"]
    got = d[f"best_offload_{cap}_items"] - d[f"best_local_{cap}_items"]
    d["capture"] = got / room
    m = room > 0.005 * d[f"best_local_{cap}_items"]
    return d[m]


def boot_today(B=1000, seed=20261226):
    """95% object-resampled interval of the gain (ideal vs best fixed, 1 s cap) at today's workload, 10 Mbps, once."""
    import scripts.q10b_final_analysis as N
    fi = G.frozen_inputs()
    C, objs = fi["C"], fi["objs"]
    pooled = C.sum(0)
    fb = pooled / np.maximum(pooled.sum(-1, keepdims=True), 1e-300)
    rng = np.random.default_rng(seed)
    out = {}
    for robot in ("light", "industrial"):
        c = G.costs(robot)
        fam = G.fixed_family(c["gating"])
        names = list(fam)
        mode = np.array([n.rsplit("[", 1)[1][:-1] for n in names])
        allowed = ~np.isin(mode, G.FIXED_EXCLUDED)
        gains = []
        for s in range(0, B, 100):
            from scripts.q8_crop_wall_trials import pace
            pace()
            W = N.weights(objs, rng, 100, True)
            Nb = np.einsum("bs,sakt->bakt", W, C)
            for b in range(100):
                P = {arm: N.probs(Nb[b:b + 1, ai], fb[ai])[0] for ai, arm in enumerate(N.ARMS)}
                tb = G.Tables(c, P=P)
                ev = tb.evaluate([fam[n] for n in names])
                feas = allowed & (ev["no_keep"] == 0) & (ev["over_1s"] <= 0.05 + 1e-12)
                bf = float(np.max(np.where(feas, ev["items"], -np.inf)))
                gains.append(G.ideal_lp(tb, cap=True)["items"] / bf - 1)
        g = np.array(gains)
        out[robot] = {"B": B, "ci95": [float(np.percentile(g, 2.5)), float(np.percentile(g, 97.5))],
                      "median": float(np.median(g))}
    return out


def extra_low_E():
    """Plot-only points below the grid's 0.5 J (reference marks sit there): same slices as the figure."""
    rows = []
    for robot in ("light", "industrial"):
        inc = G.costs(robot)["inc_h"]
        for E in (0.01, 0.0192, 0.05, 0.12, 0.2, 0.3, 0.472):
            for R in (8.45, 10.0, 42.25):
                for duty in (None, "cont"):
                    rows.append(Q.point(robot, E, E / inc, 19152.0, R, duty) | {"section": "plot_low_E"})
    df = pd.DataFrame(rows)
    df["duty"] = df["duty"].astype(str)
    return df


MARKS = {  # reference marks on the energy axis (none of them deciding; labels as in docs/phase8/sources_open.md)
    "light": [(1.15, "GR-ConvNet today\n1.15 J [ASSUMED]", INK), (0.12, "GR-ConvNet, Pagoda\n0.12 J [CALC, preprint]", INK2),
              (0.0192, "MLPerf ResNet-50\n19 mJ [CALC from MLPerf]", INK2), (0.472, "MLPerf RetinaNet\n0.47 J [CALC from MLPerf]", INK2)],
    "industrial": [(0.931, "GR-ConvNet today\n0.93 J [ASSUMED]", INK), (0.12, "GR-ConvNet, Pagoda\n0.12 J [CALC, preprint]", INK2)],
}


def fig_gain(df, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.2), sharex=True, sharey=True)
    for ci, robot in enumerate(("light", "industrial")):
        for ri, duty in enumerate(("once", "cont")):
            ax = axes[ri, ci]
            for R, col, lab in ((8.45, AQUA, "8.45 Mbps (p5, 3GPP model)"), (10.0, BLUE, "10 Mbps (frozen)"),
                                (42.25, ORANGE, "42.25 Mbps (median, 3GPP model)")):
                sl = df[(df.robot == robot) & (df.duty == duty) & np.isclose(df.R, R) & np.isclose(df.S, 19152.0)]
                sl = sl.sort_values("E")
                ax.plot(sl.E, 100 * sl.gain_1s, color=col, lw=2, marker="o", ms=3.5, label=lab)
            env = df[(df.robot == robot) & (df.duty == duty) & (df.section != "plot_low_E")].groupby("E").gain_1s.max()
            ax.plot(env.index, 100 * env.values, color=GREY, lw=1.5, ls="-", label="max over every payload (19.2 kbit-20 Mbit) and rate (2-200 Mbps)")
            ax.axhline(5, color=INK2, lw=1, ls="--")
            ax.text(590, 5.25, "5% threshold", color=INK2, fontsize=8, ha="right")
            ax.set_ylim(-0.3, 6)
            for E, lab, colr in MARKS[robot]:
                ax.axvline(E, color=GREY, lw=0.8, ls=":")
                if ri == 0:
                    ax.text(E, 0.985, lab, transform=ax.get_xaxis_transform(), rotation=90, va="top", ha="right",
                            fontsize=7, color=colr)
            ax.set_xscale("log")
            ax.grid(True, color="#e6e6e6", lw=0.6)
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.set_title(f"{robot} robot, perception {'once per attempt' if duty == 'once' else 'continuous'}",
                         fontsize=10, color=INK, loc="left")
            if ri == 1:
                ax.set_xlabel("on-robot inference energy per call, J (log)  [grid ASSUMED]", fontsize=9, color=INK2)
            if ci == 0:
                ax.set_ylabel("ideal adaptive vs best fixed, % items / 8 h", fontsize=9, color=INK2)
    axes[0, 1].legend(fontsize=8, frameon=False, loc="center right", bbox_to_anchor=(1.0, 0.45))
    fig.suptitle("Gain of the ideal adaptive policy over the best fixed policy (1 s cap; upload 19.2 kbit, measured "
                 "JPEG-20 depth frame) [CALCULATED]", fontsize=10, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.005, "Unplaced (an input not reported by the source): E3GNet, GraspNet, HGGD (Xavier NX latency only); "
             "pi0.5, GR00T N1.6, OpenVLA(-OFT), Cosmos-Policy, pi0 (energy per call, payload or calls per episode not "
             "reported). MLPerf marks are reference only.", fontsize=7, color=INK2, wrap=True)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")
    plt.close(fig)


ROBOT_MARKS = {30.0: "  Stretch 3, Pohland 30 W [S-pre]", 43.2: "  Stretch 3, 43.2 W [C from S-ds]",
               60.0: "  (Stretch 4, 64-85 W [C from S-ds])", 120.0: "  (MiR250, 125 W [C from S-ds])",
               160.0: "  (TIAGo, 144-180 W [C from S-ds])"}


def fig_heat(tab, rows, cols, val, title, path, row_label, col_label, fmt="{:.1f}", row_names=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    piv = tab.pivot_table(index=rows, columns=cols, values=val, aggfunc="max")
    fig, ax = plt.subplots(figsize=(1.0 + 0.75 * piv.shape[1] + (3.2 if row_names else 0), 1.0 + 0.45 * piv.shape[0]))
    v = 100 * piv.to_numpy()
    im = ax.imshow(np.clip(v, 0, 10), cmap="Blues", vmin=0, vmax=10, aspect="auto")
    for i in range(v.shape[0]):
        for j in range(v.shape[1]):
            ax.text(j, i, fmt.format(v[i, j]), ha="center", va="center", fontsize=7,
                    color="white" if v[i, j] > 6 else INK)
    ax.set_xticks(range(piv.shape[1]), [str(c) for c in piv.columns], fontsize=8)
    ax.set_yticks(range(piv.shape[0]), [row_names(r) if row_names else str(r) for r in piv.index], fontsize=8)
    ax.set_xlabel(col_label, fontsize=8, color=INK2)
    ax.set_ylabel(row_label, fontsize=8, color=INK2)
    ax.set_title(title, fontsize=9, color=INK, loc="left")
    fig.colorbar(im, ax=ax, label="% (clipped at 10)", shrink=0.8)
    fig.tight_layout()
    fig.savefig(path + ".png", dpi=150)
    fig.savefig(path + ".pdf")
    plt.close(fig)


def robot_maps(g):
    for robot in g.robot.unique():
        off = 0.0 if robot == "light" else 4.04          # industrial P_bg = P_robot + compute standby
        fig_heat(g[g.robot == robot], "P_bg", "duty", "gain_1s",
                 f"{robot} anchor: largest gain over the workload grid,\n1 s cap [CALCULATED]",
                 os.path.join(OUT, f"fig_robot_map_{robot}"),
                 "base + arm power P_robot, W [ASSUMED grid]" + ("" if robot == "light" else " (+4.04 W standby)"),
                 "perception period, s\n(once = once per attempt; cont = back to back)",
                 row_names=lambda r, off=off: f"{r - off:g}" + ROBOT_MARKS.get(round(r - off, 1), ""))


def figs_only():
    """Redraw the figures from the written CSVs (no bootstrap)."""
    main_df = load("main")
    low = pd.read_csv(os.path.join(OUT, "part2_plot_low_E.csv.gz"))
    low["duty"] = low["duty"].astype(str)
    fig_gain(pd.concat([main_df, low], ignore_index=True), os.path.join(OUT, "fig_gain_vs_workload"))
    robot_maps(pd.read_csv(os.path.join(OUT, "part2_robot_maxgain.csv")).assign(duty=lambda x: x.duty.astype(str)))


def main():
    from scripts.q8_crop_wall_trials import pace
    pace()
    S = {}
    main_df = load("main")
    keys = ["robot", "S", "R", "duty"]
    th = thresholds(main_df, keys)
    th_none = thresholds(main_df, keys, cap="none")
    S["main"] = {
        "points": len(main_df),
        "max_gain_1s": {r: float(main_df[main_df.robot == r].gain_1s.max()) for r in ("light", "industrial")},
        "argmax_gain_1s": {r: main_df[main_df.robot == r].sort_values("gain_1s").iloc[-1][
            ["E", "S", "R", "duty", "best_fixed_1s_name", "ideal_1s_used", "gain_1s"]].to_dict() for r in ("light", "industrial")},
        "max_gain_none": {r: float(main_df[main_df.robot == r].gain_none.max()) for r in ("light", "industrial")},
        "max_gain_guard": {r: float(main_df[main_df.robot == r].gain_guard.max()) for r in ("light", "industrial")},
        "slices_with_5pct_threshold_1s": int(th.E_star_5pct.notna().sum()), "slices": len(th),
        "slices_with_2pct_threshold_1s": int(th.E_star_2pct.notna().sum()),
        "slices_with_10pct_threshold_1s": int(th.E_star_10pct.notna().sum()),
        "slices_with_5pct_threshold_none": int(th_none.E_star_5pct.notna().sum()),
        "adaptive_only_points_1s": int((main_df.best_fixed_1s_items.isna() & main_df.ideal_1s_items.notna()).sum()),
        "fixed_within_1pct_everywhere_1s": bool((main_df.gain_1s.dropna() <= 0.01).all()),
        "share_points_gain_le_1pct_1s": float((main_df.gain_1s.dropna() <= 0.01).mean()),
    }
    th.to_csv(os.path.join(OUT, "part2_thresholds_1s.csv"), index=False)
    th_none.to_csv(os.path.join(OUT, "part2_thresholds_nocap.csv"), index=False)
    # today's point and the frozen comparison
    today = main_df[(main_df.duty == "once") & np.isclose(main_df.S, 19152.0) & np.isclose(main_df.R, 10.0)
                    & (np.isclose(main_df.E, Q.E_TODAY["light"]) | np.isclose(main_df.E, Q.E_TODAY["industrial"]))]
    S["today"] = today[["robot", "E", "best_fixed_1s_name", "best_fixed_1s_items", "ideal_1s_items", "gain_1s",
                        "best_local_1s_name", "best_local_1s_items", "best_offload_1s_name", "best_offload_1s_items",
                        "eee_awake_items", "rule_TL_items", "gain_guard"]
                       + [c for c in ("eee_prewakeF_items", "eee_spec_items", "eee_hold_items", "eee_nfwait_items",
                                      "eee_nfwait_over", "O_e_ondemand_items", "O_e_ondemand_over") if c in today]
                       ].to_dict("records")
    # always-offload capture and failing pairs
    cap_df = capture(main_df)
    S["capture"] = {"points_with_room_over_0.5pct": len(cap_df),
                    "share_offload_captures_over_half": float((cap_df.capture > 0.5).mean()) if len(cap_df) else None}
    fail = failing(main_df)
    fail.to_csv(os.path.join(OUT, "part2_failing_pairs.csv"), index=False)
    # sensitivity sections
    for sec in ("tmax", "edge", "avail", "gpu", "robot", "noL"):   # noL is POST HOC (part1 §15)
        d = load(sec)
        if d is None:
            continue
        S[sec] = {"points": len(d), "max_gain_1s": {r: float(d[d.robot == r].gain_1s.max()) for r in d.robot.unique()},
                  "points_gain_ge_5pct_1s": int((d.gain_1s >= 0.05).sum()),
                  "points_gain_ge_2pct_1s": int((d.gain_1s >= 0.02).sum()),
                  "max_gain_none": {r: float(d[d.robot == r].gain_none.max()) for r in d.robot.unique()},
                  "adaptive_only_points_1s": int((d.best_fixed_1s_items.isna() & (d.ideal_1s_items > 0)).sum())}
        if sec == "noL":
            S[sec]["by_A_duty"] = d.groupby(["robot", "A", "duty"]).gain_1s.max().reset_index().to_dict("records")
        if sec == "avail":
            S[sec]["by_A_D"] = d.groupby(["robot", "A", "D"]).gain_1s.max().reset_index().to_dict("records")
        if sec == "gpu":
            g = d.groupby(["awake", "asleep", "wake", "duty"]).gain_1s.max().reset_index()
            g.to_csv(os.path.join(OUT, "part2_gpu_maxgain.csv"), index=False)
            S[sec]["max_by_combo_top"] = g.sort_values("gain_1s").tail(5).to_dict("records")
            for duty in ("once", "cont"):
                fig_heat(g[g.duty == duty].assign(cell=lambda x: x.awake.astype(str) + " W / " + x.asleep.astype(str) + " W"),
                         "cell", "wake", "gain_1s",
                         f"Light robot: largest gain over the workload grid (1 s cap), perception {duty}",
                         os.path.join(OUT, f"fig_gpu_map_{duty}"), "GPU awake / asleep power [ASSUMED]", "wake time, s [ASSUMED]")
        if sec == "robot":
            g = d.groupby(["robot", "P_bg", "duty"]).gain_1s.max().reset_index()
            g.to_csv(os.path.join(OUT, "part2_robot_maxgain.csv"), index=False)
            reg = d[d.gain_1s >= 0.05]
            S[sec]["region_ge_5pct"] = reg[["robot", "P_bg", "duty", "E", "S", "R", "gain_1s", "best_fixed_1s_name"]].head(40).to_dict("records")
            robot_maps(g)
    low = extra_low_E()
    low.to_csv(os.path.join(OUT, "part2_plot_low_E.csv.gz"), index=False)
    fig_gain(pd.concat([main_df, low], ignore_index=True), os.path.join(OUT, "fig_gain_vs_workload"))
    S["bootstrap_today"] = boot_today()
    json.dump(S, open(os.path.join(OUT, "part2_summary.json"), "w"), indent=1, default=str)
    print(json.dumps(S, indent=1, default=str)[:6000])


if __name__ == "__main__":
    import sys
    figs_only() if "--figs" in sys.argv else main()
