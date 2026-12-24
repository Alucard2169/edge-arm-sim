"""EXPLORATORY (owner, 2026-12-24): verify that GR-ConvNet only sees, and only grasps within, the central 224 x 224
crop of the 300 x 300 depth image, and count which pilot states it affects. Raw pilot rows and the frozen code's
constants only; no trial."""
import argparse
import glob
import json
import os
import random

import numpy as np

BIN_C, HALF = (1.5, 0.0), 0.15
CAM_H, F_PX, SIZE, CROP = 0.40, (300 / 2) / np.tan(np.radians(20.0)), 300, 224   # scripts/q3_pilot_tree.py, sim/grasp_perception.py
OFF = (SIZE - CROP) // 2
FLOOR_TOP = 0.01


def half_width_mm(surface_z, px):
    """World half-width of a px-wide centred window at a surface of height surface_z (pixel-centre convention)."""
    return 1000 * (px / 2) * (CAM_H - surface_z) / F_PX


def cheb(x, y):
    return max(abs(x - BIN_C[0]), abs(y - BIN_C[1]))


def dmin(x, y):
    return HALF - cheb(x, y)


def extent(o, root):
    v = np.array([list(map(float, ln.split()[1:4])) for ln in open(os.path.join(root, o, "collision_vhacd.obj")) if ln.startswith("v ")])
    return float(np.ptp(v, 0).max())


