"""STOPPED FOR FUTILITY by the owner on 2026-12-25; not a completed pre-registered test. The re-tune change dated
2026-12-25 below (healthy references re-estimated on the scoring half) was NOT used for any reported verdict; the
verdict uses the same-data result of the earlier code. See docs/phase4/one_day_check.md.

Step c of the one-day check (docs/phase4/plan.md sections 1, 4, 5): picks lost per fault for B0, B1, B2 and M,
then the go rule. A calculation from the step-b tables (results/phase4/b_signals/rows.jsonl); no physics.

Fixed before running; no step-c result had been seen when this version was written. Dated changes of 2026-12-25:
(owner, 4th) MAIN and BEST settings; (owner, 5th) object-level split, all tuning on one half, scoring on the other.

SETTINGS (same for B2 and M)
  MAIN: added position error 2 mm random per pick + 1 mm slow wander per axis (arm and bin independent; AR(1),
        correlation time 500 picks) [A]; width and slip noise at base (0.5 mm, 1 mm) [A]; NO grip-force signal.
  BEST: perfect signals as simulated (no added position error), base width and slip noise, force included.

SPLITS (5th change)
- The 42 objects are split into two halves of 21 with a fixed seed (split s uses seed 1000 + s); both scenes of an
  object stay in the same half. 20 splits. In each split, tune on half A and score on half B, then swap; average.
- Built from the tuning half only: M's fingerprints (design shifts and success), the healthy noise estimates used
  to standardize signals, and the alarm thresholds of ALL methods.
- The simple rivals get the same advantage from the tuning half's fault data: B1's p1 = p0 + max(0.05, median
  success drop of the four faults at their design sizes); B2's CUSUM reference per signal k = max(0.1, half the
  largest design shift in that signal's direction over the faults), 0.25 if no fault moves it.
- Thresholds: each method tuned on tuning-half healthy streams to the same false-alarm rate (union ARL0 = 24,000
  picks; each of n alarms gets n x 24,000). The actual false-alarm rate is then measured on scoring-half healthy
  streams. If the methods' rates differ by more than 20% (max/min > 1.2), the healthy references and all thresholds
  are re-tuned on the scoring half's healthy picks only, and this is recorded.
- The best rival (B0, B1 or B2) is chosen on the tuning half (episodes drawn from tuning scenes), not on scores.
- Go rule at MAIN: over the 20 splits, M's mean picks lost <= 0.70 x the chosen rival's mean; M loses fewer picks
  than the rival in at least 18 of 20 splits; M's right-repair rate >= the rival's - 3 points.
- Also reported: the same-data version (tune and score on all 84 scenes) to show the head start.

EPISODES
- Severity ramps linearly from 0 to the full size over R = 200, 1,000 or 5,000 picks; camera bump: full size at
  pick 1. Horizon R + 2,400 picks. Full sizes: every tested size. Episodes per condition: 100 per fold when scoring,
  60 per fold for the rival choice, 300 for the same-data run.
- Each pick draws a random scene of the half. Signals come from that scene's row at the most severe tested level not
  beyond the current severity; success is Bernoulli with the scene's outcome interpolated linearly between the two
  bracketing levels (by mm, N or friction). Healthy rows: k = 0 or 1 at random. Noise is added per pick.
- Parking: a new direction every stop of 20 picks [A]; the drawn row's arm vector is rotated from its scene's
  direction to the stop's direction (success assumed independent of direction [A]). Camera: one fixed direction.
- Picks lost = sum over picks from onset to recovery of (scene healthy success - success) + downtime / 12 s x healthy
  success. Never recovered: losses to the horizon. B0 (no detection) uses the exact expected value.
- Downtime [A]: every check 155 s; camera-to-arm correction 60 s; force restore or pad change 600 s; updating the
  stored bin pose 0 s.
- B1: Bernoulli CUSUM on failures; on alarm every check, then the true cause is put right (checks assumed always
  right: favours B1).
- B2: CUSUM per standardized signal: arm |r| up, bin |r| up, width up and down, slip up, force down (BEST only);
  plus B1's outcome CUSUM. Fixed actions: arm -> correction (label parking); bin -> correction (label camera; it
  re-zeroes the references, so a moved bin is put right); force -> restore; slip -> pads; width or outcome -> every
  check + the true action.
- M: one CUSUM per hypothesis (cam, park, binmove, force, fric) on summed mean-shift log-likelihood ratios of the
  allowed signals (z clipped to +-5; independence assumed [A]) plus the outcome's Bernoulli LLR. Design size per
  fault: the smallest size seen in the tuning half's step-b analysis at the same setting, else the largest. Alarm ->
  hypothesis with the largest excess. Position hypotheses -> correction at once; label from the last 20 picks
  (owner's rule): arm and bin shift by the same amount -> camera; only the arm -> parking; only the bin -> bin moved
  (update the bin pose, no correction); both but different -> camera + parking. Each test uses 3 x the SE of a
  20-pick mean, with the wander as a floor that averaging cannot remove.
- Right repair: the first action fixes the true fault (camera and parking one group; bin moved: bin-pose update).
  Right cause: the final label equals the true cause (camera and parking separately). Bin moved is outside the
  go-rule means (owner: not a fault) and reported apart. A moved bin is not harmless in setup e (3rd change).
- Position references are zeroed on the tuning half's healthy mean vectors in each fold.
- Bug fixed 2026-12-25 before any step-c run: p0 is the healthy FAILURE rate; healthy_stats had returned the success
  rate, which made B1's outcome CUSUM and M's outcome term use the wrong probabilities.
- Fixed 2026-12-25 AFTER the MAIN same-data result and splits 0-3 were seen (run stopped, all results redone):
  the halves differ in healthy picks (failure rate 0.20 vs 0.29, slip SD 11 vs 15 mm), so detectors standardized on
  the tuning half drift upward on the scoring half and no threshold can equalize false alarms (split 2: B1 1.0, B2 88,
  M 29 per 24,000 after re-tuning thresholds only). The re-tune now re-estimates the healthy references (mu, sd, p0)
  from the scoring half's healthy picks before re-tuning thresholds ("re-tune on healthy picks only"). The rival is
  now chosen before the re-tune, with the tuning half's references and thresholds only. Each fold records whether
  false alarms are within 20% after the re-tune (fa_equal_after).
- If step b's gate narrows the study, --group position or --group grip keeps only that group's conditions.
Usage: python -m scripts.phase4.c_picks_lost [--splits 20] [--settings MAIN,BEST] [--group all|position|grip]
"""
import argparse
import glob
import json
import math
import os
import random
import time

