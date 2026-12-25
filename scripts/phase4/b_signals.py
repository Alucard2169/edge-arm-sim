"""Step b of the one-day check (docs/phase4/plan.md section 5): each per-pick signal against fault size, healthy
noise included, in the corrected setup e (camera 0.495 m). Frozen code is imported, never changed.

Scenes: the 84 outside-check scenes. Per scene, 20 conditions, each one attempt in its own fork child:
  healthy k=0 and k=1 (two depth-noise seeds: the recorded one and +100, as q10's attempt-1 seed)
  cam  3, 6, 10, 17 mm  real camera move (rendered camera moved; perception keeps the stored pose). Direction
                        (-1,-1)/sqrt2, so that the grasp error points like the outside check's (+12, +12) mm
  park 3, 6, 10, 17 mm  grasp target moved by eps; direction per scene as fault_test.py; the robot believes eps = 0
  force 10, 5, 2.5, 1 N finger force (default 20 N), set at run time
  fric 0.7, 0.5, 1/3, 0.2  finger friction (default 1.0), set at run time
  binmove 10 mm         bin A and the object moved together (harmless case), direction per scene
  cam+park 10 + 10 mm   both at once
Signals per attempt: bin-to-camera (perception image, raw), arm-to-camera (at DESCEND), closing width, finger force,
slip during lift, outcome (scripts/phase4/signals.py). Sensor noise for width, force and slip is added in the
analysis, not here.
Usage: python -m scripts.phase4.b_signals
"""
import contextlib
import io
import json
import math
import os
import random
import time

import numpy as np
import pybullet as p

import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q
from scripts.phase4 import signals as SG
from scripts.phase4.b0_bin_edges import scenes
from sim.grasp import GraspTarget
from sim.grasp_perception import OverheadCamera, inpaint, mask_to_bin, noisy_depth

OUT = "results/phase4/b_signals"
CONDS = ([("healthy", 0.0, 0), ("healthy", 0.0, 1)]
         + [("cam", s, 0) for s in (0.003, 0.006, 0.010, 0.017)]
         + [("park", s, 0) for s in (0.003, 0.006, 0.010, 0.017)]
         + [("force", f, 0) for f in (10.0, 5.0, 2.5, 1.0)]
         + [("fric", m, 0) for m in (0.7, 0.5, 1.0 / 3.0, 0.2)]
         + [("binmove", 0.010, 0), ("cam+park", 0.010, 0)])
CAM_DIR = (-1 / math.sqrt(2), -1 / math.sqrt(2))


def run_condition(w, per, r, kind, size, k):
    cid = w.world.client_id
    spec = w.scene.cfg.bin_a
    ns = r["noise_seed"] + 100 * k
    cx, cy = spec.center_xy
    cam_off = (0.0, 0.0)
    if kind in ("cam", "cam+park"):
        cam_off = (size * CAM_DIR[0], size * CAM_DIR[1])
    cam_actual = OverheadCamera((cx + cam_off[0], cy + cam_off[1]), height=Q.H_E)
    if kind == "binmove":
        a = random.Random("binmv" + r["object"] + str(r["ps"])).uniform(0, 2 * math.pi)
        bx, by = size * math.cos(a), size * math.sin(a)
        for bid in list(w.scene.bin_a_ids) + list(w.object_ids):
            pos, orn = p.getBasePositionAndOrientation(bid, physicsClientId=cid)
            p.resetBasePositionAndOrientation(bid, [pos[0] + bx, pos[1] + by, pos[2]], orn, physicsClientId=cid)
    # perception image: actual camera, stored-pose mask, sensor noise (as Perceiver.depth_e)
    _, d = cam_actual.render(cid)
    raw_noisy = noisy_depth(d, np.random.default_rng(ns))
    bdx, bdy, blines = SG.bin_offset(raw_noisy, per.cam_e, spec)
    depth = inpaint(noisy_depth(mask_to_bin(d, per.cam_e, spec), np.random.default_rng(ns)))
    g, info = per.grasp(depth, "e")
    row = {"bin_dx_mm": 1000 * bdx, "bin_dy_mm": 1000 * bdy, "bin_lines": blines,
           "grasp_x": g.xy[0], "grasp_y": g.xy[1], "yaw_deg": float(np.degrees(g.yaw)), "tip_z": g.tip_z,
           "opening_m": g.opening_m, "width_m": info["width_m"], "quality": info["quality"]}
    eps = (0.0, 0.0)
    if kind in ("park", "cam+park"):
        a = random.Random(r["object"] + str(r["ps"])).uniform(0, 2 * math.pi)   # fault_test.py's parking direction
        eps = (size * math.cos(a), size * math.sin(a))
        g = GraspTarget(xy=(g.xy[0] + eps[0], g.xy[1] + eps[1]), yaw=g.yaw, tip_z=g.tip_z, opening_m=g.opening_m)
    grip = w.robot.arm.gripper
    if kind == "force":
        grip.cfg.finger_max_force = size
    if kind == "fric":
        for j in range(p.getNumJoints(grip.body_id, physicsClientId=cid)):
            p.changeDynamics(grip.body_id, j, lateralFriction=size, physicsClientId=cid)
    PT.PilotCycle = SG.SigCycle
    SG.SigCycle.CTX = {"w": w, "per": per, "cam_actual": cam_actual, "park_eps": eps, "seed": ns}
    SG.SigCycle.REC = {}
    with contextlib.redirect_stdout(io.StringIO()):
        res, _ = w.attempt(g, save_state=False)
    rec = {kk: vv for kk, vv in SG.SigCycle.REC.items() if not kk.startswith("_")}
    row.update(rec)
    row.update(outcome=res["outcome"], lifted=res.get("lifted"))
    return row


def main():
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/rows.jsonl"
    done = set()
    if os.path.exists(path):
        for l in open(path):
            x = json.loads(l)
            done.add((x["object"], x["ps"], x["kind"], round(x["size"], 6), x["k"]))
    f = open(path, "a")
    t0 = time.time()
    for n, r in enumerate(scenes()):
        todo = [c for c in CONDS if (r["object"], r["ps"], c[0], round(c[1], 6), c[2]) not in done]
        if not todo:
            continue
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([r["object"]], r["ps"])
        per = Q.Perceiver(w)
        for kind, size, k in todo:
            Q.pace()
            st, out = PT.in_child(lambda kind=kind, size=size, k=k: run_condition(w, per, r, kind, size, k))
            row = {"object": r["object"], "ps": r["ps"], "kind": kind, "size": size, "k": k}
            if st != "ok":
                row.update(outcome="error", error=str(out))
            else:
                row.update(out)
            if kind == "healthy" and k == 0 and st == "ok":
                row["perception_matches_record"] = bool(
                    abs(out["grasp_x"] - r["grasp_x"]) < 1e-6 and abs(out["grasp_y"] - r["grasp_y"]) < 1e-6
                    and abs(out["yaw_deg"] - r["yaw_deg"]) < 1e-4 and abs(out["opening_m"] - r["opening_m"]) < 1e-9)
            f.write(json.dumps(row, default=float) + "\n")
            f.flush()
        per.close()
        w.close()
        print(f"scene {n + 1}/84 {time.time() - t0:.0f}s", flush=True)
    print("B_DONE", flush=True)


if __name__ == "__main__":
    main()
