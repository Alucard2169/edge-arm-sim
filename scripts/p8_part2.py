"""Phase 8, Part 2 grid (calculation only; docs/phase8/part1_inputs.md sections 3-13; decision rule committed in §9/§13).

Sections (each written to results/phase8/part2_<section>.csv.gz, appended chunk by chunk):
  main   robots x E (21) x S (8) x R (9) x duty (6); t = E / frozen increment; edge 20 ms; A 0.991, D 5 s
  tmax   t = E / (module max - idle): light 53 W, industrial 15.96 W [S-ds]; S 3 x R 3
  edge   edge latency = max(20 ms, t / 7.3) [C from S-pre]; S 3 x R 3
  avail  A in {0.976, 0.95, 0.75, 0.5} x D in {5, 120} s; S 3 x R 3
  gpu    light: awake {4, 7, 10} W x asleep {0.5, 1.1, 3} W x wake {1 ... 30} s; S 3 x R 3; duty once / continuous
  robot  P_robot 10-320 W x anchors (light compute + 216 Wh, industrial compute + 1,467 Wh) x duty; S 3 x R 3
Pacing: single thread, nice 19, pause at Tctl >= 75 C until < 70 C, pause on battery below 50% (pace()).
Usage: python -m scripts.p8_part2 [--sections main,tmax,...] [--quick]
"""
from __future__ import annotations

import argparse
import gzip
import csv
import os
import time

import numpy as np

import scripts.p8_engine as G

OUT = os.environ.get("P8_OUT", "results/phase8")
E_GRID = np.round(np.logspace(np.log10(0.5), np.log10(600.0), 20), 4).tolist()
S_GRID = np.round(np.logspace(np.log10(19152.0), np.log10(20e6), 8), 0).tolist()
S_RED = [19152.0, 1e6, 20e6]
R_GRID = [2.0, 5.0, 8.45, 10.0, 20.0, 42.25, 50.0, 100.0, 200.0]
R_RED = [8.45, 10.0, 42.25]
DUTY = [None, 6.0, 3.0, 1.0, 0.5, "cont"]
INC_MAX = {"light": 60.0 - 7.0, "industrial": 20.0 - 4.04}
E_TODAY = {"light": 23.0 * 0.05, "industrial": 9.31 * 0.10}
P_ROBOT = [10.0, 15.0, 20.0, 30.0, 43.2, 60.0, 80.0, 120.0, 160.0, 240.0, 320.0]
ANCHOR_E0 = {"light": 216.0 * 3600, "industrial": 0.9 * 1.63e3 * 3600}
NAMED = {"eee_awake": "e-e-e [awake]", "eee_prewakeF": "e-e-e [prewake]", "eee_spec": "e-e-e [spec]",
         "eee_hold": "e-e-e [hold]", "eee_nfwait": "e-e-e [nfwait]", "LLL": "L-L-L [asleep]",
         "O_e_ondemand": "O-O-O|down e [ondemand]", "rule_TL": "O-O-O|down e [awake]",
         "BL_L": "O-O-O|down L [asleep]"}
NAMED_IND = {"eee_awake": "e-e-e [awake]", "LLL": "L-L-L [awake]", "O_e_ondemand": "O-O-O|down e [awake]",
             "rule_TL": "O-O-O|down e [awake]", "BL_L": "O-O-O|down L [awake]"}


def point(robot, E, t, S, R, duty, A=0.991, D=5.0, edge=G.EDGE, awake=None, asleep=None, wake=None,
          P_robot=None, E0=None, no_L=False):
    c = G.costs(robot, E=E, t=t, S_bits=S, R_mbps=R, edge=edge, tau=duty, awake=awake, asleep=asleep, wake=wake,
                P_robot=P_robot, E0=E0)
    tb = G.Tables(c, A=A, D=D)
    fam = G.fixed_family(c["gating"])
    names = [n for n in fam if not (no_L and "L" in n.rsplit(" [", 1)[0])]
    ev = tb.evaluate([fam[n] for n in names])
    items, over, nok, ab = ev["items"], ev["over_1s"], ev["no_keep"], ev["abandoned"]
    mode = np.array([n.rsplit("[", 1)[1][:-1] for n in names])
    allowed = ~np.isin(mode, G.FIXED_EXCLUDED)
    has_O = np.array(["O" in n.split("|")[0].split(" ")[0] for n in names])
    named = NAMED if c["gating"] else NAMED_IND
    row = {"robot": robot, "E": E, "t": c["lat_h"], "S": S, "R": R, "duty": "once" if duty is None else duty,
           "A": A, "D": D, "edge": edge, "awake": c["P_gi"], "asleep": c["P_gs"], "wake": c["wake"],
           "P_bg": c["P_bg"], "E0": c["E0"], "lat_O": c["lat_up"] + c["cpu"]["O"]}
    ix = {n: i for i, n in enumerate(names)}
    for k, n in named.items():
        if n not in ix:
            continue
        i = ix[n]
        row[f"{k}_items"], row[f"{k}_over"], row[f"{k}_nokeep"], row[f"{k}_aband"] = items[i], over[i], nok[i], ab[i]
    guard = ab[ix[named["eee_awake"]]] + 0.01
    for cap in ("1s", "none"):
        feas = allowed & (nok == 0) & ((over <= 0.05 + 1e-12) if cap == "1s" else True)
        for tag, msk in (("best_fixed", feas), ("best_local", feas & ~has_O), ("best_offload", feas & has_O)):
            if msk.any():
                j = int(np.argmax(np.where(msk, items, -np.inf)))
                row[f"{tag}_{cap}_items"], row[f"{tag}_{cap}_name"], row[f"{tag}_{cap}_aband"] = items[j], names[j], ab[j]
            else:
                row[f"{tag}_{cap}_items"], row[f"{tag}_{cap}_name"], row[f"{tag}_{cap}_aband"] = np.nan, "", np.nan
        lp = G.ideal_lp(tb, cap=(cap == "1s"), no_L=no_L)
        row[f"ideal_{cap}_items"], row[f"ideal_{cap}_aband"] = lp["items"], lp.get("abandoned", np.nan)
        row[f"ideal_{cap}_used"] = ";".join(sorted(lp.get("used", {}))) if lp["status"] == 0 else f"status {lp['status']}"
        row[f"gain_{cap}"] = lp["items"] / row[f"best_fixed_{cap}_items"] - 1
    # abandonment guard (sensitivity): both sides held to e-e-e awake + 1 point, 1 s cap
    feas_g = allowed & (nok == 0) & (over <= 0.05 + 1e-12) & (ab <= guard + 1e-12)
    bfg = float(np.max(np.where(feas_g, items, -np.inf))) if feas_g.any() else np.nan
    lpg = G.ideal_lp(tb, cap=True, guard=guard, no_L=no_L)["items"]
    row["best_fixed_guard_items"], row["ideal_guard_items"], row["gain_guard"] = bfg, lpg, lpg / bfg - 1
    return row


