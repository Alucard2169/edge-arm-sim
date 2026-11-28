"""P1-2 step 4.4: measured grasp success of GG-CNN2 and GR-ConvNet in the simulator.

Protocol (docs/HANDOVER_P1-2.md 4.4; details in the results README):
one object per trial in bin A, placement seeds 100-119 (calibration used
0-19), the same placement and sensor-noise draw for every condition, a
friction-only hold (calibrated in results/p1-2-calib-9c37c08). Success =
object resting in bin B after transit and release [observed].

Conditions: oracle (hand-placed reference), ggcnn2, grconvnet, and
grconvnet on depth sent through a codec (png16, jpeg90, jpeg50, jpeg20),
which is the offload path.

Outputs (in --out): trials.csv, success.csv, auc.csv, paired.csv,
codec_sizes.csv, timing.csv, manifest.json.

Usage:
    python -m scripts.p12_grasp_eval --out results/p1-2-<hash>
"""

from __future__ import annotations

import argparse
import contextlib
import datetime
import io
import os
import platform
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats

from sim.experiment import wilson_ci
from sim.metrics import git_state, write_manifest
from scripts.p12_gripper_calibration import PRIMITIVES, YCB_FIT

SEEDS = tuple(range(100, 120))
CONDITIONS = (("oracle", None), ("ggcnn2", None), ("grconvnet", None), ("grconvnet", "png16"),
              ("grconvnet", "jpeg90"), ("grconvnet", "jpeg50"), ("grconvnet", "jpeg20"))

_NETS = {}


def _init_worker():
    import torch
    torch.set_num_threads(1)          # 10 workers on 12 CPUs; timing is benchmarked separately
    from sim.grasp_nets import load_ggcnn2, load_grconvnet
    _NETS["ggcnn2"] = load_ggcnn2()
    _NETS["grconvnet"] = load_grconvnet()


def run_one(job) -> dict:
    obj, seed, model, codec = job
    from sim.grasp_trial import Trial
    row = {"model": model, "object": obj, "object_class": "ycb" if obj.startswith("Ycb") else "primitive",
           "compression": codec or "none", "placement_seed": seed, "noise_seed": seed}
    with contextlib.redirect_stdout(io.StringIO()):
        t = Trial(obj, seed)
        try:
            com = t.com_xy()
            if model == "oracle":
                g = t.oracle_grasp()
                row.update(band_width_m=t.oracle_band_width_m)
            else:
                g, info = t.network_grasp(model, _NETS[model], t.sensed_depth(seed), codec)
                row.update(info)
            row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z,
                       opening_m=g.opening_m, com_dist_m=float(np.linalg.norm(np.array(g.xy) - com)))
            row.update(t.run(g))
        except RuntimeError as e:
            row.update(success=False, lifted=False, final_state=f"error: {e}")
        finally:
            t.close()
    return row


def auc(scores, labels) -> float:
    """Mann-Whitney AUC: P(score of a success > score of a failure), ties count half."""
    s, y = np.asarray(scores, float), np.asarray(labels, bool)
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = stats.rankdata(s)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def auc_table(df: pd.DataFrame, reps: int = 2000) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    out = []
    nets = df[df.model != "oracle"]
    for (model, comp), g0 in nets.groupby(["model", "compression"]):
        for cls in ("ALL", "ycb", "primitive"):
            g = g0 if cls == "ALL" else g0[g0.object_class == cls]
            q, y = g.quality.to_numpy(), g.success.to_numpy(bool)
            boot = [auc(q[i], y[i]) for i in (rng.integers(0, len(g), len(g)) for _ in range(reps))]
            boot = np.array([b for b in boot if np.isfinite(b)])
            out.append({"model": model, "compression": comp, "object_class": cls, "trials": len(g),
                        "successes": int(y.sum()), "auc": auc(q, y),
                        "boot_low": float(np.percentile(boot, 2.5)) if len(boot) else np.nan,
                        "boot_high": float(np.percentile(boot, 97.5)) if len(boot) else np.nan,
                        "bootstrap_reps": reps,
                        "mean_quality_success": float(q[y].mean()) if y.any() else np.nan,
                        "mean_quality_failure": float(q[~y].mean()) if (~y).any() else np.nan})
    return pd.DataFrame(out)


def success_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    keys = ["model", "compression"]
    for k, g0 in df.groupby(keys):
        for obj, g in [("ALL", g0), ("CLASS:ycb", g0[g0.object_class == "ycb"]),
                       ("CLASS:primitive", g0[g0.object_class == "primitive"])] + list(g0.groupby("object")):
            n, s = len(g), int(g.success.sum())
            lo, hi = wilson_ci(s, n)
            rows.append(dict(zip(keys, k), object=obj, trials=n, successes=s, rate=s / n if n else np.nan,
                             wilson_low=lo, wilson_high=hi, lifted=int(g.lifted.sum()),
                             mean_quality=float(g.quality.mean()) if "quality" in g and g.quality.notna().any() else np.nan))
    return pd.DataFrame(rows)


