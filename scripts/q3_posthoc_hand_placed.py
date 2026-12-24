"""POST HOC, descriptive checks of the hand-placed grasp after failures (owner, 2026-12-24, after the frozen
analysis 9f8628b had run). Not part of the pre-registered analysis; the frozen result stays the main one.

1. Hand-placed success after failures three ways: as frozen (the 8 'no graspable band' error rows count as
   failures), with those error rows excluded, and with EGAD G0 excluded (its error rows go with it; the other
   error rows still count as failures). Counts, Wilson 95% intervals and, because attempts in one scene are
   not independent, a percentile interval from resampling objects then scenes (the frozen analysis's
   two-stage scheme; 20,000 replicates).
2. For each error row: did any network option (H, L or a masked variant) succeed from the same state, that
   is the same scene after the same failed first attempt (fork-restored, so the state is identical)?
3. The gate at the measured hand-placed rate, recomputed for each version with the frozen functions and the
   frozen settings (B = 50,000, full bootstrap 2,000, closed-form check on 300 extra seeds). Only edge_e
   changes; the trees are the frozen ones.

Imports scripts.q3_pilot_shift unchanged. Usage:
  python -m scripts.q3_posthoc_hand_placed --trials results/q3-pilot/trials --frozen results/q3-analysis-9f8628b \
      --out results/q3-posthoc-hand-placed
"""
import argparse
import json
import os

import numpy as np

from scripts import q3_pilot_shift as F
from sim.scene_tree import ROBOT_OPTS

NET_OPTS = [o for o in ROBOT_OPTS if o != "oracle"]       # H, L and the masked variants


def wilson(k, n, z=1.959964):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (float(c - h), float(c + h))


def cluster_interval(g, B=20_000, seed=F.BOOT_SEED + 101):
    """Percentile 95% interval of the pooled rate, resampling objects then scenes (two_stage_weights)."""
    sc = g.groupby(["object", "placement_seed"]).agg(k=("succ", "sum"), n=("succ", "size")).reset_index()
    objs = {o: i for i, o in enumerate(sorted(sc.object.unique()))}
    W = F.two_stage_weights(np.random.default_rng(seed), sc.object.map(objs).to_numpy(), B)
    r = (W @ sc.k.to_numpy()) / (W @ sc.n.to_numpy())
    return (float(np.quantile(r, 0.025)), float(np.quantile(r, 0.975)))


def rate(g):
    k, n = int(g.succ.sum()), int(len(g))
    return {"success": k, "n": n, "rate": k / n if n else None, "wilson95": wilson(k, n),
            "cluster95": cluster_interval(g) if n else (None, None)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--frozen", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    df = F.load_rows(a.trials, "pilot")
    orc = df[(df.option == "oracle") & (df.hist_len >= 1)].copy()
    orc["succ"] = (orc.otype == "success").astype(int)
    frozen = json.load(open(os.path.join(a.frozen, "report.json")))
    out = {"note": "POST HOC, descriptive; the frozen analysis 9f8628b is the main result"}

    versions = {"frozen": orc, "excl_error_rows": orc[orc.outcome != "error"],
                "excl_EgadEvalG0": orc[orc.object != "EgadEvalG0"]}
    out["hand_placed_after_failure"] = {v: rate(g) for v, g in versions.items()}
    fr = frozen["oracle_after_failure"]
    hp = out["hand_placed_after_failure"]["frozen"]
    assert (fr["success"], fr["n"]) == (hp["success"], hp["n"]), "post hoc 'frozen' version differs from report.json"

    # 2. network options from the same state as each error row
    err = df[df.outcome == "error"]
    rows = []
    for _, e in err.iterrows():
        base = int(e.node) - ROBOT_OPTS.index("oracle")
        same = df[(df.object == e.object) & (df.placement_seed == e.placement_seed)
                  & df.node.between(base, base + len(NET_OPTS) - 1)]
        assert set(same.option) <= set(NET_OPTS) and (same.hist_len == 1).all()
        assert same.history.apply(lambda h: h == e.history).all(), "history differs within the parent node"
        per = {o: {"success": int((same[same.option == o].otype == "success").sum()),
                   "n": int((same.option == o).sum())} for o in NET_OPTS}
        rows.append({"object": e.object, "placement_seed": int(e.placement_seed), "node": int(e.node),
                     "first_attempt": e.h0 if isinstance(e.h0, str) else str(e.h0), "error": e.error,
                     "network_options": per,
                     "any_network_success": any(v["success"] > 0 for v in per.values()),
                     "options_with_success": [o for o, v in per.items() if v["success"] > 0]})
    out["error_states"] = rows

    # context: all after-failure states (scene, node) where the hand-placed grasp did not succeed
    ctx = {"states_hand_placed_not_success": 0, "of_which_a_network_option_succeeded": 0}
    for (o, ps, nd), g in orc.groupby(["object", "placement_seed", "node"]):
        if g.succ.sum() == len(g):
            continue
        ctx["states_hand_placed_not_success"] += 1
        base = int(nd) - ROBOT_OPTS.index("oracle")
        same = df[(df.object == o) & (df.placement_seed == ps) & df.node.between(base, base + len(NET_OPTS) - 1)]
        ctx["of_which_a_network_option_succeeded"] += int((same.otype == "success").any())
    out["all_hand_placed_failure_states"] = ctx

    # 3. gate at the measured hand-placed rate, per version (frozen code path of main(), edge_e only)
    sel, evl = F.split(df)
    td_sel, _, _ = F.build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = F.build_tree(evl, "measured", dur_from=df)
    out["gate_at_measured_rate"] = {}
    for v in versions:
        e_m = out["hand_placed_after_failure"][v]["rate"]
        if v == "frozen":
            g = frozen.get("gate_at_measured_hand_placed_rate")
            out["gate_at_measured_rate"][v] = {"edge_e": e_m, "source": "frozen report.json",
                                               "gate": g["gate"] if g else None,
                                               "decision": g["decision"] if g else None}
            continue
        if e_m >= F.E_CEIL:
            out["gate_at_measured_rate"][v] = {"edge_e": e_m, "note": "at or above the 0.975 ceiling: main gate applies"}
            continue
        F.pause()
        pm = {p: F.analyse_profile(p, td_sel, td_ev, e_m, B=F.BOOT_B, full_B=F.FULL_B, cf_check="extra300",
                                   log=print) for p in ("industrial", "light")}
        gm = F.gate(pm)
        out["gate_at_measured_rate"][v] = {"edge_e": e_m, "source": "recomputed post hoc", "gate": gm,
                                           "decision": F.decision(gm, F.h2(pm))}
        json.dump(out, open(os.path.join(a.out, "posthoc.json"), "w"), indent=1, default=float)
    json.dump(out, open(os.path.join(a.out, "posthoc.json"), "w"), indent=1, default=float)
    print("post hoc checks written")


if __name__ == "__main__":
    main()
