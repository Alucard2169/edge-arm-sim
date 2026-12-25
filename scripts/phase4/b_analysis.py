"""Analysis of steps b0 and b (docs/phase4/plan.md section 5).

Pass marks fixed in the plan before the runs, as amended by the owner's dated change of 2026-12-25 (written before any
step-b result was read; only the first scene's raw rows had been looked at):
- seen at size s: an ALLOWED signal shifts by |d'| >= 0.5 healthy SDs per pick. Allowed: arm and bin position,
  finger closing width, slip. NOT allowed for the gate: pick outcome, and grip force (in simulation it may just
  report the force limit we lowered). Force is reported beside the gate.
  For arm and bin, the shift must also clear the slow wander: median paired shift |v_fault - v_healthy| >= 3 x wander.
- picks start failing at size s: success drops >= 5 points against the paired healthy pick (k = 0), point estimate.
- groups: position (camera shift, parking error), grip (weak grip, worn fingers). A group passes if at least one of
  its faults fails within the tested range and is seen at a smaller size.
- gate at the MAIN setting without force: both groups pass -> continue; one -> narrow the study to it; none -> stop.
Noise added in the analysis [A, no published source used]:
- arm and bin position: random error per pick sigma_r in {0, 1, 2, 5} mm per axis, plus a slow wander sigma_w in
  {0, 1, 2} mm per axis that averaging cannot remove (per pick it is drawn as extra noise; it also sets the floor
  above). MAIN: sigma_r = 2 mm, sigma_w = 1 mm.
- width 0.5 mm, slip 1 mm (base), also halved and doubled; force 0.5 N.
- arm and bin vectors are zeroed on their healthy means before taking |r|; slip is capped at 50 mm.
Usage: python -m scripts.phase4.b_analysis
"""
import itertools
import json
import os

import numpy as np

OUT = "results/phase4/b_signals"
BASE = {"width": 0.5, "slip": 1.0, "force": 0.5}
MAIN = {"sr": 2.0, "sw": 1.0, "wn": 1.0, "force": False}      # wn = multiplier on width and slip noise
GATE_SIGS = ("arm", "bin", "width", "slip")
ALL_SIGS = ("arm", "bin", "width", "slip", "force")
KINDS = ("cam", "park", "force", "fric", "binmove", "cam+park")
GROUPS = {"position": ("cam", "park"), "grip": ("force", "fric")}
DRAWS = 20


def load():
    rows = [json.loads(l) for l in open(f"{OUT}/rows.jsonl")]
    H = [r for r in rows if r["kind"] == "healthy"]
    c = np.array([np.nanmean([1000 * r.get("arm_rx", np.nan) for r in H]), np.nanmean([1000 * r.get("arm_ry", np.nan) for r in H]),
                  np.nanmean([r.get("bin_dx_mm", np.nan) for r in H]), np.nanmean([r.get("bin_dy_mm", np.nan) for r in H])])
    for r in rows:
        r["succ"] = float(r.get("outcome") == "success")
        v = np.full(4, np.nan)
        if "arm_rx" in r:
            v[0], v[1] = 1000 * r["arm_rx"], 1000 * r["arm_ry"]
        if "bin_dx_mm" in r:
            v[2], v[3] = r["bin_dx_mm"], r["bin_dy_mm"]
        r["vec"] = v - c
        r["raw_width"] = 1000 * (r["close_width_m"] - r["width_m"]) if "close_width_m" in r else np.nan
        r["raw_slip"] = min(r["slip_mm"], 50.0) if "slip_mm" in r else np.nan
        r["raw_force"] = r.get("finger_force_n", np.nan)
    return rows


def draws(rows, st, seed=1):
    """Signal samples (len(rows), DRAWS) per signal under setting st."""
    rng = np.random.default_rng(seed)
    n = len(rows)
    V = np.array([r["vec"] for r in rows])
    s_pos = np.hypot(st["sr"], st["sw"])
    out = {}
    for name, sl in (("arm", slice(0, 2)), ("bin", slice(2, 4))):
        v = V[:, sl][:, None, :] + s_pos * rng.standard_normal((n, DRAWS, 2))
        out[name] = np.hypot(v[..., 0], v[..., 1])
    for name in ("width", "slip", "force"):
        raw = np.array([r[f"raw_{name}"] for r in rows], dtype=float)
        sig = BASE[name] * (st["wn"] if name in ("width", "slip") else 1.0)
        out[name] = raw[:, None] + sig * rng.standard_normal((n, DRAWS))
    return out