import numpy as np

from scripts.phase4 import b_analysis as BA

OUT = "results/phase4/c_picks_lost"
T_PICK, HORIZON_X, STOP, TAU = 12.0, 2400, 20, 500.0
N_SCORE, N_RIVAL, N_SAME = 100, 60, 300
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
SIGN = ("arm", "bin", "width", "force", "slip")
CONDS = ([(k, f, R) for k in ("cam", "park", "force", "fric") for f in LEVELS[k] for R in RAMPS]
         + [("cam", f, 1) for f in LEVELS["cam"]] + [("cam+park", 0.010, R) for R in RAMPS] + [("binmove", 0.010, R) for R in RAMPS])


def pace(hi=75.0, lo=70.0):
    """Owner's rule: pause at Tctl >= 75 C until < 70 C; pause on battery below 50%."""
    def tctl():
        for h in glob.glob("/sys/class/hwmon/hwmon*"):
            try:
                if open(f"{h}/name").read().strip() == "k10temp":
                    return int(open(f"{h}/temp1_input").read()) / 1000.0
            except OSError:
                pass
        return None
    t = tctl()
    if t is not None and t >= hi:
        while (tctl() or 0) >= lo:
            time.sleep(1.0)
    ac = "/sys/class/power_supply/AC/online"
    while not (os.path.exists(ac) and open(ac).read().strip() == "1"):
        caps = glob.glob("/sys/class/power_supply/BAT*/capacity")
        if not caps or int(open(caps[0]).read().strip()) >= 50:
            break
        time.sleep(15.0)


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


