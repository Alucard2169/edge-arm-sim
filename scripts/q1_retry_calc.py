"""Q1: corrected retry calculation (Phase 2, Step 1) [calc].

Time-only renewal model, no energy or battery: each item costs one travel
leg plus one arm cycle per attempt; an item is abandoned after the cap.

    items per hour = 3600 * S / (travel_s + attempt_s * A)

S = P(item delivered within the policy's attempts), A = expected attempts
per item. A policy is a sequence of models, one per attempt (H = GR-ConvNet,
L = GG-CNN2); its length is its attempt cap, so stopping early is a shorter
sequence.

Three retry models, all from the Phase 1 measured cell
(results/p1-2-final-ceffbec/trials.csv, YCB, uncompressed, 120 paired scenes
= 6 objects x 20 placements, same placement and noise for both networks):

  iid      every attempt is a fresh draw with the pooled rate (Phase 1 shift model)
  object   attempts are independent given the object (per-object rates, 6 objects)
  repeat   the scene is unchanged after a failure and each network's outcome on
           it is fixed: retrying a network that already failed fails again;
           switching gives the other network's outcome on the same scene

Also derives the equivalence margin proposed in the pre-registration: the
deviation of post-failure same-model success from the first-attempt rate
that changes items per hour by 3% for an always-same-model policy (cap 3).

Battery-limited version (added 2026-12-22, owner's item 7): items per 8 h
shift = S x min(T / time per item, usable energy / energy per item) for both
Phase 1 robot profiles (sim/params.py via sim.shift.make_scenario), with
the Phase 1 closed-form energy terms (scripts/closed_form.py): per attempt
(P_bg + P_gpu)(L + m) + P_move m + P_inc L, per item travel (P_bg + P_gpu) x 8 s.
Simplification: on the light robot a policy that uses H keeps the add-on
GPU awake all shift (7 W), otherwise it sleeps (1.1 W). Failed attempts
cost motion time m_fail (12 s, and 6 s as a sensitivity), with motion
energy scaled accordingly.

Usage: python -m scripts.q1_retry_calc --out results/q1-retry-calc
"""
from __future__ import annotations

import argparse
import csv
import itertools
import json
import os

TRIALS = "results/p1-2-final-ceffbec/trials.csv"
ATTEMPT_S = 12.0     # arm cycle per attempt [Phase 1 Table 3.3]; perception latency (<=0.1 s) ignored
TRAVEL_S = 8.0       # travel per item [Phase 1 Table 3.3]


def load_paired():
    """{(object, placement_seed): {'H': bool, 'L': bool}} for YCB, uncompressed."""
    out = {}
    for r in csv.DictReader(open(TRIALS)):
        if not r["object"].startswith("Ycb") or r["compression"] not in ("none", ""):
            continue
        m = {"grconvnet": "H", "ggcnn2": "L"}.get(r["model"])
        if m is None:
            continue
        out.setdefault((r["object"], int(r["placement_seed"])), {})[m] = r["success"] == "True"
    return {k: v for k, v in out.items() if len(v) == 2}


def seq_value(seq, succ_prob):
    """S and A for a sequence; succ_prob(i, history) -> P(success at attempt i | failures so far)."""
    S, A, alive = 0.0, 0.0, 1.0
    for i in range(len(seq)):
        A += alive
        p = succ_prob(i, seq[: i + 1])
        S += alive * p
        alive *= 1 - p
    return S, A


def evaluate(policies, scenes, travel_s):
    objects = sorted({o for o, _ in scenes})
    pooled = {m: sum(v[m] for v in scenes.values()) / len(scenes) for m in "HL"}
    per_obj = {o: {m: sum(v[m] for (oo, _), v in scenes.items() if oo == o) /
                   sum(1 for (oo, _) in scenes if oo == o) for m in "HL"} for o in objects}
    rows = []
    for seq in policies:
        res = {}
        # iid: pooled rate every attempt
        res["iid"] = seq_value(seq, lambda i, h: pooled[h[-1]])
        # object: per-object rates, average S and A over objects weighted by scenes
        S = A = 0.0
        for o in objects:
            w = sum(1 for (oo, _) in scenes if oo == o) / len(scenes)
            s, a = seq_value(seq, lambda i, h, o=o: per_obj[o][h[-1]])
            S, A = S + w * s, A + w * a
        res["object"] = (S, A)
        # repeat: per scene, deterministic outcomes
        S = A = 0.0
        for v in scenes.values():
            tried, done = set(), False
            for i, m in enumerate(seq):
                A += 1
                if m not in tried and v[m]:
                    S += 1
                    done = True
                    break
                tried.add(m)
        res["repeat"] = (S / len(scenes), A / len(scenes))
        for model, (S, A) in res.items():
            rows.append({"policy": "".join(seq), "cap": len(seq), "retry_model": model, "travel_s": travel_s,
                         "S_delivered": S, "abandoned": 1 - S, "A_attempts": A,
                         "items_per_hour": 3600 * S / (travel_s + ATTEMPT_S * A)})
    return rows, pooled


