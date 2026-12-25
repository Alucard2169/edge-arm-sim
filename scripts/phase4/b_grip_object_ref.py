"""POST HOC exploratory check on the existing step-b rows (owner, 2026-12-25, written after step b's gate was read).
It has no effect on the gate or on step c. No new trials.

Question: does knowing the object rescue the grip signals (closing width, slip)?
1. Split the healthy spread of width and slip into between-object, between-scene and repeat parts. Nested design:
   42 objects x 2 scenes x 2 repeats (k = 0, 1: two depth-noise seeds). Raw values, no added sensor noise.
2. Object reference: each pick is compared with the healthy value of the SAME object from its OTHER scene (the mean of
   that scene's k = 0 and k = 1 healthy picks). Never the same scene: its grasp is identical, so the check would look
   too good.
3. d' per weak-grip and worn-finger level, before (step b's main table) and after (object-referenced residuals).
   Sensor noise as at MAIN: width 0.5 mm, slip 1 mm per pick, added to the pick and to each reference pick (20 draws).
   Healthy residuals come from all healthy picks (k = 0 and 1) against the other scene's reference.
4. "Seen" is |d'| >= 0.5 on width or slip; "fails" is the step-b size (drop >= 5 points, unchanged).
   Pass mark (set by the owner before this was run): at least one grip fault is seen before picks start failing.
   If none is, grip faults go to future work and are not tried again.
Assumption [A]: the robot knows which object it is picking and has picked it before.
Limit: only 2 scenes per object, so this is a hint, not a result.
Usage: python -m scripts.phase4.b_grip_object_ref
"""
import json
from collections import defaultdict

import numpy as np

from scripts.phase4 import b_analysis as BA

OUT = BA.OUT
SIGS = ("width", "slip")
NOISE = {"width": BA.BASE["width"], "slip": BA.BASE["slip"]}
DRAWS = 20


def decompose(rows, sig):
    v = defaultdict(dict)
    for r in rows:
        if r["kind"] == "healthy":
            v[r["object"]][(r["ps"], r["k"])] = r[f"raw_{sig}"]
    full = []
    for o, d in v.items():
        ps = sorted({p for p, _ in d})
        x = np.array([[d.get((p, k), np.nan) for k in (0, 1)] for p in ps])
        if x.shape == (2, 2) and np.isfinite(x).all():
            full.append(x)
    X = np.array(full)                                  # (objects, scene, repeat)
    rep = float(np.mean((X[:, :, 0] - X[:, :, 1]) ** 2 / 2))
    sm = X.mean(2)
    sc_raw = float(np.mean((sm[:, 0] - sm[:, 1]) ** 2 / 2)) - rep / 2
    om = X.mean((1, 2))
    ob_raw = float(np.var(om, ddof=1)) - sc_raw / 2 - rep / 4
    sc, ob = max(sc_raw, 0.0), max(ob_raw, 0.0)
    tot = rep + sc + ob
    return {"n_objects_complete": len(full), "sd_total_mm": float(np.sqrt(tot)), "sd_between_object_mm": float(np.sqrt(ob)),
            "sd_between_scene_mm": float(np.sqrt(sc)), "sd_repeat_mm": float(np.sqrt(rep)),
            "share_object": ob / tot, "share_scene": sc / tot, "share_repeat": rep / tot,
            "raw_estimates_before_clip": {"object_var": ob_raw, "scene_var": sc_raw, "repeat_var": rep},
            "sd_all_healthy_picks_mm": float(np.nanstd([r[f"raw_{sig}"] for r in rows if r["kind"] == "healthy"], ddof=1))}


