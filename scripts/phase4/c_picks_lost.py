"""Step c of the one-day check (docs/phase4/plan.md sections 1, 4, 5): picks lost per fault for B0, B1, B2 and M,
then the go rule. A calculation from the step-b tables (results/phase4/b_signals/rows.jsonl); no physics.

Fixed before running. Rewritten by dated change (owner, 2026-12-25, before any step-b result was read):
- Two settings, same for B2 and M:
  MAIN: added position error 2 mm random per pick + 1 mm slow wander (per axis, arm and bin independent; AR(1),
        correlation time 500 picks) [A]; width and slip noise at base (0.5 mm, 1 mm) [A]; NO grip-force signal.
  BEST: perfect signals as simulated (no added position error), base width and slip noise, force included.
- Episode: severity ramps linearly from 0 to the full size over R = 200, 1,000 or 5,000 picks; camera bump: full size
  at pick 1. Horizon R + 2,400 picks. Full sizes: every tested size (swept). 300 episodes per condition.
- Each pick draws a random scene (of 84). Signals come from that scene's row at the most severe tested level not
  beyond the current severity; success is Bernoulli with the scene's outcome interpolated linearly between the two
  bracketing levels (by mm, N or friction). Healthy rows: k = 0 or 1 at random. Noise is added per pick.
- Parking: a new direction every stop of 20 picks [A]; the drawn row's arm vector is rotated from its scene's
  direction to the stop's direction (success assumed independent of direction [A]). Camera: one fixed direction.
- Picks lost = sum over picks from onset to recovery of (scene healthy success - success) + downtime / 12 s x healthy
  success. Never recovered: losses to the horizon.
- False alarms equal: B1's one alarm ARL0 = 24,000 healthy picks; each of B2's and M's n alarms ARL0 = n x 24,000,
  tuned by bisection on simulated healthy streams with the same noise and wander.
- Downtime [A]: every check 155 s; camera-to-arm correction 60 s; force restore or pad change 600 s; updating the
  stored bin pose 0 s.
- B1: Bernoulli CUSUM on failures (p0 = healthy failure rate, p1 = p0 + 0.10); on alarm every check, then the true
  cause is put right (checks assumed always right: favours B1).
- B2: CUSUM (k = 0.25 SD) per standardized signal: arm |r| up, bin |r| up, width up and down, slip up, force down
  (BEST only); plus B1's outcome CUSUM. Fixed actions: arm -> correction (label parking); bin -> correction (label
  camera; it also re-zeroes the references, so a moved bin is put right); force -> restore; slip -> pads; width or
  outcome -> every check + the true action.
- M: one CUSUM per hypothesis (cam, park, binmove, force, fric) on summed mean-shift log-likelihood ratios of the
  allowed signals (z clipped to +-5; independence assumed [A]) plus the outcome's Bernoulli LLR. Design size per
  fault: the smallest size seen in the step-b analysis at the same setting, else the largest. Alarm -> hypothesis
  with the largest excess. Position hypotheses -> correction at once; label from the last 20 picks (owner's rule):
  both arm and bin shift by the same amount -> camera; only the arm -> parking; only the bin -> bin moved (update the
  bin pose, no correction); both but different -> camera + parking. Thresholds use 3 x the SE of a 20-pick mean,
  with the wander added as a floor that averaging cannot remove.
- Right repair: the first action fixes the true fault (camera and parking one group; bin moved: bin pose update).
  Right cause: the final label equals the true cause (camera and parking separately).
- Go rule (plan section 4), at MAIN: M's mean picks lost over all fault conditions (kinds x sizes x ramps, equal
  weight; bin moved excluded) <= 0.70 x the best baseline's, and M's right-repair rate >= that baseline's - 3 points.
  BEST is reported beside it.
Dated change (2026-12-25, after the first scene of step b, before step c ran): a moved bin is NOT harmless in setup
e (the known-workspace mask uses the stored poses), so the right response is a bin-pose update (see plan).
Usage: python -m scripts.phase4.c_picks_lost
"""
import json
import math
import os
import random

import numpy as np

from scripts.phase4 import b_analysis as BA