def paired_table(df: pd.DataFrame) -> pd.DataFrame:
    """Exact McNemar test on the paired outcomes (same object and seed)."""
    key = lambda m, c: (df.model == m) & (df.compression == c)
    pairs = [(("ggcnn2", "none"), ("grconvnet", "none"))] + \
            [(("grconvnet", "none"), ("grconvnet", c)) for c in ("png16", "jpeg90", "jpeg50", "jpeg20")] + \
            [(("oracle", "none"), ("ggcnn2", "none")), (("oracle", "none"), ("grconvnet", "none"))]
    out = []
    for a, b in pairs:
        for cls in ("ALL", "ycb"):
            A = df[key(*a)].set_index(["object", "placement_seed"]).success
            B = df[key(*b)].set_index(["object", "placement_seed"]).success
            if cls == "ycb":
                A = A[A.index.get_level_values(0).str.startswith("Ycb")]
                B = B[B.index.get_level_values(0).str.startswith("Ycb")]
            A, B = A.align(B, join="inner")
            only_a, only_b = int((A & ~B).sum()), int((~A & B).sum())
            p = float(stats.binomtest(only_a, only_a + only_b, 0.5).pvalue) if only_a + only_b else 1.0
            out.append({"a": "/".join(a), "b": "/".join(b), "object_class": cls, "pairs": len(A),
                        "rate_a": float(A.mean()), "rate_b": float(B.mean()), "diff_b_minus_a": float(B.mean() - A.mean()),
                        "only_a": only_a, "only_b": only_b, "mcnemar_exact_p": p})
    return pd.DataFrame(out)


def timing(reps: int = 100) -> pd.DataFrame:
    """Forward-pass wall time on this machine's CPU, single process, after
    warm-up. Not a Jetson latency."""
    import time
    import torch
    from sim.grasp_nets import load_ggcnn2, load_grconvnet
    rows = []
    for name, net, n in (("ggcnn2", load_ggcnn2(), 300), ("grconvnet", load_grconvnet(), 224)):
        x = torch.from_numpy(np.random.default_rng(0).uniform(-0.05, 0.05, (1, 1, n, n)).astype(np.float32))
        ts = []
        with torch.no_grad():
            for i in range(reps + 10):
                t0 = time.perf_counter()
                net(x)
                if i >= 10:
                    ts.append(time.perf_counter() - t0)
        ts = np.array(ts) * 1000
        rows.append({"model": name, "input": f"1x1x{n}x{n}", "reps": reps, "median_ms": np.median(ts),
                     "p95_ms": np.percentile(ts, 95), "mean_ms": ts.mean(), "torch_threads": torch.get_num_threads(),
                     "torch": torch.__version__, "cpu": platform.processor() or platform.machine(),
                     "params": sum(p.numel() for p in net.parameters()),
                     "label": "observed on the development laptop CPU; not a Jetson latency"})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--objects", default=",".join(YCB_FIT + PRIMITIVES))
    ap.add_argument("--seeds", default=f"{SEEDS[0]}-{SEEDS[-1]}")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    git0 = git_state()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    a, b = (int(v) for v in args.seeds.split("-"))
    jobs = [(o, s, m, c) for o in args.objects.split(",") for s in range(a, b + 1) for m, c in CONDITIONS]
    with Pool(args.workers, initializer=_init_worker) as pool:
        rows = pool.map(run_one, jobs, chunksize=1)
    df = pd.DataFrame(rows)
    out = {n: f"{args.out}/{n}.csv" for n in ("trials", "success", "auc", "paired", "codec_sizes", "timing")}
    df.to_csv(out["trials"], index=False)
    success_table(df).to_csv(out["success"], index=False)
    auc_table(df).to_csv(out["auc"], index=False)
    paired_table(df).to_csv(out["paired"], index=False)
    nets = df[df.model == "grconvnet"]
    nets.groupby("compression").agg(trials=("encoded_bytes", "size"), mean_bytes=("encoded_bytes", "mean"),
                                    median_bytes=("encoded_bytes", "median"), max_bytes=("encoded_bytes", "max"),
                                    mean_abs_depth_err_mm=("depth_err_mm", "mean")) \
        .assign(mean_frame_bits=lambda t: t.mean_bytes * 8).reset_index().to_csv(out["codec_sizes"], index=False)
    timing().to_csv(out["timing"], index=False)

    from sim.grasp_trial import TrialConfig, config_record
    hashes = open("ext/grasp_model_hashes.txt").read().splitlines()
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=list(out.values()),
                   git_at_start=git0,
                   extra={"trial_config": config_record(TrialConfig()), "conditions": CONDITIONS,
                          "grasp_model_hashes": hashes,
                          "ggcnn": "github.com/dougsm/ggcnn @ 0c50aa76, GG-CNN2 Cornell epoch_50 state dict",
                          "grconvnet": "github.com/skumra/robotic-grasping @ 183c6f68, jacquard-d-grconvnet3-drop0-ch32/epoch_50_iou_0.94",
                          "ycb_source": "github.com/eleramp/pybullet-object-models @ 57cc4007 (LGPL-2.1)",
                          "postprocess_smoothing": "skimage.filters.gaussian",
                          "trial_torch_threads": 1})
    s = success_table(df)
    print(s[s.object.isin(["ALL", "CLASS:ycb", "CLASS:primitive"])].round(3).to_string(index=False))
    print(auc_table(df).round(3).to_string(index=False))
    print(paired_table(df).round(4).to_string(index=False))
    print(pd.read_csv(out["timing"]).round(2).to_string(index=False))


if __name__ == "__main__":
    main()
