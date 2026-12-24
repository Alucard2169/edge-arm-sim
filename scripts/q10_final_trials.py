"""FINAL EXPERIMENT (owner-approved 2026-12-24): complete items on fresh seeds. Plan: docs/phase2/final_preregistration.md.
Frozen pilot code (sim/, scripts/q3_pilot_tree.py) and the q8 Perceiver are imported, never changed.

Arms (each item: up to 3 attempts with the same perception; each retry from the state the arm's own failure left):
  a  pilot setup: camera 0.40 m, GR-ConvNet on the central 224 x 224 crop, no wall check (pilot make_grasp("H"))
  e  fixed setup: camera 0.495 m, crop centred on the object, GR-ConvNet, wall check (q8 variant e)
  O  e on JPEG-20-coded depth (sim/depth_codec.py roundtrip, as the pilot's O); wall check as e
  L  GG-CNN2 on the full raised-camera image, same wall check and fallback

Stages:
  stage0  development seeds 1710-1719 only (excluded from every result): reproduction checks on 20 pilot scenes
          (perception only), determinism (10 development scenes x 4 arms, run twice), run time
  main    48 objects x placement seeds 2530-2574, scenes in a fixed random order that interleaves objects, all 4 arms
          per scene; the world is built once per scene and each arm's item runs in its own os.fork child
  timing  after main, on a quiet CPU: CPU work of each arm's perception on 50 scenes (no grasp executed)

Seeds: noise = 800,000,000 + 1e6 * object index + 1e4 * (placement seed mod 100) + 100 * attempt (pilot formula,
new offset); the same seed for every arm at a given attempt.
Pacing: pace() of q8 (75/70 C polled every second; pause only on battery below 50%) before every item.
During main, progress.log holds only counts of scenes and error items, elapsed time and the projection: no outcome.
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import time

import numpy as np

import scripts.q3_pilot_tree as PT
import scripts.q8_crop_wall_trials as Q

OUT = "results/q10-final"
FINAL_OFFSET = 800_000_000
ARMS = ("a", "e", "O", "L")
MAIN_SEEDS = tuple(range(2530, 2575))
DEV_SEEDS = tuple(range(1710, 1720))
ORDER_SEED = 20261225
LIMIT_H = 15.0
OTHER_H = 0.8                 # timing run (0.3 h) + analysis (0.5 h), budgeted
MAX_ERR_SHARE = 0.02          # stop if more than 2% of items end in an error row (after 100 items)


def nseed(oi, ps, k):
    return FINAL_OFFSET + 1_000_000 * oi + 10_000 * (ps % 100) + 100 * k


def objects(rows):
    return sorted({(r["object"], r["obj_index"]) for r in rows})


# ------------------------------------------------------------------ perception per arm

def maps_L(per, depth, cam):
    """GG-CNN2 on the full 300 x 300 frame, as the pilot (network_input 'resize' = the frame itself), returned in
    the Perceiver's map format so that the same target() and wall check apply."""
    import torch
    from sim.grasp_perception import normalise, post_process
    net = PT.nets()["ggcnn2"]
    x = normalise(depth).astype(np.float32)
    with torch.no_grad():
        outs = net(torch.from_numpy(x)[None, None])
    q, ang, wid = post_process(*(o[0, 0].numpy().astype(np.float64) for o in outs))
    assert q.shape == depth.shape, q.shape
    rr, cc = np.indices(q.shape, dtype=np.float64)
    return {"q": q, "ang": ang, "w": wid, "rows": rr, "cols": cc, "z": depth, "r0": 0, "c0": 0, "infer_s": 0.0,
            "cam": cam, "floor_d": cam.height - per.floor}


