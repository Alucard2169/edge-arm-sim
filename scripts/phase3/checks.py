"""Checks before any result (docs/phase3-headroom/stop_rule.md, section 5). Writes results/phase3-headroom/checks.json.

0. Inputs: setup e counts and durations equal the frozen final experiment's files.
1. No lost or duplicated orders: invariant check after every run, on 3,000 random stress scenarios (overlapping
   disturbances of every kind, every policy, 1-16 robots, all loads).
2. With no failure every policy gives the same result (identical delivery times), with and without a spike.
3. One robot at full load matches a hand calculation (mean time per order, throughput, items per order).
4. Skipped-as-identical policies really are identical on a subset of the real cases.
5. Determinism: the same inputs give the same outputs.
Run: python -m scripts.phase3.checks   (single thread, paced)
"""
from __future__ import annotations

import json
import os
import time

import numpy as np

from scripts.phase3 import fleet_sim as F
from scripts.phase3 import scenarios as S
from scripts.phase3.pacing import pace

OUT = "results/phase3-headroom"
ALL_POLS = ([F.policy("C0"), F.policy("C4"), F.policy("PERFECT")] + [F.policy("C1", q=q) for q in S.QS + S.QS_LONG]
            + [F.policy("C2", tau=t) for t in S.TAUS] + [F.policy("C3", q=q, tau=t) for q in S.QS for t in S.TAUS])


def check_inputs():
    cnt = {}
    for line in open("results/q10-final/trials.jsonl"):
        r = json.loads(line)
        if r.get("kind", "final") != "final" or r["arm"] != "e":
            continue
        o = "lost" if r["outcome"] == "error" else r["outcome"]
        cnt.setdefault(r["attempt"], {}).setdefault(o, 0)
        cnt[r["attempt"]][o] += 1
    order = ("success", "not_lifted", "dropped_in_bin_a", "lost", "timeout")
    counts = tuple(tuple(cnt[k].get(o, 0) for o in order) for k in range(3))
    dur = json.load(open("results/q10-final/analysis.json"))["durations"]["t_type"]
    durs = tuple(dur[o] for o in order)
    ok = counts == F.E_COUNTS and all(abs(a - b) < 1e-9 for a, b in zip(durs, F.E_DUR))
    return {"pass": bool(ok), "counts_file": counts, "durations_file": durs, "item_success_chain": F.P_ITEM,
            "mean_pick_time_per_item_s": F.E_PICK_S}


def random_events(rng, n):
    ev = []
    for kind in ("B", "K", "WP", "WA"):
        k = int(rng.integers(0, 7))
        if k == 0:
            continue
        L = rng.uniform(5, 3000, k)
        if kind in ("B", "K"):   # non-overlapping per robot / controller
            free = max(F.T_SHIFT - L.sum(), 0.0)
            u = np.sort(rng.uniform(0, free, k))
            s = u + np.concatenate([[0.0], np.cumsum(L)[:-1]])
        else:
            s = rng.uniform(0, F.T_SHIFT - L)
        for si, Li in zip(s, L):
            if kind == "B":
                a = int(rng.integers(0, n))
            elif kind == "WP":
                a = int(rng.integers(0, F.N_ZONES))
            else:
                a = 0
            ev.append((kind, float(si), float(min(si + Li, F.T_SHIFT)), a))
    # breakdowns of one robot must not overlap: keep B non-overlapping globally (as in the real cases)
    ev.sort(key=lambda e: (e[1], e[0]))
    return ev


