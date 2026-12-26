"""Phase 7 Stage 0 view diagnostic (no grasp is executed). For the 3 view-check scenes: does the object move during the
0.23 s it takes the arm to reach the F3 view pose, and does it move the same amount if the arm stays still?
Explains a depth difference inside the bin footprint with no robot body in view. Writes view_diag.json."""
from __future__ import annotations

import json
import os

import numpy as np
import pybullet as p

import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q
import scripts.phase7.stage0 as S0


def probe(w, per, move_arm):
    inside = S0.footprint_mask(per, w)
    _, d0 = per.cam_e.render(w.world.client_id)
    p0, o0 = p.getBasePositionAndOrientation(w.object_id, physicsClientId=w.world.client_id)
    t0 = w.world.sim_time
    if move_arm:
        S0.move_to(w, S0.VIEW_TIP, 0.0)
    else:
        w.world.run_for(0.229)
    _, d1 = per.cam_e.render(w.world.client_id)
    p1, o1 = p.getBasePositionAndOrientation(w.object_id, physicsClientId=w.world.client_id)
    diff = np.abs(d1 - d0)[inside]
    return {"sim_s": w.world.sim_time - t0, "object_move_mm": 1000 * float(np.linalg.norm(np.subtract(p1, p0))),
            "object_rot_deg": PT.quat_angle_deg(o0, o1), "pixels_over_1mm": int((diff > 1e-3).sum()),
            "max_diff_mm": 1000 * float(diff.max()), "footprint_pixels": int(inside.sum())}


def main():
    out_dir = S0.OUT
    s0, _, _ = S0.setup()
    res = []
    for o, oi, ps in s0[:3]:
        with S0.quiet():
            w = S0.P7World([o], ps)
        per = Q.Perceiver(w)
        row = {"object": o, "ps": ps}
        for name, mv in (("arm_to_view_pose", True), ("arm_still_same_time", False)):
            Q.pace()
            st, r = PT.in_child(lambda mv=mv: probe(w, per, mv))
            row[name] = r if st == "ok" else {"error": str(r)}
        per.close()
        w.close()
        res.append(row)
        print(json.dumps(row), flush=True)
    json.dump(res, open(os.path.join(out_dir, "view_diag.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
