"""P1-2 step 4.3: gripper calibration with hand-placed grasps and a friction hold.

Each trial: one object at a seeded placement in bin A, an oracle grasp
from the clean top view (across the narrowest finger-width band, see
sim/grasp_trial.py), then the full FSM with hold_mode="friction".
If these grasps do not succeed nearly every time, network success rates
would measure PyBullet contact, not the networks (docs/HANDOVER_P1-2.md 4.3).

Outputs (in --out): calibration_trials.csv, calibration_summary.csv, manifest.json.

Usage:
    python -m scripts.p12_gripper_calibration --out results/p1-2-calib-<hash>
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import io
import itertools
import os
from multiprocessing import Pool

import numpy as np
import pandas as pd

from sim.experiment import wilson_ci
from sim.metrics import git_state, write_manifest

PRIMITIVES = ("box_3x3x3", "box_5x2.5x4", "cyl_3x6")
# YCB objects with a symmetric band <= 5 cm (owner's choice: keep the 6 cm
# gripper). The pear is excluded: its body is 6.4-6.5 cm and its narrow
# neck is a taper (calibration run 3, session 3).
YCB_FIT = ("YcbMediumClamp", "YcbScissors", "YcbBanana", "YcbGelatinBox", "YcbStrawberry", "YcbFoamBrick")


def run_one(args) -> dict:
    obj, seed, fric, force = args
    import pybullet as p
    from sim.grasp_trial import Trial, TrialConfig
    cfg = TrialConfig(finger_friction=fric, finger_force_n=force)
    row = {"object": obj, "placement_seed": seed, "finger_friction": fric if fric is not None else 0.5,
           "finger_force_n": force}
    with contextlib.redirect_stdout(io.StringIO()):
        t = Trial(obj, seed, cfg)
        try:
            g = t.oracle_grasp()
            row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], grasp_yaw_deg=np.degrees(g.yaw), tip_z=g.tip_z,
                       band_width_m=t.oracle_band_width_m, com_dist_m=t.oracle_com_dist_m)
            row.update(t.run(g))
            pos, _ = p.getBasePositionAndOrientation(t.object_id, physicsClientId=t.world.client_id)
            row.update(final_x=pos[0], final_y=pos[1], final_z=pos[2])
        except RuntimeError as e:
            row.update(success=False, lifted=False, final_state=f"error: {e}")
        finally:
            t.close()
    return row


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=10)
    ap.add_argument("--frictions", default="default,1.0")
    ap.add_argument("--forces", default="20,40")
    ap.add_argument("--objects", default=",".join(PRIMITIVES + YCB_FIT))
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    git0 = git_state()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)

    fr = [None if f == "default" else float(f) for f in args.frictions.split(",")]
    fo = [float(f) for f in args.forces.split(",")]
    jobs = list(itertools.product(args.objects.split(","), range(args.seeds), fr, fo))
    with Pool(args.workers) as pool:
        rows = pool.map(run_one, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    trials = f"{args.out}/calibration_trials.csv"
    df.to_csv(trials, index=False)

    def summarise(g):
        k, n = int(g.success.sum()), len(g)
        lo, hi = wilson_ci(k, n)
        return pd.Series({"trials": n, "successes": k, "rate": k / n, "wilson_low": lo, "wilson_high": hi,
                          "lifted": int(g.lifted.sum())})
    keys = ["finger_friction", "finger_force_n"]
    summ = pd.concat([df.groupby(keys + ["object"]).apply(summarise).reset_index(),
                      df.groupby(keys).apply(summarise).reset_index().assign(object="ALL")])
    summary = f"{args.out}/calibration_summary.csv"
    summ.to_csv(summary, index=False)

    from sim.grasp_trial import TrialConfig, config_record
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started,
                   outputs=[trials, summary], git_at_start=git0,
                   extra={"trial_config_defaults": config_record(TrialConfig()),
                          "ycb_source": "github.com/eleramp/pybullet-object-models @ 57cc4007 (LGPL-2.1)"})
    print(summ[summ.object == "ALL"].round(3).to_string(index=False))
    print(summ.pivot_table(index="object", columns=keys, values="successes").to_string())


if __name__ == "__main__":
    main()
