"""Step b0 (plan section 1, second dated change): are the inner bottom edges of bin A visible to the 0.495 m camera
in the raw image (before the bin mask), also when the object covers part of them? Render only; no grasp is run.

Scenes: the 84 outside-check scenes (same selection as fault_test.py). Per scene and per depth-noise seed (2):
lines found per wall and the bin-to-camera estimate. Sanity: the same estimator on a camera moved 10 mm (random
direction per scene) must return about minus the move.
Pass mark [A, plan]: all 4 walls found in >= 99% of healthy images and healthy SD <= 1.0 mm on each axis.
Usage: python -m scripts.phase4.b0_bin_edges
"""
import contextlib
import io
import json
import math
import os
import random

import numpy as np

import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q
from scripts.phase4.signals import bin_offset
from sim.grasp_perception import OverheadCamera, noisy_depth

OUT = "results/phase4/b_signals"


def scenes():
    R = [json.loads(l) for l in open("results/q10-final/trials.jsonl")]
    R = [r for r in R if r["arm"] == "e" and r["attempt"] == 0 and r["object"].startswith("Egad")]
    random.Random(7).shuffle(R)
    seen, S = {}, []
    for r in R:
        if seen.get(r["object"], 0) < 2:
            seen[r["object"]] = seen.get(r["object"], 0) + 1
            S.append(r)
    random.Random(8).shuffle(S)
    return S


def main():
    os.makedirs(OUT, exist_ok=True)
    f = open(f"{OUT}/b0_bin_edges.jsonl", "w")
    for r in scenes():
        Q.pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([r["object"]], r["ps"])
        cid = w.world.client_id
        spec = w.scene.cfg.bin_a
        cam = OverheadCamera(spec.center_xy, height=Q.H_E)
        _, d = cam.render(cid)
        row = {"object": r["object"], "ps": r["ps"]}
        for k in (0, 1):
            dn = noisy_depth(d, np.random.default_rng(r["noise_seed"] + 100 * k))
            dx, dy, nl = bin_offset(dn, cam, spec)
            row[f"h{k}"] = {"dx_mm": 1000 * dx, "dy_mm": 1000 * dy, "lines": nl}
        a = random.Random("b0cam" + r["object"] + str(r["ps"])).uniform(0, 2 * math.pi)
        mv = OverheadCamera((spec.center_xy[0] + 0.010 * math.cos(a), spec.center_xy[1] + 0.010 * math.sin(a)), height=Q.H_E)
        _, dm = mv.render(cid)
        dx, dy, nl = bin_offset(noisy_depth(dm, np.random.default_rng(r["noise_seed"])), cam, spec)
        row["cam10"] = {"dx_mm": 1000 * dx, "dy_mm": 1000 * dy, "true_dx_mm": -10 * math.cos(a), "true_dy_mm": -10 * math.sin(a), "lines": nl}
        f.write(json.dumps(row) + "\n")
        f.flush()
        w.close()
    print("B0_DONE", flush=True)


if __name__ == "__main__":
    main()
