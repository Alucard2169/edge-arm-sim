"""Phase 8, Part 1: check that the frozen q10b shift model is reused unchanged (calculation only, existing data).

1. Point estimates of the five frozen main policies (pooled rates, as q10b.boot's point estimate) against the frozen
   final_result.md table: light a 543, e 621, e pre-wake 685, L 604, O 702; industrial a 741, e 847, L 723, O 848.
2. The 'retries not foreseen' pre-wake variant (Phase 5 retry_timing_note: retries wake on demand), done by wrapping
   q10b.attempt_cost for attempts k > 0 only, against Phase 5's event-model value 670.4 (-2.10% vs 684.7).
3. Time per q10b.evaluate call (for the Part 2 run-time estimate).
Frozen files are imported, never edited; the wrapper is restored after use.
"""
from __future__ import annotations

import contextlib
import json
import os
import time

import numpy as np

import scripts.q10b_final_analysis as N


@contextlib.contextmanager
def retries_not_foreseen():
    """GPU mode 'prewake' behaves as 'ondemand' on retries (k > 0): the failure is known only when its attempt ends."""
    orig = N.attempt_cost

    def ac(m, gpu, c, t_type, mv_type, k, y):
        return orig(m, "ondemand" if (gpu == "prewake" and k > 0) else gpu, c, t_type, mv_type, k, y)
    N.attempt_cost = ac
    try:
        yield
    finally:
        N.attempt_cost = orig


def main():
    from scripts.q8_crop_wall_trials import pace
    pace()
    rows = N.load_rows(os.path.join(N.OUT, "trials.jsonl"))
    timing = json.load(open(os.path.join(N.OUT, "timing.json")))
    scenes, objs, C = N.tensor(rows)
    t, mv, _ = N.durations(rows)
    checks = N.mean_checks(rows)
    fb = float(np.mean([r["encoded_bytes"] for r in rows if r.get("arm") == "O" and r.get("encoded_bytes")]))
    pooled = C.sum(0)
    P0 = {a: (pooled[i] / np.maximum(pooled[i].sum(-1, keepdims=True), 1e-300))[None] for i, a in enumerate(N.ARMS)}
    frozen = {"light": {"aaa": 543, "eee": 621, "eee_prewake": 685, "LLL": 604, "O": 702},
              "industrial": {"aaa": 741, "eee": 847, "LLL": 723, "O": 848}}
    out = {"frame_bytes_mean": fb, "costs": {}, "main": {}}
    for rn in ("light", "industrial"):
        c = N.robot_costs(rn, timing, checks, fb)
        out["costs"][rn] = {k: v for k, v in c.items() if k != "cpu"} | {"cpu": c["cpu"]}
        for n, pol in N.main_policies().items():
            if n not in frozen[rn]:
                continue
            v = N.evaluate(pol, P0, c, t, mv)
            out["main"][f"{rn}:{n}"] = {"items": float(v["items"][0]), "frozen": frozen[rn][n],
                                        "over_1s": float(v["over_1s_share"][0]), "abandoned": float(v["abandoned"][0]),
                                        "ends_by_time": bool(v["ends_by_time"][0])}
    c = N.robot_costs("light", timing, checks, fb)
    pw = N.seq_policy(("e",) * 3, ("e",) * 3, "prewake")
    f = float(N.evaluate(pw, P0, c, t, mv)["items"][0])
    with retries_not_foreseen():
        v = N.evaluate(pw, P0, c, t, mv)
    nf = float(v["items"][0])
    out["prewake_retries_not_foreseen"] = {"foreseen": f, "not_foreseen": nf, "diff_pct": 100 * (nf / f - 1),
                                           "over_1s_not_foreseen": float(v["over_1s_share"][0]),
                                           "phase5_event_model": {"foreseen": 684.7, "not_foreseen": 670.4, "diff_pct": -2.10}}
    t0 = time.perf_counter()
    for _ in range(200):
        N.evaluate(pw, P0, c, t, mv)
    out["evaluate_ms"] = 1e3 * (time.perf_counter() - t0) / 200
    os.makedirs("results/phase8", exist_ok=True)
    json.dump(out, open("results/phase8/reuse_check.json", "w"), indent=1, default=float)
    for k, v in out["main"].items():
        print(f"{k:24s} {v['items']:7.1f}  frozen {v['frozen']}  over1s {v['over_1s']:.3f}  by_time {v['ends_by_time']}")
    print(json.dumps(out["prewake_retries_not_foreseen"]), f"evaluate {out['evaluate_ms']:.2f} ms")


if __name__ == "__main__":
    main()
