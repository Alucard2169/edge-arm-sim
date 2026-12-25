"""Step c of the one-day check (docs/phase4/plan.md sections 1, 4, 5): picks lost per fault for B0, B1, B2 and M,
then the go rule. A calculation from the step-b tables (results/phase4/b_signals/rows.jsonl); no physics.

Fixed before running (committed with this file):
- Episode: severity ramps linearly from 0 to the full size over R = 200, 1,000 or 5,000 picks; camera bump: full size
  at pick 1. Horizon R + 2,400 picks. Full sizes: every tested size (swept). 300 episodes per condition.
- Each pick draws a random scene (of 84). Signals come from that scene's row at the most severe tested level not
  beyond the current severity; success is Bernoulli with the scene's outcome interpolated linearly between the two
  bracketing levels (parameter value: mm, N or friction). Healthy rows: k = 0 or 1 at random.
- Parking: a new direction every stop of 20 picks [A]; the drawn row's arm vector is rotated from its scene's
  direction to the stop's direction (success assumed independent of direction [A]). Camera: one fixed direction.
- Picks lost = sum over picks from onset to recovery of (scene healthy success - success) + downtime / 12 s x healthy
  success. Never recovered: losses to the horizon.
- False alarms equal: B1's one alarm has ARL0 = 24,000 healthy picks; B2's 7 alarms and M's 5 alarms each get
  ARL0 = n x 24,000 (union about 24,000), tuned by bisection on simulated healthy streams.
- Downtime [A]: every check 155 s; camera-to-arm correction 60 s; force restore or pad change 600 s; per-stop
  re-measure after a parking diagnosis 2 s per stop.
- B1: Bernoulli CUSUM on failures (p0 = healthy failure rate, p1 = p0 + 0.10); on alarm every check, then the true
  cause is repaired (checks assumed always right: favours B1).
- B2: CUSUM (k = 0.25 SD) per standardized signal: arm |r| up, bin |r| up, width up and down, force down, slip up;
  plus B1's outcome CUSUM. Fixed repairs: arm -> correction (label parking); bin -> correction (label camera);
  force -> restore; slip -> pads; width or outcome -> every check + true repair. A correction re-zeroes both
  position references.
- M: one CUSUM per hypothesis (cam, park, binmove, force, fric) on summed mean-shift log-likelihood ratios of all
  signals (z clipped to +-5; independence assumed [A]) plus the outcome's Bernoulli LLR. Design size per fault: the
  smallest tested size seen (|d'| >= 0.5) in step b, else the largest. Alarm -> hypothesis with the largest
  statistic. cam/park -> correction at once; label from the last 20 picks: |mean bin| > 3 SE means the camera moved,
  |mean (arm - bin)| > 3 SE means parking; neither or bin only -> bin moved. binmove -> no repair, re-zero bin.
- Right repair: the first repair fixes the true fault (camera and parking one group; bin moved: no repair).
  Right cause: the final label equals the true cause.
- Go rule (plan section 4): M's mean picks lost over all fault conditions (kinds x sizes x ramps, equal weight; bin
  moved excluded as it is not a fault) <= 0.70 x the best baseline's, and M's right-repair rate >= that baseline's
  - 3 points. False alarms are equal by construction.
Dated change (2026-12-25, after the first scene of step b, before step c ran): a moved bin is NOT harmless in setup
e. The known-workspace mask uses the stored camera and bin poses, so a 10 mm bin move (or a camera move of 10 mm or
more) lets the network grasp the wall top. The right response to a moved bin is to update the stored bin pose
(0 s [A]); no camera-to-arm correction and no hardware repair. B1's checks find it (155 s); B2's position alarm
corrects camera-to-arm (60 s, wrong action) and re-zeroes both references, which also updates the bin pose; M
updates the bin pose when it labels "bin moved". Bin moved stays outside the go-rule mean and is reported apart.
Usage: python -m scripts.phase4.c_picks_lost
"""
import json
import os

import numpy as np

B = "results/phase4/b_signals"
OUT = "results/phase4/c_picks_lost"
T_PICK, HORIZON_X, N_EP, STOP = 12.0, 2400, 300, 20
ARL0 = 24000.0
DT = {"checks": 155.0, "corr": 60.0, "force": 600.0, "pads": 600.0, "stop": 2.0}
SIG = ["arm", "bin", "width", "force", "slip"]
NOISE = {"width": 0.5, "force": 0.5, "slip": 1.0}
RAMPS = (200, 1000, 5000)


