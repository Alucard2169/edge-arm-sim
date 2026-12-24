"""Independent check of the near-wall finding (owner, 2026-12-24). EXPLORATORY, post hoc; reads the raw pilot trial rows
(results/q3-pilot/trials/*.jsonl) directly, without the frozen analysis code; runs no simulation.

Unit: a post-failure state = the saved state after the first failing seed of H (node 0) or L (node 1) at attempt 1
(row with state_saved true; its final_pose is the object's pose when attempt 2 starts).
For each state and each attempt-2 option o: success fraction over its repeats, minus the baseline: the first-attempt
success of o's base method (H for H/Hm10/Hm20/Hm30, L for the L family, the hand-placed grasp on the initial scene for
'oracle') on the same object's OTHER nine placements (leave one placement out).
Distance to the wall: bin A's inner floor is 0.30 x 0.30 m centred at (1.5, 0.0) (sim/scene.py); centre distance =
min over the four walls of the object's final xy to the wall; edge distance = centre distance - half the object's
largest extent (collision mesh). Intervals: two-stage bootstrap (objects, then states within object), B = 5,000.
"""
import argparse
import glob
import json
import os
import random

import numpy as np

BIN_C, HALF = (1.5, 0.0), 0.15
BASE = {"H": "H", "Hm10": "H", "Hm20": "H", "Hm30": "H", "L": "L", "Lm10": "L", "Lm20": "L", "Lm30": "L", "oracle": "oracle"}
GROUP = {("H", "H"): "same network", ("L", "L"): "same network", ("H", "L"): "switch", ("L", "H"): "switch",
         ("H", "Hm20"): "same, masked", ("L", "Lm20"): "same, masked", ("H", "Hm10"): "same, masked", ("H", "Hm30"): "same, masked",
         ("L", "Lm10"): "same, masked", ("L", "Lm30"): "same, masked", ("H", "Lm20"): "switch, masked", ("L", "Hm20"): "switch, masked",
         ("H", "Lm10"): "switch, masked", ("H", "Lm30"): "switch, masked", ("L", "Hm10"): "switch, masked", ("L", "Hm30"): "switch, masked",
         ("H", "oracle"): "hand-placed", ("L", "oracle"): "hand-placed"}


def wall_dists(x, y):
    d = sorted([x - (BIN_C[0] - HALF), (BIN_C[0] + HALF) - x, y - (BIN_C[1] - HALF), (BIN_C[1] + HALF) - y])
    return d[0], d[1]


def tilt_deg(q):
    x, y, z, w = q
    r22 = 1 - 2 * (x * x + y * y)                      # z-axis of the object frame against world z
    return float(np.degrees(np.arccos(np.clip(r22, -1, 1))))


def extent(obj, root):
    v = np.array([list(map(float, ln.split()[1:4])) for ln in open(os.path.join(root, obj, "collision_vhacd.obj")) if ln.startswith("v ")])
    return float(np.ptp(v, 0).max())