def healthy_stats(T, st, idx, rng):
    H0 = np.concatenate([T[("healthy", 0.0, 0)][idx], T[("healthy", 0.0, 1)][idx]])
    H = np.repeat(H0, 50, 0)
    s_pos = math.hypot(st["sr"], st["sw"])
    P = H[:, 0:4] + s_pos * rng.standard_normal((len(H), 4))
    cols = {"arm": np.hypot(P[:, 0], P[:, 1]), "bin": np.hypot(P[:, 2], P[:, 3]),
            "width": H[:, 4] + BA.BASE["width"] * st["wn"] * rng.standard_normal(len(H)),
            "force": H[:, 5] + BA.BASE["force"] * rng.standard_normal(len(H)),
            "slip": H[:, 6] + BA.BASE["slip"] * st["wn"] * rng.standard_normal(len(H))}
    mu = {k: float(np.nanmean(v)) for k, v in cols.items()}
    sd = {k: float(np.nanstd(v, ddof=1)) for k, v in cols.items()}
    sd["arm_axis"] = float(np.nanmean(np.nanstd(H0[:, 0:2], 0, ddof=1)))
    sd["bin_axis"] = float(np.nanmean(np.nanstd(H0[:, 2:4], 0, ddof=1)))
    return mu, sd, 1.0 - float(np.nanmean(H0[:, 7]))   # p0 = healthy FAILURE rate (column 7 is success)


def zsig(A, mu, sd, use_force):
    Z = np.stack([(np.hypot(A[:, 0], A[:, 1]) - mu["arm"]) / sd["arm"], (np.hypot(A[:, 2], A[:, 3]) - mu["bin"]) / sd["bin"],
                  (A[:, 4] - mu["width"]) / sd["width"], (A[:, 5] - mu["force"]) / sd["force"], (A[:, 6] - mu["slip"]) / sd["slip"]], 1)
    Z = np.clip(np.nan_to_num(Z, nan=0.0), -5, 5)
    if not use_force:
        Z[:, 3] = 0.0
    return Z


# ----------------------------------------------------------------------------- tuning-half design
def design_from(ana):
    """M's fingerprints, B1's p1 shift and B2's references, all from one half's step-b analysis."""
    st = ana["setting"]
    allowed = set(BA.GATE_SIGS) | ({"force"} if st["force"] else set())
    design, drops = {}, []
    for kind in ("cam", "park", "binmove", "force", "fric"):
        ents = ana["table"][kind]
        ch = next((e for e in ents if e["seen_by"]), ents[-1])
        delta = [ch[f"{s}_dprime"] if (s in allowed and np.isfinite(ch[f"{s}_dprime"])) else 0.0 for s in SIGN]
        design[kind] = {"size": ch["size"], "delta": delta, "p": ch["success"]}
        if kind != "binmove":
            drops.append(ch["drop"])
    D = np.array([design[k]["delta"] for k in ("cam", "park", "binmove", "force", "fric")])
    def ref(col, sign):
        m = float(np.max(sign * D[:, col]))
        return max(0.1, 0.5 * m) if m > 0 else 0.25
    b2k = {"arm": ref(0, 1), "bin": ref(1, 1), "width+": ref(2, 1), "width-": ref(2, -1), "slip+": ref(4, 1), "force-": ref(3, -1)}
    return design, max(0.05, float(np.median(drops))), b2k


class Detectors:
    def __init__(self, kind, p0, use_force, design=None, p1_shift=0.10, b2k=None):
        self.kind, self.p0, self.p1 = kind, p0, min(p0 + p1_shift, 0.99)
        self.b2k = b2k or {}
        if kind == "M":
            self.names = list(design)
            self.D = np.array([design[h]["delta"] for h in self.names])
            self.ph = np.array([min(max(design[h]["p"], 0.01), 1 - p0) for h in self.names])   # success under h, <= healthy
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
            k = self.b2k
            cols = {"arm": Z[:, 0] - k["arm"], "bin": Z[:, 1] - k["bin"], "width+": Z[:, 2] - k["width+"],
                    "width-": -Z[:, 2] - k["width-"], "slip+": Z[:, 4] - k["slip+"], "outcome": lo, "force-": -Z[:, 3] - k["force-"]}
            return np.stack([cols[n] for n in self.names], 1)
        ps = 1 - self.p0
        out = s[:, None] * np.log(self.ph[None, :] / ps) + (1 - s)[:, None] * np.log((1 - self.ph[None, :]) / (1 - ps))
        return Z @ self.D.T - 0.5 * (self.D ** 2).sum(1)[None, :] + out