def main():
    rows = BA.load()
    rng = np.random.default_rng(11)
    other = {}
    for o in {r["object"] for r in rows}:
        ps = sorted({r["ps"] for r in rows if r["object"] == o})
        other[(o, ps[0])], other[(o, ps[1])] = (o, ps[1]), (o, ps[0])
    H = defaultdict(list)
    for r in rows:
        if r["kind"] == "healthy":
            H[(r["object"], r["ps"])].append(r)

    def resid(R, sig):
        """(len(R), DRAWS) object-referenced residuals with sensor noise; NaN where the pick or the reference is missing."""
        s = NOISE[sig]
        out = np.full((len(R), DRAWS), np.nan)
        for i, r in enumerate(R):
            refs = np.array([h[f"raw_{sig}"] for h in H[other[(r["object"], r["ps"])]]], dtype=float)
            refs = refs[np.isfinite(refs)]
            x = r[f"raw_{sig}"]
            if not np.isfinite(x) or len(refs) == 0:
                continue
            ref = (refs[:, None] + s * rng.standard_normal((len(refs), DRAWS))).mean(0)
            out[i] = x + s * rng.standard_normal(DRAWS) - ref
        return out

    healthy = [r for r in rows if r["kind"] == "healthy"]
    hs = {}
    for sig in SIGS:
        D = resid(healthy, sig)
        hs[sig] = (float(np.nanmean(D)), float(np.nanstd(D, ddof=1)), int(np.isfinite(D[:, 0]).sum()))
    before = json.load(open(f"{OUT}/analysis.json"))["main"]
    res = {"decomposition": {sig: decompose(rows, sig) for sig in SIGS},
           "healthy_residual": {sig: {"mean_mm": hs[sig][0], "sd_mm": hs[sig][1], "n": hs[sig][2]} for sig in SIGS},
           "healthy_population_sd_with_noise_mm": {sig: before["healthy"]["signals"][sig][1] for sig in SIGS},
           "faults": {}, "verdict": {}}
    for kind in ("force", "fric"):
        ents = []
        for e in before["table"][kind]:
            F = [r for r in rows if r["kind"] == kind and abs(r["size"] - e["size"]) < 1e-9]
            ent = {"size": e["size"], "drop": e["drop"], "n": len(F)}
            seen_after = []
            for sig in SIGS:
                D = resid(F, sig)
                d_after = (float(np.nanmean(D)) - hs[sig][0]) / hs[sig][1]
                ent[f"{sig}_dprime_before"] = e[f"{sig}_dprime"]
                ent[f"{sig}_dprime_after"] = d_after
                ent[f"{sig}_n_after"] = int(np.isfinite(D[:, 0]).sum())
                if abs(d_after) >= 0.5:
                    seen_after.append(sig)
            ent["seen_by_before"] = [s for s in e["seen_by"] if s in SIGS]
            ent["seen_by_after"] = seen_after
            ents.append(ent)
        res["faults"][kind] = ents
        order = [x["size"] for x in ents]
        fail = next((x["size"] for x in ents if x["drop"] >= 0.05), None)
        sb = next((x["size"] for x in ents if x["seen_by_before"]), None)
        sa = next((x["size"] for x in ents if x["seen_by_after"]), None)
        res["verdict"][kind] = {"fails_at": fail, "seen_at_before": sb, "seen_at_after": sa,
                                "seen_before_fail_before": bool(sb is not None and fail is not None and order.index(sb) < order.index(fail)),
                                "seen_before_fail_after": bool(sa is not None and fail is not None and order.index(sa) < order.index(fail))}
    res["pass"] = any(v["seen_before_fail_after"] for v in res["verdict"].values())
    json.dump(res, open(f"{OUT}/grip_object_ref.json", "w"), indent=1, default=float)
    for sig in SIGS:
        d = res["decomposition"][sig]
        print(sig, {k: round(v, 2) for k, v in d.items() if isinstance(v, float)}, "n", d["n_objects_complete"])
        print("  healthy residual", {k: round(v, 2) for k, v in res["healthy_residual"][sig].items()})
    for kind, ents in res["faults"].items():
        for x in ents:
            print(kind, round(x["size"], 3), f"drop {x['drop']:+.3f}", " ".join(
                f"{s} {x[s + '_dprime_before']:+.2f}->{x[s + '_dprime_after']:+.2f} (n{x[s + '_n_after']})" for s in SIGS),
                "seen", x["seen_by_before"], "->", x["seen_by_after"])
        print(kind, res["verdict"][kind])
    print("PASS" if res["pass"] else "FAIL")


if __name__ == "__main__":
    main()
