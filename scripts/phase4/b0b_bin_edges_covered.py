"""Step b0, part 2: the same bin-edge check when the object covers part of an edge.
Per scene, the object is moved (kinematically, before any physics) to touch one wall, chosen at random, at the middle
of that wall, and the bin-to-camera estimate is repeated (2 depth-noise seeds). Same pass mark as b0.
Usage: python -m scripts.phase4.b0b_bin_edges_covered
"""
import contextlib, io, json, math, random
import numpy as np
import pybullet as p
import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q
from scripts.phase4.b0_bin_edges import scenes, OUT
from scripts.phase4.signals import bin_offset
from sim.grasp_perception import OverheadCamera, noisy_depth


def main():
    f = open(f"{OUT}/b0b_bin_edges_covered.jsonl", "w")
    for r in scenes():
        Q.pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([r["object"]], r["ps"])
        cid = w.world.client_id
        spec = w.scene.cfg.bin_a
        cx, cy = spec.center_xy
        half = spec.inner_size[0] / 2
        oid = w.object_id
        lo, hi = p.getAABB(oid, physicsClientId=cid)
        ex, ey = (hi[0] - lo[0]) / 2, (hi[1] - lo[1]) / 2
        pos, orn = p.getBasePositionAndOrientation(oid, physicsClientId=cid)
        cxo, cyo = (lo[0] + hi[0]) / 2 - pos[0], (lo[1] + hi[1]) / 2 - pos[1]   # AABB centre offset from base
        side = random.Random("cover" + r["object"] + str(r["ps"])).choice(["x+", "x-", "y+", "y-"])
        tx, ty = {"x+": (cx + half - ex - 0.001, cy), "x-": (cx - half + ex + 0.001, cy),
                  "y+": (cx, cy + half - ey - 0.001), "y-": (cx, cy - half + ey + 0.001)}[side]
        p.resetBasePositionAndOrientation(oid, [tx - cxo, ty - cyo, pos[2]], orn, physicsClientId=cid)
        cam = OverheadCamera(spec.center_xy, height=Q.H_E)
        _, d = cam.render(cid)
        row = {"object": r["object"], "ps": r["ps"], "side": side, "extent_mm": [2000 * ex, 2000 * ey]}
        for k in (0, 1):
            dx, dy, nl = bin_offset(noisy_depth(d, np.random.default_rng(r["noise_seed"] + 100 * k)), cam, spec)
            row[f"h{k}"] = {"dx_mm": 1000 * dx, "dy_mm": 1000 * dy, "lines": nl}
        f.write(json.dumps(row) + "\n"); f.flush()
        w.close()
    print("B0B_DONE", flush=True)


if __name__ == "__main__":
    main()
