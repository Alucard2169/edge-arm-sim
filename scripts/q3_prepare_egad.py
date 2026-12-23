"""Q3: prepare EGAD meshes and the pilot object list (pre-registration v0.4, §4.1).

Source (addendum 1, 2026-12-22): the official QUT server was unreachable; the
49 evaluation meshes come from github.com/pearl-robot-lab/neugraspnet at commit
baf9dc14041459b7831d9a2273a56c2805ca84b6 (neugraspnet/data/egad_eval_set), used
as data only. SHA-256 per file: docs/phase2/egad_eval_set_sha256.txt.

Steps:
  prepare  read the EGAD evaluation meshes (a directory or a zip), scale each
           mesh by EGAD's own rule for this gripper (Addendum 5, replacing the 8 cm
           rule of §4.1 step 1; EGAD scripts/prepare_meshes.py): longest side of the
           trimesh oriented bounding box = 6 cm (the full opening), then, if its
           smallest side exceeds 4.8 cm (80%), scaled down to 4.8 cm; mass = volume x 400 kg/m^3 clipped
           to 0.02-0.20 kg, lateral friction 0.5, V-HACD collision shape; write a
           URDF per object under ext/pilot_objects/Egad<name>/ next to symlinks
           to the 6 YCB objects, so EDGE_ARM_YCB_ROOT=ext/pilot_objects serves both.
           Meshes that are not watertight (any boundary or non-manifold edge; in this
           copy B4, B5, C5 and D4) take their volume, hence mass, and their centre of
           mass from the V-HACD collision shape instead of the mesh (addendum 1).
  select   read results/q3-pilot/screening.json and write objects.json (addendum 1):
           42 or more qualifying evaluation objects -> 42 (stratified draw, seed 1999,
           if more than 42) plus the 6 YCB objects; 30 to 41 -> all of them plus the
           6 YCB objects; fewer than 30 -> exit code 3 (stop for the owner). No
           training-set top-up.

Usage:
  python -m scripts.q3_prepare_egad prepare --dir ext/neugraspnet/neugraspnet/data/egad_eval_set --set eval
  python -m scripts.q3_prepare_egad select --out results/q3-pilot
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import zipfile

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PILOT_OBJECTS = os.path.join(ROOT, "ext", "pilot_objects")
YCB6 = ("YcbBanana", "YcbFoamBrick", "YcbGelatinBox", "YcbMediumClamp", "YcbScissors", "YcbStrawberry")
GRIPPER_WIDTH_M, GRIPPER_FRAC = 0.06, 0.8       # Addendum 5: EGAD's rule; 2 x GRIPPER_MAX_OPENING
DENSITY, MASS_LO, MASS_HI, FRICTION = 400.0, 0.02, 0.20, 0.5


def egad_scale(v, f) -> tuple[float, list]:
    """EGAD scripts/prepare_meshes.py: scale so the oriented bounding box's longest side equals the
    gripper width; then, if its smallest side exceeds 0.8 x width, scale down to 0.8 x width.
    Returns (total scale, final OBB extents in m)."""
    import trimesh
    m = trimesh.Trimesh(vertices=v, faces=f, process=False)
    exts = m.bounding_box_oriented.primitive.extents
    s = GRIPPER_WIDTH_M / max(exts)
    m.apply_scale(s)
    exts = m.bounding_box_oriented.primitive.extents
    if min(exts) > GRIPPER_WIDTH_M * GRIPPER_FRAC:
        s2 = GRIPPER_WIDTH_M * GRIPPER_FRAC / min(exts)
        m.apply_scale(s2)
        s *= s2
        exts = m.bounding_box_oriented.primitive.extents
    return float(s), [float(x) for x in exts]
K_EGAD, K_EGAD_MIN = 42, 30


def read_obj(path):
    v, f = [], []
    for ln in open(path):
        if ln.startswith("v "):
            v.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("f "):
            idx = [int(t.split("/")[0]) for t in ln.split()[1:]]
            idx = [i - 1 if i > 0 else len(v) + i for i in idx]
            for k in range(1, len(idx) - 1):          # fan triangulation
                f.append([idx[0], idx[k], idx[k + 1]])
    return np.array(v, float), np.array(f, int)


def volume_centroid(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    vol6 = np.einsum("ij,ij->i", a, np.cross(b, c))
    vol = vol6.sum() / 6.0
    cen = ((a + b + c) * vol6[:, None]).sum(0) / (24.0 * vol) if abs(vol) > 1e-12 else v.mean(0)
    return abs(vol), cen


def edge_check(f):
    """(boundary edges, non-manifold edges) of a triangle mesh."""
    from collections import Counter
    e = Counter()
    for t in f:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            e[(min(a, b), max(a, b))] += 1
    return sum(c == 1 for c in e.values()), sum(c > 2 for c in e.values())


def vhacd_volume_centroid(path):
    """Sum of the convex pieces of a V-HACD output OBJ ('o' groups, global vertex indices)."""
    v, groups, cur = [], [], None
    for ln in open(path):
        if ln.startswith("o ") or cur is None and ln.startswith("f "):
            cur = []
            groups.append(cur)
        if ln.startswith("v "):
            v.append([float(x) for x in ln.split()[1:4]])
        elif ln.startswith("f "):
            idx = [int(t.split("/")[0]) - 1 for t in ln.split()[1:]]
            for k in range(1, len(idx) - 1):
                cur.append([idx[0], idx[k], idx[k + 1]])
    v = np.array(v, float)
    vol, mom = 0.0, np.zeros(3)
    for g in groups:
        if not g:
            continue
        gv, gc = volume_centroid(v, np.array(g, int))
        vol += gv
        mom += gv * gc
    return vol, mom / vol


def shift_obj(path, delta):
    out = []
    for ln in open(path):
        if ln.startswith("v "):
            x = np.array([float(t) for t in ln.split()[1:4]]) - delta
            ln = f"v {x[0]:.7f} {x[1]:.7f} {x[2]:.7f}\n"
        out.append(ln)
    open(path, "w").writelines(out)


def write_obj(path, v, f):
    with open(path, "w") as fh:
        for x in v:
            fh.write(f"v {x[0]:.7f} {x[1]:.7f} {x[2]:.7f}\n")
        for t in f:
            fh.write(f"f {t[0] + 1} {t[1] + 1} {t[2] + 1}\n")


URDF = """<?xml version="1.0"?>
<robot name="{name}">
  <link name="base">
    <contact><lateral_friction value="{mu}"/></contact>
    <inertial>
      <origin xyz="0 0 0"/>
      <mass value="{mass:.5f}"/>
      <inertia ixx="{ixx:.3e}" ixy="0" ixz="0" iyy="{iyy:.3e}" iyz="0" izz="{izz:.3e}"/>
    </inertial>
    <visual><geometry><mesh filename="visual.obj"/></geometry></visual>
    <collision><geometry><mesh filename="collision_vhacd.obj"/></geometry></collision>
  </link>
