"""Analysis of steps b0 and b (docs/phase4/plan.md section 5). Pass marks as fixed in the plan before the runs:
- b0 reliable bin edges: all 4 walls found in >= 99% of healthy images, healthy SD of the bin signal <= 1.0 mm per axis.
- seen at size s: a signal other than outcome shifts by |d'| >= 0.5 healthy SDs per pick.
- picks start failing at size s: success drops >= 5 points against the paired healthy pick (k=0), point estimate.
- continue if at least two faults fail within the tested range and are seen at a smaller size.
Arm and bin vectors are zeroed on their healthy means before taking |r|.
Sensor noise added here [A]: width 0.5 mm, force 0.5 N, slip 1 mm (fixed seed). Slip is capped at 50 mm.
Usage: python -m scripts.phase4.b_analysis
"""
import json
import os

import numpy as np

OUT = "results/phase4/b_signals"
NOISE = {"width": 0.5, "force": 0.5, "slip": 1.0}
SIGS = ("arm", "bin", "width", "force", "slip")


def load():
    rows = [json.loads(l) for l in open(f"{OUT}/rows.jsonl")]
    rng = np.random.default_rng(20261225)
    # position references zeroed on the healthy mean vectors (commissioning)
    H = [r for r in rows if r["kind"] == "healthy"]
    ax = np.nanmean([1000 * r.get("arm_rx", np.nan) for r in H]); ay = np.nanmean([1000 * r.get("arm_ry", np.nan) for r in H])
    bx = np.nanmean([r.get("bin_dx_mm", np.nan) for r in H]); by = np.nanmean([r.get("bin_dy_mm", np.nan) for r in H])
    for r in rows:
        r["succ"] = float(r.get("outcome") == "success")
        r["sig_arm"] = float(np.hypot(1000 * r["arm_rx"] - ax, 1000 * r["arm_ry"] - ay)) if "arm_rx" in r else np.nan
        r["sig_bin"] = float(np.hypot(r["bin_dx_mm"] - bx, r["bin_dy_mm"] - by)) if "bin_dx_mm" in r else np.nan
        r["sig_width"] = (1000 * (r["close_width_m"] - r["width_m"]) + NOISE["width"] * rng.standard_normal()) if "close_width_m" in r else np.nan
        r["sig_force"] = (r["finger_force_n"] + NOISE["force"] * rng.standard_normal()) if "finger_force_n" in r else np.nan
        r["sig_slip"] = (min(r["slip_mm"], 50.0) + NOISE["slip"] * rng.standard_normal()) if "slip_mm" in r else np.nan
    return rows


def boot_drop(h, f, B=4000, seed=1):
    rng = np.random.default_rng(seed)
    d = h - f
    idx = rng.integers(0, len(d), (B, len(d)))
    m = d[idx].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def b0_summary():
    path = f"{OUT}/b0_bin_edges.jsonl"
    if not os.path.exists(path):
        return None
    R = [json.loads(l) for l in open(path)]
    hs = [r[f"h{k}"] for r in R for k in (0, 1)]
    found = [all(v >= 20 for v in h["lines"].values()) for h in hs]
    dx = np.array([h["dx_mm"] for h in hs])
    dy = np.array([h["dy_mm"] for h in hs])
    c = [r["cam10"] for r in R]
    err = np.array([np.hypot(x["dx_mm"] - x["true_dx_mm"], x["dy_mm"] - x["true_dy_mm"]) for x in c])
    minlines = {s: int(min(h["lines"][s] for h in hs)) for s in ("x+", "x-", "y+", "y-")}
    out = {"n_images": len(hs), "all4_found_share": float(np.mean(found)), "min_lines_per_wall": minlines,
           "healthy_mean_mm": [float(np.nanmean(dx)), float(np.nanmean(dy))],
           "healthy_sd_mm": [float(np.nanstd(dx, ddof=1)), float(np.nanstd(dy, ddof=1))],
           "cam10_abs_error_mm": {"median": float(np.nanmedian(err)), "p95": float(np.nanpercentile(err, 95)), "max": float(np.nanmax(err))}}
    out["reliable"] = bool(out["all4_found_share"] >= 0.99 and max(out["healthy_sd_mm"]) <= 1.0)
    return out