B = "results/phase4/b_signals"
OUT = "results/phase4/c_picks_lost"
T_PICK, HORIZON_X, N_EP, STOP, TAU = 12.0, 2400, 300, 20, 500.0
ARL0 = 24000.0
DT = {"checks": 155.0, "corr": 60.0, "force": 600.0, "pads": 600.0}
RAMPS = (200, 1000, 5000)
SETTINGS = {"MAIN": {"sr": 2.0, "sw": 1.0, "wn": 1.0, "force": False},
            "BEST": {"sr": 0.0, "sw": 0.0, "wn": 1.0, "force": True}}
LEVELS = {"cam": (0.003, 0.006, 0.010, 0.017), "park": (0.003, 0.006, 0.010, 0.017),
          "force": (10.0, 5.0, 2.5, 1.0), "fric": (0.7, 0.5, round(1 / 3, 6), 0.2),
          "binmove": (0.010,), "cam+park": (0.010,)}
NOMINAL = {"cam": 0.0, "park": 0.0, "force": 20.0, "fric": 1.0, "binmove": 0.0, "cam+park": 0.0}
TRUE = {"cam": "camera", "park": "parking", "cam+park": "camera+parking", "force": "weak grip", "fric": "worn fingers",
        "binmove": "bin moved"}


# ----------------------------------------------------------------------------- data and noise
def load_tables(rows):
    scenes = sorted({(r["object"], r["ps"]) for r in rows})
    si = {s: i for i, s in enumerate(scenes)}
    T = {}
    for r in rows:   # cols: arm_x, arm_y, bin_x, bin_y (zeroed on healthy means), width, force, slip, success
        v = np.concatenate([r["vec"], [r["raw_width"], r["raw_force"], r["raw_slip"], r["succ"]]])
        T.setdefault((r["kind"], round(r["size"], 6), r["k"]), np.full((len(scenes), 8), np.nan))[si[(r["object"], r["ps"])]] = v
    park_dir = np.array([random.Random(o + str(ps)).uniform(0, 2 * math.pi) for o, ps in scenes])
    return T, scenes, park_dir


class Noise:
    """Per-stream added noise: position random error + AR(1) wander (4 axes); width, slip, force sensor noise."""

    def __init__(self, st, n, rng):
        self.st, self.rng = st, rng
        self.rho = math.exp(-1.0 / TAU)
        self.w = st["sw"] * rng.standard_normal((n, 4))

    def apply(self, A):
        st, rng = self.st, self.rng
        n = len(A)
        self.w = self.rho * self.w + math.sqrt(1 - self.rho ** 2) * st["sw"] * rng.standard_normal((n, 4))
        A = A.copy()
        A[:, 0:4] += self.w + st["sr"] * rng.standard_normal((n, 4))
        A[:, 4] += BA.BASE["width"] * st["wn"] * rng.standard_normal(n)
        A[:, 6] += BA.BASE["slip"] * st["wn"] * rng.standard_normal(n)
        A[:, 5] += BA.BASE["force"] * rng.standard_normal(n)
        return A


def healthy_stats(T, st, rng):
    H = np.concatenate([T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]])
    H = np.repeat(H, 50, 0)
    s_pos = math.hypot(st["sr"], st["sw"])
    P = H[:, 0:4] + s_pos * rng.standard_normal((len(H), 4))
    cols = {"arm": np.hypot(P[:, 0], P[:, 1]), "bin": np.hypot(P[:, 2], P[:, 3]),
            "width": H[:, 4] + BA.BASE["width"] * st["wn"] * rng.standard_normal(len(H)),
            "force": H[:, 5] + BA.BASE["force"] * rng.standard_normal(len(H)),
            "slip": H[:, 6] + BA.BASE["slip"] * st["wn"] * rng.standard_normal(len(H))}
    mu = {k: float(np.nanmean(v)) for k, v in cols.items()}
    sd = {k: float(np.nanstd(v, ddof=1)) for k, v in cols.items()}
    H0 = np.concatenate([T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]])
    sd["arm_axis"] = float(np.nanmean(np.nanstd(H0[:, 0:2], 0, ddof=1)))
    sd["bin_axis"] = float(np.nanmean(np.nanstd(H0[:, 2:4], 0, ddof=1)))
    return mu, sd, float(np.nanmean(H0[:, 7]))