def jobs(section, quick=False):
    E_g = E_GRID[::4] if quick else E_GRID
    for robot in ("light", "industrial"):
        inc = G.costs(robot)["inc_h"]
        Es = sorted(set(E_g + [E_TODAY[robot]]))
        if section == "main":
            for duty in DUTY:
                yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=duty) for E in Es for S in S_GRID for R in R_GRID]
        elif section == "tmax":
            for duty in DUTY:
                yield [dict(robot=robot, E=E, t=E / INC_MAX[robot], S=S, R=R, duty=duty) for E in Es for S in S_RED for R in R_RED]
        elif section == "edge":
            for duty in DUTY:
                yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=duty, edge=max(G.EDGE, E / inc / 7.3))
                       for E in Es for S in S_RED for R in R_RED]
        elif section == "avail":
            for A in (0.976, 0.95, 0.75, 0.5):
                for D in (5.0, 120.0):
                    yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=None, A=A, D=D) for E in Es for S in S_RED for R in R_RED]
        elif section == "gpu" and robot == "light":
            for aw in (4.0, 7.0, 10.0):
                for sl in (0.5, 1.1, 3.0):
                    yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=duty, awake=aw, asleep=sl, wake=wk)
                           for wk in (1.0, 2.0, 3.5, 5.0, 7.0, 10.0, 15.0, 20.0, 30.0) for duty in (None, "cont")
                           for E in Es for S in S_RED for R in R_RED]
        elif section == "noL":       # POST HOC (added after the first main chunk was seen): no GG-CNN2 anywhere
            for duty in DUTY:
                yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=duty, no_L=True) for E in Es for S in S_RED for R in R_RED]
            for A in (0.95, 0.75, 0.5):
                yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=None, A=A, D=5.0, no_L=True) for E in Es for S in S_RED for R in R_RED]
        elif section == "robot":
            for anchor in ("light", "industrial"):
                if anchor != robot:
                    continue
                for duty in DUTY:
                    yield [dict(robot=robot, E=E, t=E / inc, S=S, R=R, duty=duty, P_robot=P, E0=ANCHOR_E0[anchor])
                           for P in P_ROBOT for E in Es for S in S_RED for R in R_RED]


def write(path, rows):
    # Fixed after the Part 2 run: the first chunk's header (light) had been reused for industrial rows, which have
    # fewer named-policy columns. Now later chunks are written under the file's existing header (missing columns
    # empty). Files written before the fix are read row by row per robot (p8_part2_analysis.load).
    new = not os.path.exists(path)
    if new:
        header = list(rows[0])
    else:
        with gzip.open(path, "rt", newline="") as f:
            header = next(csv.reader(f))
    with gzip.open(path, "at", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, restval="")
        if new:
            w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sections", default="main,tmax,edge,avail,robot,gpu")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    from scripts.q8_crop_wall_trials import pace
    os.makedirs(a.out, exist_ok=True)
    for sec in a.sections.split(","):
        path = os.path.join(a.out, f"part2_{sec}{'_quick' if a.quick else ''}.csv.gz")
        if os.path.exists(path):
            os.remove(path)
        t0, n = time.time(), 0
        for chunk in jobs(sec, a.quick):
            rows = []
            for i, kw in enumerate(chunk):
                if i % 25 == 0:
                    pace()
                rows.append(point(**kw) | {"section": sec})
            write(path, rows)
            n += len(rows)
            print(f"{time.strftime('%H:%M:%S')} {sec}: {n} points, {time.time() - t0:.0f} s", flush=True)
        print(f"{sec} done: {n} points in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
