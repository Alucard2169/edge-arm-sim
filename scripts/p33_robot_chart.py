"""Design chart: where battery-aware perception placement can pay, across real robots (P3-3).

Applies the fluid bound of F8 / H2c (sim.experiment.fluid_regime, validated
out of sample in results/p2-2b-c6d0eff) to mobile manipulators with
official, post-2015 specifications. No policy is searched: the bound needs
only each fixed path's long-run deliveries per second and per joule.

Each robot is crossed with two perception-compute options for the heavy
model, so the chart separates the platform from the compute choice:
    integrated  heavy model on a GPU that is part of the main computer
                (Jetson Xavier NX figures of the industrial profile, no gating)
    add-on      heavy model on a separate Jetson AGX Orin that sleeps when
                unused (figures of the light profile)
The light model runs on the robot's main computer: +20 W burst on an
Intel NUC / i5-i7 class PC (light profile), +2 W on a Jetson (industrial).

rho = usable battery energy / energy the fastest fixed path needs for the
shift. The bound depends on rho, not on the shift length (F8).

Outputs: robots.csv (inputs and sources), chart.csv (per robot x compute x
object set: zone, peak, value at the robot's real battery for 4 h and 8 h
shifts), curves.csv, fig_design_chart.png/pdf, summary.txt, manifest.json.

Usage:
    python -m scripts.p33_robot_chart --out results/p3-3-<hash> [--workers 8]
"""

from __future__ import annotations

import argparse
import datetime
import multiprocessing as mp
import os
from dataclasses import replace

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from scripts.p22_bound_validation import blind_policies, p_fast
from sim.experiment import TUNING_SEEDS, fluid_regime, long_run_rates
from sim.metrics import git_state, write_manifest
from sim.params import INDUSTRIAL, LIGHT, P
from sim.shift import make_scenario

RHOS = tuple(round(0.30 + 0.01 * k, 2) for k in range(91))     # 0.30 .. 1.20
OBJECTS = ("measured", "household")
ENV = "mid-ap"
SHIFTS_H = (4.0, 8.0)

# name, label, battery Wh (nominal), usable share, runtime h, runtime condition, main computer,
# arm move increment W, arm idle W, year, sources
ROBOTS = [
    dict(name="stretch3", label="Hello Robot Stretch 3", wh=216.0, usable=1.0, runtime_h=5.0,
         cond="light CPU load", main="nuc", arm_move=0.0, arm_idle=0.0, year=2023,
         src="hello-stretch3.com/stretch-3-product (5 h light CPU); 216 Wh as in sim/params.py LIGHT"),
    dict(name="stretch4", label="Hello Robot Stretch 4", wh=512.0, usable=1.0, runtime_h=8.0,
         cond="light CPU load", main="nuc", arm_move=0.0, arm_idle=0.0, year=2026,
         src="Hello Robot Stretch 4 data sheet Rev5 (2026): 512 Wh LiFePO4, runtime 8 h (light CPU load), "
             "Intel NUC 15 + Jetson Orin NX"),
    dict(name="tiago", label="PAL TIAGo (1 battery)", wh=36.0 * 20.0, usable=1.0, runtime_h=4.5,
         cond="autonomy 4-5 h, midpoint", main="nuc", arm_move=0.0, arm_idle=0.0, year=2015,
         src="pal-robotics.com/datasheet/tiago: battery 36 V 20 Ah, autonomy 4-5 h (1 battery), Intel i5/i7"),
    dict(name="spot_arm", label="Boston Dynamics Spot + Arm", wh=564.0, usable=1.0, runtime_h=1.5,
         cond="average runtime 90 min", main="nuc", arm_move=0.0, arm_idle=0.0, year=2020,
         src="bostondynamics.com/products/spot: 564 Wh, average runtime 90 min; Spot Arm data sheet (2020)"),
    dict(name="mir250_xarm6", label="MiR250 + UFactory xArm 6", wh=None, usable=None, runtime_h=None,
         cond="industrial profile", main="jetson", arm_move=None, arm_idle=None, year=2020,
         src="sim/params.py INDUSTRIAL (MiR250 1.63 kWh, 13 h; xArm 6 8.4 W min, 200 W typical)"),
    dict(name="mir250_kinova", label="MiR250 + Kinova Gen3", wh=None, usable=None, runtime_h=None,
         cond="industrial base", main="jetson", arm_move=36.0, arm_idle=0.0, year=2020,
         src="MiR250 as INDUSTRIAL; kinovarobotics.com/product/gen3-robots: average power 36 W "
             "(taken as the motion increment, idle 0 W [choice])"),
]


