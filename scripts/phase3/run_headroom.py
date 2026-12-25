"""Main run of the headroom check (docs/phase3-headroom/stop_rule.md). Single thread, paced, resumable.

Unit = (fleet size, load, seed). For each unit: the no-disturbance run, then every disturbance case with the policies
that can differ in that type (identical ones are skipped and expanded in the analysis; checks.py verifies them):
  B:  C0, C1q*, C4                      (C2 = C0, C3 = C1, PERFECT = C0)
  S2, S3: C0                            (every policy identical)
  K:  C0, C1q*, C2t*, C3q*t*            (C4 = C0, PERFECT = no-disturbance run)
  WP, WA: C0, C1q*                      (C2 = C0, C3 = C1, C4 = C0, PERFECT = no-disturbance run)
  ALL: C0, C1q*, C2t*, C3q*t*, C4, PERFECT
Output: results/phase3-headroom/runs.jsonl.gz, one line per (unit, type, case); per policy a list of integers
(FIELDS below). Run: python -m scripts.phase3.run_headroom [--sets tune,test] [--long-queues CASEFILE]
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import time

import numpy as np

from scripts.phase3 import fleet_sim as F
from scripts.phase3 import scenarios as S
from scripts.phase3.pacing import pace

OUT = "results/phase3-headroom"
GRID = 10.0
FIELDS = (["items", "delivered"] + [f"ontime{int(d / 60)}" for d in S.DEADLINES] + [f"late{int(d / 60)}" for d in S.DEADLINES]
          + [f"undet{int(d / 60)}" for d in S.DEADLINES]
          + [f"{g}_{f}" for g in ("early", "last") for f in ["n_ev"] + [f"xlate{int(d / 60)}" for d in S.DEADLINES]
             + ["clear_sum_s", "n_censored", "clear_max_s"]]
          + [f"unattributed{int(d / 60)}" for d in S.DEADLINES])


def pols_for(dtype, qs=S.QS):
    c1 = [F.policy("C1", q=q) for q in qs]
    c2 = [F.policy("C2", tau=t) for t in S.TAUS]
    c3 = [F.policy("C3", q=q, tau=t) for q in qs for t in S.TAUS]
    if dtype == "B":
        return [F.policy("C0")] + c1 + [F.policy("C4")]
    if dtype in ("S2", "S3", "NONE"):
        return [F.policy("C0")]
    if dtype == "K":
        return [F.policy("C0")] + c1 + c2 + c3
    if dtype in ("WP", "WA"):
        return [F.policy("C0")] + c1
    if dtype == "ALL":
        return [F.policy("C0")] + c1 + c2 + c3 + [F.policy("C4"), F.policy("PERFECT")]
    raise ValueError(dtype)


class Clean:
    """No-disturbance reference for one unit: delivery and lateness by base-order key, backlog on the grid."""

    def __init__(self, od, deliv):
        self.arr = np.asarray(od.arr)
        self.deliv = deliv
        self.grid = np.arange(0.0, F.T_SHIFT + GRID / 2, GRID)
        self.open = open_on_grid(self.arr, deliv, self.grid)
        self.late = [late_flags(self.arr, deliv, D) for D in S.DEADLINES]


def open_on_grid(arr, deliv, grid):
    a = np.sort(arr)
    d = np.sort(deliv[np.isfinite(deliv)])
    return np.searchsorted(a, grid, side="right") - np.searchsorted(d, grid, side="right")


def late_flags(arr, deliv, D):
    fin = np.isfinite(deliv)
    return (fin & (deliv - arr > D)) | (~fin & (arr + D <= F.T_SHIFT))


def metrics(od, res, clean: Clean | None, windows):
    arr = np.asarray(od.arr)
    d = res.deliv_t
    fin = np.isfinite(d)
    row = [int(res.items), int(res.delivered)]
    if od.full_load:
        return row + [0] * (len(FIELDS) - 2)
    ont, lat, und = [], [], []
    lates = []
    for D in S.DEADLINES:
        on = fin & (d - arr <= D)
        lt = late_flags(arr, d, D)
        ont.append(int(on.sum()))
        lat.append(int(lt.sum()))
        und.append(int((~fin & (arr + D > F.T_SHIFT)).sum()))
        lates.append(lt)
    row += ont + lat + und
    grp = {g: [0, 0, 0, 0, 0.0, 0, 0.0] for g in ("early", "last")}
    unattr = [0, 0, 0]
    if clean is not None and windows:
        key = np.asarray(od.key)
        has = key >= 0
        starts = np.asarray([w[0] for w in windows])
        ends = np.asarray([w[1] for w in windows])
        is_last = starts >= F.T_SHIFT - 3600.0
        for i in range(len(windows)):
            g = "last" if is_last[i] else "early"
            grp[g][0] += 1
        for j, D in enumerate(S.DEADLINES):
            late_c = np.zeros(len(arr), dtype=bool)
            late_c[has] = clean.late[j][key[has]]
            newly = lates[j] & ~late_c
            fixed = ~lates[j] & late_c & has
            for mask, sgn in ((newly, 1), (fixed, -1)):
                if not mask.any():
                    continue
                idx = np.searchsorted(starts, arr[mask] + D, side="right") - 1
                unattr[j] += sgn * int((idx < 0).sum())
                idx = idx[idx >= 0]
                last_mask = is_last[idx]
                grp["last"][1 + j] += sgn * int(last_mask.sum())
                grp["early"][1 + j] += sgn * int((~last_mask).sum())
        op = open_on_grid(arr, d, clean.grid)
        for i in range(len(windows)):
            g = "last" if is_last[i] else "early"
            e = ends[i]
            later = starts[starts > e]
            nxt = float(later.min()) if later.size else F.T_SHIFT
            g0 = int(math.ceil(e / GRID - 1e-9))
            g1 = int(math.floor(nxt / GRID + 1e-9))
            seg = np.flatnonzero(op[g0:g1 + 1] <= clean.open[g0:g1 + 1] + 1)
            if seg.size:
                ct = (g0 + seg[0]) * GRID - e
                ct = max(ct, 0.0)
                grp[g][4] += ct
                grp[g][6] = max(grp[g][6], ct)
            else:
                ct = nxt - e
                grp[g][4] += ct
                grp[g][5] += 1
                grp[g][6] = max(grp[g][6], ct)
    for g in ("early", "last"):
        v = grp[g]
        row += [v[0], v[1], v[2], v[3], int(round(v[4])), v[5], int(round(v[6]))]
    row += unattr
    return row


def unit(n_idx, n, load_idx, load, set_name, seed, mu, qs=S.QS, only=None, local=False):
    """Yields output lines for one (fleet, load, seed) unit. only: optional set of (type, L, share) to run."""
    full = load == "full"
    lam = None if full else load * mu[str(n)]
    base = F.make_base(seed, n_idx, 3 if full else load_idx, lam, full_load_n=n * 500 if full else None)
    od0 = F.merge(base, full_load=full)
    r0 = F.simulate(od0, n, [], F.policy("C0"))
    clean = None if full else Clean(od0, r0.deliv_t)
    head = {"set": set_name, "seed": seed, "n": n, "load": load}
    if only is None and not local:
        yield dict(head, type="NONE", L=0, share=0, k=0, extra=False, arrived=r0.arrived,
                   pols={"C0": metrics(od0, r0, clean, [])})
    spikes = {}
    for dtype in (["WA"] if local else S.types_for(load)):
        cases = [(0.0, 0.0, 0, False)] if dtype in ("S2", "S3") else S.combos()
        for (L, sh, k, extra) in cases:
            if only is not None and (dtype, L, sh) not in only:
                continue
            ev, sp = S.build_events(dtype, L, sh, k, set_name, seed, n) if dtype not in ("S2", "S3") else ([], int(dtype[1]))
            if sp is not None and not full:
                if sp not in spikes:
                    s0 = S.spike_start(set_name, seed)
                    spikes[sp] = F.merge(base, F.make_spike(seed, n_idx, load_idx, lam, sp, s0))
                od = spikes[sp]
            else:
                sp = None if full else sp
                od = od0
            windows = S.event_windows(dtype, ev, set_name, seed, sp)
            pols = {}
            for p in ([F.policy("LOCAL")] if local else pols_for(dtype, qs)):
                r = F.simulate(od, n, ev, p)
                pols[p.name] = metrics(od, r, clean, windows)
            if dtype in ("K", "WP", "WA") and not local:
                # PERFECT = the no-disturbance run (verified in checks.py), measured against this case's windows
                pols["PERFECT"] = metrics(od0, r0, clean, windows)
            yield dict(head, type=dtype, L=L, share=sh, k=k, extra=extra, arrived=sum(1 for a in od.arr if a <= F.T_SHIFT),
                       n_windows=len(windows), pols=pols)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", default="tune,test")
    ap.add_argument("--fleets", default=",".join(str(n) for n in S.FLEETS))
    ap.add_argument("--loads", default="0.6,0.8,0.95,full")
    ap.add_argument("--out", default=os.path.join(OUT, "runs.jsonl.gz"))
    ap.add_argument("--long-queues", default=None, help="JSON list of cases [n, load, type, L, share] for Q 16/32")
    ap.add_argument("--local", action="store_true", help="run only LOCAL on WA cases (60/80/95%% load)")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    mu = json.load(open(os.path.join(OUT, "calibration.json")))["mu_orders_per_s"]
    loads = [("full" if x == "full" else float(x)) for x in args.loads.split(",")]
    fleets = [int(x) for x in args.fleets.split(",")]
    qs, only_by = S.QS, None
    if args.long_queues:
        qs = S.QS_LONG
        only_by = {}
        for (n, load, dt, L, sh) in json.load(open(args.long_queues)):
            only_by.setdefault((int(n), load), set()).add((dt, float(L), float(sh)))
    done_path = args.out + ".done"
    done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
    log = open(os.path.join(OUT, "run_local.log" if args.local else ("run.log" if not args.long_queues else "run_long.log")), "a")

    def say(msg):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    say(f"start sets={args.sets} fleets={fleets} loads={loads} qs={qs}")
    t_start, n_units, paused = time.time(), 0, 0.0
    for load in loads:
        load_idx = S.LOADS.index(load)
        for n in fleets:
            n_idx = S.FLEETS.index(n)
            if only_by is not None and (n, load) not in only_by:
                continue
            for set_name in args.sets.split(","):
                for seed in S.SEED_SETS[set_name][1]:
                    tag = f"{n}:{load}:{set_name}:{seed}"
                    if tag in done:
                        continue
                    paused += pace(log=say)
                    t0 = time.time()
                    lines = list(unit(n_idx, n, load_idx, load, set_name, seed, mu, qs,
                                      None if only_by is None else only_by[(n, load)], local=args.local))
                    with gzip.open(args.out, "at") as f:
                        for ln in lines:
                            f.write(json.dumps(ln, separators=(",", ":")) + "\n")
                    with open(done_path, "a") as f:
                        f.write(tag + "\n")
                    n_units += 1
                    say(f"unit {tag} lines={len(lines)} {time.time() - t0:.1f}s")
    say(f"finished units={n_units} wall={time.time() - t_start:.0f}s paused={paused:.0f}s")


if __name__ == "__main__":
    main()