def zsig(A, mu, sd, use_force):
    """Standardized signals (N, 5): arm |r|, bin |r|, width, force, slip; NaN -> 0; clipped +-5; force 0 if unused."""
    Z = np.stack([(np.hypot(A[:, 0], A[:, 1]) - mu["arm"]) / sd["arm"], (np.hypot(A[:, 2], A[:, 3]) - mu["bin"]) / sd["bin"],
                  (A[:, 4] - mu["width"]) / sd["width"], (A[:, 5] - mu["force"]) / sd["force"], (A[:, 6] - mu["slip"]) / sd["slip"]], 1)
    Z = np.clip(np.nan_to_num(Z, nan=0.0), -5, 5)
    if not use_force:
        Z[:, 3] = 0.0
    return Z


# ----------------------------------------------------------------------------- detectors
class Detectors:
    def __init__(self, kind, p0, use_force, design=None):
        self.kind, self.p0, self.p1 = kind, p0, min(p0 + 0.10, 0.99)
        if kind == "M":
            self.names = list(design)
            self.D = np.array([design[h]["delta"] for h in self.names])
            self.ph = np.array([min(design[h]["p"], 1 - p0) for h in self.names])
        elif kind == "B2":
            self.names = ["arm", "bin", "width+", "width-", "slip+", "outcome"] + (["force-"] if use_force else [])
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
            cols = {"arm": Z[:, 0] - k, "bin": Z[:, 1] - k, "width+": Z[:, 2] - k, "width-": -Z[:, 2] - k, "slip+": Z[:, 4] - k,
                    "outcome": lo, "force-": -Z[:, 3] - k}
            return np.stack([cols[n] for n in self.names], 1)
        ps = 1 - self.p0
        out = s[:, None] * np.log(self.ph[None, :] / ps) + (1 - s)[:, None] * np.log((1 - self.ph[None, :]) / (1 - ps))
        return Z @ self.D.T - 0.5 * (self.D ** 2).sum(1)[None, :] + out


def tune(det, T, st, mu, sd, n_streams=3000, Tn=3000, iters=13, seed=5):
    target = ARL0 * len(det.names)
    rng = np.random.default_rng(seed)
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]
    nz = Noise(st, n_streams, rng)
    incs = np.empty((Tn, n_streams, len(det.names)))
    for t in range(Tn):
        sc = rng.integers(0, len(H0), n_streams)
        A = np.where(rng.integers(0, 2, n_streams)[:, None] == 0, H0[sc], H1[sc])
        A = nz.apply(A)
        incs[t] = det.inc(zsig(A, mu, sd, st["force"]), A[:, 7])
    hs = []
    for a in range(len(det.names)):
        lo, hi = 0.2, 80.0
        for _ in range(iters):
            h = 0.5 * (lo + hi)
            S = np.zeros(n_streams)
            alarms = 0
            for t in range(Tn):
                S = np.maximum(0.0, S + incs[t, :, a])
                fired = S > h
                alarms += int(fired.sum())
                S[fired] = 0.0
            arl = n_streams * Tn / max(alarms, 0.5)
            lo, hi = (h, hi) if arl < target else (lo, h)
        hs.append(0.5 * (lo + hi))
    det.h = np.array(hs)
    return det


# ----------------------------------------------------------------------------- episodes
def repair(method, name, kind, arm_h, bin_h, sd, st):
    """Returns (downtime s, fixes the true fault, label, right action)."""
    pos = kind in ("cam", "park", "cam+park")
    if method == "B1" or name in ("outcome", "width+", "width-"):
        rep = {"cam": DT["corr"], "park": DT["corr"], "cam+park": DT["corr"], "force": DT["force"], "fric": DT["pads"], "binmove": 0.0}[kind]
        return DT["checks"] + rep, True, TRUE[kind], True
    if method == "B2":
        if name in ("arm", "bin"):
            return DT["corr"], pos or kind == "binmove", ("parking" if name == "arm" else "camera"), pos
        if name == "force-":
            return DT["force"], kind == "force", "weak grip", kind == "force"
        if name == "slip+":
            return DT["pads"], kind == "fric", "worn fingers", kind == "fric"
    if name in ("cam", "park", "binmove"):
        a = np.nan_to_num(np.array(arm_h[-STOP:]))
        b = np.nan_to_num(np.array(bin_h[-STOP:]))
        n = max(len(a), 1)
        se_bin = 3 * math.sqrt((sd["bin_axis"] ** 2 + st["sr"] ** 2) / n + st["sw"] ** 2)
        se_arm = 3 * math.sqrt((sd["arm_axis"] ** 2 + st["sr"] ** 2) / n + st["sw"] ** 2)
        se_diff = 3 * math.sqrt((sd["arm_axis"] ** 2 + sd["bin_axis"] ** 2 + 2 * st["sr"] ** 2) / n + 2 * st["sw"] ** 2)
        ma = np.linalg.norm(a.mean(0)) if len(a) else 0.0
        mb = np.linalg.norm(b.mean(0)) if len(b) else 0.0
        mab = np.linalg.norm((a - b).mean(0)) if len(a) else 0.0
        arm_shift, bin_shift, same = ma > se_arm, mb > se_bin, mab <= se_diff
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