def rpy_R(r, p_, y):
    cr, sr, cp, sp, cy, sy = np.cos(r), np.sin(r), np.cos(p_), np.sin(p_), np.cos(y), np.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def quat_R(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mesh_in_com(o, root):
    """Collision-mesh vertices in the frame PyBullet reports as the base pose (the inertial frame)."""
    import re
    v = np.array([list(map(float, ln.split()[1:4])) for ln in open(os.path.join(root, o, "collision_vhacd.obj")) if ln.startswith("v ")])
    u = open(os.path.join(root, o, "model.urdf")).read()
    m = re.search(r"<inertial>.*?<origin([^>]*)/>", u, re.S)
    xyz, rpy = np.zeros(3), np.zeros(3)
    if m:
        a = re.search(r'xyz="([^"]*)"', m.group(1))
        b = re.search(r'rpy="([^"]*)"', m.group(1))
        xyz = np.array([float(s) for s in a.group(1).split()]) if a else xyz
        rpy = np.array([float(s.rstrip(".") or 0) for s in b.group(1).split()]) if b else rpy
    return (v - xyz) @ rpy_R(*rpy)          # R_in^T (v - t_in), row-vector form


def outside_px(Vw):
    """Largest image offset (px, either axis) of world points from the image centre, camera at CAM_H."""
    d = CAM_H - Vw[:, 2]
    return np.max(np.maximum(np.abs(Vw[:, 0] - BIN_C[0]), np.abs(Vw[:, 1] - BIN_C[1])) * F_PX / d), \
        np.maximum(np.abs(Vw[:, 0] - BIN_C[0]), np.abs(Vw[:, 1] - BIN_C[1])) * F_PX / d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", default="results/q3-pilot/trials")
    ap.add_argument("--objects-root", default="ext/pilot_objects")
    ap.add_argument("--out", default="results/q8-crop-wall")
    a = ap.parse_args()
    rows = [json.loads(ln) for fn in sorted(glob.glob(os.path.join(a.trials, "*.jsonl"))) if "clutter" not in fn for ln in open(fn)]
    rows = [r for r in rows if "outcome" in r and r.get("kind") == "pilot"]
    out = {"note": "EXPLORATORY; pilot rows; no trial",
           "geometry": {"camera_height_m": CAM_H, "focal_px": F_PX, "crop_px": [OFF, OFF + CROP - 1],
                        "crop_half_width_mm_at_floor": half_width_mm(FLOOR_TOP, CROP),
                        "crop_half_width_mm_at_surface_z_0.03": half_width_mm(0.03, CROP),
                        "crop_half_width_mm_at_surface_z_0.06": half_width_mm(0.06, CROP),
                        "frame_half_width_mm_at_floor": half_width_mm(FLOOR_TOP, SIZE),
                        "bin_inner_half_width_mm": 1000 * HALF,
                        "code": ["scripts/q3_pilot_tree.py: network_grasp_masked: crop = CROP_OFFSET if model == 'grconvnet'; "
                                 "mode = 'crop'", "sim/grasp_perception.py: network_input(..., 'crop') = normalise(depth[38:262, 38:262]); "
                                 "predict(crop_offset=38) maps the argmax back with + 38", "CAMERA_HEIGHT = 0.40"]}}
    # 1. where each option's grasps land
    ext = {}
    for opt in ("H", "Hm20", "Hm10", "Hm30", "O", "L", "Lm20", "oracle"):
        sub = [r for r in rows if r["option"] == opt and r.get("grasp_x") is not None]
        if not sub:
            continue
        c = np.array([cheb(r["grasp_x"], r["grasp_y"]) for r in sub])
        e = {"n": len(sub), "max_mm": 1000 * c.max(), "p99_mm": 1000 * np.percentile(c, 99)}
        if sub[0].get("pixel_row") is not None:
            pr = np.array([r["pixel_row"] for r in sub])
            pc = np.array([r["pixel_col"] for r in sub])
            e.update(row_range=[float(pr.min()), float(pr.max())], col_range=[float(pc.min()), float(pc.max())],
                     at_crop_edge=int(np.sum((np.minimum(pr, pc) <= OFF + 0.5) | (np.maximum(pr, pc) >= OFF + CROP - 1.5))))
        ext[opt] = e
    out["grasp_extent"] = ext
    # 2. post-failure states (first failing seed), near (< 50 mm) and beyond the crop
    st = {}
    for r in rows:
        if r.get("state_saved") and not r["history"] and r["option"] in ("H", "L"):
            k = (r["object"], r["placement_seed"], r["option"])
            if k not in st or r["rep"] < st[k]["rep"]:
                st[k] = r
    E = {o: extent(o, a.objects_root) for o in {k[0] for k in st}}
    MC = {o: mesh_in_com(o, a.objects_root) for o in E}
    recs = []
    for (o, s, m), r in st.items():
        x, y = r["final_pose"][:2]
        h = [q for q in rows if q["object"] == o and q["placement_seed"] == s and q["history"] == [m] and q["option"] == "H"]
        Vw = MC[o] @ quat_R(r["final_pose"][3:]).T + np.array(r["final_pose"][:3])
        mx, per_v = outside_px(Vw)
        recs.append({"object": o, "seed": s, "first": m, "near": dmin(x, y) < 0.05, "cheb_mm": 1000 * cheb(x, y),
                     "part_outside_frame": bool(mx > SIZE / 2), "share_vertices_outside_frame": float(np.mean(per_v > SIZE / 2)),
                     "part_outside_crop": bool(mx > CROP / 2), "share_vertices_outside_crop": float(np.mean(per_v > CROP / 2)),
                     "beyond_106": cheb(x, y) > half_width_mm(FLOOR_TOP, CROP) / 1000,
                     "outside_entirely": cheb(x, y) - E[o] / 2 > half_width_mm(FLOOR_TOP, CROP) / 1000,
                     "H_success": [q["outcome"] == "success" for q in h],
                     "L_success": [q["outcome"] == "success" for q in rows if q["object"] == o and q["placement_seed"] == s
                                   and q["history"] == [m] and q["option"] == "L"],
                     "H_at_edge": [bool(min(q["pixel_row"], q["pixel_col"]) <= OFF + 0.5 or max(q["pixel_row"], q["pixel_col"]) >= OFF + CROP - 1.5)
                                   for q in h if q.get("pixel_row") is not None]})
    near = [r for r in recs if r["near"]]
    away = [r for r in recs if not r["near"]]

    def summ(sub):
        hs = [v for r in sub for v in r["H_success"]]
        he = [v for r in sub for v in r["H_at_edge"]]
        ls = [v for r in sub for v in r["L_success"]]
        return {"states": len(sub), "H_attempts": len(hs), "H_success": float(np.mean(hs)) if hs else None,
                "L_attempts": len(ls), "L_success": float(np.mean(ls)) if ls else None,
                "H_grasp_at_crop_edge": float(np.mean(he)) if he else None}
    out["states"] = {"near": summ(near), "away": summ(away),
                     "near_centre_beyond_crop_edge_at_floor": int(sum(r["beyond_106"] for r in near)),
                     "near_object_entirely_outside_crop": int(sum(r["outside_entirely"] for r in near)),
                     "away_centre_beyond_crop_edge_at_floor": int(sum(r["beyond_106"] for r in away)),
                     "near_part_outside_300_frame": int(sum(r["part_outside_frame"] for r in near)),
                     "near_part_outside_224_crop": int(sum(r["part_outside_crop"] for r in near)),
                     "away_part_outside_300_frame": int(sum(r["part_outside_frame"] for r in away)),
                     "away_part_outside_224_crop": int(sum(r["part_outside_crop"] for r in away)),
                     "near_mean_share_vertices_outside_frame": float(np.mean([r["share_vertices_outside_frame"] for r in near])),
                     "near_mean_share_vertices_outside_frame_if_any": float(np.mean([r["share_vertices_outside_frame"] for r in near if r["part_outside_frame"]] or [0])),
                     "near_outside_frame_by_first": {m_: int(sum(r["part_outside_frame"] for r in near if r["first"] == m_)) for m_ in ("H", "L")},
                     "near_part_outside_frame_rates": summ([r for r in near if r["part_outside_frame"]]),
                     "near_whole_in_frame_rates": summ([r for r in near if not r["part_outside_frame"]]),
                     "near_beyond": summ([r for r in near if r["beyond_106"]]),
                     "near_inside": summ([r for r in near if not r["beyond_106"]])}
    # 3. initial placements (reconstructed spawn, as scripts/q6_wall_effect.py): does any object reach past the crop?
    objs = sorted({r["object"] for r in rows})
    allE = {o: extent(o, a.objects_root) for o in objs}
    init = []
    for o in objs:
        for s in range(2000, 2010):
            rng = random.Random(s)
            mg = min(allE[o] / 2 + 0.04, 0.13)
            x = BIN_C[0] + rng.uniform(-HALF + mg, HALF - mg)
            y = BIN_C[1] + rng.uniform(-HALF + mg, HALF - mg)
            init.append((cheb(x, y), cheb(x, y) + allE[o] / 2))
    init = np.array(init)
    lim = half_width_mm(FLOOR_TOP, CROP) / 1000
    out["initial"] = {"scenes": len(init), "centre_cheb_max_mm": 1000 * init[:, 0].max(),
                      "centre_beyond_crop": int(np.sum(init[:, 0] > lim)),
                      "object_reaches_past_crop_edge": int(np.sum(init[:, 1] > lim)),
                      "note": "spawn xy reconstructed before the drop settles"}
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "crop_flaw.json"), "w"), indent=1, default=float)
    print(json.dumps({k: out[k] for k in ("geometry", "states", "initial")}, indent=1, default=float))
    print(json.dumps(out["grasp_extent"], default=float))


if __name__ == "__main__":
    main()
