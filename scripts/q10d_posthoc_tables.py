"""POST HOC tables for the thesis write-up (owner, 2026-12-25 ~08:30 IST, after the results were confirmed and frozen).
Existing data only (results/q10-final/trials.jsonl and timing.json); no new trials; the frozen shift model of
scripts/q10b_final_analysis.py is imported and not changed. Nothing here is a test or a proposed method.

Table P1 (light robot, 8 h shift, mean outage 5 s; availability 0.5, 0.75, 0.95, 0.991):
  rule            the q5 rule as run in the final analysis: theta is undefined, so it always uses its time-limited table:
                  O when the link is up, e with the GPU awake when it is down (GPU awake all shift)
  O on-demand     O when the link is up; e when it is down, GPU asleep and woken 3.5 s at each on-robot attempt
  ideal rule      O when the link is up; e with perfect pre-wake when it is down (GPU asleep otherwise). A post hoc
                  reference, NOT a proposed method: it assumes the robot knows 3.5 s ahead that it will perceive on the
                  robot
  e awake, e pre-wake
  Items per shift, abandonment and gains against e with pre-wake and against e awake; 95% intervals with objects
  resampled (all 2,160 scenes), B = 10,000, seed 20261226. Also on the evaluation half (odd placement seeds, as the
  rule comparison), same B and seed + 1.
Table P2 (light robot): e with pre-wake against e awake - main GPU figures (B = 50,000, the main analysis's weights:
  seed 20261224 objects fixed, 20261225 objects resampled), the 3 x 3 GPU grid and sleep entry 0 / 0.5 / 2 s (B = 2,000,
  seed 20261224 + 7 as the main sensitivities). A shift-model result; pre-wake assumes each perception is predicted
  3.5 s ahead.

Usage: python -m scripts.q10d_posthoc_tables [--out results/q10-posthoc]
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np

import scripts.q10b_final_analysis as N

AVAIL = (0.5, 0.75, 0.95, 0.991)
SEED = 20261226


def pboot(*a, **k):
    """N.boot after the pacing rule (pause at Tctl >= 75 C until < 70 C; pause on battery below 50%)."""
    import scripts.q8_crop_wall_trials as Q
    Q.pace()
    return N.boot(*a, **k)


def setup():
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    t, mv, _ = N.durations(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    return scenes, objs, C, t, mv, (timing, checks, fb)


def p1_policies():
    sp = N.seq_policy
    return {"rule": sp(("O",) * 3, ("e",) * 3, "awake"), "O on-demand": sp(("O",) * 3, ("e",) * 3, "ondemand"),
            "ideal rule": sp(("O",) * 3, ("e",) * 3, "prewake"), "e awake": sp(("e",) * 3, ("e",) * 3, "awake"),
            "e pre-wake": sp(("e",) * 3, ("e",) * 3, "prewake")}


def table_p1(C, objs, c, t, mv, Bn, seed):
    pols = p1_policies()

    def fn(P):
        out = {}
        for A in AVAIL:
            ev = {n: N.evaluate(p, P, c, t, mv, A, N.D_MAIN) for n, p in pols.items()}
            for n, v in ev.items():
                out[f"{A}|{n}|items"] = v["items"]
                out[f"{A}|{n}|abandoned"] = v["abandoned"]
                out[f"{A}|{n}|over_1s"] = v["over_1s_share"]
                for ref in ("e pre-wake", "e awake"):
                    if n != ref:
                        out[f"{A}|{n}|vs {ref}"] = v["items"] / ev[ref]["items"] - 1
                        out[f"{A}|{n}|aband diff vs {ref}"] = v["abandoned"] - ev[ref]["abandoned"]
                out[f"{A}|{n}|ends_by_time"] = v["ends_by_time"].astype(float)
        return out
    est, dr = pboot(C, objs, fn, Bn, seed, True)
    res = {}
    for A in AVAIL:
        r = {}
        for n in pols:
            k = f"{A}|{n}"
            d = {"items": est[k + "|items"], "items_ci95": N.ci(dr[k + "|items"]), "abandoned": est[k + "|abandoned"],
                 "over_1s_share": est[k + "|over_1s"], "ends_by_time": bool(est[k + "|ends_by_time"])}
            for ref in ("e pre-wake", "e awake"):
                if n != ref:
                    d[f"vs {ref}"] = est[f"{k}|vs {ref}"]
                    d[f"vs {ref} ci95"] = N.ci(dr[f"{k}|vs {ref}"])
                    d[f"abandoned diff vs {ref} (points)"] = 100 * est[f"{k}|aband diff vs {ref}"]
            r[n] = d
        res[str(A)] = r
    return res


def table_p2(C, objs, args, t, mv):
    pw, aw = N.seq_policy(("e",) * 3, ("e",) * 3, "prewake"), N.seq_policy(("e",) * 3, ("e",) * 3, "awake")

    def make(c):
        def fn(P):
            a, b = N.evaluate(pw, P, c, t, mv), N.evaluate(aw, P, c, t, mv)
            return {"gain": a["items"] / b["items"] - 1, "pw_items": a["items"], "aw_items": b["items"],
                    "pw_over_1s": a["over_1s_share"]}
        return fn
    out = {}
    c = N.robot_costs("light", *args)
    est_o, dr_o = pboot(C, objs, make(c), N.B_MAIN, N.BOOT_SEED + 1, True)
    est_c, dr_c = pboot(C, objs, make(c), N.B_MAIN, N.BOOT_SEED, False)
    out["main (7 W awake, 1.1 W asleep, 3.5 s wake, 0.5 s sleep entry)"] = {
        "estimate": est_o["gain"], "ci95_objects_resampled": N.ci(dr_o["gain"]), "ci95_objects_fixed": N.ci(dr_c["gain"]),
        "items_prewake": est_o["pw_items"], "items_awake": est_o["aw_items"], "prewake_over_1s_share": est_o["pw_over_1s"],
        "B": N.B_MAIN}
    grid = {}
    for awv in (4.0, 7.0, 10.0):
        for slv in (0.5, 1.1, 3.0):
            cc = N.robot_costs("light", *args, awake=awv, asleep=slv)
            e_, d_ = pboot(C, objs, make(cc), N.B_SEC, N.BOOT_SEED + 7, True)
            grid[f"awake {awv:g} W, asleep {slv:g} W"] = {"estimate": e_["gain"], "ci95_objects_resampled": N.ci(d_["gain"])}
    out["gpu_grid (B = 2,000, objects resampled)"] = grid
    se = {}
    keep = N.SLEEP_ENTRY
    for s in (0.0, 0.5, 2.0):
        N.SLEEP_ENTRY = s
        e_, d_ = pboot(C, objs, make(N.robot_costs("light", *args)), N.B_SEC, N.BOOT_SEED + 7, True)
        se[f"{s:g} s"] = {"estimate": e_["gain"], "ci95_objects_resampled": N.ci(d_["gain"])}
    N.SLEEP_ENTRY = keep
    out["sleep_entry (B = 2,000, objects resampled)"] = se
    out["note"] = ("POST HOC, shift-model result: pre-wake assumes the robot predicts each perception 3.5 s ahead and wakes "
                   "the GPU during the motion before it; the 7 W, 1.1 W and 3.5 s figures come from forum posts")
    return out


def theta_explanation(scenes, C, c, t, mv):
    """Why theta is undefined (post hoc explanation): selection-half (even seeds) abandonment of e-e-e (GPU awake), O with
    e fallback, and the battery-limited branch (O when up, L when down) at the rule's availabilities; theta needs the
    branch at or below e-e-e + 1 point - margin (margin >= 1 point), i.e. at most e-e-e's own abandonment."""
    ps = np.array([p for _, p in scenes])
    Nn = C[ps % 2 == 0].sum(0)
    P = {a: (Nn[i] / np.maximum(Nn[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    sp = N.seq_policy
    out = {"eee_awake": float(N.evaluate(sp(("e",) * 3, ("e",) * 3, "awake"), P, c, t, mv)["abandoned"][0]),
           "O_with_e_fallback": float(N.evaluate(sp(("O",) * 3, ("e",) * 3, "awake"), P, c, t, mv)["abandoned"][0])}
    for A in N.AVAILS:
        out[f"branch_O_up_L_down_A{A}"] = float(N.evaluate(sp(("O",) * 3, ("L",) * 3, "asleep"), P, c, t, mv, A, 5.0)["abandoned"][0])
    out["note"] = "POST HOC explanation; selection half; light robot costs (abandonment does not depend on the robot)"
    return out


def t1_split(C, objs, args, t, mv):
    """POST HOC split of T1 (e vs a) in the frozen shift model, both robots, GPU awake as in T1: e's rates (and e's CPU
    work) swapped in for the first attempt only (e-a-a), for retries only (a-e-e), and for both (e-e-e), each against a-a-a.
    Each attempt uses that method's own measured rate at that attempt index; the retry part therefore mixes better
    perception with different leftover states (each setup's attempt-2/3 rates come from its own failures) [A].
    First-attempt share = mean over the two swap orders of the first attempt's contribution / the total change."""
    sp = N.seq_policy
    pols = {"aaa": sp(("a",) * 3, ("a",) * 3, "awake"), "first": sp(("e", "a", "a"), ("e", "a", "a"), "awake"),
            "retries": sp(("a", "e", "e"), ("a", "e", "e"), "awake"), "both": sp(("e",) * 3, ("e",) * 3, "awake")}
    costs = {rn: N.robot_costs(rn, *args) for rn in ("light", "industrial")}

    def fn(P):
        out = {}
        for rn, c in costs.items():
            v = {k: N.evaluate(p, P, c, t, mv) for k, p in pols.items()}
            it = {k: x["items"] for k, x in v.items()}
            for k in ("first", "retries", "both"):
                out[f"{rn}|{k}|gain"] = it[k] / it["aaa"] - 1
                out[f"{rn}|{k}|aband_diff"] = v[k]["abandoned"] - v["aaa"]["abandoned"]
                out[f"{rn}|{k}|items"] = it[k]
            out[f"{rn}|aaa|items"] = it["aaa"]
            tot = it["both"] - it["aaa"]
            out[f"{rn}|first_share"] = 0.5 * ((it["first"] - it["aaa"]) + (it["both"] - it["retries"])) / tot
        return out
    res = {}
    for flag, seed, name in ((False, N.BOOT_SEED, "objects_fixed"), (True, N.BOOT_SEED + 1, "objects_resampled")):
        est, dr = pboot(C, objs, fn, N.B_MAIN, seed, flag)
        res["estimate"] = est
        res[f"ci95_{name}"] = {k: N.ci(v) for k, v in dr.items()}
    res["note"] = ("POST HOC split of T1 (owner, 2026-12-25); frozen shift model; GPU awake; B = 50,000 with the main "
                   "analysis's weights (seed 20261224 objects fixed, 20261225 objects resampled); the retry part mixes "
                   "better perception with different leftover states")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="results/q10-posthoc")
    ap.add_argument("--B", type=int, default=10_000)
    ap.add_argument("--theta-only", action="store_true", help="only the theta explanation (posthoc_theta.json)")
    ap.add_argument("--split-only", action="store_true", help="only the T1 split (posthoc_t1_split.json)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.split_only:
        scenes, objs, C, t, mv, args = setup()
        r = t1_split(C, objs, args, t, mv)
        json.dump(r, open(os.path.join(a.out, "posthoc_t1_split.json"), "w"), indent=1)
        print(json.dumps(r["estimate"], indent=1))
        return
    if a.theta_only:
        scenes, objs, C, t, mv, args = setup()
        r = theta_explanation(scenes, C, N.robot_costs("light", *args), t, mv)
        json.dump(r, open(os.path.join(a.out, "posthoc_theta.json"), "w"), indent=1)
        print(json.dumps(r, indent=1))
        return
    t0 = time.time()
    scenes, objs, C, t, mv, args = setup()
    c = N.robot_costs("light", *args)
    ps = np.array([p for _, p in scenes])
    ev = ps % 2 == 1
    out = {"note": ("POST HOC (owner, 2026-12-25, after the results were frozen); existing data; frozen shift model; light "
                    "robot, 8 h, mean outage 5 s. The ideal rule is a reference, not a proposed method."),
           "P1_all_scenes": table_p1(C, objs, c, t, mv, a.B, SEED),
           "P1_evaluation_half": table_p1(C[ev], objs[ev], c, t, mv, a.B, SEED + 1),
           "P2_prewake_vs_awake": table_p2(C, objs, args, t, mv)}
    out["seconds"] = time.time() - t0
    json.dump(out, open(os.path.join(a.out, "posthoc_tables.json"), "w"), indent=1,
              default=lambda x: x.item() if hasattr(x, "item") else str(x))
    print(json.dumps(out, indent=1, default=float)[:6000])


if __name__ == "__main__":
    main()