def grasp_L(per, depth, cam, check_walls=True):
    m = maps_L(per, depth, cam)
    extra = {}
    if check_walls:
        picks, checks = per.pick(m, True)
        extra.update(wall_checks=checks, no_feasible=not picks)
        if picks:
            i, j, dw = picks[0]
            extra["wall_dist_mm"] = 1000 * dw
        else:
            i, j = np.unravel_index(int(np.argmax(m["q"])), m["q"].shape)
    else:
        i, j = np.unravel_index(int(np.argmax(m["q"])), m["q"].shape)
    g, info = per.target(m, i, j)
    info.update(extra)
    return g, info


def perceive(arm, w, per, ns):
    from sim.depth_codec import roundtrip
    if arm == "a":
        with contextlib.redirect_stdout(io.StringIO()):
            return w.make_grasp("H", ns, [])
    d = per.depth_e(ns)
    if arm == "e":
        return per.grasp(d, "e")
    if arm == "O":
        dd, nbytes = roundtrip(d, "jpeg20")
        g, info = per.grasp(dd, "e")
        info.update(codec="jpeg20", encoded_bytes=nbytes)
        return g, info
    if arm == "L":
        return grasp_L(per, d, per.cam_e)
    raise ValueError(arm)


def run_item(w, per, arm, oi, ps):
    """One complete item in the current world (call inside a fork child)."""
    rows = []
    for k in range(3):
        ns = nseed(oi, ps, k)
        g, info = perceive(arm, w, per, ns)
        row = {"attempt": k, "noise_seed": ns}
        row.update({kk: vv for kk, vv in info.items() if kk != "infer_s"})
        row.update(grasp_x=g.xy[0], grasp_y=g.xy[1], yaw_deg=float(np.degrees(g.yaw)), tip_z=g.tip_z, opening_m=g.opening_m)
        with contextlib.redirect_stdout(io.StringIO()):
            res, _ = w.attempt(g, save_state=False)
        row.update(res)
        rows.append(row)
        if res["outcome"] in ("success", "lost", "error") or res.get("retriable") is False:
            break
    return rows


