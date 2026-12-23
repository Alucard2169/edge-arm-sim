"""Q3: fingerprint every input the pilot trials load (owner, 2026-12-23; Addendum 7).

Writes into OUT (default results/q3-pilot):
  input_objects_sha256.txt   SHA-256 of every file under ext/pilot_objects, links followed (the 6 YCB
                             objects included), as `sha256sum` prints it, paths relative to ext/pilot_objects
  input_weights_sha256.txt   SHA-256 of the GR-ConvNet and GG-CNN2 weight files the trials load
                             (sim/grasp_nets.py), and of the released archive GG-CNN2 came from
  input_environment.json     Python, PyBullet, PyTorch, NumPy, trimesh, OpenCV, SciPy, pandas versions;
                             git commits (and clean/dirty) of the network-code, YCB-object and EGAD-source
                             repositories under ext/; the V-HACD parameters read from every selected
                             EGAD object's vhacd.log
Run it again after the last trial with --out <dir> --compare results/q3-pilot: it exits 4 and lists the
differences if any input changed. Reads files only; loads no network and runs no simulation.

Usage:
  python -m scripts.q3_fingerprint_inputs
  python -m scripts.q3_fingerprint_inputs --out <dir> --compare results/q3-pilot
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OBJ_DIR = os.path.join(ROOT, "ext", "pilot_objects")
REPOS = {"ggcnn (GG-CNN2 code, architecture copied into sim/grasp_nets.py)": "ext/ggcnn",
         "robotic-grasping (GR-ConvNet code and weights)": "ext/robotic-grasping",
         "pybullet-object-models (YCB objects)": "ext/pybullet-object-models",
         "neugraspnet (EGAD evaluation-set source copy, Addendum 1)": "ext/neugraspnet"}
FILES = ("input_objects_sha256.txt", "input_weights_sha256.txt", "input_environment.json")


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def object_hashes() -> str:
    paths = []
    for d, _, fs in os.walk(OBJ_DIR, followlinks=True):
        paths += [os.path.join(d, f) for f in fs]
    rel = sorted(os.path.relpath(p, OBJ_DIR) for p in paths)
    return "".join(f"{sha256(os.path.join(OBJ_DIR, r))}  ./{r}\n" for r in rel)


def weight_hashes() -> str:
    from sim.grasp_nets import GGCNN2_STATEDICT, GRCONVNET_JACQUARD_D
    files = [GRCONVNET_JACQUARD_D, GGCNN2_STATEDICT, os.path.join(ROOT, "ext", "ggcnn_weights", "ggcnn2_weights_cornell.zip")]
    return "".join(f"{sha256(p)}  {os.path.relpath(p, ROOT)}\n" for p in files)


def git(repo: str, *a) -> str:
    r = subprocess.run(["git", "-C", os.path.join(ROOT, repo), *a], capture_output=True, text=True)
    return r.stdout.strip()


def vhacd_params(objs) -> dict:
    sets = {}
    for o in objs:
        txt = open(os.path.join(OBJ_DIR, o, "vhacd.log")).read()
        blk = txt.split("+ Parameters", 1)[1].split("\n+ ", 1)[0]
        kv = {}
        for ln in blk.splitlines():
            m = re.match(r"\s*(.+?)\s+(\S+)\s*$", ln)
            if m and m.group(1) not in ("input", "output", "log"):
                kv[m.group(1)] = m.group(2)
        sets.setdefault(json.dumps(kv, sort_keys=True), []).append(o)
    return {"identical_for_all": len(sets) == 1, "parameters": [json.loads(k) for k in sets],
            "objects_per_set": [len(v) for v in sets.values()],
            "called_as": "pybullet.vhacd(visual.obj, collision_vhacd.obj, vhacd.log) with pybullet's defaults "
                         "(scripts/q3_prepare_egad.py prepare_mesh)"}


def environment() -> dict:
    import cv2
    import numpy
    import pandas
    import pybullet
    import scipy
    import torch
    import trimesh
    objs = json.load(open(os.path.join(ROOT, "results", "q3-pilot", "objects.json")))["objects"]
    egad = [o for o in objs if o.startswith("Egad")]
    rep = {}
    for name, path in REPOS.items():
        rep[name] = {"path": path, "commit": git(path, "rev-parse", "HEAD"), "origin": git(path, "remote", "get-url", "origin"),
                     "worktree_clean": git(path, "status", "--porcelain", "--untracked-files=no") == ""}
    rep["pybullet-object-models (YCB objects)"]["note"] = "the 6 YCB objects: ext/pilot_objects/Ycb* are links into this repository"
    src = os.path.join(ROOT, "ext", "neugraspnet", "neugraspnet", "data", "egad_eval_set")
    want = dict(reversed(ln.split()) for ln in open(os.path.join(ROOT, "docs", "phase2", "egad_eval_set_sha256.txt")) if ln.strip())
    rep["neugraspnet (EGAD evaluation-set source copy, Addendum 1)"].update(
        note="only neugraspnet/data/egad_eval_set is checked out (the rest shows as deleted)",
        eval_set_matches_docs_phase2_egad_eval_set_sha256=all(
            os.path.exists(os.path.join(src, f)) and sha256(os.path.join(src, f)) == h for f, h in want.items()),
        eval_set_files=len(want))
    return {"python": sys.version.split()[0], "pybullet": pybullet.__version__ if hasattr(pybullet, "__version__") else None,
            "pybullet_api_version": pybullet.getAPIVersion(), "torch": torch.__version__, "numpy": numpy.__version__,
            "trimesh": trimesh.__version__, "opencv": cv2.__version__, "scipy": scipy.__version__, "pandas": pandas.__version__,
            "platform": platform.platform(), "repositories": rep, "vhacd": vhacd_params(egad),
            "egad_licence": {"file": "LICENSE in github.com/dougsm/egad (master 264ac921; last changed a35f60f7)",
                             "sha256": "3fa99635183f273fb626a570a56e5d05a953e160af39f3b799964dcb1bff88a0"}}


def pkg_versions() -> dict:
    from importlib.metadata import version
    return {p: version(p) for p in ("pybullet", "torch", "numpy", "trimesh", "opencv-python", "scipy", "pandas")
            if _has(p)}


def _has(p):
    from importlib.metadata import PackageNotFoundError, version
    try:
        version(p)
        return True
    except PackageNotFoundError:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "results", "q3-pilot"))
    ap.add_argument("--compare", default=None, help="directory holding an earlier fingerprint to compare against")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, FILES[0]), "w").write(object_hashes())
    open(os.path.join(a.out, FILES[1]), "w").write(weight_hashes())
    env = environment()
    env["package_versions"] = pkg_versions()
    json.dump(env, open(os.path.join(a.out, FILES[2]), "w"), indent=1)
    n = len(open(os.path.join(a.out, FILES[0])).read().splitlines())
    print(f"fingerprint written to {a.out}: {n} object files, 3 weight files; V-HACD identical for all: "
          f"{env['vhacd']['identical_for_all']}")
    if a.compare:
        diffs = [f for f in FILES if open(os.path.join(a.out, f)).read() != open(os.path.join(a.compare, f)).read()]
        print("INPUTS UNCHANGED" if not diffs else f"INPUTS CHANGED: {diffs}")
        raise SystemExit(4 if diffs else 0)


if __name__ == "__main__":
    main()