def position_terms(seq, scenes, model, pooled, per_obj):
    """Expected successes and failures at each attempt position, averaged over items."""
    n = len(seq)
    succ, fail = [0.0] * n, [0.0] * n
    if model in ("iid", "object"):
        groups = [(1.0, pooled)] if model == "iid" else [
            (sum(1 for (oo, _) in scenes if oo == o) / len(scenes), per_obj[o]) for o in per_obj]
        for w, rates in groups:
            alive = 1.0
            for i, m in enumerate(seq):
                p = rates[m]
                succ[i] += w * alive * p
                fail[i] += w * alive * (1 - p)
                alive *= 1 - p
    else:
        for v in scenes.values():
            tried = set()
            for i, m in enumerate(seq):
                ok = m not in tried and v[m]
                succ[i] += ok / len(scenes)
                fail[i] += (not ok) / len(scenes)
                if ok:
                    break
                tried.add(m)
    return succ, fail


def battery_limited(policies, scenes, pooled, per_obj, m_fail):
    from sim.shift import make_scenario
    rows = []
    for prof in ("industrial", "light"):
        scn = make_scenario(prof, objects="measured")
        pr, tk = scn.profile, scn.task
        P_bg = pr.p_base_w.value + pr.p_arm_idle_w.value + pr.p_compute_standby_w.value
        P_mv, m, trv = pr.p_arm_move_w.value, tk.motion_s.value, tk.travel_s.value
        lat = {"L": pr.lat_light_s.value, "H": pr.lat_heavy_s.value}
        inc = {"L": pr.p_light_inc_w.value, "H": pr.p_heavy_inc_w.value}
        E0, T = pr.capacity_j.value, scn.shift_s
        for seq in policies:
            gpu = (pr.p_gpu_idle_w.value if "H" in seq else pr.p_gpu_sleep_w.value) if pr.gpu_gating.value else 0.0
            for model in ("iid", "object", "repeat"):
                succ, fail = position_terms(seq, scenes, model, pooled, per_obj)
                t_item, e_item = trv, (P_bg + gpu) * trv
                for i, k in enumerate(seq):
                    for cnt, mt in ((succ[i], m), (fail[i], m_fail)):
                        t_item += cnt * (lat[k] + mt)
                        e_item += cnt * ((P_bg + gpu) * (lat[k] + mt) + P_mv * mt + inc[k] * lat[k])
                S = sum(succ)
                n_time, n_energy = T / t_item, E0 / e_item
                rows.append({"robot": prof, "policy": "".join(seq), "retry_model": model, "m_fail_s": m_fail,
                             "S_delivered": S, "abandoned": 1 - S, "time_per_item_s": t_item,
                             "energy_per_item_j": e_item, "items_per_shift": S * min(n_time, n_energy),
                             "binding": "battery" if n_energy < n_time else "time",
                             "battery_lasts_h": E0 / (e_item / t_item) / 3600})
    return rows