def boot_drop(h, f, B=4000, seed=1):
    rng = np.random.default_rng(seed)
    d = h - f
    m = d[rng.integers(0, len(d), (B, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def analyse(rows, st):
    key = lambda r: (r["object"], r["ps"])
    H = [r for r in rows if r["kind"] == "healthy"]
    H0 = {key(r): r for r in H if r["k"] == 0}
    Dh = draws(H, st, seed=2)
    hs = {s: (float(np.nanmean(Dh[s])), float(np.nanstd(Dh[s], ddof=1))) for s in ALL_SIGS}
    ph = float(np.mean([r["succ"] for r in H]))
    allowed = GATE_SIGS + (("force",) if st["force"] else ())
    table = {}
    for kind in KINDS:
        sizes = sorted({r["size"] for r in rows if r["kind"] == kind}, key=lambda x: (-x if kind in ("force", "fric") else x))
        table[kind] = []
        for sz in sizes:
            F = [r for r in rows if r["kind"] == kind and r["size"] == sz]
            if not F:
                continue
            pairs = [(H0[key(r)]["succ"], r["succ"]) for r in F if key(r) in H0]
            drop, lo, hi = boot_drop(np.array([a for a, _ in pairs]), np.array([b for _, b in pairs]))
            Df = draws(F, st, seed=3)
            ent = {"size": sz, "n": len(F), "success": float(np.mean([r["succ"] for r in F])), "drop": drop, "drop_ci95": [lo, hi]}
            for s in ALL_SIGS:
                m = float(np.nanmean(Df[s])) if np.isfinite(Df[s]).any() else np.nan
                ent[f"{s}_dprime"] = (m - hs[s][0]) / hs[s][1] if hs[s][1] > 0 else np.nan
            for s, sl in (("arm", slice(0, 2)), ("bin", slice(2, 4))):
                sh = [np.linalg.norm(r["vec"][sl] - H0[key(r)]["vec"][sl]) for r in F if key(r) in H0]
                ent[f"{s}_paired_shift_mm"] = float(np.nanmedian(sh)) if sh else np.nan
            ent["outcome_dprime"] = -drop / np.sqrt(ph * (1 - ph))
            seen_by = []
            for s in allowed:
                d = ent[f"{s}_dprime"]
                if not np.isfinite(d) or abs(d) < 0.5:
                    continue
                if s in ("arm", "bin") and not ent[f"{s}_paired_shift_mm"] >= 3 * st["sw"]:
                    continue
                seen_by.append(s)
            ent["seen_by"] = seen_by
            table[kind].append(ent)
    verdict = {}
    for kind in ("cam", "park", "force", "fric"):
        order = [e["size"] for e in table[kind]]
        seen = next((e["size"] for e in table[kind] if e["seen_by"]), None)
        fail = next((e["size"] for e in table[kind] if e["drop"] >= 0.05), None)
        verdict[kind] = {"seen_at": seen, "seen_by": next((e["seen_by"] for e in table[kind] if e["seen_by"]), []),
                         "fails_at": fail, "seen_before_fail": bool(seen is not None and fail is not None and order.index(seen) < order.index(fail))}
    groups = {g: any(verdict[k]["seen_before_fail"] for k in ks) for g, ks in GROUPS.items()}
    gate = "continue" if all(groups.values()) else ("narrow to " + next(g for g, v in groups.items() if v) if any(groups.values()) else "stop")
    return {"setting": st, "healthy": {"signals": hs, "success": ph}, "table": table, "verdict": verdict, "groups": groups, "gate": gate}


def b0_summary():
    out = {}
    for name in ("b0_summary.json", "b0b_summary.json"):
        if os.path.exists(f"{OUT}/{name}"):
            out[name] = json.load(open(f"{OUT}/{name}"))
    return out


def main():
    rows = load()
    res = {"b0": b0_summary(), "n_rows": len(rows), "errors": sum(r.get("outcome") == "error" for r in rows),
           "perception_matches_record": [sum(bool(r.get("perception_matches_record")) for r in rows if r["kind"] == "healthy" and r["k"] == 0),
                                         sum(1 for r in rows if r["kind"] == "healthy" and r["k"] == 0)]}
    res["main"] = analyse(rows, MAIN)
    res["main_with_force"] = analyse(rows, dict(MAIN, force=True))
    res["perfect_with_force"] = analyse(rows, {"sr": 0.0, "sw": 0.0, "wn": 1.0, "force": True})
    tol = []
    for sr, sw, wn in itertools.product((0.0, 1.0, 2.0, 5.0), (0.0, 1.0, 2.0), (0.5, 1.0, 2.0)):
        a = analyse(rows, {"sr": sr, "sw": sw, "wn": wn, "force": False})
        tol.append({"sr": sr, "sw": sw, "wn": wn, "groups": a["groups"], "gate": a["gate"],
                    "seen_at": {k: v["seen_at"] for k, v in a["verdict"].items()}})
    res["tolerance"] = tol
    json.dump(res, open(f"{OUT}/analysis.json", "w"), indent=1, default=float)
    m = res["main"]
    print(json.dumps({"n_rows": res["n_rows"], "errors": res["errors"], "perception_matches_record": res["perception_matches_record"],
                      "main_verdict": m["verdict"], "main_groups": m["groups"], "main_gate": m["gate"],
                      "with_force_gate": res["main_with_force"]["gate"], "perfect_gate": res["perfect_with_force"]["gate"]}, default=float, indent=1))


if __name__ == "__main__":
    main()