# ----------------------------------------------------------------------------- data
def load_tables():
    rows = [json.loads(l) for l in open(f"{B}/rows.jsonl")]
    rng = np.random.default_rng(20261225)
    scenes = sorted({(r["object"], r["ps"]) for r in rows})
    si = {s: i for i, s in enumerate(scenes)}

    def vec(r):
        v = np.full(9, np.nan)          # arm_x, arm_y, bin_x, bin_y, width, force, slip, succ, dir
        if "arm_rx" in r:
            v[0], v[1] = 1000 * r["arm_rx"], 1000 * r["arm_ry"]
        if "bin_dx_mm" in r and np.isfinite(r["bin_dx_mm"]):
            v[2], v[3] = r["bin_dx_mm"], r["bin_dy_mm"]
        if "close_width_m" in r:
            v[4] = 1000 * (r["close_width_m"] - r["width_m"]) + NOISE["width"] * rng.standard_normal()
        if "finger_force_n" in r:
            v[5] = r["finger_force_n"] + NOISE["force"] * rng.standard_normal()
        if "slip_mm" in r:
            v[6] = min(r["slip_mm"], 50.0) + NOISE["slip"] * rng.standard_normal()
        v[7] = float(r.get("outcome") == "success")
        return v

    import math
    import random
    T = {}
    for r in rows:
        T.setdefault((r["kind"], round(r["size"], 6), r["k"]), np.full((len(scenes), 9), np.nan))[si[(r["object"], r["ps"])]] = vec(r)
    park_dir = np.array([random.Random(o + str(ps)).uniform(0, 2 * math.pi) for o, ps in scenes])
    # references zeroed at commissioning: subtract the healthy mean arm and bin vectors from every row
    H = np.concatenate([T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]])
    bias = np.nanmean(H[:, 0:4], 0)
    for key in T:
        T[key][:, 0:4] -= bias
    return T, scenes, park_dir


LEVELS = {"cam": (0.003, 0.006, 0.010, 0.017), "park": (0.003, 0.006, 0.010, 0.017),
          "force": (10.0, 5.0, 2.5, 1.0), "fric": (0.7, 0.5, round(1 / 3, 6), 0.2),
          "binmove": (0.010,), "cam+park": (0.010,)}
NOMINAL = {"cam": 0.0, "park": 0.0, "force": 20.0, "fric": 1.0, "binmove": 0.0, "cam+park": 0.0}


def stats(T):
    H = np.concatenate([T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]])
    mag = lambda A, i: np.hypot(A[:, i], A[:, i + 1])
    cols = {"arm": mag(H, 0), "bin": mag(H, 2), "width": H[:, 4], "force": H[:, 5], "slip": H[:, 6]}
    mu = {k: float(np.nanmean(v)) for k, v in cols.items()}
    sd = {k: float(np.nanstd(v, ddof=1)) for k, v in cols.items()}
    p0 = float(np.nanmean(H[:, 7]))
    sd["arm_axis"] = float(np.nanmean(np.nanstd(H[:, 0:2], 0, ddof=1)))
    sd["bin_axis"] = float(np.nanmean(np.nanstd(H[:, 2:4], 0, ddof=1)))
    return mu, sd, p0


def zsig(A, mu, sd):
    """Standardized signals (N, 5): arm |r|, bin |r|, width, force, slip; NaN -> 0 (uninformative); clipped +-5."""
    arm = np.hypot(A[:, 0], A[:, 1])
    binm = np.hypot(A[:, 2], A[:, 3])
    Z = np.stack([(arm - mu["arm"]) / sd["arm"], (binm - mu["bin"]) / sd["bin"], (A[:, 4] - mu["width"]) / sd["width"],
                  (A[:, 5] - mu["force"]) / sd["force"], (A[:, 6] - mu["slip"]) / sd["slip"]], 1)
    return np.clip(np.nan_to_num(Z, nan=0.0), -5, 5)