def _v(value, unit, label, src):
    return P(value, unit, label, src)


def profile_for(robot: dict, compute: str):
    """RobotProfile for one robot and one compute option."""
    if robot["name"].startswith("mir250"):
        base = INDUSTRIAL
        prof = base
        if robot["arm_move"] is not None:
            prof = replace(prof, p_arm_move_w=_v(robot["arm_move"], "W", "cited", robot["src"]),
                           p_arm_idle_w=_v(robot["arm_idle"], "W", "choice", robot["src"]))
    else:
        cap = robot["wh"] * robot["usable"] * 3600.0
        prof = replace(LIGHT,
                       capacity_j=_v(cap, "J", "cited", robot["src"]),
                       p_base_w=_v(robot["wh"] / robot["runtime_h"], "W", "calc",
                                   f"{robot['wh']:g} Wh / {robot['runtime_h']:g} h ({robot['cond']}), {robot['src']}"),
                       p_arm_move_w=_v(robot["arm_move"], "W", "choice", "inside the rated-runtime average"),
                       p_arm_idle_w=_v(robot["arm_idle"], "W", "choice", "inside the rated-runtime average"))
    # light model on the main computer
    light_src = LIGHT if robot["main"] == "nuc" else INDUSTRIAL
    prof = replace(prof, p_light_inc_w=light_src.p_light_inc_w, lat_light_s=light_src.lat_light_s)
    # heavy model
    heavy_src = INDUSTRIAL if compute == "integrated" else LIGHT
    keys = ("p_compute_standby_w", "p_heavy_inc_w", "gpu_gating", "p_gpu_idle_w", "p_gpu_sleep_w",
            "gpu_wake_s", "gpu_idle_timeout_s", "lat_heavy_s")
    prof = replace(prof, **{k: getattr(heavy_src, k) for k in keys})
    return replace(prof, name=f"{robot['name']}/{compute}", description=f"{robot['label']}, {compute} heavy GPU")


def _job(args):
    robot, compute, obj = args
    prof = profile_for(robot, compute)
    scn = replace(make_scenario("industrial", ENV, obj, 8.0, 1.0), profile=prof)
    df, _ = long_run_rates(scn, blind_policies(), TUNING_SEEDS)
    r = df[df.feasible]
    pf = p_fast(r)
    kl = r.per_j.idxmax()
    rho_lean = float((r.per_s[kl] / r.per_j[kl]) / pf)
    T = 8 * 3600.0
    curve = [{"robot": robot["name"], "compute": compute, "objects": obj, "rho": rho,
              "bound_pct": fluid_regime(r, T, rho * T * pf).mix_gain_pct} for rho in RHOS]
    cv = pd.DataFrame(curve)
    k = cv.bound_pct.idxmax()
    zone = cv[cv.bound_pct >= 0.5]
    row = {"robot": robot["name"], "label": robot["label"], "compute": compute, "objects": obj,
           "fastest_path": r.per_s.idxmax(), "leanest_path": kl, "p_fast_w": pf,
           "rho_lean": rho_lean, "peak_bound_pct": float(cv.bound_pct[k]), "rho_at_peak": float(cv.rho[k]),
           "zone_lo_rho": float(zone.rho.min()) if len(zone) else np.nan,
           "zone_hi_rho": float(zone.rho.max()) if len(zone) else np.nan,
           "capacity_j": prof.capacity_j.value}
    for h in SHIFTS_H:
        Th = h * 3600.0
        row[f"rho_real_{h:g}h"] = prof.capacity_j.value / (Th * pf)
        row[f"bound_real_{h:g}h_pct"] = fluid_regime(r, Th, prof.capacity_j.value).mix_gain_pct
    print("done", robot["name"], compute, obj, f"peak {row['peak_bound_pct']:.2f}%", flush=True)
    return row, curve


