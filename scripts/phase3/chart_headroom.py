"""One chart: PERFECT's gain over the best simple fix, by outage length and share of the shift lost.
Left: items at full load (%). Right: orders on time at 60/80/95% load (points, 30-min deadline).
Each cell shows the largest gain over disturbance type, fleet size, load and takeover delay; an outline marks a cell
holding a case that passes the stop rule. Reads results/phase3-headroom/analysis.json; writes headroom_chart.png."""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

from scripts.phase3 import scenarios as S  # noqa: E402

BLUE = ["#cce3fd", "#b6d5f8", "#9dc8f7", "#84b9f3", "#6aabf1", "#519ced", "#338ced", "#257de0", "#2370cd",
        "#1b64be", "#1757ac", "#0f4a96", "#0e3d7e"]
INK, INK2, GRIDC, NA = "#191919", "#666666", "#e7e7e7", "#efefef"
ROWS = [(10.0, "10 s"), (60.0, "1 min"), (300.0, "5 min"), (900.0, "15 min"), (3600.0, "60 min")]
COLS = [(0.001, "0.1%"), (0.01, "1%"), (0.05, "5%"), (0.10, "10%"), (0.125, "12.5%*")]
SHORT = {"B": "breakdown", "K": "controller", "WP": "Wi-Fi zone", "WA": "Wi-Fi all", "ALL": "all together"}


def cell_table(cases, full):
    tab = {}
    for r in cases:
        if (r["load"] == "full") != full or r["type"] in ("S2", "S3"):
            continue
        m = "items" if full else "ontime30"
        g = r[f"{m}_gain"] * (100 if full else 1)
        k = (r["L"], r["share"])
        p = r["items_pass"] if full else r["service_pass"]
        cur = tab.get(k)
        if cur is None or g > cur["g"]:
            tab[k] = {"g": g, "r": r, "pass": cur["pass"] if cur else False}
        tab[k]["pass"] = tab[k]["pass"] or p
    return tab


def draw(ax, tab, vmax, unit, title):
    cmap = LinearSegmentedColormap.from_list("seq", BLUE)
    for i, (L, lname) in enumerate(ROWS):
        for j, (sh, sname) in enumerate(COLS):
            c = tab.get((L, sh))
            x, y = j, len(ROWS) - 1 - i
            if c is None:
                ax.add_patch(Rectangle((x + 0.03, y + 0.03), 0.94, 0.94, facecolor=NA, edgecolor="white", hatch="///", lw=0))
                ax.text(x + 0.5, y + 0.5, "not possible", ha="center", va="center", fontsize=7, color=INK2)
                continue
            v = max(c["g"], 0.0) / vmax
            fc = cmap(min(v, 1.0))
            ax.add_patch(Rectangle((x + 0.03, y + 0.03), 0.94, 0.94, facecolor=fc, edgecolor="white", lw=0))
            txt = "white" if v > 0.55 else INK
            r = c["r"]
            load = "full" if r["load"] == "full" else f"{int(round(r['load'] * 100))}%"
            ax.text(x + 0.5, y + 0.60, f"{c['g']:+.1f}{unit}", ha="center", va="center", fontsize=10, color=txt, weight="bold")
            ax.text(x + 0.5, y + 0.30, f"{SHORT[r['type']]}, {r['n']} rob., {load}", ha="center", va="center", fontsize=6.3, color=txt)
            if c["pass"]:
                ax.add_patch(Rectangle((x + 0.06, y + 0.06), 0.88, 0.88, fill=False, edgecolor=INK, lw=2.0))
    ax.set_xlim(0, len(COLS))
    ax.set_ylim(0, len(ROWS))
    ax.set_xticks([j + 0.5 for j in range(len(COLS))], [s for _, s in COLS], fontsize=9, color=INK2)
    ax.set_yticks([len(ROWS) - 1 - i + 0.5 for i in range(len(ROWS))], [s for _, s in ROWS], fontsize=9, color=INK2)
    ax.set_xlabel("Share of the shift lost", fontsize=9, color=INK2)
    ax.set_ylabel("Outage length", fontsize=9, color=INK2)
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(title, fontsize=10.5, color=INK, loc="left")


def main():
    a = json.load(open("results/phase3-headroom/analysis.json"))
    cases = a["cases"]
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=150)
    t_full = cell_table(cases, True)
    t_serv = cell_table(cases, False)
    draw(axes[0], t_full, max(10.0, max(c["g"] for c in t_full.values())), "%",
         "Items per shift at full load: PERFECT vs best simple fix (%)")
    draw(axes[1], t_serv, max(20.0, max(c["g"] for c in t_serv.values())), " pt",
         "Orders on time, 60–95% load, 30-min deadline (points)")
    fig.suptitle("How much could perfect reallocation add over the best simple fix? Largest gain in each cell "
                 "(over disturbance type, fleet size, load and backup delay)", fontsize=11, color=INK, x=0.01, ha="left")
    fig.text(0.01, 0.01, "Outlined: a case in this cell passes the pre-registered rule (items: ≥5% and lower 95% bound > 0; "
             "service: ≥5 points and lower bound > 0 for 2 of 3 deadlines). * one 60-min outage; no listed share fits one. "
             "30 test seeds per case; best simple fix chosen on 10 separate tuning seeds. Simulation only.",
             fontsize=7.2, color=INK2, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    fig.savefig("results/phase3-headroom/headroom_chart.png", facecolor="white")
    print("wrote results/phase3-headroom/headroom_chart.png")


if __name__ == "__main__":
    main()