def emit_factory(path):
    f = open(path, "a")

    def emit(row):
        row["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        f.write(json.dumps(row, default=float) + "\n")
        f.flush()
    return emit


def run_scene(o, oi, ps, emit, kind, arms=ARMS, done=frozenset()):
    """Build the world once; each arm's item in its own fork child. Returns (items, error items)."""
    with contextlib.redirect_stdout(io.StringIO()):
        w = PT.PilotWorld([o], ps)
    per = Q.Perceiver(w)
    n = err = 0
    for arm in arms:
        if (o, ps, arm) in done:
            continue
        Q.pace()
        st, out = PT.in_child(lambda arm=arm: run_item(w, per, arm, oi, ps))
        base = {"kind": kind, "object": o, "obj_index": oi, "ps": ps, "arm": arm}
        if st != "ok":
            out = [{"attempt": 0, "outcome": "error", "error": str(out)}]
            err += 1
        for r in out:
            emit(dict(base, **r))
        n += 1
    per.close()
    w.close()
    return n, err


# ------------------------------------------------------------------ stage 0

def stage0(a, rows):
    from sim.depth_codec import roundtrip
    t0 = time.time()
    res = {"note": "stage 0: development seeds only, excluded from every result"}
    PT.nets()
    # 1. reproduction on 20 pilot scenes (perception only; no grasp executed)
    pil = {}
    for r in rows:
        if not r["history"] and r["rep"] == 0 and r["option"] in ("H", "L"):
            pil[(r["object"], r["placement_seed"], r["option"])] = r
    sc = Q.scenes_100(rows)[:20]
    rep = {"a_vs_pilot_H": [], "L_code_vs_pilot_L": [], "jpeg20_roundtrip_deterministic": []}
    for o, oi, ps in sc:
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Q.Perceiver(w)
        for opt, key in (("H", "a_vs_pilot_H"), ("L", "L_code_vs_pilot_L")):
            pr = pil[(o, ps, opt)]
            ns = pr["noise_seed"]
            if opt == "H":
                with contextlib.redirect_stdout(io.StringIO()):
                    g, info = w.make_grasp("H", ns, [])
            else:
                g, info = grasp_L(per, w.sensed_depth(ns), per.cam, check_walls=False)
            ok = (abs(info["pixel_row"] - pr["pixel_row"]) < 1e-6 and abs(info["pixel_col"] - pr["pixel_col"]) < 1e-6
                  and abs(g.xy[0] - pr["grasp_x"]) < 1e-6 and abs(g.xy[1] - pr["grasp_y"]) < 1e-6
                  and abs(np.degrees(g.yaw) - pr["yaw_deg"]) < 1e-4 and abs(g.opening_m - pr["opening_m"]) < 1e-9)
            rep[key].append(bool(ok))
        d = per.depth_e(nseed(oi, ps, 0))
        d1, n1 = roundtrip(d, "jpeg20")
        d2, n2 = roundtrip(d, "jpeg20")
        rep["jpeg20_roundtrip_deterministic"].append(bool(n1 == n2 and np.array_equal(d1, d2)))
        per.close()
        w.close()
    res["reproduction"] = {k: {"n": len(v), "ok": int(sum(v))} for k, v in rep.items()}
    # 2. determinism on 10 development scenes x 4 arms, run twice; 3. run time per scene
    objs = objects(rows)[:10]
    runs = []
    times = []
    view = []
    for rr in range(2):
        out = []
        emit = out.append
        for (o, oi), ps in zip(objs, DEV_SEEDS):
            ts = time.time()
            run_scene(o, oi, ps, emit, "dev")
            times.append(time.time() - ts)
        runs.append(out)
    key = lambda r: (r["object"], r["ps"], r["arm"], r["attempt"])  # noqa: E731
    A_ = {key(r): r for r in runs[0]}
    B_ = {key(r): r for r in runs[1]}
    same = [k for k in A_ if k in B_ and A_[k]["outcome"] == B_[k]["outcome"]
            and np.allclose(A_[k].get("final_pose") or [0], B_[k].get("final_pose") or [0], atol=1e-9)
            and abs(A_[k].get("grasp_x", 0) - B_[k].get("grasp_x", 0)) < 1e-12]
    res["determinism"] = {"attempt_rows_run1": len(A_), "attempt_rows_run2": len(B_), "identical": len(same),
                          "errors": sum(r["outcome"] == "error" for r in runs[0] + runs[1])}
    # raised camera sees no robot body at the start of each development scene
    for (o, oi), ps in zip(objs, DEV_SEEDS):
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Q.Perceiver(w)
        view.append(len(per.view_e_clear()) == 0)
        per.close()
        w.close()
    res["raised_camera_clear"] = {"n": len(view), "ok": int(sum(view))}
    res["seconds_per_scene_4_arms"] = {"mean": float(np.mean(times)), "max": float(np.max(times)), "n": len(times)}
    n_sc = 48 * len(MAIN_SEEDS)
    res["projection"] = {"main_h": n_sc * float(np.mean(times)) / 3600, "stage0_h": (time.time() - t0) / 3600}
    res["projection"]["total_h"] = res["projection"]["main_h"] + res["projection"]["stage0_h"] + OTHER_H
    res["pass"] = bool(all(v["ok"] == v["n"] for v in res["reproduction"].values())
                       and res["determinism"]["identical"] == res["determinism"]["attempt_rows_run1"] == res["determinism"]["attempt_rows_run2"]
                       and res["determinism"]["errors"] == 0 and res["raised_camera_clear"]["ok"] == res["raised_camera_clear"]["n"]
                       and res["projection"]["total_h"] <= LIMIT_H)
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "stage0.json"), "w"), indent=1)
    # stage-0 rows are development rows: kept apart, never read by the analysis
    with open(os.path.join(a.out, "stage0_dev_rows.jsonl"), "w") as f:
        for r in runs[0] + runs[1]:
            f.write(json.dumps(r, default=float) + "\n")
    print(json.dumps({k: v for k, v in res.items()}, indent=1))