def check_stress(n_scen=3000, seed=7):
    rng = np.random.default_rng(seed)
    fails = []
    n_runs = 0
    for i in range(n_scen):
        if i % 100 == 0:
            pace()
        n = int(rng.choice([1, 2, 4, 8, 16]))
        load = rng.choice([0.3, 0.6, 0.95, 1.2, -1.0])
        lam = float(load) * n / 152.0
        if load < 0:
            od = F.merge(F.make_base(90000 + i, 0, 3, None, full_load_n=n * 500), full_load=True)
        else:
            base = F.make_base(90000 + i, 0, 0, lam)
            sp = F.make_spike(90000 + i, 0, 0, lam, 3, float(rng.uniform(0, F.T_SHIFT - 1800))) if rng.random() < 0.3 else None
            od = F.merge(base, sp)
        ev = random_events(rng, n)
        pols = [ALL_POLS[j] for j in rng.choice(len(ALL_POLS), size=4, replace=False)]
        for p in pols:
            n_runs += 1
            try:
                r = F.simulate(od, n, ev, p, check=True)
                arrived = sum(1 for a in od.arr if a <= F.T_SHIFT)
                if r.arrived != arrived or r.delivered != int(np.isfinite(r.deliv_t).sum()):
                    raise F.SimError("arrival or delivery count mismatch")
            except Exception as e:  # noqa: BLE001
                fails.append({"scenario": i, "policy": p.name, "n": n, "load": float(load), "error": repr(e)})
    return {"pass": not fails, "scenarios": n_scen, "runs": n_runs, "failures": fails[:20], "n_failures": len(fails)}


def check_identity(mu):
    res = []
    for n_idx, n in enumerate(S.FLEETS):
        for load_idx, load in enumerate((0.60, 0.95, "full")):
            for seed in (1000, 2000, 2001):
                pace()
                if load == "full":
                    ods = {"none": F.merge(F.make_base(seed, n_idx, 3, None, full_load_n=n * 500), full_load=True)}
                else:
                    lam = load * mu[str(n)]
                    base = F.make_base(seed, n_idx, load_idx, lam)
                    ods = {"none": F.merge(base)}
                    for m in (2, 3):
                        ods[f"S{m}"] = F.merge(base, F.make_spike(seed, n_idx, load_idx, lam, m, S.spike_start("test" if seed >= 2000 else "tune", seed)))
                for tag, od in ods.items():
                    ref = F.simulate(od, n, [], F.policy("C0")).deliv_t
                    bad = [p.name for p in ALL_POLS if not np.array_equal(F.simulate(od, n, [], p).deliv_t, ref)]
                    res.append({"n": n, "load": load, "seed": seed, "orders": tag, "differs": bad})
    return {"pass": all(not r["differs"] for r in res), "cases": len(res), "policies": len(ALL_POLS),
            "failures": [r for r in res if r["differs"]]}


