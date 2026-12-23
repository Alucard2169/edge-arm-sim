"""Q3: owner's point 2 (2026-12-23): load all 48 frozen objects once on a development seed with
EDGE_ARM_YCB_ROOT=ext/pilot_objects, without running any grasp (Addendum 6). Writes results/q3-pilot/load_check.json.
Usage (repository root): EDGE_ARM_YCB_ROOT=ext/pilot_objects python scripts/q3_load_check.py

Records per object: the resolved model path, whether the world built, number of bodies, whether the
object settled in bin A, and its mass in the simulator. No grasp is executed."""
import contextlib
import io
import json
import os
import sys
import time

import pybullet as p

sys.path.insert(0, os.getcwd())
from scripts import q3_pilot_tree as T          # noqa: E402
from scripts.q2_power import cool_down          # noqa: E402
from sim.scene import ycb_root                  # noqa: E402

DEV_SEED = 1750                                  # development seeds 1700-1799, excluded from all results
out = "results/q3-pilot"
objs = json.load(open(os.path.join(out, "objects.json")))["objects"]
root = ycb_root()
rows, t0 = [], time.time()
with contextlib.redirect_stdout(io.StringIO()):
    net_ok, net_err = True, ""
    try:
        T.nets()
    except Exception as e:                       # noqa: BLE001
        net_ok, net_err = False, repr(e)[:200]
for o in objs:
    cool_down()
    urdf = os.path.join(root, o, "model.urdf")
    r = {"object": o, "urdf": os.path.realpath(urdf), "urdf_exists": os.path.exists(urdf)}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            w = T.PilotWorld([o], DEV_SEED)
        r.update(built=True, n_bodies=len(w.object_ids), in_bin_a=bool(w.in_bin_a(w.object_ids[0])),
                 sim_mass_kg=p.getDynamicsInfo(w.object_ids[0], -1, physicsClientId=w.world.client_id)[0])
        w.close()
    except Exception as e:                       # noqa: BLE001
        r.update(built=False, error_type=type(e).__name__, error=repr(e)[:200])
    rows.append(r)
    print(f"load {o}: {'ok' if r.get('built') and r.get('in_bin_a') else 'CHECK'}", flush=True)
summary = {"dev_seed": DEV_SEED, "ycb_root": root, "env_EDGE_ARM_YCB_ROOT": os.environ.get("EDGE_ARM_YCB_ROOT"),
           "nets_loaded": net_ok, "nets_error": net_err, "n_objects": len(objs),
           "n_built": sum(r.get("built", False) for r in rows),
           "n_missing_file": sum(r.get("error_type") == "FileNotFoundError" for r in rows),
           "n_in_bin_a": sum(r.get("in_bin_a", False) for r in rows), "seconds": round(time.time() - t0, 1), "objects": rows}
json.dump(summary, open(os.path.join(out, "load_check.json"), "w"), indent=1)
print(f"LOAD CHECK built {summary['n_built']}/{len(objs)}, missing files {summary['n_missing_file']}, "
      f"in bin A {summary['n_in_bin_a']}, nets {'ok' if net_ok else 'FAIL'}", flush=True)