# ----------------------------------------------------------------------------- detectors
class Detectors:
    """Vectorized CUSUMs. kind: 'B1', 'B2' or 'M'. Increments from standardized signals Z (N,5) and success s (N,)."""

    def __init__(self, kind, mu, sd, p0, design=None):
        self.kind, self.p0 = kind, p0
        self.p1 = min(p0 + 0.10, 0.99)
        if kind == "M":
            self.names = list(design)
            self.D = np.array([design[h]["delta"] for h in self.names])          # (H,5) shifts in SD units
            self.ph = np.array([min(design[h]["p"], 1 - p0) for h in self.names])  # success prob at design size
        elif kind == "B2":
            self.names = ["arm", "bin", "width+", "width-", "force-", "slip+", "outcome"]
        else:
            self.names = ["outcome"]
        self.h = np.ones(len(self.names))

    def inc(self, Z, s):
        fail = 1.0 - s
        lo = fail * np.log(self.p1 / self.p0) + (1 - fail) * np.log((1 - self.p1) / (1 - self.p0))
        if self.kind == "B1":
            return lo[:, None]
        if self.kind == "B2":
            k = 0.25
            return np.stack([Z[:, 0] - k, Z[:, 1] - k, Z[:, 2] - k, -Z[:, 2] - k, -Z[:, 3] - k, Z[:, 4] - k, lo], 1)
        llr = Z @ self.D.T - 0.5 * (self.D ** 2).sum(1)[None, :]
        ps = 1 - self.p0
        out = s[:, None] * np.log(self.ph[None, :] / ps) + (1 - s)[:, None] * np.log((1 - self.ph[None, :]) / (1 - ps))
        return llr + out


def tune(det, healthy_draw, n_streams=4000, T=3000, iters=14):
    """Per-alarm threshold so that each alarm alone has ARL0 = n_alarms x ARL0 (restart after an alarm)."""
    target = ARL0 * len(det.names)
    Zs, Ss = healthy_draw(n_streams, T)
    hs = []
    for a in range(len(det.names)):
        incs = np.empty((T, n_streams))
        for t in range(T):
            incs[t] = det.inc(Zs[t], Ss[t])[:, a]
        lo, hi = 0.5, 60.0
        for _ in range(iters):
            h = 0.5 * (lo + hi)
            S = np.zeros(n_streams)
            alarms = 0
            for t in range(T):
                S = np.maximum(0.0, S + incs[t])
                fired = S > h
                alarms += int(fired.sum())
                S[fired] = 0.0
            arl = n_streams * T / max(alarms, 0.5)
            lo, hi = (h, hi) if arl < target else (lo, h)
        hs.append(0.5 * (lo + hi))
    det.h = np.array(hs)
    return det