# ------------------------------------------------------------------ main

def stage_main(a, rows):
    objs = objects(rows)
    scenes = [(o, oi, ps) for o, oi in objs for ps in MAIN_SEEDS]
    order = [scenes[i] for i in np.random.default_rng(ORDER_SEED).permutation(len(scenes))]
    path = os.path.join(a.out, "trials.jsonl")
    done = set()
    if os.path.exists(path):
        for ln in open(path):
            r = json.loads(ln)
            done.add((r["object"], r["ps"], r["arm"]))
    emit = emit_factory(path)
    prog = open(os.path.join(a.out, "progress.log"), "a")

    def log(msg):
        prog.write(time.strftime("%Y-%m-%d %H:%M:%S IST ", time.localtime()) + msg + "\n")
        prog.flush()

    PT.nets()
    t0 = time.time()
    n_items = n_err = n_sc = 0
    keep = MAIN_SEEDS[-1]
    checked = False
    stage0_h = json.load(open(os.path.join(a.out, "stage0.json")))["projection"]["stage0_h"]
    log(f"start: {len(order)} scenes, {len(done)} items already recorded (resume)")
    for o, oi, ps in order:
        if ps > keep:
            continue
        if all((o, ps, arm) in done for arm in ARMS):
            continue
        n, e = run_scene(o, oi, ps, emit, "final", done=done)
        n_items += n
        n_err += e
        n_sc += 1
        el = (time.time() - t0) / 3600
        if n_sc % 10 == 0:
            log(f"scenes {n_sc}, error items {n_err}, elapsed {el:.2f} h, Tctl {PT.tctl()}")
        if n_items >= 100 and n_err > MAX_ERR_SHARE * n_items:
            log(f"STOP: error items {n_err} of {n_items} exceed {MAX_ERR_SHARE:.0%}")
            print("STOPPED_ERRORS", flush=True)
            return
        if not checked and n_sc >= 0.1 * len(order):
            checked = True
            per_sc = el / n_sc
            proj = stage0_h + per_sc * len(order) + OTHER_H
            log(f"10% check: {per_sc * 3600:.1f} s per scene, projected total {proj:.2f} h (limit {LIMIT_H} h)")
            if proj > LIMIT_H:
                n_keep = int((LIMIT_H - stage0_h - OTHER_H) / per_sc / 48)
                keep = MAIN_SEEDS[0] + n_keep - 1
                log(f"STOP RULE: placement seeds above {keep} dropped for every object ({n_keep} per object)")
    log(f"done: scenes {n_sc}, items {n_items}, error items {n_err}, hours {(time.time() - t0) / 3600:.2f}")
    print("MAIN_DONE", flush=True)


# ------------------------------------------------------------------ timing (after main, quiet CPU)

