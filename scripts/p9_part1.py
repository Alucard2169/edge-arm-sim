"""PHASE 9, Part 1 (planning only; follow-on, outside the frozen thesis). No trial, no shift-model output, no Q1/Q2 number.

From the final experiment's existing rows (results/q10-final/trials.jsonl, frozen) only:
  1. inventory of per-object data by arm and attempt (what Part 2 can and cannot use);
  2. object tilt w_o ~ exp(-theta p_o), p_o = GR-ConvNet (arm e) first-attempt success of object o [M];
     theta solved so that the weighted mean of p_o hits each target [C]; Kish effective number of objects
     N_eff = (sum w)^2 / sum w^2 [C], on all 48 objects and on the proposed Q2 scoring half;
  3. proposed Q2 object split (stratified by p_o, seeded), fixed here before any Part 2 output.
Usage: python -m scripts.p9_part1   Output: results/p9-part1/part1.json
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

import numpy as np

import scripts.q10b_final_analysis as N

OUT = "results/p9-part1"
TARGETS = (0.95, 0.90, 0.80, 0.70, 0.61)
SPLIT_SEED = 20261226
NEFF_MIN = 10.0


def solve_theta(p, target, lo=-500.0, hi=500.0):
    def mean(th):
        z = -th * p
        w = np.exp(z - z.max())
        return float((w * p).sum() / w.sum()), w / w.sum()
    m_lo, m_hi = mean(lo)[0], mean(hi)[0]
    if not (m_hi <= target <= m_lo):
        return None, None
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mean(mid)[0] > target:
            lo = mid
        else:
            hi = mid
    th = 0.5 * (lo + hi)
    return th, mean(th)[1]


def kish(w):
    w = np.asarray(w, float)
    return float(w.sum() ** 2 / (w ** 2).sum()) if w.sum() > 0 else 0.0


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    scenes, objs, C = N.tensor(rows)
    uo = sorted(set(objs.tolist()))
    ai = {a: i for i, a in enumerate(N.ARMS)}
    ps = np.array([p for _, p in scenes])
    res = {"note": "PHASE 9 PART 1, planning only; final-experiment rows; no shift-model or Q1/Q2 output",
           "scenes": len(scenes), "objects": len(uo), "arms": list(N.ARMS)}

    # ---- 1. inventory: rows per arm and attempt; post-failure actions present in the data
    seq = defaultdict(list)
    for r in rows:
        if r.get("kind", "final") == "final":
            seq[(r["object"], int(r["ps"]), r["arm"])].append((r.get("attempt", 0), r["outcome"]))
    res["arm_attempt_rows"] = {a: [int(C[:, ai[a], k].sum()) for k in range(3)] for a in N.ARMS}
    res["arm_switch_rows"] = "none: every row's arm fixes the method for all its attempts (a, e, O, L sequences only)"
    pooled = C.sum(0)
    res["pooled_rates"] = {a: {f"attempt {k + 1}": {"n": int(pooled[ai[a], k].sum()),
                                                     **{t: float(pooled[ai[a], k, j] / max(1, pooled[ai[a], k].sum()))
                                                        for j, t in enumerate(N.TYPES)}} for k in range(3)} for a in N.ARMS}
    # same scene, e vs O first attempt (O = GR-ConvNet on the edge server from a JPEG frame)
    e1 = C[:, ai["e"], 0].argmax(-1)
    o1 = C[:, ai["O"], 0].argmax(-1)
    res["e_vs_O_first_attempt_same_outcome_share"] = float((e1 == o1).mean())
    # per object, arm e: first-attempt success, retriable states and attempt-2/3 success, per placement half
    per = {}
    for o in uo:
        m = objs == o
        d = {}
        for a in N.ARMS:
            X = C[m, ai[a]]
            d[a] = {"n1": int(X[:, 0].sum()), "s1": int(X[:, 0, 0].sum()), "n2": int(X[:, 1].sum()), "s2": int(X[:, 1, 0].sum()),
                    "n3": int(X[:, 2].sum()), "s3": int(X[:, 2, 0].sum())}
        Xe = C[m, ai["e"]]
        for h, hm in (("even", ps[m] % 2 == 0), ("odd", ps[m] % 2 == 1)):
            d["e"][f"n2_{h}"] = int(Xe[hm, 1].sum())
            d["e"][f"n3_{h}"] = int(Xe[hm, 2].sum())
        per[o] = d
    res["per_object"] = per
    p = np.array([per[o]["e"]["s1"] / per[o]["e"]["n1"] for o in uo])
    n2 = np.array([per[o]["e"]["n2"] for o in uo])
    res["p_o_summary"] = {"min": float(p.min()), "q25": float(np.percentile(p, 25)), "median": float(np.median(p)),
                          "q75": float(np.percentile(p, 75)), "max": float(p.max()), "unweighted_mean": float(p.mean()),
                          "objects_at_1.0": int((p == 1.0).sum()), "objects_below_0.5": int((p < 0.5).sum())}
    res["e_attempt2_states_per_object"] = {"total": int(n2.sum()), "objects_with_0": int((n2 == 0).sum()),
                                           "median": float(np.median(n2)), "max": int(n2.max())}
    # durations by outcome type per arm (the frozen model pools them over arms; robots share the physics)
    dur = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r.get("kind", "final") == "final" and r["outcome"] != "error" and "duration_s" in r:
            dur[r["arm"]][r["outcome"]].append((r["duration_s"], r.get("moving_s", np.nan)))
    res["durations_median_by_arm_sim_s"] = {a: {t: {"n": len(v), "duration": float(np.median([x[0] for x in v])),
                                                    "moving": float(np.nanmedian([x[1] for x in v]))}
                                                for t, v in dur[a].items()} for a in N.ARMS}

    # ---- 3. proposed Q2 split: objects sorted by p_o, paired; one of each pair to each half (seeded coin)
    rng = np.random.default_rng(SPLIT_SEED)
    order = np.argsort(p, kind="stable")
    tune, score = [], []
    for i in range(0, len(order), 2):
        a, b = order[i], order[i + 1]
        if rng.random() < 0.5:
            a, b = b, a
        tune.append(int(a))
        score.append(int(b))
    res["q2_split"] = {"rule": "objects sorted by p_o, consecutive pairs, a seeded coin sends one of each pair to each half",
                       "seed": SPLIT_SEED, "tuning": [uo[i] for i in sorted(tune)], "scoring": [uo[i] for i in sorted(score)]}

    # ---- 2. tilt per target
    tilt = {}
    for tg in TARGETS:
        th, w = solve_theta(p, tg)
        if th is None:
            tilt[str(tg)] = {"reachable": False}
            continue
        ws = w[score]
        wt = w[tune]
        neff = kish(w)
        # effective number of retriable attempt-2 states (Kish over states, each state carrying its object's weight)
        ws_states = np.repeat(w, n2)
        tilt[str(tg)] = {"theta": th, "check_weighted_mean_p": float((w * p).sum()), "n_eff_48": neff,
                         "reliable": bool(neff >= NEFF_MIN),
                         "n_eff_scoring_half": kish(ws), "n_eff_tuning_half": kish(wt),
                         "weighted_mean_p_scoring_half": float((ws * p[score]).sum() / ws.sum()),
                         "weighted_mean_p_tuning_half": float((wt * p[tune]).sum() / wt.sum()),
                         "max_object_weight_share": float(w.max()),
                         "top5_objects_weight_share": float(np.sort(w)[-5:].sum()),
                         "objects_for_half_the_weight": int(np.searchsorted(np.cumsum(np.sort(w)[::-1]), 0.5) + 1),
                         "n_eff_attempt2_states": kish(ws_states) if ws_states.size else 0.0,
                         "weighted_share_of_items_reaching_attempt2": float((w * n2 / 45.0).sum())}
        # variant: theta solved within each half, so that each half sits at the target on its own
        for nm, idx in (("scoring", score), ("tuning", tune)):
            th_h, w_h = solve_theta(p[idx], tg)
            tilt[str(tg)][f"per_half_{nm}"] = ({"theta": th_h, "n_eff": kish(w_h)} if th_h is not None
                                               else {"reachable": False})
    res["tilt"] = tilt
    json.dump(res, open(os.path.join(OUT, "part1.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("per_object", "durations_median_by_arm_sim_s", "q2_split")}, indent=1))


if __name__ == "__main__":
    main()
