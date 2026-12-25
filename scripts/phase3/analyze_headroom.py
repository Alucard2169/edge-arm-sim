"""Analysis of the headroom check, exactly as pre-registered in docs/phase3-headroom/stop_rule.md (section 1).

- Best simple fix (among C1q*, C2t<tau>, C3q*t<tau>, C4) chosen per case and per measure on the tuning seeds.
- PERFECT vs that fix on the 30 test seeds: paired; 95% interval by paired bootstrap (10,000, percentile).
- Items pass: full load, gain >= 5% and lower bound > 0.
- Service pass: 60/80/95% load, on-time gain >= 5 points with lower bound > 0 for at least two of the three deadlines.
Writes results/phase3-headroom/{analysis.json, cases.csv, per_outage.csv}.
Run: python -m scripts.phase3.analyze_headroom [--runs runs.jsonl.gz] [--long runs_long.jsonl.gz]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import os
from collections import defaultdict

import numpy as np
from scipy import stats

from scripts.phase3 import scenarios as S
from scripts.phase3.run_headroom import FIELDS

OUT = "results/phase3-headroom"
FI = {f: i for i, f in enumerate(FIELDS)}
DL = [int(d / 60) for d in S.DEADLINES]
B_BOOT = 10_000
TEST = list(S.SEED_SETS["test"][1])
TUNE = list(S.SEED_SETS["tune"][1])


def all_names(qs=S.QS):
    return (["C0"] + [f"C1q{q}" for q in qs] + [f"C2t{int(t)}" for t in S.TAUS]
            + [f"C3q{q}t{int(t)}" for q in qs for t in S.TAUS] + ["C4", "PERFECT"])


def expand(dtype, pols, qs=S.QS):
    """Fill in policies skipped as identical (verified in checks.py)."""
    p = dict(pols)
    c0 = p["C0"]
    if dtype in ("S2", "S3", "NONE"):
        return {nm: c0 for nm in all_names(qs)}
    if dtype in ("B", "WP", "WA"):
        for t in S.TAUS:
            p.setdefault(f"C2t{int(t)}", c0)
            for q in qs:
                p.setdefault(f"C3q{q}t{int(t)}", p[f"C1q{q}"])
    if dtype in ("K", "WP", "WA"):
        p.setdefault("C4", c0)
    if dtype == "B":
        p.setdefault("PERFECT", c0)
    missing = [nm for nm in all_names(qs) if nm not in p]
    if missing:
        raise KeyError(f"{dtype}: missing {missing}")
    return p


def load_runs(path, qs=S.QS):
    data = defaultdict(lambda: {"tune": {}, "test": {}})
    arrived = defaultdict(lambda: {"tune": {}, "test": {}})
    meta = {}
    with gzip.open(path, "rt") as f:
        for line in f:
            r = json.loads(line)
            key = (r["n"], r["load"], r["type"], r["L"], r["share"])
            data[key][r["set"]][r["seed"]] = expand(r["type"], r["pols"], qs)
            arrived[key][r["set"]][r["seed"]] = r["arrived"]
            meta[key] = {"k": r["k"], "extra": r["extra"], "n_windows": r.get("n_windows", 0)}
    return data, arrived, meta


def candidates(tau, qs=S.QS):
    t = int(tau if tau is not None else S.TAUS[0])
    return [f"C1q{q}" for q in qs] + [f"C2t{t}"] + [f"C3q{q}t{t}" for q in qs] + ["C4"]


def value(rec, arrived, measure):
    if measure == "items":
        return rec[FI["items"]]
    if measure.startswith("ontime"):
        return 100.0 * rec[FI[measure]] / arrived
    raise ValueError(measure)


def boot_idx(n, seed=12345):
    return np.random.default_rng(seed).integers(0, n, size=(B_BOOT, n))


IDX = boot_idx(len(TEST))


def compare(P, Bv, kind):
    """kind 'rel' (items: relative gain of means) or 'pp' (mean difference in points)."""
    P, Bv = np.asarray(P, float), np.asarray(Bv, float)
    if kind == "rel":
        est = P.mean() / Bv.mean() - 1
        bs = P[IDX].mean(1) / Bv[IDX].mean(1) - 1
        d = P / Bv - 1
    else:
        est = (P - Bv).mean()
        bs = (P - Bv)[IDX].mean(1)
        d = P - Bv
    lo, hi = np.percentile(bs, [2.5, 97.5])
    sd = d.std(ddof=1)
    p_t = float(stats.t.sf(d.mean() / (sd / np.sqrt(len(d))), len(d) - 1)) if sd > 0 else (0.0 if d.mean() > 0 else 1.0)
    return float(est), float(lo), float(hi), p_t


def select(tune_vals):
    """tune_vals: {name: mean}; best = highest mean, ties broken by candidate order."""
    best, bv = None, -np.inf
    for nm, v in tune_vals.items():
        if v > bv + 1e-12:
            best, bv = nm, v
    return best


def analyse(data, arrived, meta, qs=S.QS, exclude=(), long=None):
    rows = []
    for key in sorted(data, key=lambda k: (str(k[1]), k[0], k[2], k[3], k[4])):
        n, load, dtype, L, sh = key
        if dtype == "NONE":
            continue
        d = data[key]
        if len(d["test"]) != len(TEST) or len(d["tune"]) != len(TUNE):
            continue
        taus = S.TAUS if dtype in ("K", "ALL") else (None,)
        measures = ["items"] if load == "full" else ["items"] + [f"ontime{x}" for x in DL]
        for tau in taus:
            cands = [c for c in candidates(tau, qs) if c not in exclude]
            row = {"n": n, "load": load, "type": dtype, "L": L, "share": sh, "tau": tau, **meta[key]}
            for m in measures:
                tv = {c: np.mean([value(d["tune"][s][c], arrived[key]["tune"][s], m) for s in TUNE]) for c in cands}
                best = select(tv)
                P = [value(d["test"][s]["PERFECT"], arrived[key]["test"][s], m) for s in TEST]
                Bv = [value(d["test"][s][best], arrived[key]["test"][s], m) for s in TEST]
                if dtype == "WA" and "PERFECT" not in exclude:
                    # stricter WA rule (2026-12-25 13:10): LOCAL against the same best fix; LOCAL = PERFECT at full load
                    if load == "full":
                        Lv = P
                    elif all("LOCAL" in d["test"][s] for s in TEST):
                        Lv = [value(d["test"][s]["LOCAL"], arrived[key]["test"][s], m) for s in TEST]
                    else:
                        Lv = None
                    if Lv is not None:
                        (row[f"{m}_local_gain"], row[f"{m}_local_lo"], row[f"{m}_local_hi"],
                         row[f"{m}_local_p"]) = compare(Lv, Bv, "rel" if m == "items" else "pp")
                    if load == "full" and m == "items" and long is not None and key in long:
                        for q in S.QS_LONG:
                            Qv = [value(long[key]["test"][s][f"C1q{q}"], arrived[key]["test"][s], m) for s in TEST]
                            (row[f"items_vs_q{q}_gain"], row[f"items_vs_q{q}_lo"], row[f"items_vs_q{q}_hi"],
                             row[f"items_vs_q{q}_p"]) = compare(P, Qv, "rel")
                C0 = [value(d["test"][s]["C0"], arrived[key]["test"][s], m) for s in TEST]
                est, lo, hi, p = compare(P, Bv, "rel" if m == "items" else "pp")
                row[f"{m}_best"] = best
                row[f"{m}_perfect"] = float(np.mean(P))
                row[f"{m}_bestfix"] = float(np.mean(Bv))
                row[f"{m}_c0"] = float(np.mean(C0))
                row[f"{m}_gain"], row[f"{m}_lo"], row[f"{m}_hi"], row[f"{m}_p"] = est, lo, hi, p
            if load == "full":
                row["items_pass"] = bool(row["items_gain"] >= 0.05 and row["items_lo"] > 0)
                row["service_pass"] = False
                if dtype == "WA" and "PERFECT" not in exclude:
                    row["items_pass_perfect_vs_bestfix"] = row["items_pass"]
                    longok = [row.get(f"items_vs_q{q}_gain") is not None and row[f"items_vs_q{q}_gain"] >= 0.05
                              and row[f"items_vs_q{q}_lo"] > 0 for q in S.QS_LONG]
                    row["items_long_queue_data"] = all(row.get(f"items_vs_q{q}_gain") is not None for q in S.QS_LONG)
                    row["items_pass"] = bool(row["items_pass"] and all(longok))
            else:
                ok = [row[f"ontime{x}_gain"] >= 5.0 and row[f"ontime{x}_lo"] > 0 for x in DL]
                row["service_deadlines_ok"] = int(sum(ok))
                row["service_pass"] = bool(sum(ok) >= 2)
                row["items_pass"] = False
                if dtype == "WA" and "PERFECT" not in exclude:
                    row["service_pass_perfect"] = row["service_pass"]
                    if "ontime30_local_gain" in row:
                        okl = [row[f"ontime{x}_local_gain"] >= 5.0 and row[f"ontime{x}_local_lo"] > 0 for x in DL]
                        row["service_deadlines_ok_local"] = int(sum(okl))
                        row["service_pass"] = bool(sum(okl) >= 2)
                    else:
                        row["service_pass"] = False
                        row["local_missing"] = True
                    row["needs_surviving_link"] = bool(row["service_pass_perfect"] and not row["service_pass"])
                # descriptive: late and undetermined shares, PERFECT and best fix (on-time at 30 min)
                b30 = row["ontime30_best"]
                for x in DL:
                    for who, nm in (("perfect", "PERFECT"), ("bestfix", b30), ("c0", "C0")):
                        row[f"late{x}_{who}"] = float(np.mean([100.0 * d["test"][s][nm][FI[f"late{x}"]] / arrived[key]["test"][s] for s in TEST]))
                        row[f"undet{x}_{who}"] = float(np.mean([100.0 * d["test"][s][nm][FI[f"undet{x}"]] / arrived[key]["test"][s] for s in TEST]))
            rows.append(row)
    return rows


def per_outage(data, rows):
    """Per outage (60/80/95% load, test seeds): extra late orders and backlog-clearing time, split by start time."""
    out = []
    for row in rows:
        if row["load"] == "full":
            continue
        key = (row["n"], row["load"], row["type"], row["L"], row["share"])
        d = data[key]["test"]
        whos = [("PERFECT", "PERFECT"), ("bestfix", row["ontime30_best"]), ("C0", "C0")]
        if row["type"] == "WA" and all("LOCAL" in d[s] for s in TEST):
            whos.insert(1, ("LOCAL", "LOCAL"))
        for who, nm in whos:
            rec = {"n": row["n"], "load": row["load"], "type": row["type"], "L": row["L"], "share": row["share"],
                   "tau": row["tau"], "policy": who, "policy_name": nm}
            for g in ("early", "last"):
                nev = sum(d[s][nm][FI[f"{g}_n_ev"]] for s in TEST)
                rec[f"{g}_outages"] = nev
                if nev:
                    for x in DL:
                        rec[f"{g}_extra_late{x}_per_outage"] = sum(d[s][nm][FI[f"{g}_xlate{x}"]] for s in TEST) / nev
                    rec[f"{g}_clear_mean_min"] = sum(d[s][nm][FI[f"{g}_clear_sum_s"]] for s in TEST) / nev / 60
                    rec[f"{g}_censored_share"] = sum(d[s][nm][FI[f"{g}_n_censored"]] for s in TEST) / nev
                    rec[f"{g}_clear_max_min"] = max(d[s][nm][FI[f"{g}_clear_max_s"]] for s in TEST) / 60
            out.append(rec)
    return out


def holm_survivors(pvals, alpha=0.025):
    order = np.argsort(pvals)
    m = len(pvals)
    surv = np.zeros(m, dtype=bool)
    for rank, i in enumerate(order):
        if pvals[i] <= alpha / (m - rank):
            surv[i] = True
        else:
            break
    return surv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=os.path.join(OUT, "runs.jsonl.gz"))
    ap.add_argument("--long", default=os.path.join(OUT, "runs_long.jsonl.gz"))
    ap.add_argument("--local", default=os.path.join(OUT, "runs_local.jsonl.gz"))
    args = ap.parse_args()
    data, arrived, meta = load_runs(args.runs)
    if os.path.exists(args.local):
        with gzip.open(args.local, "rt") as f:
            for line in f:
                r = json.loads(line)
                key = (r["n"], r["load"], r["type"], r["L"], r["share"])
                data[key][r["set"]][r["seed"]]["LOCAL"] = r["pols"]["LOCAL"]
    long = None
    if args.long and os.path.exists(args.long):
        long, _la, _lm = load_runs(args.long, qs=S.QS_LONG)
    rows = analyse(data, arrived, meta, long=long)
    rows_no_spare = analyse(data, arrived, meta, exclude=("C4",), long=long)
    items_pass = [r for r in rows if r["items_pass"]]
    serv_pass = [r for r in rows if r["service_pass"]]
    verdict = "STOP" if not items_pass and not serv_pass else "PENDING"

    # Holm (descriptive): one-sided paired t p-values, alpha 0.025, over all items tests and over all service tests
    it = [r for r in rows if r["load"] == "full"]
    sv = [(r, x) for r in rows if r["load"] != "full" for x in DL]
    holm = {}
    if it:
        s = holm_survivors(np.array([r["items_p"] for r in it]))
        holm["items_passes_surviving_holm"] = int(sum(1 for r, ok in zip(it, s) if ok and r["items_pass"]))
        holm["items_tests"] = len(it)
    if sv:
        s = holm_survivors(np.array([r[f"ontime{x}_p"] for r, x in sv]))
        surv = defaultdict(int)
        for (r, x), ok in zip(sv, s):
            if ok and r[f"ontime{x}_gain"] >= 5.0:
                surv[id(r)] += 1
        holm["service_passes_surviving_holm"] = int(sum(1 for r in serv_pass if surv[id(r)] >= 2))
        holm["service_tests"] = len(sv)

    def brief(r, m):
        return {k: r[k] for k in ("n", "load", "type", "L", "share", "tau", "k", "extra")} | {
            "best": r[f"{m}_best"], "gain": r[f"{m}_gain"], "lo": r[f"{m}_lo"], "hi": r[f"{m}_hi"]}

    summary = {
        "verdict": verdict,
        "n_cases": len(rows), "n_cases_full_load": len(it), "n_cases_service": len(rows) - len(it),
        "items_passes": [brief(r, "items") for r in items_pass],
        "service_passes": [{k: r[k] for k in ("n", "load", "type", "L", "share", "tau", "k", "extra", "service_deadlines_ok")}
                           | {f"ontime{x}": [r[f"ontime{x}_gain"], r[f"ontime{x}_lo"], r[f"ontime{x}_best"]] for x in DL}
                           for r in serv_pass],
        "needs_surviving_link_for_new_orders": [{k: r[k] for k in ("n", "load", "type", "L", "share", "k", "extra")}
                                                 | {f"ontime{x}": [r[f"ontime{x}_gain"], r.get(f"ontime{x}_local_gain")] for x in DL}
                                                 for r in rows if r.get("needs_surviving_link")],
        "wa_full_load_perfect_passes_failing_long_queue": [brief(r, "items") | {f"vs_q{q}": [r.get(f"items_vs_q{q}_gain"), r.get(f"items_vs_q{q}_lo")] for q in S.QS_LONG}
                                                           for r in rows if r.get("items_pass_perfect_vs_bestfix") and not r["items_pass"]],
        "holm_descriptive": holm,
        "max_items_gain_full": max((brief(r, "items") for r in it), key=lambda b: b["gain"]) if it else None,
        "max_items_gain_partial_load": max((brief(r, "items") for r in rows if r["load"] != "full"), key=lambda b: b["gain"], default=None),
        "secondary_no_spare": {
            "items_passes": [brief(r, "items") for r in rows_no_spare if r["items_pass"]],
            "service_passes": len([r for r in rows_no_spare if r["service_pass"]]),
        },
    }
    if long is not None:
        ld, la, lm = load_runs(args.long, qs=S.QS_LONG)
        long_rows = analyse(ld, la, lm, qs=S.QS_LONG, exclude=("C4", "PERFECT"))
        summary["descriptive_long_queues"] = [
            {k: r[k] for k in ("n", "load", "type", "L", "share", "tau")}
            | {m: [r[f"{m}_gain"], r[f"{m}_lo"], r[f"{m}_hi"], r[f"{m}_best"]] for m in (["items"] if r["load"] == "full" else [f"ontime{x}" for x in DL])}
            for r in long_rows]
    json.dump({"summary": summary, "cases": rows}, open(os.path.join(OUT, "analysis.json"), "w"), indent=1, default=float)
    keys = sorted({k for r in rows for k in r}, key=lambda k: (k not in ("n", "load", "type", "L", "share", "tau"), k))
    with open(os.path.join(OUT, "cases.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    po = per_outage(data, rows)
    keys = sorted({k for r in po for k in r}, key=lambda k: (k not in ("n", "load", "type", "L", "share", "tau", "policy"), k))
    with open(os.path.join(OUT, "per_outage.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(po)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("service_passes",)}, indent=1, default=float)[:4000])
    print("service passes:", len(serv_pass))


if __name__ == "__main__":
    main()