def healthy_incs(det, T, st, mu, sd, idx, n_streams, Tn, seed):
    rng = np.random.default_rng(seed)
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]
    nz = Noise(st, n_streams, rng)
    incs = np.empty((Tn, n_streams, len(det.names)))
    for t in range(Tn):
        sc = rng.choice(idx, n_streams)
        A = np.where(rng.integers(0, 2, n_streams)[:, None] == 0, H0[sc], H1[sc])
        A = nz.apply(A)
        incs[t] = det.inc(zsig(A, mu, sd, st["force"]), A[:, 7])
    return incs


def tune(det, incs, iters=13):
    target = ARL0 * len(det.names)
    Tn, n = incs.shape[:2]
    hs = []
    for a in range(len(det.names)):
        lo, hi = 0.2, 80.0
        for _ in range(iters):
            h = 0.5 * (lo + hi)
            S = np.zeros(n)
            alarms = 0
            for t in range(Tn):
                S = np.maximum(0.0, S + incs[t, :, a])
                fired = S > h
                alarms += int(fired.sum())
                S[fired] = 0.0
            arl = n * Tn / max(alarms, 0.5)
            lo, hi = (h, hi) if arl < target else (lo, h)
        hs.append(0.5 * (lo + hi))
    det.h = np.array(hs)
    return det


def fa_rate(det, incs):
    """Union false alarms per 24,000 healthy picks."""
    Tn, n = incs.shape[:2]
    S = np.zeros((n, len(det.names)))
    alarms = 0
    for t in range(Tn):
        S = np.maximum(0.0, S + incs[t])
        fired = (S > det.h[None, :]).any(1)
        alarms += int(fired.sum())
        S[fired] = 0.0
    return alarms / (n * Tn) * ARL0


# ----------------------------------------------------------------------------- episodes
def repair(method, name, kind, a, b, sd, st):
    """Returns (downtime s, fixes the true fault, label, right action). a, b: last <= 20 arm and bin vectors."""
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
        n = max(len(a), 1)
        se_bin = 3 * math.sqrt((sd["bin_axis"] ** 2 + st["sr"] ** 2) / n + st["sw"] ** 2)
        se_arm = 3 * math.sqrt((sd["arm_axis"] ** 2 + st["sr"] ** 2) / n + st["sw"] ** 2)
        se_diff = 3 * math.sqrt((sd["arm_axis"] ** 2 + sd["bin_axis"] ** 2 + 2 * st["sr"] ** 2) / n + 2 * st["sw"] ** 2)
        a, b = np.nan_to_num(a), np.nan_to_num(b)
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


def schedule(kind, full, R):
    """Per pick: (level index, next level index, weight) and the horizon."""
    vals = [NOMINAL[kind]] + list(LEVELS[kind])
    nom = vals[0]
    full_i = LEVELS[kind].index(full) + 1
    Hn = (R if R > 1 else 0) + HORIZON_X
    out = []
    for i in range(Hn):
        frac = 1.0 if R <= 1 else min(1.0, (i + 1) / R)
        cur = abs(frac * (vals[full_i] - nom))
        lv = max(j for j in range(full_i + 1) if abs(vals[j] - nom) <= cur + 1e-12)
        nxt = min(lv + 1, full_i)
        w = 0.0 if nxt == lv else (cur - abs(vals[lv] - nom)) / (abs(vals[nxt] - nom) - abs(vals[lv] - nom))
        out.append((lv, nxt, w))
    return vals, out


def b0_expected(kind, full, R, T, idx, scene_ph):
    vals, sch = schedule(kind, full, R)
    H = np.nanmean(np.stack([T[("healthy", 0.0, 0)][idx, 7], T[("healthy", 0.0, 1)][idx, 7]]), 0)
    lev = lambda L: H if L == 0 else T[(kind, round(vals[L], 6), 0)][idx, 7]
    ph = float(np.mean(scene_ph[idx]))
    return float(sum(ph - np.nanmean((1 - w) * lev(lv) + w * lev(nx)) for lv, nx, w in sch))