def check_one_robot(n_seeds=2000):
    # hand calculation
    ex = np.mean([np.mean(np.abs(np.linspace(0, F.X_MAX, 400001) - xs)) for xs in F.STATIONS_X])
    ex_exact = np.mean([(xs ** 2 + (F.X_MAX - xs) ** 2) / (2 * F.X_MAX) for xs in F.STATIONS_X])
    ey = (F.Y_MIN + F.Y_MAX) / 2
    leg = (ex_exact + ey) / F.SPEED
    em = 1 + F.MEAN_EXTRA_ITEMS
    es = 2 * leg + em * F.E_PICK_S + (em - 1) * F.ITEM_GAP_S + F.UNLOAD_S
    hand = {"mean_x_distance_m": ex_exact, "numeric_check_m": float(ex), "mean_y_m": ey, "travel_leg_s": leg,
            "mean_time_per_order_s": es, "throughput_orders_per_h": 3600 / es,
            "items_per_order": em * F.P_ITEM, "items_per_shift": F.T_SHIFT / es * em * F.P_ITEM}
    durs, items, orders, m_del = [], 0, 0, 0
    for s in range(n_seeds):
        if s % 200 == 0:
            pace()
        od = F.merge(F.make_base(50000 + s, 0, 3, None, full_load_n=400), full_load=True)
        r = F.simulate(od, 1, [], F.policy("C0"))
        fin = np.isfinite(r.deliv_t)
        d = np.sort(r.deliv_t[fin])
        durs.extend(np.diff(d).tolist())       # time per order after the first (robot starts at a station)
        items += r.items
        orders += r.delivered
        m_del += int(np.asarray(od.m)[fin].sum())
    durs = np.asarray(durs)
    sim = {"mean_time_per_order_s": float(durs.mean()), "se_s": float(durs.std(ddof=1) / np.sqrt(len(durs))),
           "throughput_orders_per_h": 3600 / float(durs.mean()), "items_per_order": items / orders,
           "items_per_shift": items / n_seeds, "orders": int(orders)}
    # conditional hand values: the same formulas with the order sizes actually drawn (tests the pick chain itself)
    mb = m_del / orders
    hand["conditional_on_drawn_sizes"] = {"mean_items_drawn_per_delivered_order": mb,
                                          "items_per_order": mb * F.P_ITEM,
                                          "mean_time_per_order_s": 2 * leg + mb * F.E_PICK_S + (mb - 1) * F.ITEM_GAP_S + F.UNLOAD_S}
    rel = {k: sim[k] / hand[k] - 1 for k in ("mean_time_per_order_s", "throughput_orders_per_h", "items_per_order")}
    cond = hand["conditional_on_drawn_sizes"]
    rel["conditional_items_per_order"] = sim["items_per_order"] / cond["items_per_order"] - 1
    rel["conditional_time_per_order"] = sim["mean_time_per_order_s"] / cond["mean_time_per_order_s"] - 1
    # items per shift differs from the renewal value by the unfinished last order and the first leg from a station
    rel["items_per_shift"] = sim["items_per_shift"] / hand["items_per_shift"] - 1
    ok = all(abs(rel[k]) < 0.01 for k in ("mean_time_per_order_s", "throughput_orders_per_h", "items_per_order")) \
        and abs(rel["items_per_shift"]) < 0.02 \
        and abs(rel["conditional_items_per_order"]) < 0.005 and abs(rel["conditional_time_per_order"]) < 0.005
    return {"pass": bool(ok), "hand": hand, "sim": sim, "relative_difference": rel,
            "limits": "1% for time, throughput and items per order; 2% for items per shift (end effects); "
                      "0.5% for the conditional values",
            "history": "First run (200 seeds) failed: items per order +1.15% (limit 1%). Cause: those seeds drew "
                       "larger orders (2.515 items per order over all 400 orders, vs 2.5); the pick draws match the "
                       "chain exactly (2,000,000 items: success 0.8636 vs 0.8634). Re-run with 2,000 seeds and the "
                       "conditional values added; limits unchanged. First run kept in "
                       "checks_first_run_one_robot_failed.json."}


def check_pruning(mu):
    """C2 = C0 and C3 = C1 when the controller never fails; C4 = C0 when no robot breaks; PERFECT = no-disturbance
    run when only K, WP or WA occur; PERFECT = C0 under breakdowns only; everything = C0 under spikes only."""
    fails, n_cmp = [], 0
    n_idx, n = 1, 8
    for load_idx, load in ((1, 0.80), (3, "full")):
        for seed in (1000, 2000):
            set_name = "tune" if seed < 2000 else "test"
            if load == "full":
                base = F.make_base(seed, n_idx, 3, None, full_load_n=n * 500)
                lam = None
            else:
                lam = load * mu[str(n)]
                base = F.make_base(seed, n_idx, load_idx, lam)
            od0 = F.merge(base, full_load=(load == "full"))
            clean = F.simulate(od0, n, [], F.policy("C0")).deliv_t
            for (L, sh, k, _x) in S.combos():
                pace()
                for dt in ("B", "K", "WP", "WA"):
                    ev, _ = S.build_events(dt, L, sh, k, set_name, seed, n)
                    run = {p.name: F.simulate(od0, n, ev, p).deliv_t for p in ALL_POLS}
                    pairs = []
                    if dt in ("B", "WP", "WA"):
                        pairs += [(f"C2t{int(t)}", "C0") for t in S.TAUS]
                        pairs += [(f"C3q{q}t{int(t)}", f"C1q{q}") for q in S.QS for t in S.TAUS]
                    if dt in ("K", "WP", "WA"):
                        pairs += [("C4", "C0")]
                    if dt == "B":
                        pairs += [("PERFECT", "C0")]
                    for a, b in pairs:
                        n_cmp += 1
                        if not np.array_equal(run[a], run[b]):
                            fails.append({"load": load, "seed": seed, "L": L, "share": sh, "type": dt, "a": a, "b": b})
                    if dt in ("K", "WP", "WA"):
                        n_cmp += 1
                        if not np.array_equal(run["PERFECT"], clean):
                            fails.append({"load": load, "seed": seed, "L": L, "share": sh, "type": dt, "a": "PERFECT", "b": "clean"})
    return {"pass": not fails, "comparisons": n_cmp, "failures": fails[:20]}