def margin(p, target=0.03, cap=3, travel_s=TRAVEL_S):
    """Smallest d such that post-failure success p - d (attempts 2..cap) lowers
    items/hour of an always-same-model policy by `target` (the 'iid' policy
    has post-failure success p)."""
    def iph(r):
        S, A = seq_value("X" * cap, lambda i, h: p if i == 0 else r)
        return S / (travel_s + ATTEMPT_S * A)
    base, lo, hi = iph(p), 0.0, p
    for _ in range(60):
        mid = (lo + hi) / 2
        if 1 - iph(p - mid) / base < target:
            lo = mid
        else:
            hi = mid
    up = None
    if p < 1:
        lo2, hi2 = 0.0, 1 - p
        if iph(1.0) / base - 1 >= target:
            for _ in range(60):
                mid = (lo2 + hi2) / 2
                if iph(p + mid) / base - 1 < target:
                    lo2 = mid
                else:
                    hi2 = mid
            up = hi2
    return hi, up


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    out = ap.parse_args().out
    os.makedirs(out, exist_ok=True)
    scenes = load_paired()
    policies = [tuple(s) for n in (1, 2, 3) for s in itertools.product("HL", repeat=n)]
    rows = []
    for travel in (TRAVEL_S, 0.0):
        r, pooled = evaluate(policies, scenes, travel)
        rows += r
    with open(f"{out}/policies.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    get = lambda pol, model, travel: next(x for x in rows if x["policy"] == pol and x["retry_model"] == model and x["travel_s"] == travel)
    checks = {}
    for travel in (TRAVEL_S, 0.0):
        t = f"travel{int(travel)}"
        checks[t] = {
            "HHH_repeat_vs_HHH_iid": get("HHH", "repeat", travel)["items_per_hour"] / get("HHH", "iid", travel)["items_per_hour"] - 1,
            "HHH_object_vs_HHH_iid": get("HHH", "object", travel)["items_per_hour"] / get("HHH", "iid", travel)["items_per_hour"] - 1,
            "HL_cap2_repeat_vs_HHH_repeat (earlier +26% figure)": get("HL", "repeat", travel)["items_per_hour"] / get("HHH", "repeat", travel)["items_per_hour"] - 1,
            "HLH_repeat_vs_HHH_repeat (equal caps)": get("HLH", "repeat", travel)["items_per_hour"] / get("HHH", "repeat", travel)["items_per_hour"] - 1,
            "LHL_repeat_vs_HHH_repeat (equal caps)": get("LHL", "repeat", travel)["items_per_hour"] / get("HHH", "repeat", travel)["items_per_hour"] - 1,
            "H_cap1_repeat_vs_HHH_repeat (give up at once)": get("H", "repeat", travel)["items_per_hour"] / get("HHH", "repeat", travel)["items_per_hour"] - 1,
            "HL_cap2_repeat_vs_H_cap1_repeat": get("HL", "repeat", travel)["items_per_hour"] / get("H", "repeat", travel)["items_per_hour"] - 1,
            "delivered_ratio_HLH_vs_HHH_repeat": get("HLH", "repeat", travel)["S_delivered"] / get("HHH", "repeat", travel)["S_delivered"] - 1,
        }
    # battery-limited version (item 7)
    objects = sorted({o for o, _ in scenes})
    per_obj = {o: {mm: sum(v[mm] for (oo, _), v in scenes.items() if oo == o) /
                   sum(1 for (oo, _) in scenes if oo == o) for mm in "HL"} for o in objects}
    brows = battery_limited(policies, scenes, pooled, per_obj, 12.0) + battery_limited(policies, scenes, pooled, per_obj, 6.0)
    with open(f"{out}/battery_limited.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(brows[0]))
        w.writeheader()
        w.writerows(brows)
    bget = lambda rob, pol, model, mf: next(x for x in brows if x["robot"] == rob and x["policy"] == pol and x["retry_model"] == model and x["m_fail_s"] == mf)
    bchecks = {}
    for rob in ("industrial", "light"):
        for mf in (12.0, 6.0):
            key = f"{rob}_mfail{int(mf)}"
            g = lambda a, b, ma, mb: bget(rob, a, ma, mf)["items_per_shift"] / bget(rob, b, mb, mf)["items_per_shift"] - 1
            bchecks[key] = {
                "HHH_repeat_vs_HHH_iid": g("HHH", "HHH", "repeat", "iid"),
                "HHH_object_vs_HHH_iid": g("HHH", "HHH", "object", "iid"),
                "HLH_repeat_vs_HHH_repeat (equal caps)": g("HLH", "HHH", "repeat", "repeat"),
                "LHL_repeat_vs_HHH_repeat (equal caps)": g("LHL", "HHH", "repeat", "repeat"),
                "HL_cap2_repeat_vs_HHH_repeat": g("HL", "HHH", "repeat", "repeat"),
                "H_cap1_repeat_vs_HHH_repeat": g("H", "HHH", "repeat", "repeat"),
                "HHH_iid_binding": bget(rob, "HHH", "iid", mf)["binding"],
                "HHH_iid_battery_lasts_h": bget(rob, "HHH", "iid", mf)["battery_lasts_h"],
                "HHH_iid_items_per_shift": bget(rob, "HHH", "iid", mf)["items_per_shift"],
            }
    m = {k: margin(v) for k, v in pooled.items()}
    summary = {"pooled_first_attempt": pooled, "n_scenes": len(scenes), "checks": checks, "battery_limited_checks": bchecks,
               "equivalence_margin_3pct": {k: {"lower_side_d": v[0], "upper_side_d": v[1]} for k, v in m.items()},
               "assumptions": {"attempt_s": ATTEMPT_S, "travel_s": TRAVEL_S, "energy": "not modelled"}}
    json.dump(summary, open(f"{out}/summary.json", "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
