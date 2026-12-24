"""DEVELOPMENT (owner, 2026-12-24): offline check of the planned small CNN scorer on the 2,000 step-3 first runs.
No grasp is executed. Settings fixed before any run: docs/phase2/scorer_offline_check.md.

Stages:
  patches  rebuild each of the 100 step-3 scenes (recorded object, placement seed and noise seed), render the
           raised-camera depth, rebuild the 10 candidates of setup e, check them against the recorded pixels and
           save one 64 x 64 depth patch per candidate (rotated to the grasp axis) with GR-ConvNet's quality
  train    5 random splits x 4 object folds x training fractions 25/50/100% of the 36 training objects; gain =
           chosen candidate's first-run success minus the top-ranked candidate's, on test objects only
  --dry    (train) one model, one epoch; prints only shapes and time, no measure
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import time
from collections import defaultdict

import numpy as np

OUT = "results/q9-scorer-offline"
N = 64
FRACS = (0.25, 0.5, 1.0)


# ------------------------------------------------------------------ patches

def patch(z, i, j, ang, floor_d, n=N):
    from scipy.ndimage import map_coordinates
    u = np.arange(n) - (n - 1) / 2.0
    U, V = np.meshgrid(u, u, indexing="ij")          # first axis along the grasp axis
    r = i - U * np.sin(ang) + V * np.cos(ang)
    c = j + U * np.cos(ang) + V * np.sin(ang)
    d = map_coordinates(z, [r, c], order=1, mode="constant", cval=floor_d)
    return (np.clip(d - z[i, j], -0.05, 0.05) * 20.0).astype(np.float32)


def stage_patches(a):
    import scripts.q3_pilot_tree as PT
    import scripts.q8_crop_wall_trials as Q
    rows = Q.pilot_rows(a.trials)
    cand = [json.loads(ln) for ln in open(a.cands)]
    rec = defaultdict(dict)
    for r in cand:
        rec[(r["object"], r["ps"])].setdefault(r["cand"], {"row": r["pixel_row"], "col": r["pixel_col"], "succ": 0, "n": 0,
                                                            "quality": r["quality"]})
        d = rec[(r["object"], r["ps"])][r["cand"]]
        d["succ"] += r["outcome"] == "success"
        d["n"] += 1
    PT.nets()
    P, Qv, obj, ps_, ci_, succ, nrun, match = [], [], [], [], [], [], [], []
    t0 = time.time()
    bad = []
    for o, oi, ps in Q.scenes_100(rows):
        Q.pace()
        with contextlib.redirect_stdout(io.StringIO()):
            w = PT.PilotWorld([o], ps)
        per = Q.Perceiver(w)
        nseed = PT.noise_seed("pilot", oi, ps, 0, 0)
        m, picks, _, _ = per.candidates(per.depth_e(nseed), "e")
        R = rec[(o, ps)]
        ok = len(picks) == len(R) == 10
        for c, (i, j, _) in enumerate(picks):
            ok = ok and c in R and abs(m["rows"][i, j] - R[c]["row"]) < 1e-9 and abs(m["cols"][i, j] - R[c]["col"]) < 1e-9
        if not ok:
            bad.append([o, ps])
        for c, (i, j, _) in enumerate(picks):
            P.append(patch(m["z"], i, j, float(m["ang"][i, j]), m["floor_d"]))
            Qv.append(float(m["q"][i, j]))
            obj.append(o)
            ps_.append(ps)
            ci_.append(c)
            succ.append(R.get(c, {}).get("succ", -1))
            nrun.append(R.get(c, {}).get("n", 0))
            match.append(ok)
        per.close()
        w.close()
    os.makedirs(a.out, exist_ok=True)
    np.savez_compressed(os.path.join(a.out, "patches.npz"), patch=np.stack(P), quality=np.array(Qv), object=np.array(obj),
                        ps=np.array(ps_), cand=np.array(ci_), succ=np.array(succ), nrun=np.array(nrun), match=np.array(match))
    info = {"scenes": 100, "candidates": len(P), "scenes_not_reproduced": bad, "render_s": time.time() - t0}
    json.dump(info, open(os.path.join(a.out, "patches_info.json"), "w"), indent=1)
    print(json.dumps(info))


# ------------------------------------------------------------------ model

def make_net():
    import torch.nn as nn

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.f = nn.Sequential(nn.Conv2d(1, 16, 5, 2, 2), nn.ReLU(), nn.Conv2d(16, 32, 5, 2, 2), nn.ReLU(),
                                   nn.Conv2d(32, 32, 3, 2, 1), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten())
            self.h = nn.Sequential(nn.Linear(33, 32), nn.ReLU(), nn.Linear(32, 1))

        def forward(self, x, q):
            import torch
            return self.h(torch.cat([self.f(x), q[:, None]], 1))[:, 0]
    return Net()


def train_one(X, Qn, Y, fit, val, seed, epochs=30, bs=64, pace=None):
    import torch
    torch.manual_seed(seed)
    net = make_net()
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    lossf = torch.nn.BCEWithLogitsLoss()
    Xt, Qt, Yt = torch.from_numpy(X[:, None]), torch.from_numpy(Qn), torch.from_numpy(Y)
    fi, vi = torch.from_numpy(fit), torch.from_numpy(val)
    g = torch.Generator().manual_seed(seed)
    best, best_state, best_ep = np.inf, None, -1
    for ep in range(epochs):
        if pace is not None:
            pace()                                   # 75/70 C rule; does not change the computation
        net.train()
        perm = fi[torch.randperm(len(fi), generator=g)]
        for k in range(0, len(perm), bs):
            b = perm[k:k + bs]
            opt.zero_grad()
            lossf(net(Xt[b], Qt[b]), Yt[b]).backward()
            opt.step()
        net.eval()
        with torch.no_grad():
            vl = float(lossf(net(Xt[vi], Qt[vi]), Yt[vi]))
        if vl < best:
            best, best_ep = vl, ep
            best_state = {k: v.clone() for k, v in net.state_dict().items()}
    net.load_state_dict(best_state)
    net.eval()
    return net, best_ep


def folds_for(objs, split):
    grp = defaultdict(list)
    for o in objs:
        grp["YCB" if o.startswith("Ycb") else o[len("EgadEval")]].append(o)
    rng = np.random.default_rng(split)
    seq = []
    for k in sorted(grp):
        L = sorted(grp[k])
        seq += [L[i] for i in rng.permutation(len(L))]
    return {o: i % 4 for i, o in enumerate(seq)}


def boot_scenes(scen, B=2000, seed=7):
    """scen: list of (object, value). Two-stage bootstrap: objects, then scenes within object."""
    by = defaultdict(list)
    for o, v in scen:
        by[o].append(v)
    objs = sorted(by)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(B):
        s = []
        for i in rng.integers(len(objs), size=len(objs)):
            L = by[objs[i]]
            s += [L[j] for j in rng.integers(len(L), size=len(L))]
        vals.append(np.mean(s))
    return [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]


def noise_chances(top_k, top_n, scenes, succ, idx, k_obs, R=20000, seed=11):
    """Owner, 2026-12-24: chance that a scorer with no real gain passes the 3-point screen, and that one with a true
    5-point gain fails, from the run noise in these data (fixed before the run). The scorer disagrees with the
    top-ranked grasp in k of the 100 scenes, chosen at random. Each scene's true top-ranked success is its 6-run
    rate shrunk as (s + 1) / (n + 2). No gain: the chosen candidate's true success equals it. True 5-point gain:
    uplifts in the k scenes are water-filled, capped at 1, to add 5 points over all scenes. Outcomes: 2 runs for
    the chosen candidate, 6 for the top-ranked one. Averaging over splits reuses the same runs, so it is ignored."""
    rng = np.random.default_rng(seed)
    p0 = np.array([(top_k[sc] + 1) / (top_n[sc] + 2) for sc in scenes])
    S = len(scenes)
    out = {}
    for k in sorted({10, 20, 30, 50, 75, 100, max(1, k_obs)}):
        res = {}
        for G in (0.0, 0.05):
            hits = 0
            feasible = 0
            for _ in range(R):
                sel = rng.choice(S, size=k, replace=False)
                pc = p0[sel].copy()
                if G > 0:
                    need = G * S
                    room = 1 - pc
                    if room.sum() < need:
                        continue
                    lo, hi = 0.0, 1.0
                    for _ in range(40):
                        mid = (lo + hi) / 2
                        lo, hi = (mid, hi) if np.minimum(room, mid).sum() < need else (lo, mid)
                    pc = pc + np.minimum(room, hi)
                feasible += 1
                d = rng.binomial(2, pc) / 2 - rng.binomial(6, p0[sel]) / 6
                hits += d.sum() / S >= 0.03
            res["no_gain_passes" if G == 0 else "true_5pt_fails"] = (hits / feasible if G == 0 else 1 - hits / feasible) if feasible else None
        out[str(k)] = res
    out["k_observed"] = k_obs
    return out


def stage_train(a):
    import torch
    import scripts.q8_crop_wall_trials as Q
    torch.set_num_threads(1)
    D = np.load(os.path.join(a.out, "patches.npz"))
    keep = D["match"] & (D["nrun"] == 2)
    X, Qr, obj, ps, cand, succ = (D[k][keep] for k in ("patch", "quality", "object", "ps", "cand", "succ"))
    Y = (succ / 2.0).astype(np.float32)
    objs = sorted(set(obj.tolist()))
    scenes = sorted({(o, int(s)) for o, s in zip(obj, ps)})
    idx = defaultdict(list)
    for n, (o, s, c) in enumerate(zip(obj, ps, cand)):
        idx[(o, int(s))].append((int(c), n))
    for k in idx:
        idx[k].sort()
    nparams = sum(p.numel() for p in make_net().parameters())
    # owner, 2026-12-24 ~21:15 IST: the top-ranked grasp is scored on all 6 of its runs (2 first + 4 confirmation);
    # any other candidate on its 2 first runs only (the picker's extra runs were chosen by result); training uses
    # first runs only. A scene where the scorer picks the top-ranked grasp has a difference of exactly 0.
    conf = [json.loads(ln) for ln in open(a.confirm)]
    top_k = defaultdict(int)
    top_n = defaultdict(int)
    for r in conf:
        if r["role"] == "baseline":
            k_ = (r["object"], int(r["ps"]))
            top_n[k_] += 1
            top_k[k_] += r["outcome"] == "success"
    for sc in scenes:
        c0 = idx[sc][0]
        assert c0[0] == 0 and top_n[sc] == 4, sc
        top_k[sc] += int(succ[c0[1]])
        top_n[sc] += 2
    top6 = {sc: top_k[sc] / top_n[sc] for sc in scenes}
    if a.dry:
        t0 = time.time()
        fit = np.arange(0, len(X), 2)
        val = np.arange(1, len(X), 2)
        Qn = ((Qr - Qr.mean()) / Qr.std()).astype(np.float32)
        train_one(X, Qn, Y, fit, val, 0, epochs=1)
        print(json.dumps({"X": list(X.shape), "scenes": len(scenes), "objects": len(objs), "params": nparams,
                          "one_epoch_s": time.time() - t0}))
        return
    t0 = time.time()
    res = {f: defaultdict(dict) for f in FRACS}       # frac -> split -> scene -> dict
    diag = {f: {"bce_model": [], "bce_const": [], "best_epoch": []} for f in FRACS}
    for split in range(5):
        fold = folds_for(objs, split)
        for f in range(4):
            test = sorted(o for o in objs if fold[o] == f)
            pool = sorted(o for o in objs if fold[o] != f)
            perm = [pool[i] for i in np.random.default_rng([split, f, 1]).permutation(len(pool))]
            for fi_, frac in enumerate(FRACS):
                sub = perm[:int(round(frac * len(pool)))]
                nval = max(2, int(round(0.25 * len(sub))))
                vr = np.random.default_rng([split, f, fi_, 2]).permutation(len(sub))
                val_o = {sub[i] for i in vr[:nval]}
                fit_o = set(sub) - val_o
                fit = np.array([n for n, o in enumerate(obj) if o in fit_o])
                val = np.array([n for n, o in enumerate(obj) if o in val_o])
                tst = np.array([n for n, o in enumerate(obj) if o in set(test)])
                mu, sd = Qr[fit].mean(), Qr[fit].std()
                Qn = ((Qr - mu) / sd).astype(np.float32)
                net, bep = train_one(X, Qn, Y, fit, val, 1000 * split + 10 * f + fi_, pace=Q.pace)
                with torch.no_grad():
                    logit = net(torch.from_numpy(X[tst][:, None]), torch.from_numpy(Qn[tst])).numpy()
                score = dict(zip(tst.tolist(), logit.tolist()))
                yt = Y[tst]
                pr = 1 / (1 + np.exp(-logit))
                eps = 1e-7
                bce = lambda pp: float(-np.mean(yt * np.log(np.clip(pp, eps, 1)) + (1 - yt) * np.log(np.clip(1 - pp, eps, 1))))  # noqa: E731
                diag[frac]["bce_model"].append(bce(pr))
                diag[frac]["bce_const"].append(bce(np.full_like(yt, Y[fit].mean())))
                diag[frac]["best_epoch"].append(bep)
                for sc in scenes:
                    if sc[0] not in test:
                        continue
                    cs = idx[sc]
                    sv = [score[n] for _, n in cs]
                    ch = int(np.argmax(sv))              # first maximum = network's ranking breaks ties
                    top = top6[sc]
                    chs = top if ch == 0 else float(Y[cs[ch][1]])
                    res[frac][split][sc] = {"object": sc[0], "gain": 0.0 if ch == 0 else float(chs - top), "chosen": cs[ch][0],
                                            "scorer": chs, "top": float(top),
                                            "random": float(np.mean([top] + [Y[n] for c_, n in cs if c_ != 0]))}
    train_s = time.time() - t0
    out = {"note": "DEVELOPMENT; pilot seeds; the same runs decided step 3's go; settings fixed in "
                   "docs/phase2/scorer_offline_check.md before the run", "params": nparams, "objects": len(objs),
           "scenes": len(scenes), "train_and_eval_s": train_s, "models": 5 * 4 * len(FRACS)}
    for frac in FRACS:
        per_split = [float(np.mean([v["gain"] for v in res[frac][s].values()])) for s in range(5)]
        avg = {sc: np.mean([res[frac][s][sc]["gain"] for s in range(5)]) for sc in scenes}
        ob = defaultdict(list)
        for sc, v in avg.items():
            ob[sc[0]].append(v)
        out[f"train_{int(100 * frac)}pct"] = {
            "mean_gain_over_splits": float(np.mean(per_split)), "per_split_gain": per_split,
            "ci95_over_objects": boot_scenes([(sc[0], v) for sc, v in avg.items()]),
            "top_ranked_success": float(np.mean([res[frac][0][sc]["top"] for sc in scenes])),
            "scorer_success": float(np.mean([np.mean([res[frac][s][sc]["scorer"] for s in range(5)]) for sc in scenes])),
            "random_choice_reference": float(np.mean([res[frac][0][sc]["random"] for sc in scenes])),
            "share_choosing_other_than_top": float(np.mean([res[frac][s][sc]["chosen"] != 0 for s in range(5) for sc in scenes])),
            "test_bce_model_mean": float(np.mean(diag[frac]["bce_model"])),
            "test_bce_constant_mean": float(np.mean(diag[frac]["bce_const"])),
            "best_epoch_mean": float(np.mean(diag[frac]["best_epoch"])),
            "per_object_gain": {o: float(np.mean(v)) for o, v in sorted(ob.items())},
            "training_objects": int(round(frac * 36))}
    g = out["train_100pct"]["mean_gain_over_splits"]
    out["screen_go"] = bool(g >= 0.03)
    out["rule"] = ("SCREEN, not a test: it only decides whether the scorer gets an arm in the final experiment. Go if the "
                   "mean gain (100% training, mean over the 5 splits) is at least 3 points, otherwise no-go; the interval "
                   "is reported but not used; no inconclusive option and no second attempt (owner, 2026-12-24)")
    out["wording_if_no_go"] = "a small screen did not show enough gain to justify a full test"
    k_obs = int(round(len(scenes) * out["train_100pct"]["share_choosing_other_than_top"]))
    out["error_chances"] = noise_chances(top_k, top_n, scenes, succ, idx, k_obs)
    json.dump(out, open(os.path.join(a.out, "scorer_offline.json"), "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != "per_object_gain"})
                      for k, v in out.items()}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=("patches", "train"), required=True)
    ap.add_argument("--trials", default="results/q3-pilot/trials")
    ap.add_argument("--cands", default="results/q8-crop-wall/cand_trials.jsonl")
    ap.add_argument("--confirm", default="results/q8-crop-wall/confirm_trials.jsonl")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    (stage_patches if a.stage == "patches" else stage_train)(a)


if __name__ == "__main__":
    main()