def check_local(mu):
    """LOCAL (added 2026-12-25 13:10): = PERFECT without WA and at full load; with WA no order that arrives during
    the outage is delivered before it ends; invariants hold."""
    fails, n_cmp = [], 0
    for n_idx, n in enumerate(S.FLEETS):
        for load_idx, load in ((0, 0.60), (2, 0.95), (3, "full")):
            for seed in (1000, 2000):
                pace()
                set_name = "tune" if seed < 2000 else "test"
                full = load == "full"
                od = F.merge(F.make_base(seed, n_idx, 3 if full else load_idx, None if full else load * mu[str(n)],
                                         full_load_n=n * 500 if full else None), full_load=full)
                arr = np.asarray(od.arr)
                for (L, sh, k, _x) in S.combos():
                    for dt in ("B", "K", "WP", "WA"):
                        ev, _ = S.build_events(dt, L, sh, k, set_name, seed, n)
                        loc = F.simulate(od, n, ev, F.policy("LOCAL"))
                        per = F.simulate(od, n, ev, F.policy("PERFECT"))
                        n_cmp += 1
                        if (dt != "WA" or full) and not np.array_equal(loc.deliv_t, per.deliv_t):
                            fails.append({"n": n, "load": load, "seed": seed, "L": L, "share": sh, "type": dt, "what": "LOCAL != PERFECT"})
                        if dt == "WA" and not full:
                            for (_, s0, e0, _a) in ev:
                                m = (arr >= s0) & (arr < e0)
                                if (loc.deliv_t[m] < e0).any():
                                    fails.append({"n": n, "load": load, "seed": seed, "L": L, "share": sh, "what": "delivered before Wi-Fi returned"})
    return {"pass": not fails, "comparisons": n_cmp, "failures": fails[:20]}


def check_determinism(mu):
    od = F.merge(F.make_base(2000, 1, 2, 0.95 * mu["8"]))
    ev, _ = S.build_events("WA", 300.0, 0.10, 10, "test", 2000, 8)
    a = F.simulate(od, 8, ev, F.policy("C3", q=3, tau=30)).deliv_t
    od2 = F.merge(F.make_base(2000, 1, 2, 0.95 * mu["8"]))
    b = F.simulate(od2, 8, ev, F.policy("C3", q=3, tau=30)).deliv_t
    return {"pass": bool(np.array_equal(a, b))}


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    mu = json.load(open(os.path.join(OUT, "calibration.json")))["mu_orders_per_s"]
    out = {"note": "Checks before any result; no policy comparison is reported here.", "started": time.ctime(t0)}
    only = os.environ.get("CHECKS_ONLY")
    if only and os.path.exists(os.path.join(OUT, "checks.json")):
        out = json.load(open(os.path.join(OUT, "checks.json")))
        out["rerun_" + only] = time.ctime(t0)
    for name, fn in (("0_inputs", check_inputs), ("3_one_robot", check_one_robot),
                     ("2_identity_no_failure", lambda: check_identity(mu)),
                     ("4_pruning_identities", lambda: check_pruning(mu)),
                     ("5_determinism", lambda: check_determinism(mu)),
                     ("6_local", lambda: check_local(mu)),
                     ("1_no_lost_or_duplicated_orders", check_stress)):
        if only and name != only:
            continue
        t1 = time.time()
        out[name] = fn()
        out[name]["seconds"] = round(time.time() - t1, 1)
        print(name, "PASS" if out[name]["pass"] else "FAIL", out[name]["seconds"], "s", flush=True)
        json.dump(out, open(os.path.join(OUT, "checks.json"), "w"), indent=1, default=float)
    out["all_pass"] = all(v["pass"] for k, v in out.items() if isinstance(v, dict) and "pass" in v)
    json.dump(out, open(os.path.join(OUT, "checks.json"), "w"), indent=1, default=float)
    print("ALL PASS" if out["all_pass"] else "SOME CHECK FAILED", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