def run(method, det, kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, idx, N, rng):
    vals, sch = schedule(kind, full, R)
    nz = Noise(st, N, rng)
    S = np.zeros((N, len(det.names)))
    active = np.ones(N, bool)
    lost = np.zeros(N)
    first = np.zeros(N, bool)
    acted = np.zeros(N, bool)
    label = ["none"] * N
    stop_dir = rng.uniform(0, 2 * np.pi, N)
    abuf = np.zeros((N, STOP, 4))
    cnt = np.zeros(N, int)
    H0, H1 = T[("healthy", 0.0, 0)], T[("healthy", 0.0, 1)]
    ph_mean = float(np.mean(scene_ph[idx]))
    for i, (lv, nxt, w) in enumerate(sch):
        sc = rng.choice(idx, N)
        hrow = np.where(rng.integers(0, 2, N)[:, None] == 0, H0[sc], H1[sc])
        row = (lambda L: hrow if L == 0 else T[(kind, round(vals[L], 6), 0)][sc])
        A = row(lv).copy()
        s = (rng.random(N) < np.nan_to_num((1 - w) * row(lv)[:, 7] + w * row(nxt)[:, 7], nan=1 - p0)).astype(float)
        A[:, 7] = s
        if kind in ("park", "cam+park"):
            if i % STOP == 0:
                stop_dir = rng.uniform(0, 2 * np.pi, N)
            dth = stop_dir - park_dir[sc]
            c, sn = np.cos(dth), np.sin(dth)
            if kind == "cam+park":
                ex, ey = A[:, 0] - A[:, 2], A[:, 1] - A[:, 3]
                A[:, 0], A[:, 1] = A[:, 2] + c * ex - sn * ey, A[:, 3] + sn * ex + c * ey
            else:
                A[:, 0], A[:, 1] = c * A[:, 0] - sn * A[:, 1], sn * A[:, 0] + c * A[:, 1]
        A = nz.apply(A)
        lost += active * (scene_ph[sc] - s)
        S = np.where(active[:, None], np.maximum(0.0, S + det.inc(zsig(A, mu, sd, st["force"]), s)), 0.0)
        abuf[:, i % STOP] = A[:, 0:4]
        cnt = np.minimum(cnt + 1, STOP)
        fired = active & (S > det.h[None, :]).any(1)
        for e in np.nonzero(fired)[0]:
            name = det.names[int(np.argmax(S[e] - det.h))]
            buf = abuf[e, :cnt[e]]
            down, fixes, lab, right = repair(method, name, kind, buf[:, 0:2], buf[:, 2:4], sd, st)
            lost[e] += down / T_PICK * ph_mean
            if not acted[e]:
                first[e], acted[e] = bool(right), True
            label[e] = lab
            S[e] = 0.0
            if fixes:
                active[e] = False
        if not active.any():
            break
    rc = np.array([lab == TRUE[kind] for lab in label])
    return {"picks_lost": float(lost.mean()), "recovered": float((~active).mean()), "right_repair": float(first.mean()),
            "right_cause": float(rc.mean())}


# ----------------------------------------------------------------------------- one fold
def recentre(T, tune_rows, tune_idx):
    """Position references zeroed on the TUNING half's healthy mean vectors (commissioning), for T and the rows."""
    H = np.concatenate([T[("healthy", 0.0, 0)][tune_idx], T[("healthy", 0.0, 1)][tune_idx]])
    bias = np.nanmean(H[:, 0:4], 0)
    Tf = {}
    for k, v in T.items():
        v = v.copy()
        v[:, 0:4] -= bias
        Tf[k] = v
    rf = [dict(r, vec=r["vec"] - bias) for r in tune_rows]
    return Tf, rf