</robot>
"""


def prepare_mesh(src_obj: str, name: str) -> dict:
    import pybullet as p
    v, f = read_obj(src_obj)
    s, obb = egad_scale(v, f)
    v = v * s
    boundary, nonmanifold = edge_check(f)
    d = os.path.join(PILOT_OBJECTS, name)
    os.makedirs(d, exist_ok=True)
    vis, col = os.path.join(d, "visual.obj"), os.path.join(d, "collision_vhacd.obj")
    write_obj(vis, v, f)
    cid = p.connect(p.DIRECT)
    p.vhacd(vis, col, os.path.join(d, "vhacd.log"), physicsClientId=cid)
    p.disconnect(cid)
    watertight = boundary == 0 and nonmanifold == 0
    vol, cen = volume_centroid(v, f) if watertight else vhacd_volume_centroid(col)
    shift_obj(vis, cen)                               # centre of mass at the link origin
    shift_obj(col, cen)
    v = v - cen
    mass = float(np.clip(vol * DENSITY, MASS_LO, MASS_HI))
    ex = np.ptp(v, 0)                                # box approximation of the inertia
    ixx, iyy, izz = (mass / 12 * (ex[1] ** 2 + ex[2] ** 2), mass / 12 * (ex[0] ** 2 + ex[2] ** 2),
                     mass / 12 * (ex[0] ** 2 + ex[1] ** 2))
    open(os.path.join(d, "model.urdf"), "w").write(URDF.format(name=name, mu=FRICTION, mass=mass, ixx=ixx, iyy=iyy, izz=izz))
    return {"name": name, "source": os.path.relpath(src_obj, ROOT), "scale": s, "watertight": watertight,
            "boundary_edges": boundary, "nonmanifold_edges": nonmanifold,
            "volume_source": "mesh" if watertight else "vhacd", "volume_m3": vol, "mass_kg": mass,
            "extent_m": ex.tolist(), "obb_extent_m": obb}


def link_ycb():
    from sim.scene import ycb_root
    os.makedirs(PILOT_OBJECTS, exist_ok=True)
    src = ycb_root()
    for n in YCB6:
        dst = os.path.join(PILOT_OBJECTS, n)
        if not os.path.exists(dst):
            os.symlink(os.path.join(src, n), dst)


def prepare(src: str, which: str):
    link_ycb()
    if src.endswith(".zip"):
        xdir = os.path.join(os.path.dirname(src), f"egad_{which}_extracted")
        with zipfile.ZipFile(src) as z:
            z.extractall(xdir)
    else:
        xdir = src
    objs = sorted(glob.glob(os.path.join(xdir, "**", "*.obj"), recursive=True))
    meta = []
    from scripts.q2_power import cool_down       # owner's pacing: pause only past 75 C
    for o in objs:
        cool_down()
        stem = re.sub(r"[^A-Za-z0-9]", "", os.path.splitext(os.path.basename(o))[0])
        name = f"Egad{'Eval' if which == 'eval' else 'Train'}{stem}"
        meta.append(prepare_mesh(o, name))
    import trimesh
    json.dump(meta, open(os.path.join(PILOT_OBJECTS, f"egad_{which}_meta.json"), "w"), indent=1)
    json.dump({"rule": "EGAD prepare_meshes.py, width 0.06 m, frac 0.8 (Addendum 5)", "trimesh": trimesh.__version__},
              open(os.path.join(PILOT_OBJECTS, f"egad_{which}_rule.json"), "w"), indent=1)
    print(f"prepared {len(meta)} {which}-set meshes")


def grid_cell(name: str):
    m = re.search(r"([A-G])(\d)$", name)
    return (m.group(1), int(m.group(2))) if m else ("?", -1)


def select(out: str):
    rows = json.load(open(os.path.join(out, "screening.json")))
    ev = [r["object"] for r in rows if r["object"].startswith("EgadEval") and r["qualifies"]]
    rng = np.random.default_rng(1999)
    if len(ev) > K_EGAD:                             # stratified over the complexity letter
        by = {}
        for n in sorted(ev):
            by.setdefault(grid_cell(n)[0], []).append(n)
        quota = {k: K_EGAD * len(v) / len(ev) for k, v in by.items()}
        take = {k: int(np.floor(q)) for k, q in quota.items()}
        for k in sorted(quota, key=lambda k: -(quota[k] - take[k]))[:K_EGAD - sum(take.values())]:
            take[k] += 1
        chosen = []
        for k, v in sorted(by.items()):
            v = list(v)
            rng.shuffle(v)
            chosen += sorted(v[:take[k]])
    else:
        chosen = sorted(ev)
    objects = list(YCB6) + chosen
    summary = {"objects": objects, "n_total": len(objects), "n_egad": len(chosen),
               "screened": {"eval": sum(r["object"].startswith("EgadEval") for r in rows),
                            "train": sum(r["object"].startswith("EgadTrain") for r in rows)},
               "rejected": [{"object": r["object"], "cell": grid_cell(r["object"]),
                             "placements_with_band": r["placements_with_band"]} for r in rows if not r["qualifies"]]}
    json.dump(summary, open(os.path.join(out, "objects.json"), "w"), indent=1)
    print(f"objects: {len(objects)} ({len(chosen)} EGAD); rejected {len(summary['rejected'])}")
    if len(chosen) < K_EGAD_MIN:
        raise SystemExit(3)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("prepare")
    a1.add_argument("--dir", required=True, help="directory of .obj files, or a .zip")
    a1.add_argument("--set", choices=["eval", "train"], required=True)
    a2 = sub.add_parser("select")
    a2.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "prepare":
        prepare(a.dir, a.set)
    else:
        select(a.out)


if __name__ == "__main__":
    main()