# ----------------------------------------------------------------------------- episodes
def run(method, det, kind, full, R, T, mu, sd, p0, scene_ph, park_dir, rng):
    levels = LEVELS[kind]
    nom = NOMINAL[kind]
    vals = [nom] + list(levels)
    full_i = levels.index(full) + 1
    Hn = (R if R > 1 else 0) + HORIZON_X
    N = N_EP
    S = np.zeros((N, len(det.names)))
    active = np.ones(N, bool)
    fault_on = np.ones(N, bool)          # fault still present
    lost = np.zeros(N)
    first_repair = np.full(N, None, dtype=object)
    label = np.full(N, None, dtype=object)
    stop_dir = None
    binzero = np.zeros(N, bool)
    arm_hist = [[] for _ in range(N)]
    bin_hist = [[] for _ in range(N)]
    true = {"cam": "camera", "park": "parking", "cam+park": "camera+parking", "force": "weak grip", "fric": "worn fingers",
            "binmove": "bin moved"}[kind]
    for i in range(Hn):
        frac = 1.0 if R <= 1 else min(1.0, (i + 1) / R)
        cur = nom + frac * (vals[full_i] - nom)
        # most severe tested level not beyond cur; bracketing for success
        lv = 0
        for j in range(1, full_i + 1):
            if abs(vals[j] - nom) <= abs(cur - nom) + 1e-12:
                lv = j
        nxt = min(lv + 1, full_i)
        w = 0.0 if nxt == lv else (abs(cur - nom) - abs(vals[lv] - nom)) / (abs(vals[nxt] - nom) - abs(vals[lv] - nom))
        sc = rng.integers(0, len(scene_ph), N)
        kk = rng.integers(0, 2, N)
        hrow = np.where(kk[:, None] == 0, T[("healthy", 0.0, 0)][sc], T[("healthy", 0.0, 1)][sc])

        def row(level):
            return hrow if level == 0 else T[(kind, round(vals[level], 6), 0)][sc]
        A = np.where(fault_on[:, None], row(lv), hrow)
        s_lo = np.where(fault_on, row(lv)[:, 7], hrow[:, 7])
        s_hi = np.where(fault_on, row(nxt)[:, 7], hrow[:, 7])
        psucc = np.nan_to_num((1 - w) * s_lo + w * s_hi, nan=p0)
        s = (rng.random(N) < psucc).astype(float)
        if kind in ("park", "cam+park"):
            if i % STOP == 0:
                stop_dir = rng.uniform(0, 2 * np.pi, N)
            dth = stop_dir - park_dir[sc]
            c, sn = np.cos(dth), np.sin(dth)
            ax, ay = A[:, 0].copy(), A[:, 1].copy()
            if kind == "cam+park":   # rotate only the parking part: arm = -cam + eps; bin = -cam
                cx, cy = A[:, 2], A[:, 3]
                ex, ey = ax - cx, ay - cy
                ax, ay = cx + c * ex - sn * ey, cy + sn * ex + c * ey
            else:
                ax, ay = c * A[:, 0] - sn * A[:, 1], sn * A[:, 0] + c * A[:, 1]
            A = A.copy()
            A[:, 0] = np.where(fault_on, ax, A[:, 0])
            A[:, 1] = np.where(fault_on, ay, A[:, 1])
        if kind == "binmove" and binzero.any():
            A = A.copy()
            A[binzero, 2:4] = hrow[binzero, 2:4]
        Z = zsig(A, mu, sd)
        lost += active * (scene_ph[sc] - s)
        if method == "B0":
            continue
        S = np.where(active[:, None], np.maximum(0.0, S + det.inc(Z, s)), 0.0)
        for e in np.nonzero(active)[0]:
            arm_hist[e].append(A[e, 0:2].copy())
            bin_hist[e].append(A[e, 2:4].copy())
        fired = active & (S > det.h[None, :]).any(1)
        for e in np.nonzero(fired)[0]:
            a = int(np.argmax(S[e] - det.h))
            name = det.names[a]
            down, fixes, lab, right = repair(method, name, kind, arm_hist[e], bin_hist[e], sd)
            lost[e] += down / T_PICK * float(np.mean(scene_ph))
            if first_repair[e] is None:
                first_repair[e] = bool(right)
            label[e] = lab
            S[e] = 0.0
            arm_hist[e], bin_hist[e] = [], []
            if lab == "bin moved" or (method == "B2" and name in ("arm", "bin")):
                binzero[e] = True          # position references re-zeroed
            if fixes:
                fault_on[e] = False
                active[e] = False
        if not active.any():
            break
    for e in range(N):
        if first_repair[e] is None:            # never acted
            first_repair[e] = False
        if label[e] is None:
            label[e] = "none"
    rr = np.array([bool(x) for x in first_repair])
    rc = np.array([lab == true for lab in label])
    return {"picks_lost_mean": float(lost.mean()), "picks_lost_ci": [float(np.percentile(lost, 2.5)), float(np.percentile(lost, 97.5))],
            "recovered_share": float((~active).mean()),
            "right_repair": float(rr.mean()), "right_cause": float(rc.mean())}


def repair(method, name, kind, arm_h, bin_h, sd):
    """Returns (downtime s, fixes the true fault, label, right action)."""
    pos = kind in ("cam", "park", "cam+park")
    if method == "B1" or name in ("outcome", "width+", "width-"):
        lab = {"cam": "camera", "park": "parking", "cam+park": "camera+parking", "force": "weak grip", "fric": "worn fingers", "binmove": "bin moved"}[kind]
        rep = {"cam": DT["corr"], "park": DT["corr"], "cam+park": DT["corr"], "force": DT["force"], "fric": DT["pads"], "binmove": 0.0}[kind]
        return DT["checks"] + rep, True, lab, True
    if method == "B2":
        if name in ("arm", "bin"):
            return DT["corr"], pos or kind == "binmove", ("parking" if name == "arm" else "camera"), pos
        if name == "force-":
            return DT["force"], kind == "force", "weak grip", kind == "force"
        if name == "slip+":
            return DT["pads"], kind == "fric", "worn fingers", kind == "fric"
    # M
    if name in ("cam", "park", "binmove"):
        a = np.nan_to_num(np.array(arm_h[-STOP:]))
        b = np.nan_to_num(np.array(bin_h[-STOP:]))
        se_b = sd["bin_axis"] / np.sqrt(max(len(b), 1)) * 3
        se_a = np.hypot(sd["arm_axis"], sd["bin_axis"]) / np.sqrt(max(len(a), 1)) * 3
        mb = np.linalg.norm(b.mean(0)) if len(b) else 0.0
        mab = np.linalg.norm((a - b).mean(0)) if len(a) else 0.0
        ma = np.linalg.norm(a.mean(0)) if len(a) else 0.0
        arm_shift, bin_shift, same = ma > se_a, mb > se_b, mab <= se_a
        # owner's rule (2026-12-25): both shift by the same amount -> camera; only the arm -> parking;
        # only the bin -> bin moved; both but different -> camera and parking
        if arm_shift and bin_shift:
            lab = "camera" if same else "camera+parking"
        elif arm_shift:
            lab = "parking"
        elif bin_shift:
            lab = "bin moved"
        else:
            lab = {"cam": "camera", "park": "parking", "binmove": "bin moved"}[name]
        if lab == "bin moved":
            return 0.0, kind == "binmove", lab, kind == "binmove"
        return DT["corr"], pos, lab, pos
    if name == "force":
        return DT["force"], kind == "force", "weak grip", kind == "force"
    if name == "fric":
        return DT["pads"], kind == "fric", "worn fingers", kind == "fric"
    raise ValueError(name)