def run(method, det, kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, rng):
    levels = LEVELS[kind]
    nom = NOMINAL[kind]
    vals = [nom] + list(levels)
    full_i = levels.index(full) + 1
    Hn = (R if R > 1 else 0) + HORIZON_X
    N = N_EP
    nz = Noise(st, N, rng)
    S = np.zeros((N, len(det.names)))
    active = np.ones(N, bool)
    fault_on = np.ones(N, bool)
    lost = np.zeros(N)
    first = [None] * N
    label = ["none"] * N
    stop_dir = rng.uniform(0, 2 * np.pi, N)
    arm_hist = [[] for _ in range(N)]
    bin_hist = [[] for _ in range(N)]
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]
    for i in range(Hn):
        frac = 1.0 if R <= 1 else min(1.0, (i + 1) / R)
        cur = abs(frac * (vals[full_i] - nom))
        lv = max(j for j in range(full_i + 1) if abs(vals[j] - nom) <= cur + 1e-12)
        nxt = min(lv + 1, full_i)
        w = 0.0 if nxt == lv else (cur - abs(vals[lv] - nom)) / (abs(vals[nxt] - nom) - abs(vals[lv] - nom))
        sc = rng.integers(0, len(scene_ph), N)
        hrow = np.where(rng.integers(0, 2, N)[:, None] == 0, H0[sc], H1[sc])
        row = lambda level: hrow if level == 0 else T[(kind, round(vals[level], 6), 0)][sc]
        A = np.where(fault_on[:, None], row(lv), hrow).copy()
        p_lo = np.where(fault_on, row(lv)[:, 7], hrow[:, 7])
        p_hi = np.where(fault_on, row(nxt)[:, 7], hrow[:, 7])
        s = (rng.random(N) < np.nan_to_num((1 - w) * p_lo + w * p_hi, nan=p0)).astype(float)
        A[:, 7] = s
        if kind in ("park", "cam+park"):
            if i % STOP == 0:
                stop_dir = rng.uniform(0, 2 * np.pi, N)
            dth = stop_dir - park_dir[sc]
            c, sn = np.cos(dth), np.sin(dth)
            if kind == "cam+park":   # rotate only the parking part: arm = -cam + eps, bin = -cam
                ex, ey = A[:, 0] - A[:, 2], A[:, 1] - A[:, 3]
                ax, ay = A[:, 2] + c * ex - sn * ey, A[:, 3] + sn * ex + c * ey
            else:
                ax, ay = c * A[:, 0] - sn * A[:, 1], sn * A[:, 0] + c * A[:, 1]
            A[:, 0] = np.where(fault_on, ax, A[:, 0])
            A[:, 1] = np.where(fault_on, ay, A[:, 1])
        A = nz.apply(A)
        lost += active * (scene_ph[sc] - s)
        if method == "B0":
            continue
        Z = zsig(A, mu, sd, st["force"])
        S = np.where(active[:, None], np.maximum(0.0, S + det.inc(Z, s)), 0.0)
        for e in np.nonzero(active)[0]:
            arm_hist[e].append(A[e, 0:2].copy())
            bin_hist[e].append(A[e, 2:4].copy())
            if len(arm_hist[e]) > STOP:
                arm_hist[e].pop(0)
                bin_hist[e].pop(0)
        fired = active & (S > det.h[None, :]).any(1)
        for e in np.nonzero(fired)[0]:
            name = det.names[int(np.argmax(S[e] - det.h))]
            down, fixes, lab, right = repair(method, name, kind, arm_hist[e], bin_hist[e], sd, st)
            lost[e] += down / T_PICK * float(np.mean(scene_ph))
            if first[e] is None:
                first[e] = bool(right)
            label[e] = lab
            S[e] = 0.0
            if fixes:
                fault_on[e] = False
                active[e] = False
        if not active.any():
            break
    rr = np.array([bool(x) for x in first])
    rc = np.array([lab == TRUE[kind] for lab in label])
    return {"picks_lost_mean": float(lost.mean()), "picks_lost_p95": float(np.percentile(lost, 95)),
            "recovered_share": float((~active).mean()), "right_repair": float(rr.mean()), "right_cause": float(rc.mean())}