def main():
    res = {"b0": b0_summary()}
    rows = load()
    res["n_rows"] = len(rows)
    res["errors"] = sum(r.get("outcome") == "error" for r in rows)
    res["perception_matches_record"] = [sum(bool(r.get("perception_matches_record")) for r in rows if r["kind"] == "healthy" and r["k"] == 0),
                                        sum(1 for r in rows if r["kind"] == "healthy" and r["k"] == 0)]
    key = lambda r: (r["object"], r["ps"])
    H = [r for r in rows if r["kind"] == "healthy"]
    H0 = {key(r): r for r in H if r["k"] == 0}
    hstats = {}
    for s in SIGS:
        v = np.array([r[f"sig_{s}"] for r in H], dtype=float)
        hstats[s] = {"mean": float(np.nanmean(v)), "sd": float(np.nanstd(v, ddof=1)), "n": int(np.isfinite(v).sum())}
    ph = float(np.mean([r["succ"] for r in H]))
    hstats["success"] = {"mean": ph, "n": len(H), "k0": float(np.mean([r["succ"] for r in H0.values()]))}
    res["healthy"] = hstats
    table = {}
    for kind in ("cam", "park", "force", "fric", "binmove", "cam+park"):
        sizes = sorted({r["size"] for r in rows if r["kind"] == kind}, key=lambda x: (-x if kind in ("force", "fric") else x))
        table[kind] = []
        for sz in sizes:
            F = [r for r in rows if r["kind"] == kind and r["size"] == sz]
            pairs = [(H0[key(r)]["succ"], r["succ"]) for r in F if key(r) in H0]
            h, f = np.array([a for a, _ in pairs]), np.array([b for _, b in pairs])
            drop, lo, hi = boot_drop(h, f)
            ent = {"size": sz, "n": len(F), "success": float(f.mean()), "drop_vs_healthy": drop, "drop_ci95": [lo, hi]}
            for s in SIGS:
                v = np.array([r[f"sig_{s}"] for r in F], dtype=float)
                m = float(np.nanmean(v)) if np.isfinite(v).any() else np.nan
                ent[f"{s}_mean"] = m
                ent[f"{s}_dprime"] = (m - hstats[s]["mean"]) / hstats[s]["sd"] if hstats[s]["sd"] > 0 else np.nan
            ent["outcome_dprime"] = -drop / np.sqrt(ph * (1 - ph))
            if kind in ("cam", "park", "binmove", "cam+park"):
                ent["bin_vec_mm"] = [float(np.nanmean([r.get("bin_dx_mm", np.nan) for r in F])), float(np.nanmean([r.get("bin_dy_mm", np.nan) for r in F]))]
                ent["arm_vec_mm"] = [float(np.nanmean([1000 * r.get("arm_rx", np.nan) for r in F])), float(np.nanmean([1000 * r.get("arm_ry", np.nan) for r in F]))]
            table[kind].append(ent)
    res["table"] = table
    # seen size and fail size per fault (sizes ordered from mild to severe)
    verdict = {}
    for kind in ("cam", "park", "force", "fric"):
        seen = fail = None
        for ent in table[kind]:
            best = max((abs(ent[f"{s}_dprime"]), s) for s in SIGS if np.isfinite(ent[f"{s}_dprime"]))
            if seen is None and best[0] >= 0.5:
                seen = (ent["size"], best[1], best[0])
            if fail is None and ent["drop_vs_healthy"] >= 0.05:
                fail = ent["size"]
        order = [e["size"] for e in table[kind]]
        before = bool(fail is not None and seen is not None and order.index(seen[0]) < order.index(fail))
        verdict[kind] = {"seen_at": seen, "fails_at": fail, "seen_before_fail": before}
    res["verdict"] = verdict
    res["n_seen_before_fail"] = sum(v["seen_before_fail"] for v in verdict.values())
    res["pass_b"] = res["n_seen_before_fail"] >= 2
    json.dump(res, open(f"{OUT}/analysis.json", "w"), indent=1, default=float)
    print(json.dumps({k: res[k] for k in ("n_rows", "errors", "perception_matches_record", "verdict", "n_seen_before_fail", "pass_b")}, default=float, indent=1))


if __name__ == "__main__":
    main()