def fold(rows, T, park_dir, scene_ph, st, tune_idx, score_idx, tune_rows, seed, n_score, conds=CONDS, rival_choice=True):
    rng = np.random.default_rng(seed)
    T, tune_rows = recentre(T, tune_rows, tune_idx)
    mu, sd, p0 = healthy_stats(T, st, tune_idx, rng)
    design, p1_shift, b2k = design_from(BA.analyse(tune_rows, st))

    def make(p0_):
        return {"B1": Detectors("B1", p0_, st["force"], p1_shift=p1_shift),
                "B2": Detectors("B2", p0_, st["force"], p1_shift=p1_shift, b2k=b2k),
                "M": Detectors("M", p0_, st["force"], design=design, p1_shift=p1_shift)}
    dets = make(p0)
    for m, d in dets.items():
        tune(d, healthy_incs(d, T, st, mu, sd, tune_idx, 2000, 2500, seed + 1))
    out = {"p1_shift": p1_shift, "b2k": b2k, "design": {k: v["size"] for k, v in design.items()}}
    if rival_choice:   # best rival on the tuning half, with the tuning half's references and thresholds
        tl = {"B0": [], "B1": [], "B2": []}
        for kind, full, R in conds:
            if kind == "binmove":
                continue
            tl["B0"].append(b0_expected(kind, full, R, T, tune_idx, scene_ph))
            for m in ("B1", "B2"):
                tl[m].append(run(m, dets[m], kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, tune_idx, N_RIVAL, rng)["picks_lost"])
        out["tuning_half_mean"] = {m: float(np.mean(v)) for m, v in tl.items()}
        out["rival"] = min(tl, key=lambda m: np.mean(tl[m]))
    fa = {m: fa_rate(d, healthy_incs(d, T, st, mu, sd, score_idx, 2000, 2500, seed + 2)) for m, d in dets.items()}
    adjusted = bool(max(fa.values()) > 1.2 * max(min(fa.values()), 1e-9))
    if adjusted:   # re-tune on the scoring half's healthy picks only: healthy references (mu, sd, p0), then thresholds
        mu, sd, p0 = healthy_stats(T, st, score_idx, rng)
        dets = make(p0)
        for m, d in dets.items():
            tune(d, healthy_incs(d, T, st, mu, sd, score_idx, 2000, 2500, seed + 3))
        fa_after = {m: fa_rate(d, healthy_incs(d, T, st, mu, sd, score_idx, 2000, 2500, seed + 4)) for m, d in dets.items()}
    else:
        fa_after = fa
    out.update(fa_per_24000_scoring=fa, fa_adjusted=adjusted, fa_after=fa_after,
               fa_equal_after=bool(max(fa_after.values()) <= 1.2 * max(min(fa_after.values()), 1e-9)))
    cells = []
    for kind, full, R in conds:
        pace()
        b0 = b0_expected(kind, full, R, T, score_idx, scene_ph)
        cells.append({"method": "B0", "kind": kind, "full": full, "ramp": R, "picks_lost": b0, "recovered": 0.0,
                      "right_repair": float(kind == "binmove" and False), "right_cause": 0.0})
        for m in ("B1", "B2", "M"):
            c = run(m, dets[m], kind, full, R, T, st, mu, sd, p0, scene_ph, park_dir, score_idx, n_score, rng)
            c.update(method=m, kind=kind, full=full, ramp=R)
            cells.append(c)
    out["cells"] = cells
    faults = [c for c in cells if c["kind"] != "binmove"]
    out["mean"] = {m: float(np.mean([c["picks_lost"] for c in faults if c["method"] == m])) for m in ("B0", "B1", "B2", "M")}
    out["right_repair"] = {m: float(np.mean([c["right_repair"] for c in faults if c["method"] == m])) for m in ("B0", "B1", "B2", "M")}
    out["right_cause"] = {m: float(np.mean([c["right_cause"] for c in faults if c["method"] == m])) for m in ("B0", "B1", "B2", "M")}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", type=int, default=20)
    ap.add_argument("--settings", default="MAIN,BEST")
    ap.add_argument("--group", default="all", choices=("all", "position", "grip"),
                    help="narrowed study after step b's gate: position (cam, park, cam+park, binmove) or grip (force, fric)")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    rows = BA.load()
    T, scenes, park_dir = load_tables(rows)
    scene_ph = np.nanmean(np.stack([T[("healthy", 0.0, 0)][:, 7], T[("healthy", 0.0, 1)][:, 7]]), 0)
    objs = sorted({o for o, _ in scenes})
    keep = {"all": None, "position": ("cam", "park", "cam+park", "binmove"), "grip": ("force", "fric")}[a.group]
    conds = [c for c in CONDS if keep is None or c[0] in keep]
    res_path = f"{OUT}/results_{a.group}.json"
    res = json.load(open(res_path)) if os.path.exists(res_path) else {"settings": SETTINGS, "per_setting": {}}
    for sname in a.settings.split(","):
        st = SETTINGS[sname]
        ps = res["per_setting"].setdefault(sname, {"splits": []})
        all_idx = np.arange(len(scenes))
        if "same_data" not in ps:
            t0 = time.time()
            sd_out = fold(rows, T, park_dir, scene_ph, st, all_idx, all_idx, rows, 99, N_SAME, conds=conds, rival_choice=True)
            ps["same_data"] = {k: sd_out[k] for k in ("mean", "right_repair", "right_cause", "rival", "tuning_half_mean", "fa_per_24000_scoring")}
            json.dump(res, open(res_path, "w"), indent=1, default=float)
            print(sname, "same-data", json.dumps(ps["same_data"]["mean"]), f"{time.time() - t0:.0f}s", flush=True)
        for s in range(len(ps["splits"]), a.splits):
            t0 = time.time()
            perm = np.random.default_rng(1000 + s).permutation(len(objs))
            half = {objs[j] for j in perm[: len(objs) // 2]}
            ia = np.array([i for i, (o, _) in enumerate(scenes) if o in half])
            ib = np.array([i for i, (o, _) in enumerate(scenes) if o not in half])
            ra = [r for r in rows if r["object"] in half]
            rb = [r for r in rows if r["object"] not in half]
            f1 = fold(rows, T, park_dir, scene_ph, st, ia, ib, ra, 10 * s + 1, N_SCORE, conds=conds)
            f2 = fold(rows, T, park_dir, scene_ph, st, ib, ia, rb, 10 * s + 2, N_SCORE, conds=conds)
            sp = {"split": s, "folds": [{k: f[k] for k in f if k != "cells"} for f in (f1, f2)],
                  "cells": [f1["cells"], f2["cells"]]}
            sp["M"] = float(np.mean([f1["mean"]["M"], f2["mean"]["M"]]))
            sp["rival"] = float(np.mean([f1["mean"][f1["rival"]], f2["mean"][f2["rival"]]]))
            sp["rr_M"] = float(np.mean([f1["right_repair"]["M"], f2["right_repair"]["M"]]))
            sp["rr_rival"] = float(np.mean([f1["right_repair"][f1["rival"]], f2["right_repair"][f2["rival"]]]))
            ps["splits"].append(sp)
            json.dump(res, open(res_path, "w"), indent=1, default=float)
            print(sname, "split", s, f"M {sp['M']:.1f} rival {sp['rival']:.1f} ({f1['rival']},{f2['rival']})",
                  f"FA {f1['fa_per_24000_scoring']} adj {f1['fa_adjusted']},{f2['fa_adjusted']}", f"{time.time() - t0:.0f}s", flush=True)
        sp = ps["splits"]
        if len(sp) >= a.splits:
            Mm, Rm = float(np.mean([x["M"] for x in sp])), float(np.mean([x["rival"] for x in sp]))
            wins = int(sum(x["M"] < x["rival"] for x in sp))
            rrM, rrR = float(np.mean([x["rr_M"] for x in sp])), float(np.mean([x["rr_rival"] for x in sp]))
            ps["summary"] = {"M_mean": Mm, "rival_mean": Rm, "ratio": Mm / Rm if Rm > 0 else None, "M_better_splits": wins,
                             "rr_M": rrM, "rr_rival": rrR, "n_splits": len(sp),
                             "go": bool(Mm <= 0.70 * Rm and wins >= 18 and rrM >= rrR - 0.03)}
            json.dump(res, open(res_path, "w"), indent=1, default=float)
            print(sname, "SUMMARY", json.dumps(ps["summary"]), flush=True)
    print("C_DONE", flush=True)


if __name__ == "__main__":
    main()