def stage_timing(a, rows):
    """CPU work of each arm's perception, from depth image to grasp pose, excluding the network forward pass
    (charged from sim/params.py). 50 scenes = the first 50 of the main order, initial state (no grasp)."""
    import torch
    from sim.depth_codec import encode
    from sim.grasp_perception import CROP_OFFSET, GRCONVNET_SIZE, normalise, post_process
    objs = objects(rows)
    scenes = [(o, oi, ps) for o, oi in objs for ps in MAIN_SEEDS]
    order = [scenes[i] for i in np.random.default_rng(ORDER_SEED).permutation(len(scenes))][:50]
    PT.nets()
    T = {k: [] for k in ("pre_a", "post_H", "pre_e", "wall_e", "enc_O", "pre_L", "post_L", "wall_L",
                         "net_H_cpu_reported_only", "net_L_cpu_reported_only")}
    checks = {"wall_e": [], "wall_L": []}
    pc = time.perf_counter
    for o, oi, ps in order:
        Q.pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Q.Perceiver(w)
        ns = nseed(oi, ps, 0)
        d_a = w.sensed_depth(ns)
        d_e = per.depth_e(ns)
        for _ in range(4):
            t = pc()
            x = normalise(d_a[CROP_OFFSET:CROP_OFFSET + GRCONVNET_SIZE, CROP_OFFSET:CROP_OFFSET + GRCONVNET_SIZE]).astype(np.float32)
            T["pre_a"].append(pc() - t)
            with torch.no_grad():
                t = pc()
                outs = PT.nets()["grconvnet"](torch.from_numpy(x)[None, None])
                T["net_H_cpu_reported_only"].append(pc() - t)
            raw = [oo[0, 0].numpy().astype(np.float64) for oo in outs]
            t = pc()
            post_process(*raw)
            T["post_H"].append(pc() - t)
            # e: object centroid, padded centred crop, normalise (as Perceiver.maps), then the wall check
            t = pc()
            floor_d = per.cam_e.height - per.floor
            obj = d_e < floor_d - Q.OBJ_ABOVE
            rc, cc_ = (np.argwhere(obj).mean(0) if obj.any() else (149.5, 149.5))
            r0, c0 = int(round(rc)) - Q.PAD, int(round(cc_)) - Q.PAD
            padded = np.pad(d_e, Q.PAD, mode="constant", constant_values=floor_d)
            crop = padded[r0 + Q.PAD:r0 + Q.PAD + GRCONVNET_SIZE, c0 + Q.PAD:c0 + Q.PAD + GRCONVNET_SIZE]
            normalise(crop).astype(np.float32)
            T["pre_e"].append(pc() - t)
            m = per.maps(d_e, centred=True, cam=per.cam_e)
            t = pc()
            picks, nc = per.pick(m, True)
            T["wall_e"].append(pc() - t)
            checks["wall_e"].append(nc)
            t = pc()
            encode(d_e, "jpeg20")
            T["enc_O"].append(pc() - t)
            t = pc()
            xl = normalise(d_e).astype(np.float32)
            T["pre_L"].append(pc() - t)
            with torch.no_grad():
                t = pc()
                outs = PT.nets()["ggcnn2"](torch.from_numpy(xl)[None, None])
                T["net_L_cpu_reported_only"].append(pc() - t)
            raw = [oo[0, 0].numpy().astype(np.float64) for oo in outs]
            t = pc()
            post_process(*raw)
            T["post_L"].append(pc() - t)
            mL = maps_L(per, d_e, per.cam_e)
            t = pc()
            picks, nc = per.pick(mL, True)
            T["wall_L"].append(pc() - t)
            checks["wall_L"].append(nc)
        per.close()
        w.close()
    out = {"note": "quiet CPU, single thread, after all trials; laptop seconds; network forward passes are reported only "
                   "(the analysis charges the pilot's GPU latencies from sim/params.py)",
           "n_per_path": {k: len(v) for k, v in T.items()}}
    for k, v in T.items():
        out[k] = {"mean_s": float(np.mean(v)), "median_s": float(np.median(v)), "p95_s": float(np.percentile(v, 95))}
    for k in ("wall_e", "wall_L"):
        c = np.array(checks[k], float)
        t = np.array(T[k])
        A_ = np.vstack([np.ones_like(c), c]).T
        b, *_ = np.linalg.lstsq(A_, t, rcond=None)
        out[k]["fixed_s"], out[k]["per_check_s"] = float(b[0]), float(b[1])
        out[k]["checks_mean"] = float(c.mean())
    json.dump(out, open(os.path.join(a.out, "timing.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("stage0", "main", "timing"), required=True)
    ap.add_argument("--trials", default="results/q3-pilot/trials")
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rows = Q.pilot_rows(a.trials)
    {"stage0": stage0, "main": stage_main, "timing": stage_timing}[a.stage](a, rows)


if __name__ == "__main__":
    main()