def boot(rows, key, B=5000, seed=7):
    """Two-stage bootstrap of the mean of key over rows (objects, then rows within object)."""
    objs = sorted({r["object"] for r in rows})
    by = {o: np.array([r[key] for r in rows if r["object"] == o]) for o in objs}
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for b in range(B):
        pick = rng.integers(len(objs), size=len(objs))
        vals = np.concatenate([rng.choice(by[objs[i]], size=len(by[objs[i]])) for i in pick])
        out[b] = vals.mean()
    return float(np.mean([r[key] for r in rows])), [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))], len(rows), len(objs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--objects-root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--boot", type=int, default=5000)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = []
    for fn in sorted(glob.glob(os.path.join(a.trials, "*.jsonl"))):
        if os.path.basename(fn) == "clutter.jsonl":
            continue
        for ln in open(fn):
            r = json.loads(ln)
            if "outcome" in r and r.get("kind") == "pilot":
                rows.append(r)
    succ = lambda r: r["outcome"] == "success"       # noqa: E731 (errors count as failures, as frozen)
    # first-attempt success per (object, seed, base method)
    first = {}
    for r in rows:
        if len(r["history"]) == 0:
            base = {"H": "H", "L": "L", "oracle": "oracle"}.get(r["option"])
            if base:
                first.setdefault((r["object"], r["placement_seed"], base), []).append(succ(r))
    seeds_of = {}
    for (o, s, b) in first:
        seeds_of.setdefault(o, set()).add(s)

    def loo(o, s, b):
        v = [x for s2 in seeds_of[o] if s2 != s for x in first.get((o, s2, b), [])]
        return float(np.mean(v)) if v else np.nan
    # saved post-failure states after H or L at attempt 1
    # every failing first attempt saved its end state; attempt 2 starts from the FIRST failing seed's state
    # (lowest repeat; pilot plan sec. 4.3, as in the frozen parent_moved)
    states = {}
    for r in rows:
        if r.get("state_saved") and len(r["history"]) == 0 and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in states or r["rep"] < states[k]["rep"]:
                states[k] = r
    ext = {o: extent(o, a.objects_root) for o in seeds_of}
    # attempt-2 outcomes from each state
    att2 = {}
    for r in rows:
        if len(r["history"]) == 1 and r["history"][0] in ("H", "L"):
            att2.setdefault((r["object"], r["placement_seed"], r["history"][0], r["option"]), []).append(succ(r))
    recs = []
    for (o, s, m), st in states.items():
        x, y = st["final_pose"][0], st["final_pose"][1]
        d1, d2 = wall_dists(x, y)
        for (o2, s2, m2, opt), v in att2.items():
            if (o2, s2, m2) != (o, s, m):
                continue
            b = loo(o, s, BASE[opt])
            recs.append({"object": o, "seed": s, "first": m, "option": opt, "group": GROUP.get((m, opt), "other"),
                         "n": len(v), "succ": float(np.mean(v)), "baseline": b, "effect": float(np.mean(v)) - b,
                         "d_centre_mm": 1000 * d1, "d2_centre_mm": 1000 * d2, "d_edge_mm": 1000 * (d1 - ext[o] / 2),
                         "failure": st["outcome"], "move_mm": st.get("move_mm"), "rot_deg": st.get("rot_deg"),
                         "tilt_deg": tilt_deg(st["final_pose"][3:7])})
    n_states = len(states)
    near_states = sum(1 for (o, s, m), st in states.items() if wall_dists(st["final_pose"][0], st["final_pose"][1])[0] < 0.05)
    res = {"n_states": n_states, "n_states_centre_within_50mm": near_states, "n_records": len(recs)}

    def split(cut, dist="d_centre_mm", flt=lambda r: True):
        near = [r for r in recs if r[dist] < cut and flt(r)]
        away = [r for r in recs if r[dist] >= cut and flt(r)]
        out = {}
        for lab, sub in (("near", near), ("away", away)):
            if len(sub) >= 5 and len({r["object"] for r in sub}) >= 3:
                m_, ci, n, no = boot(sub, "effect", a.boot)
                out[lab] = {"effect": m_, "ci95": ci, "records": n, "objects": no,
                            "states": len({(r["object"], r["seed"], r["first"]) for r in sub})}
            else:
                out[lab] = {"records": len(sub), "note": "too few"}
        return out
    res["main_50mm_centre"] = split(50)
    res["by_group_50mm"] = {g: split(50, flt=lambda r, g=g: r["group"] == g) for g in sorted({r["group"] for r in recs})}
    res["by_first_and_option_50mm"] = {f"{m}->{o}": split(50, flt=lambda r, m=m, o=o: r["first"] == m and r["option"] == o)
                                       for m in ("H", "L") for o in ("H", "L", "Hm20", "Lm20", "oracle")}
    res["cutoffs_centre"] = {c: split(c) for c in (20, 30, 40, 50, 60, 75, 100)}
    res["cutoffs_edge"] = {c: split(c, "d_edge_mm") for c in (0, 10, 20, 30, 50)}
    # continuous: mean effect by centre-distance bin, and a linear fit of effect on min(distance, 100 mm)
    bins = [0, 10, 20, 30, 40, 50, 60, 70, 80, 100, 130, 200]
    res["by_distance_bin"] = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        sub = [r for r in recs if lo <= r["d_centre_mm"] < hi]
        if len(sub) >= 5 and len({r["object"] for r in sub}) >= 3:
            m_, ci, n, no = boot(sub, "effect", min(a.boot, 2000))
            res["by_distance_bin"].append({"bin_mm": [lo, hi], "effect": m_, "ci95": ci, "records": n, "objects": no})
        else:
            res["by_distance_bin"].append({"bin_mm": [lo, hi], "records": len(sub)})
    X = np.array([[1.0, min(r["d_centre_mm"], 100.0) / 100.0] for r in recs])
    Y = np.array([r["effect"] for r in recs])
    beta = np.linalg.lstsq(X, Y, rcond=None)[0]
    objs = sorted({r["object"] for r in recs})
    rng = np.random.default_rng(11)
    bb = []
    for _ in range(2000):
        pick = rng.integers(len(objs), size=len(objs))
        idx = np.concatenate([np.nonzero(np.array([r["object"] == objs[i] for r in recs]))[0] for i in pick])
        bb.append(np.linalg.lstsq(X[idx], Y[idx], rcond=None)[0])
    bb = np.array(bb)
    res["linear_fit_effect_on_distance_to_100mm"] = {"intercept_at_0mm": float(beta[0]), "slope_per_100mm": float(beta[1]),
                                                     "intercept_ci95": np.percentile(bb[:, 0], [2.5, 97.5]).tolist(),
                                                     "slope_ci95": np.percentile(bb[:, 1], [2.5, 97.5]).tolist()}
    # other explanations: within strata
    res["corner_50mm"] = {"two walls < 50 mm": split(50, flt=lambda r: r["d2_centre_mm"] < 50),
                          "one wall only": split(50, flt=lambda r: r["d2_centre_mm"] >= 50)}
    res["by_failure_type_50mm"] = {f: split(50, flt=lambda r, f=f: r["failure"] == f) for f in sorted({r["failure"] for r in recs})}
    res["by_move_50mm"] = {lab: split(50, flt=lambda r, lo=lo, hi=hi: lo <= (r["move_mm"] or 0) < hi)
                           for lab, lo, hi in (("move < 20 mm", 0, 20), ("move 20-100 mm", 20, 100), ("move >= 100 mm", 100, 1e9))}
    res["by_rotation_50mm"] = {lab: split(50, flt=lambda r, lo=lo, hi=hi: lo <= (r["rot_deg"] or 0) < hi)
                               for lab, lo, hi in (("rotated < 30 deg", 0, 30), ("30-90 deg", 30, 90), (">= 90 deg", 90, 1e9))}
    res["by_final_tilt_50mm"] = {lab: split(50, flt=lambda r, lo=lo, hi=hi: lo <= r["tilt_deg"] < hi)
                                 for lab, lo, hi in (("tilt < 20 deg", 0, 20), ("20-60 deg", 20, 60), (">= 60 deg", 60, 1e9))}
    # multiple regression (linear probability on the effect): near-wall indicator with the other candidates
    names = ["const", "near_50mm", "corner", "log1p_move", "rot_over_90", "tilt_over_20", "dropped", "timeout", "switch", "hand_placed"]

    def feats(r):
        return [1.0, float(r["d_centre_mm"] < 50), float(r["d2_centre_mm"] < 50), np.log1p(r["move_mm"] or 0) / 5,
                float((r["rot_deg"] or 0) >= 90), float(r["tilt_deg"] >= 20), float(r["failure"] == "dropped_in_bin_a"),
                float(r["failure"] == "timeout"), float(r["group"].startswith("switch")), float(r["group"] == "hand-placed")]
    X = np.array([feats(r) for r in recs])
    beta = np.linalg.lstsq(X, Y, rcond=None)[0]
    bb = []
    obj_idx = {o: np.nonzero(np.array([r["object"] == o for r in recs]))[0] for o in objs}
    for _ in range(2000):
        pick = rng.integers(len(objs), size=len(objs))
        idx = np.concatenate([obj_idx[objs[i]] for i in pick])
        bb.append(np.linalg.lstsq(X[idx], Y[idx], rcond=None)[0])
    bb = np.array(bb)
    res["regression"] = {n: {"coef": float(c), "ci95": np.percentile(bb[:, i], [2.5, 97.5]).tolist()} for i, (n, c) in enumerate(zip(names, beta))}
    # by object (near vs away, 50 mm): mean effect and counts
    res["by_object_50mm"] = {}
    for o in objs:
        sub = [r for r in recs if r["object"] == o]
        nr = [r["effect"] for r in sub if r["d_centre_mm"] < 50]
        aw = [r["effect"] for r in sub if r["d_centre_mm"] >= 50]
        res["by_object_50mm"][o] = {"near_states": len({(r["seed"], r["first"]) for r in sub if r["d_centre_mm"] < 50}),
                                    "away_states": len({(r["seed"], r["first"]) for r in sub if r["d_centre_mm"] >= 50}),
                                    "near_effect": float(np.mean(nr)) if nr else None, "away_effect": float(np.mean(aw)) if aw else None}
    # same-network scene-difficulty prediction (pilot plan sec. 6) inside near and away states: does it cancel?
    res["same_network_cancellation"] = {}
    for m in ("H", "L"):
        for lab, cond in (("all", lambda d: True), ("near", lambda d: d < 50), ("away", lambda d: d >= 50)):
            num_r = den_w = num_p = 0.0
            for (o, s, mm), st in states.items():
                if mm != m or not cond(1000 * wall_dists(st["final_pose"][0], st["final_pose"][1])[0]):
                    continue
                f = first[(o, s, m)]
                k, n = sum(f), len(f)
                w = 1 - k / n
                v = att2.get((o, s, m, m))
                if not v or w <= 0:
                    continue
                num_r += w * np.mean(v)
                den_w += w
                num_p += k * (n - k) / (n * (n - 1))
            if den_w > 0:
                res["same_network_cancellation"][f"{m} after {m}, {lab}"] = {"measured": num_r / den_w, "predicted": num_p / den_w,
                                                                           "difference": (num_r - num_p) / den_w}
    # initial placements: reconstruct the spawn xy (sim/scene.py, random.Random(seed)) and its wall distance
    mins = []
    for o in objs:
        margin = min(ext[o] / 2 + 0.04, 0.13)
        for s in sorted(seeds_of[o]):
            rr = random.Random(s)
            x = rr.uniform(BIN_C[0] - HALF + margin, BIN_C[0] + HALF - margin)
            y = rr.uniform(BIN_C[1] - HALF + margin, BIN_C[1] + HALF - margin)
            mins.append(1000 * wall_dists(x, y)[0])
    res["initial_spawn_centre_distance_mm"] = {"min": float(np.min(mins)), "p05": float(np.percentile(mins, 5)),
                                               "median": float(np.median(mins)), "n": len(mins),
                                               "note": "spawn xy before the drop settles; the margin is half the extent + 40 mm"}
    json.dump(res, open(os.path.join(a.out, "wall_effect.json"), "w"), indent=1, default=float)
    print(json.dumps({k: res[k] for k in ("n_states", "n_states_centre_within_50mm", "n_records", "main_50mm_centre")}, indent=1, default=float))


if __name__ == "__main__":
    main()