def fig(chart: pd.DataFrame, curves: pd.DataFrame, stem: str) -> list[str]:
    """Measured grasp success only (the household panel is zero everywhere; see chart.csv)."""
    names = [r["name"] for r in ROBOTS]
    labels = {r["name"]: r["label"] for r in ROBOTS}
    cols = {"integrated": "#3b6fb6", "add-on": "#d1495b"}
    fig, ax = plt.subplots(figsize=(9.5, 5.8))
    y, yt, yl = 0.0, [], []
    for n in names:
        for comp in ("integrated", "add-on"):
            c = chart[(chart.robot == n) & (chart.compute == comp) & (chart.objects == "measured")].iloc[0]
            col = cols[comp]
            if not np.isnan(c.zone_lo_rho):
                lo, hi = c.zone_lo_rho - 0.005, c.zone_hi_rho + 0.005
                ax.fill_between([lo, hi], y - 0.32, y + 0.32, color=col, alpha=0.45, lw=0)
            for h, mk, fill in ((8.0, "o", True), (4.0, "s", False)):
                rr = c[f"rho_real_{h:g}h"]
                if rr <= 1.2:
                    ax.plot(rr, y, mk, color=col, ms=6, mfc=col if fill else "white", mew=1.4, zorder=3)
                else:
                    ax.plot(1.2, y, ">", color=col, ms=6, mfc=col if fill else "white", mew=1.4, clip_on=False, zorder=3)
            txt = (f"peak {c.peak_bound_pct:.1f}% at ρ≈{c.rho_at_peak:.2f}" if c.peak_bound_pct >= 0.5
                   else f"≤ {max(c.peak_bound_pct, 0.0):.2f}% everywhere")
            txt += f"   | own battery: {c.bound_real_8h_pct:.1f}% (8 h), {c.bound_real_4h_pct:.1f}% (4 h)"
            ax.text(1.235, y, txt, va="center", fontsize=7.5, color=col, transform=ax.transData, clip_on=False)
            yt.append(y)
            yl.append(f"{labels[n]}  ·  {comp} GPU")
            y -= 1
        y -= 0.6
    ax.axvline(1.0, color="grey", lw=0.8, ls=":")
    ax.set_xlim(0.15, 1.2)
    ax.set_ylim(y + 0.6, 0.8)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=8)
    ax.set_xlabel("ρ = usable battery / energy the fastest path needs for the shift")
    ax.grid(axis="x", alpha=0.3)
    ax.plot([], [], "s", color="grey", alpha=0.45, ms=9, label="zone where a battery rule can add ≥ 0.5%")
    ax.plot([], [], "o", color="grey", label="robot's own battery, 8 h shift")
    ax.plot([], [], "s", color="grey", mfc="white", label="robot's own battery, 4 h shift")
    ax.plot([], [], ">", color="grey", label="beyond ρ = 1.2")
    ax.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, frameon=False)
    ax.set_title("Can battery-aware vision placement pay? Fluid-bound prediction, measured grasp success", fontsize=10)
    fig.subplots_adjust(left=0.30, right=0.62, top=0.93, bottom=0.22)
    out = []
    for ext in ("png", "pdf"):
        fig.savefig(f"{stem}.{ext}", dpi=170)
        out.append(f"{stem}.{ext}")
    plt.close(fig)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    git0 = git_state()
    os.makedirs(args.out, exist_ok=True)

    rob = []
    for r in ROBOTS:
        p = profile_for(r, "integrated")
        rob.append({"robot": r["name"], "label": r["label"], "year": r["year"],
                    "usable_wh": p.capacity_j.value / 3600, "p_base_w": p.p_base_w.value,
                    "p_arm_move_w": p.p_arm_move_w.value, "p_light_inc_w": p.p_light_inc_w.value,
                    "main_computer": r["main"], "source": r["src"]})
    pd.DataFrame(rob).to_csv(f"{args.out}/robots.csv", index=False)

    jobs = [(r, c, o) for r in ROBOTS for c in ("integrated", "add-on") for o in OBJECTS]
    with mp.get_context("fork").Pool(args.workers) as pool:
        out = pool.map(_job, jobs, chunksize=1)
    chart = pd.DataFrame([o[0] for o in out])
    curves = pd.DataFrame([row for o in out for row in o[1]])
    chart.to_csv(f"{args.out}/chart.csv", index=False)
    curves.to_csv(f"{args.out}/curves.csv", index=False)
    files = [f"{args.out}/{f}" for f in ("robots.csv", "chart.csv", "curves.csv")]
    files += fig(chart, curves, f"{args.out}/fig_design_chart")

    cols = ["label", "compute", "objects", "fastest_path", "leanest_path", "peak_bound_pct", "zone_lo_rho",
            "zone_hi_rho", "rho_real_8h", "bound_real_8h_pct", "rho_real_4h", "bound_real_4h_pct"]
    L = ["P3-3: design chart, fluid bound across robots (env " + ENV + ")", "",
         chart[cols].round(3).to_string(index=False)]
    with open(f"{args.out}/summary.txt", "w") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))
    files.append(f"{args.out}/summary.txt")
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"robots": ROBOTS, "rhos": [RHOS[0], RHOS[-1], len(RHOS)], "env": ENV,
                          "tuning_seeds": TUNING_SEEDS}, git_at_start=git0)


if __name__ == "__main__":
    main()