def main():
    os.makedirs(OUT, exist_ok=True)
    T, scenes, park_dir = load_tables()
    mu, sd, p0 = stats(T)
    scene_ph = np.nanmean(np.stack([T[("healthy", 0.0, 0)][:, 7], T[("healthy", 0.0, 1)][:, 7]]), 0)
    ana = json.load(open(f"{B}/analysis.json"))
    # M design: smallest tested size seen (|d'| >= 0.5), else the largest
    design = {}
    for kind, hyp in (("cam", "cam"), ("park", "park"), ("binmove", "binmove"), ("force", "force"), ("fric", "fric")):
        ents = ana["table"][kind]
        ch = next((e for e in ents if max(abs(e[f"{s}_dprime"]) for s in SIG if e[f"{s}_dprime"] == e[f"{s}_dprime"]) >= 0.5), ents[-1])
        delta = [ch[f"{s}_dprime"] if ch[f"{s}_dprime"] == ch[f"{s}_dprime"] else 0.0 for s in SIG]
        design[hyp] = {"size": ch["size"], "delta": delta, "p": ch["success"]}
    rng0 = np.random.default_rng(7)
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]

    def healthy_draw(n, t):
        Zs, Ss = [], []
        for _ in range(t):
            sc = rng0.integers(0, len(scenes), n)
            A = np.where(rng0.integers(0, 2, n)[:, None] == 0, H0[sc], H1[sc])
            Zs.append(zsig(A, mu, sd))
            Ss.append(A[:, 7].copy())
        return Zs, Ss
    dets = {"B0": None}
    for m in ("B1", "B2", "M"):
        dets[m] = tune(Detectors(m, mu, sd, p0, design if m == "M" else None), healthy_draw)
    res = {"healthy": {"mu": mu, "sd": sd, "p0": p0}, "design_M": design,
           "thresholds": {m: (dets[m].h.tolist() if dets[m] is not None else None) for m in dets}, "cells": []}
    rng = np.random.default_rng(11)
    conds = [(k, f, R) for k in ("cam", "park", "force", "fric") for f in LEVELS[k] for R in RAMPS]
    conds += [("cam", f, 1) for f in LEVELS["cam"]] + [("cam+park", 0.010, R) for R in RAMPS] + [("binmove", 0.010, R) for R in RAMPS]
    for kind, full, R in conds:
        for m in ("B0", "B1", "B2", "M"):
            out = run(m, dets[m] or Detectors("B1", mu, sd, p0), kind, full, R, T, mu, sd, p0, scene_ph, park_dir, rng)
            out.update(method=m, kind=kind, full=full, ramp=R)
            res["cells"].append(out)
            print(json.dumps(out, default=float), flush=True)
    faults = [c for c in res["cells"] if c["kind"] != "binmove"]
    mean = {m: float(np.mean([c["picks_lost_mean"] for c in faults if c["method"] == m])) for m in ("B0", "B1", "B2", "M")}
    rrep = {m: float(np.mean([c["right_repair"] for c in faults if c["method"] == m])) for m in ("B0", "B1", "B2", "M")}
    best = min(("B0", "B1", "B2"), key=lambda m: mean[m])
    res["summary"] = {"mean_picks_lost": mean, "right_repair": rrep, "best_baseline": best,
                      "ratio_M_to_best": mean["M"] / mean[best] if mean[best] > 0 else None,
                      "go": bool(mean["M"] <= 0.70 * mean[best] and rrep["M"] >= rrep[best] - 0.03)}
    json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=float)
    print(json.dumps(res["summary"], indent=1, default=float))


if __name__ == "__main__":
    main()