def design_for(ana):
    design = {}
    for kind in ("cam", "park", "binmove", "force", "fric"):
        ents = ana["table"][kind]
        ch = next((e for e in ents if e["seen_by"]), ents[-1])
        allowed = set(BA.GATE_SIGS) | ({"force"} if ana["setting"]["force"] else set())
        delta = [ch[f"{s}_dprime"] if (s in allowed and np.isfinite(ch[f"{s}_dprime"])) else 0.0
                 for s in ("arm", "bin", "width", "force", "slip")]
        design[kind] = {"size": ch["size"], "delta": delta, "p": ch["success"]}
    return design


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = BA.load()
    T, scenes, park_dir = load_tables(rows)
    scene_ph = np.nanmean(np.stack([T[("healthy", 0.0, 0)][:, 7], T[("healthy", 0.0, 1)][:, 7]]), 0)
    res = {"settings": SETTINGS, "per_setting": {}}
    conds = [(k, f, R) for k in ("cam", "park", "force", "fric") for f in LEVELS[k] for R in RAMPS]
    conds += [("cam", f, 1) for f in LEVELS["cam"]] + [("cam+park", 0.010, R) for R in RAMPS] + [("binmove", 0.010, R) for R in RAMPS]
    for sname, st in SETTINGS.items():
        mu, sd, p0 = healthy_stats(T, st, np.random.default_rng(3))
        design = design_for(BA.analyse(rows, st))
        dets = {"B0": Detectors("B1", p0, st["force"])}
        for m in ("B1", "B2", "M"):
            dets[m] = tune(Detectors(m, p0, st["force"], design if m == "M" else None), T, st, mu, sd)
        cells = []
        rng = np.random.default_rng(11)
        for kind, full, R in conds:
            for m in ("B0", "B1", "B2", "M"):
                out = run(m, dets[m], kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, rng)
                out.update(method=m, kind=kind, full=full, ramp=R)
                cells.append(out)
            print(sname, kind, full, R, {c["method"]: round(c["picks_lost_mean"], 1) for c in cells[-4:]}, flush=True)
        faults = [c for c in cells if c["kind"] != "binmove"]
        mean = {m: float(np.mean([c["picks_lost_mean"] for c in faults if c["method"] == m])) for m in dets}
        rrep = {m: float(np.mean([c["right_repair"] for c in faults if c["method"] == m])) for m in dets}
        rcau = {m: float(np.mean([c["right_cause"] for c in faults if c["method"] == m])) for m in dets}
        best = min(("B0", "B1", "B2"), key=lambda m: mean[m])
        summ = {"mean_picks_lost": mean, "right_repair": rrep, "right_cause": rcau, "best_baseline": best,
                "ratio_M_to_best": mean["M"] / mean[best] if mean[best] > 0 else None,
                "go": bool(mean["M"] <= 0.70 * mean[best] and rrep["M"] >= rrep[best] - 0.03)}
        res["per_setting"][sname] = {"healthy": {"mu": mu, "sd": sd, "p0": p0}, "design_M": design,
                                     "thresholds": {m: dets[m].h.tolist() for m in dets}, "cells": cells, "summary": summ}
        json.dump(res, open(f"{OUT}/results.json", "w"), indent=1, default=float)
        print(sname, json.dumps(summ, default=float), flush=True)
    print("C_DONE", flush=True)


if __name__ == "__main__":
    main()
