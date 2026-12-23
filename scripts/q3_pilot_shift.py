"""Q3: analysis of the Step 3 pilot (pre-registration v0.4 §2, §6, §7 and addenda).

Reads the trial rows written by scripts/q3_pilot_tree.py and produces the
pre-registered Step 3 outputs:
  trial level  H1 (TOST, GR-ConvNet margin 0.11; GG-CNN2 0.07 secondary); the
               retry decomposition (scene difficulty vs the failure itself);
               option contrasts from the same saved states (exact McNemar and
               bootstrap intervals); moved / unmoved failures; failure types;
               measured durations; the hand-placed grasp after failures; per object
  shift level  per robot profile, primary scenario: selection of R, O, E_after,
               E_all on the selection placements and tuning shift seeds
               (guardrails, 1 s p95 latency limit); evaluation on the evaluation
               placements and seeds; closed-form check (0.5%); cond bootstrap
               (B = 50,000; simulator with B = 500 if the check fails); v1 full
               bootstrap (B = 2000); the 4-test gate family and H2 with the
               coverage correction and Holm step-down; conservative checks;
               break-even e* for (a) and (b) at 3% and 8%; edge requests per
               delivered item; the gate decision
  secondary    R baselines (none, H, LLL, HLH); mask radius 10 / 30 mm; Phase 1
               durations; end-of-aisle, two APs, NIST channels, 4.5 h shift;
               the gate at the measured hand-placed rate if below 0.975;
               clutter direction check

Choices fixed here, before any pilot result is opened (recorded in the addendum
that carries this file's commit):
  - 'error' rows count as lost (no retry) and are reported
  - a reachable node without trials (should not occur) takes the scene's
    first-attempt rates of the same network, and is reported
  - closed-form GPU terms per policy come from the simulator run of that
    policy (see sim/scene_tree.py); break-even and the full bootstrap select
    with the closed form, using GPU terms from the selection run
  - the conservative comparator is the best R on the evaluation half under the
    same rule as the selection (HHH guardrail, latency limit)
  - clutter direction check: the policies selected on single objects,
    evaluated on the 30 clutter scenes; re-selection within clutter is exploratory
Owner's decisions of Addendum 5 (2026-12-23):
  - O measured (option O = GR-ConvNet on JPEG-20 depth, node 52): offloaded first
    attempts use O's rows; offloaded attempts 2-3 use H's node minus the pooled
    first-attempt penalty max(0, H - O) of the same half, spread over the failure
    types in proportion to the node's own failure shares; after an O failure the
    item continues from H's failure state; the penalty is re-estimated in every
    bootstrap replicate (scene values of the policies that depend on it are
    interpolated on an 81-point penalty grid); sensitivity with O = H and with
    O = H - 0.017; a pass that changes between the three versions is flagged
  - E_after includes the first attempt offloaded (O) for R sequences that start with H
  - closed-form check against the simulator on 300 extra shift seeds (5000-5299)
  - hand-placed grasp on the initial scene (node 53); if below 0.975, gate (b) is
    also reported with the edge model's first attempt at that rate
  - repeat failures by distance moved (< 5, 5-20, > 20 mm), no conclusion below 30
  - edge requests count edge-model calls only; O uploads are reported separately

Usage:
  python -m scripts.q3_pilot_shift --trials results/q3-pilot/trials --out results/q3-analysis-<hash>
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import time
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy.stats import binomtest, norm

from sim.params import RadioParams, with_values
from sim.radio import NIST_SITES_5G
from sim.scene_tree import (A2, FAIL_TYPES, OUT_TYPES, ROBOT_OPTS, TreeData, TreePolicy, abandonment, e_after_family,
                            e_all_family, find, gpu_terms_from_sim, GpuTerms, items_from_means, latency_p95,
                            o_family, policy_means, radio_summary, r_family, scene_values, shift_success, simulate_tree,
                            uses_offload_after_first)
from sim.shift import make_scenario, make_world
from scripts.q2_power import cool_down

SEL_PS, EVAL_PS = tuple(range(2000, 2005)), tuple(range(2005, 2010))
TUNE_SHIFT, EVAL_SHIFT = tuple(range(0, 30)), tuple(range(1000, 1030))
OUTCOMES = ("success",) + OUT_TYPES
DELTA = {"H": 0.11, "L": 0.07}
ALPHA, CORR = 0.05, 0.5            # coverage correction: bounds read at alpha/2 (§7)
A1 = CORR * ALPHA / 2              # one-sided level of a single corrected 95% bound
GUARD, LAT_LIMIT, CF_TOL = 0.01, 1.0, 0.005
TARGETS = (0.03, 0.08)
E_CEIL = 0.975
BOOT_B, FULL_B, SIM_B = 50_000, 2000, 500
BOOT_SEED = 20261222
EDGE_GRID = np.round(np.arange(0.0, 1.0001, 0.01), 2)
EXTRA_SHIFT = tuple(range(5000, 5300))       # closed-form check against the simulator's expectation (option, see --cf-check)
R_BASELINES = {"HHH": "H-H-H", "none": None, "H": "H", "LLL": "L-L-L", "HLH": "H-L-H"}
O_MODES = ("measured", "equal", "minus")    # Addendum 5 item 3: measured O; sensitivity O = H and O = H - 1.7 points
O_PHASE1 = 0.017                            # Phase 1's measured GR-ConvNet minus GR-ConvNet-on-JPEG-20 (90/120 vs 92/120)
MOVE_BINS = ((0.0, 5.0, "under 5 mm"), (5.0, 20.0, "5-20 mm"), (20.0, np.inf, "over 20 mm"))   # Addendum 5 item 6
MIN_GROUP = 30                              # no conclusion from a movement group with fewer failures


# ================================================================== loading

def prepare(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["placement_seed"] = df.placement_seed.astype(int)
    df["hist_len"] = df.history.apply(len)
    df["h0"] = df.history.apply(lambda h: h[0] if len(h) > 0 else None)
    df["h1"] = df.history.apply(lambda h: h[1] if len(h) > 1 else None)
    df["otype"] = df.outcome.replace({"error": "lost"})
    return df


def load_rows(trial_dir: str, kind: str = "pilot") -> pd.DataFrame:
    rows = []
    for fn in sorted(glob.glob(os.path.join(trial_dir, "*.jsonl"))):
        with open(fn) as f:
            for ln in f:
                r = json.loads(ln)
                if "outcome" in r and r.get("kind") == kind:
                    rows.append(r)
    if not rows:
        return pd.DataFrame()
    return prepare(pd.DataFrame(rows))


def duration_model(df: pd.DataFrame, mode: str = "measured"):
    """§3 item 4: success 12 s and full motion; a failure of type x costs 12 s x median(x) / median(success),
    and its arm-moving time is scaled by the same factor. Types: aborted at the lift (not_lifted);
    lifted then dropped (dropped_in_bin_a and lost, pooled); timeout. mode 'phase1': every failure 12 s."""
    keys = ("success",) + OUT_TYPES
    if mode == "phase1":
        t = {k: 12.0 for k in keys}
        return t, dict(t), {}
    ok = df[df.outcome == "success"]
    med = float(ok.duration_s.median())
    sc = 12.0 / med
    groups = {"not_lifted": ["not_lifted"], "dropped_in_bin_a": ["dropped_in_bin_a", "lost"],
              "lost": ["dropped_in_bin_a", "lost"], "timeout": ["timeout"]}
    t, mv, info = {"success": 12.0}, {"success": 12.0}, {"success_median_s": med, "scale": sc}
    for k, g in groups.items():
        x = df[df.outcome.isin(g)]
        t[k] = float(x.duration_s.median()) * sc if len(x) else 12.0
        mv[k] = float(x.moving_s.median()) * sc if len(x) else 12.0
        info[k] = {"n": int(len(x)), "median_duration_s": float(x.duration_s.median()) if len(x) else None,
                   "median_moving_s": float(x.moving_s.median()) if len(x) else None}
    info["success"] = {"n": int(len(ok)), "median_duration_s": med, "median_moving_s": float(ok.moving_s.median())}
    return t, mv, info


def _probs(g: pd.DataFrame) -> np.ndarray:
    return np.array([(g.otype == o).mean() for o in OUTCOMES])


def build_tree(df: pd.DataFrame, durations: str = "measured", o_delta: float = 0.0, dur_from: pd.DataFrame = None):
    """Node estimates per scene. dur_from: rows used for the duration model (default df)."""
    scenes = sorted({(o, int(p)) for o, p in zip(df.object, df.placement_seed)})
    S = len(scenes)
    six = {s: i for i, s in enumerate(scenes)}
    p1 = np.full((S, 2, 5), np.nan)
    p2 = np.full((S, 2, len(ROBOT_OPTS), 5), np.nan)
    p3 = np.full((S, 2, 4, 4, 5), np.nan)
    n1, n2, n3 = np.zeros(p1.shape[:2]), np.zeros(p2.shape[:3]), np.zeros(p3.shape[:4])
    p1o, n1o = np.full((S, 5), np.nan), np.zeros(S)
    for (obj, ps, hl, h0, h1, opt), g in df.groupby(["object", "placement_seed", "hist_len", "h0", "h1", "option"],
                                                    dropna=False):
        s = six[(obj, int(ps))]
        if hl == 0 and opt in ("H", "L"):
            m = 0 if opt == "H" else 1
            p1[s, m], n1[s, m] = _probs(g), len(g)
        elif hl == 0 and opt == "O":
            p1o[s], n1o[s] = _probs(g), len(g)
        elif hl == 1 and opt in ROBOT_OPTS:
            m, k = (0 if h0 == "H" else 1), ROBOT_OPTS.index(opt)
            p2[s, m, k], n2[s, m, k] = _probs(g), len(g)
        elif hl == 2 and opt in A2 and h1 in A2:
            m, i, j = (0 if h0 == "H" else 1), A2.index(h1), A2.index(opt)
            p3[s, m, i, j], n3[s, m, i, j] = _probs(g), len(g)
    missing = []
    for s in range(S):
        for m in range(2):
            if np.isnan(p1[s, m]).any():
                missing.append((scenes[s], "first", m))
                p1[s, m] = [0.0, 1.0, 0.0, 0.0, 0.0]
            retri = p1[s, m, 2:].sum() > 0
            for k in range(len(ROBOT_OPTS)):
                if np.isnan(p2[s, m, k]).any():
                    if retri and k < 4:
                        missing.append((scenes[s], "attempt2", m, ROBOT_OPTS[k]))
                    p2[s, m, k] = p1[s, 0 if ROBOT_OPTS[k][0] in "Ho" else 1]
            for i in range(4):
                for j in range(4):
                    if np.isnan(p3[s, m, i, j]).any():
                        if retri and n2[s, m, i] > 0 and p2[s, m, i, 2:].sum() > 0:
                            missing.append((scenes[s], "attempt3", m, A2[i], A2[j]))
                        p3[s, m, i, j] = p1[s, 0 if A2[j][0] == "H" else 1]
        if np.isnan(p1o[s]).any():                   # no O trial on this scene (should not occur): O = H here
            missing.append((scenes[s], "first", "O"))
            p1o[s] = p1[s, 0]
    t, mv, info = duration_model(df if dur_from is None else dur_from, durations)
    robot = df[~df.option.isin(["oracle", "O"])]     # on-robot networks only
    fails = robot[robot.otype != "success"]
    mix = np.array([(fails.otype == o).sum() for o in OUT_TYPES], float)
    td = TreeData(scenes, p1, p2, p3, n1, n2, n3, t, mv, mix, o_delta, p1o, n1o)
    return td, missing, info


# ================================================================== the offload path O (Addendum 5 item 3)

def o_penalty(td: TreeData, W=None) -> np.ndarray:
    """max(0, pooled first-attempt success H - O) under scene weights W (B, S); (B,). The owner's
    d = min(0, O - H) is minus this. Scenes without O trials are left out."""
    S = len(td.scenes)
    W = np.full((1, S), 1.0 / S) if W is None else np.atleast_2d(W)
    have = (td.n1o > 0).astype(float)
    diff = (td.p1[:, 0, 0] - td.p1o[:, 0]) * have
    return np.maximum(0.0, (W @ diff) / np.maximum(W @ have, 1e-300))


def with_o(td: TreeData, mode: str = "measured") -> TreeData:
    """measured: O's own first-attempt rows, attempts 2-3 at H minus the pooled penalty (point estimate);
    equal: O = H everywhere; minus: O = H - 1.7 points at every offloaded attempt (sensitivity)."""
    if mode in ("measured", "measured_fixed"):          # measured_fixed: penalty not resampled (tests only)
        return replace(td, o_delta=float(o_penalty(td)[0]))
    if mode == "equal":
        return replace(td, p1o=td.p1[:, 0].copy(), o_delta=0.0)
    if mode == "minus":
        return replace(td, p1o=shift_success(td.p1[:, 0], O_PHASE1, td.pooled_fail_mix), o_delta=O_PHASE1)
    raise ValueError(mode)


def o_summary(td: TreeData) -> dict:
    have = td.n1o > 0
    return {"scenes_with_O": int(have.sum()), "O_first": float(td.p1o[have, 0].mean()) if have.any() else None,
            "H_first": float(td.p1[have, 0, 0].mean()) if have.any() else None, "penalty_used": float(td.o_delta)}


class OGrid:
    """Scene values of the policies whose value depends on o_delta (offloaded attempts 2-3), on a grid of
    penalties, so each bootstrap replicate can use its own resampled penalty (linear interpolation)."""

    def __init__(self, scn, td, pols, cols, edge_e, rs, d_hat):
        self.cols = list(cols)
        top = max(0.10, min(1.0, 2.5 * d_hat + 0.05))
        self.grid = np.linspace(0.0, top, 81)
        self.V = None
        if self.cols:
            sub = [pols[c] for c in self.cols]
            self.V = np.stack([scene_values(scn, replace(td, o_delta=float(g)), sub, edge_e, rs) for g in self.grid])
        self.beyond = 0

    def means(self, W, V, d):
        """(B, P, 6) weighted means of V (S, P, 6), with the O-dependent columns at penalty d (B,)."""
        M = np.einsum("bs,spk->bpk", W, V)
        if not self.cols:
            return M
        g = self.grid
        self.beyond += int((d > g[-1]).sum())
        dc = np.clip(d, g[0], g[-1])
        k = np.clip(np.searchsorted(g, dc, side="right") - 1, 0, len(g) - 2)
        f = (dc - g[k]) / (g[k + 1] - g[k])
        cols = np.array(self.cols)
        for kk in np.unique(k):
            rows = np.nonzero(k == kk)[0]
            lo = np.einsum("bs,spk->bpk", W[rows], self.V[kk])
            hi = np.einsum("bs,spk->bpk", W[rows], self.V[kk + 1])
            ff = f[rows][:, None, None]
            M[np.ix_(rows, cols)] = (1 - ff) * lo + ff * hi
        return M


def split(df):
    return df[df.placement_seed.isin(SEL_PS)], df[df.placement_seed.isin(EVAL_PS)]


# ================================================================== bootstrap weights

def two_stage_weights(rng, scene_obj: np.ndarray, B: int) -> np.ndarray:
    """(B, S) normalised weights: objects with replacement, then each picked object's scenes with
    replacement. An object picked c times contributes c*n_k uniform draws over its n_k scenes."""
    scene_obj = np.asarray(scene_obj)
    K = int(scene_obj.max()) + 1
    W = np.zeros((B, len(scene_obj)))
    c = rng.multinomial(K, np.full(K, 1.0 / K), size=B)
    for k in range(K):
        mem = np.nonzero(scene_obj == k)[0]
        n = len(mem)
        if n:
            W[:, mem] = rng.multinomial(c[:, k] * n, np.full(n, 1.0 / n))
    return W / W.sum(1, keepdims=True)


# ================================================================== H1 and the retry decomposition

def scene_stats(df: pd.DataFrame, m: str):
    scenes = sorted({(o, int(p)) for o, p in zip(df.object, df.placement_seed)})
    ix = {s: i for i, s in enumerate(scenes)}
    S = len(scenes)
    k, n = np.zeros(S), np.zeros(S)
    for (o, p), g in df[(df.hist_len == 0) & (df.option == m)].groupby(["object", "placement_seed"]):
        i = ix[(o, int(p))]
        k[i], n[i] = (g.otype == "success").sum(), len(g)
    r = {o: np.full(S, np.nan) for o in ROBOT_OPTS}
    for (o, p, opt), g in df[(df.hist_len == 1) & (df.h0 == m)].groupby(["object", "placement_seed", "option"]):
        r[opt][ix[(o, int(p))]] = (g.otype == "success").mean()
    objs = sorted({o for o, _ in scenes})
    return scenes, np.array([objs.index(o) for o, _ in scenes]), k, n, r


def retry_from_stats(k, n, r, W=None):
    """§6 estimators under scene weights W (B, S): first-attempt rate, failure-weighted post-failure
    success per option, the scene-difficulty prediction."""
    S = len(k)
    W = np.full((1, S), 1.0 / S) if W is None else W
    have = n > 0
    pf = np.where(have, k / np.maximum(n, 1), 0.0)
    out = {"p_first": (W * have * pf).sum(1) / np.maximum((W * have).sum(1), 1e-300)}
    w = np.where(have, 1 - pf, 0.0)
    for o, ro in r.items():
        ok = ~np.isnan(ro)
        if ok.any():
            ww = W * w * ok
            out[f"r_{o}"] = (ww * np.nan_to_num(ro)).sum(1) / np.maximum(ww.sum(1), 1e-300)
    pq = np.where(n > 1, k * (n - k) / np.maximum(n * (n - 1), 1), 0.0)
    out["r_pred"] = (W * pq).sum(1) / np.maximum((W * w).sum(1), 1e-300)
    return out


def retry_analysis(df: pd.DataFrame, m: str, B: int, seed: int):
    pause()
    _, sobj, k, n, r = scene_stats(df, m)
    est = {key: float(v[0]) for key, v in retry_from_stats(k, n, r).items()}
    W = two_stage_weights(np.random.default_rng(seed), sobj, B)
    bt = retry_from_stats(k, n, r, W)
    d = bt[f"r_{m}"] - bt["p_first"]
    rep = bt[f"r_{m}"] - bt["r_pred"]
    est_d = est[f"r_{m}"] - est["p_first"]
    lo90, hi90 = np.percentile(d, [5, 95])
    out = {"network": m, "R0": int(n.max()) if len(n) else 0, "estimates": est,
           "d_same_minus_first": est_d, "d_ci90": [float(lo90), float(hi90)], "d_ci95": np.percentile(d, [2.5, 97.5]).tolist(),
           "margin": DELTA[m], "equivalent": bool(lo90 > -DELTA[m] and hi90 < DELTA[m]),
           "scene_difficulty_part": est["r_pred"] - est["p_first"],
           "scene_difficulty_ci95": np.percentile(bt["r_pred"] - bt["p_first"], [2.5, 97.5]).tolist(),
           "repeat_effect": est[f"r_{m}"] - est["r_pred"], "repeat_effect_ci95": np.percentile(rep, [2.5, 97.5]).tolist(),
           "per_option_ci95": {o: np.percentile(bt[f"r_{o}"], [2.5, 97.5]).tolist() for o in ROBOT_OPTS if f"r_{o}" in bt}}
    return out


def contrasts(df: pd.DataFrame, B: int, seed: int):
    """Option contrasts from the same saved post-failure states: exact McNemar (paired by noise seed)
    and failure-weighted differences with bootstrap 95% intervals."""
    out = {}
    for m in ("H", "L"):
        other = "L" if m == "H" else "H"
        pairs = [(f"{m}m20", m), (other, m), (f"{other}m20", other), (f"{m}m10", m), (f"{m}m30", m)]
        _, sobj, k, n, r = scene_stats(df, m)
        W = two_stage_weights(np.random.default_rng(seed + (m == "L")), sobj, B)
        bt = retry_from_stats(k, n, r, W)
        est = retry_from_stats(k, n, r)
        after = df[(df.hist_len == 1) & (df.h0 == m)]
        for a, b in pairs:
            if f"r_{a}" not in est or f"r_{b}" not in est:
                continue
            A = after[after.option == a].set_index(["object", "placement_seed", "rep"]).otype.eq("success")
            Bv = after[after.option == b].set_index(["object", "placement_seed", "rep"]).otype.eq("success")
            j = A.index.intersection(Bv.index)
            n10, n01 = int((A[j] & ~Bv[j]).sum()), int((~A[j] & Bv[j]).sum())
            p = binomtest(n10, n10 + n01, 0.5).pvalue if n10 + n01 else 1.0
            diff = bt[f"r_{a}"] - bt[f"r_{b}"]
            out[f"after {m}: {a} vs {b}"] = {"pairs": int(len(j)), f"only_{a}": n10, f"only_{b}": n01,
                                             "mcnemar_exact_p": float(p), "diff": float(est[f"r_{a}"][0] - est[f"r_{b}"][0]),
                                             "diff_ci95": np.percentile(diff, [2.5, 97.5]).tolist()}
    return out


def parent_moved(df: pd.DataFrame) -> dict:
    """(object, seed, history tuple) -> moved flag of the failure that created the saved state."""
    out = {}
    sv = df[df.state_saved == True].sort_values(["object", "placement_seed", "hist_len", "rep"])  # noqa: E712
    for r in sv.itertuples():
        key = (r.object, int(r.placement_seed), tuple(r.history) + (r.option,))
        if key not in out:                       # the state is made by the first failing seed (§4.3)
            out[key] = bool(getattr(r, "moved", False))
    return out


def moved_split(df: pd.DataFrame):
    pm = parent_moved(df)
    rows = []
    for _, r in df[df.hist_len >= 1].iterrows():
        mv = pm.get((r.object, int(r.placement_seed), tuple(r.history)))
        if mv is None:
            continue
        rows.append({"attempt": int(r.hist_len) + 1, "after": "-".join(r.history), "moved": mv, "option": r.option,
                     "success": r.otype == "success"})
    t = pd.DataFrame(rows)
    if t.empty:
        return t, {}
    tab = t.groupby(["attempt", "moved", "option"]).success.agg(["size", "sum"]).rename(columns={"size": "n", "sum": "succ"})
    tab["rate"] = tab.succ / tab.n
    fl = df[(df.otype != "success") & df.move_mm.notna()] if "move_mm" in df else df.iloc[:0]
    dist = {}
    if len(fl):
        for k in ("move_mm", "rot_deg"):
            dist[k] = {f"q{q}": float(np.percentile(fl[k], q)) for q in (10, 25, 50, 75, 90)}
        dist["moved_share"] = float(fl.moved.mean())
        dist["n_failures_with_pose"] = int(len(fl))
    return tab.reset_index(), dist


def parent_move_mm(df: pd.DataFrame) -> dict:
    """(object, seed, history tuple) -> distance (mm) the object moved in the failure that created the state."""
    out = {}
    sv = df[df.state_saved == True].sort_values(["object", "placement_seed", "hist_len", "rep"])  # noqa: E712
    for r in sv.itertuples():
        key = (r.object, int(r.placement_seed), tuple(r.history) + (r.option,))
        if key not in out:
            out[key] = float(getattr(r, "move_mm", np.nan))
    return out


def distance_split(df: pd.DataFrame, B: int, seed: int) -> dict:
    """Addendum 5 item 6: repeat failures (same network, unmasked, attempt 2) by the distance the object moved
    in the failure that made the state: under 5 mm, 5-20 mm, over 20 mm. Counts per group; estimates and
    intervals only for groups with at least MIN_GROUP failures (no conclusion otherwise)."""
    pmm = parent_move_mm(df)
    out = {}
    for m in ("H", "L"):
        scenes, sobj, k, n, r = scene_stats(df, m)
        mv = np.array([pmm.get((o, p, (m,)), np.nan) for o, p in scenes])
        res = {}
        for lo, hi, name in MOVE_BINS:
            inb = (mv >= lo) & (mv < hi) & ~np.isnan(r[m])
            keys = {scenes[i] for i in np.nonzero(inb)[0]}
            same = df[(df.hist_len == 1) & (df.h0 == m) & (df.option == m)]
            g = {"failures": int(inb.sum()),
                 "trials": int(sum((o, int(q)) in keys for o, q in zip(same.object, same.placement_seed))),
                 "conclusion_allowed": bool(inb.sum() >= MIN_GROUP)}
            if inb.any():
                kk, nn, rr = k[inb], n[inb], {m: r[m][inb]}
                e = retry_from_stats(kk, nn, rr)
                g.update(post_failure_success=float(e[f"r_{m}"][0]), repeat_failure_rate=float(1 - e[f"r_{m}"][0]),
                         scene_difficulty_prediction=float(e["r_pred"][0]), repeat_effect=float(e[f"r_{m}"][0] - e["r_pred"][0]))
                if g["conclusion_allowed"]:
                    so = sobj[inb]
                    _, so = np.unique(so, return_inverse=True)
                    W = two_stage_weights(np.random.default_rng(seed + (m == "L")), so, B)
                    bt = retry_from_stats(kk, nn, rr, W)
                    g["repeat_effect_ci95"] = np.percentile(bt[f"r_{m}"] - bt["r_pred"], [2.5, 97.5]).tolist()
                    g["post_failure_success_ci95"] = np.percentile(bt[f"r_{m}"], [2.5, 97.5]).tolist()
            res[name] = g
        res["no_distance_recorded"] = int((np.isnan(mv) & ~np.isnan(r[m])).sum())
        out[m] = res
    return out


def per_object_table(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for obj, g in df.groupby("object"):
        row = {"object": obj, "trials": int(len(g))}
        for m in ("H", "L", "O", "oracle"):
            f = g[(g.hist_len == 0) & (g.option == m)]
            row[f"first_{m}"] = float((f.otype == "success").mean()) if len(f) else np.nan
        for m in ("H", "L"):
            a = g[(g.hist_len == 1) & (g.h0 == m)]
            row[f"saved_states_after_{m}"] = int(a[["placement_seed"]].drop_duplicates().shape[0])
            for o in ("H", "L", "Hm20", "Lm20", "oracle"):
                x = a[a.option == o]
                row[f"after_{m}_{o}"] = float((x.otype == "success").mean()) if len(x) else np.nan
        row["saved_states_attempt3"] = int(g[g.hist_len == 2][["placement_seed", "h0", "h1"]].drop_duplicates().shape[0])
        fl = g[g.otype != "success"]
        for o in OUT_TYPES:
            row[f"fail_{o}"] = int((fl.otype == o).sum())
        row["errors"] = int((g.outcome == "error").sum())
        rows.append(row)
    return pd.DataFrame(rows)


# ================================================================== tests and bounds

def one_sided_bound(est, dist, se, a, side):
    """Bound at one-sided level a: bootstrap distance (draws centred on the estimate) combined with the
    shift-seed term, h = sqrt(h_boot^2 + (z * SE_shift)^2) (§7)."""
    q = np.quantile(dist, a if side == "lo" else 1 - a)
    h = max(est - q, 0.0) if side == "lo" else max(q - est, 0.0)
    h = float(np.hypot(h, norm.ppf(1 - a) * se))
    return est - h if side == "lo" else est + h


def p_one_sided(est, dist, se, thr, side):
    """Smallest one-sided level at which the bound clears thr (lower bound > thr, or upper bound < thr)."""
    def clears(a):
        b = one_sided_bound(est, dist, se, a, side)
        return b > thr if side == "lo" else b < thr
    lo, hi = 1e-8, 0.5
    if not clears(hi):
        return 1.0
    if clears(lo):
        return lo
    for _ in range(80):
        mid = np.sqrt(lo * hi)
        if clears(mid):
            hi = mid
        else:
            lo = mid
    return hi


def holm(family: dict, thr: float, side: str, a1: float = A1):
    """Holm step-down with the coverage correction: the smallest p-value is compared with a1 / k, the
    next with a1 / (k - 1), ... (a1 = alpha / 4 one-sided, i.e. the corrected 97.5% interval for k = 1).
    family: name -> (estimate, centred draws, SE_shift). Returns per test the p-value, level, Holm-adjusted
    bound and whether the null is rejected."""
    k = len(family)
    p = {n: p_one_sided(*v, thr, side) for n, v in family.items()}
    out, going = {}, True
    for r, n in enumerate(sorted(family, key=p.get)):
        a = a1 / (k - r)
        rej = going and p[n] <= a
        going = going and rej
        est, dist, se = family[n]
        out[n] = {"p_one_sided": p[n], "level": a, "bound": one_sided_bound(est, dist, se, a, side), "rejected": bool(rej)}
    return out


# ================================================================== shift analysis

def scenario(profile, env="mid-ap", channel="3gpp-inf", shift_h=8.0):
    radio = RadioParams() if channel == "3gpp-inf" else with_values(
        RadioParams(), pl_model="nist", pl_gamma=NIST_SITES_5G[channel][0], pl_intercept_db=NIST_SITES_5G[channel][1])
    return make_scenario(profile, env=env, objects="measured", radio=radio, shift_h=shift_h)


def families(mask="m20"):
    R = r_family(mask)
    seqs = {p.seq for p in R}
    Ea = e_after_family(mask)
    El = [p for p in e_all_family() if p.seq in seqs] if mask == "m20" else \
        [TreePolicy(f"Eall{md}|{p.name}", p.seq, ("E", "E" if md >= 2 else None, "E" if md >= 3 else None), "E_all")
         for p in R for md in (1, 2, 3)]
    O = o_family() if mask == "m20" else []
    pols = R + O + Ea + El
    idx = {"R": [i for i, p in enumerate(pols) if p.family.startswith("R")]}
    for f in ("O", "E_after", "E_all"):
        idx[f] = [i for i, p in enumerate(pols) if p.family == f]
    return pols, idx


def choose(items, ab, cand, base_ab, lat_ok):
    ok = [i for i in cand if lat_ok[i] and (base_ab is None or ab[i] <= base_ab + GUARD + 1e-12)]
    return max(ok, key=lambda i: items[i]) if ok else None


def pause():
    """Owner's pacing rule: if Tctl reaches 75 C, wait until it is below 70 C."""
    cool_down(75.0, 70.0)


def run_sim(scn, td, pols, seeds, edge_e, world):
    pause()
    res = simulate_tree(scn, td, pols, list(seeds), edge_e, world=world)
    m = policy_means(res, len(pols))
    return res, m


def select_all(pols, idx, items, ab, lat_ok):
    ref = find(pols, "H-H-H")
    r = choose(items, ab, idx["R"], ab[ref], lat_ok)
    ch = {"R": r, "HHH": ref}
    for f in ("O", "E_after", "E_all"):
        ch[f] = choose(items, ab, idx[f], ab[r], lat_ok) if idx[f] else None
    sens = {}
    for b, nm in R_BASELINES.items():
        base = None if nm is None else ab[find(pols, nm)]
        j = choose(items, ab, idx["R"], base, lat_ok)
        sens[b] = pols[j].name if j is not None else None
    return ch, sens


def comparisons(ch):
    c = {"H2_R_vs_HHH": ("R", "HHH"), "a_E_after_vs_R": ("E_after", "R"), "b_E_all_vs_R": ("E_all", "R"),
         "O_vs_R": ("O", "R"), "E_after_vs_O": ("E_after", "O"), "H5_E_after_vs_E_all": ("E_after", "E_all")}
    return {k: v for k, v in c.items() if ch.get(v[0]) is not None and ch.get(v[1]) is not None}


def analyse_profile(profile, td_sel, td_ev, edge_e=E_CEIL, B=BOOT_B, full_B=FULL_B, sim_B=SIM_B, mask="m20",
                    scn=None, n_shift=30, bootstrap=True, cf_check="extra300", be_B=10_000, o_mode="measured", log=print):
    """cf_check: 'extra300' (owner's decision 4, Addendum 5) compares the closed form with the simulator on
    300 extra shift seeds (5000-5299); 'eval30' (v0.4's rule) with the simulator's point estimates on the 30
    evaluation shift seeds. o_mode: see with_o; with 'measured' the O penalty is re-estimated in every
    bootstrap replicate. full_B = 0 or be_B = 0 skips the full bootstrap or break-even."""
    scn = scn or scenario(profile)
    td_sel, td_ev = with_o(td_sel, o_mode), with_o(td_ev, o_mode)
    resample_o = o_mode == "measured"
    pols, idx = families(mask)
    tune, ev = list(TUNE_SHIFT[:n_shift]), list(EVAL_SHIFT[:n_shift])
    w_t, w_e = make_world(scn, tune), make_world(scn, ev)
    t0 = time.time()
    res_t, m_t = run_sim(scn, td_sel, pols, tune, edge_e, w_t)
    ab_t = abandonment(m_t)
    p95 = latency_p95(res_t, len(pols))
    lat_ok = p95 <= LAT_LIMIT + 1e-9
    ch, sens = select_all(pols, idx, m_t["n_delivered"], ab_t, lat_ok)
    # conservative comparator: best R on the evaluation half, same rule
    R_idx = idx["R"]
    _, m_rc = run_sim(scn, td_ev, [pols[i] for i in R_idx], ev, edge_e, w_e)
    ab_rc = abandonment(m_rc)
    ref_local = R_idx.index(find(pols, "H-H-H"))
    rc_l = choose(m_rc["n_delivered"], ab_rc, list(range(len(R_idx))), ab_rc[ref_local], lat_ok[R_idx])
    ch["R_cons"] = R_idx[rc_l]
    rep = sorted({i for i in ch.values() if i is not None})
    rpols = [pols[i] for i in rep]
    pos = {i: k for k, i in enumerate(rep)}
    res_e, m_e = run_sim(scn, td_ev, rpols, ev, edge_e, w_e)
    log(f"  {profile} edge={edge_e} mask={mask}: simulations {time.time() - t0:.0f}s")
    per_seed = {i: res_e["n_delivered"][res_e["policy_index"] == pos[i]].astype(float) for i in rep}
    ab_e = abandonment(m_e)
    out = {"scenario": scn.scenario_id, "edge_e": edge_e, "mask": mask, "edge_first": td_ev.edge_first,
           "o": {"mode": o_mode, "selection": o_summary(td_sel), "evaluation": o_summary(td_ev)},
           "chosen": {f: (pols[i].name if i is not None else None) for f, i in ch.items()},
           "r_baseline_sensitivity": sens,
           "p95_latency_s": {f: float(p95[i]) for f, i in ch.items() if i is not None},
           "excluded_by_latency": [pols[i].name for i in range(len(pols)) if not lat_ok[i]],
           "items_eval": {pols[i].name: float(m_e["n_delivered"][pos[i]]) for i in rep},
           "abandon_eval": {pols[i].name: float(ab_e[pos[i]]) for i in rep},
           "energy_per_delivered_j": {pols[i].name: float(m_e["energy_j"][pos[i]] / max(1e-9, m_e["n_delivered"][pos[i]])) for i in rep},
           "requests_per_delivered": {pols[i].name: float(m_e["n_edge_requests"][pos[i]] / max(1e-9, m_e["n_delivered"][pos[i]])) for i in rep},
           "offload_requests_per_delivered": {pols[i].name: float(m_e["n_offload_requests"][pos[i]] / max(1e-9, m_e["n_delivered"][pos[i]])) for i in rep}}
    comps = comparisons(ch)
    est = {}
    for key, (fa, fb) in comps.items():
        a, b = ch[fa], ch[fb]
        g = per_seed[a] / per_seed[b] - 1
        est[key] = {"estimate": float(m_e["n_delivered"][pos[a]] / m_e["n_delivered"][pos[b]] - 1),
                    "se_shift": float(g.std(ddof=1) / np.sqrt(len(g))), "policy": pols[a].name, "against": pols[b].name,
                    "abandon_diff": float(ab_e[pos[a]] - ab_e[pos[b]])}
    for f in ("E_after", "E_all"):
        if ch[f] is not None:
            est[f"conservative_{f}"] = {"estimate": float(m_e["n_delivered"][pos[ch[f]]] / m_e["n_delivered"][pos[ch["R_cons"]]] - 1),
                                        "against": pols[ch["R_cons"]].name}
    out["comparisons"] = est
    # closed form on the evaluation half, checked against the simulator
    visited = float((m_e["n_delivered"] + m_e["n_abandoned"]).max())
    rs = radio_summary(scn, w_e, int(1.1 * visited) + 1, scn.shift_s / max(1.0, visited))
    gpu_e = gpu_terms_from_sim(m_e)
    V = scene_values(scn, td_ev, rpols, edge_e, rs)
    cf_items, cf_ab, cf_rpd = items_from_means(scn, V.mean(0), gpu_e)
    gap = cf_items / m_e["n_delivered"] - 1
    ok30 = bool(np.all(np.abs(gap) <= CF_TOL))
    out["closed_form"] = {"check": cf_check, "ok_eval30": ok30, "gap_eval30": {pols[i].name: float(gap[pos[i]]) for i in rep},
                          "radio": rs.__dict__}
    if cf_check == "extra300" and bootstrap:
        w_x = make_world(scn, list(EXTRA_SHIFT))
        _, m_x = run_sim(scn, td_ev, rpols, EXTRA_SHIFT, edge_e, w_x)
        it_x, _, _ = items_from_means(scn, V.mean(0), gpu_terms_from_sim(m_x))
        gx = it_x / m_x["n_delivered"] - 1
        out["closed_form"]["gap_extra300"] = {pols[i].name: float(gx[pos[i]]) for i in rep}
        out["closed_form"]["ok_extra300"] = bool(np.all(np.abs(gx) <= CF_TOL))
        cf_ok = out["closed_form"]["ok_extra300"]
    else:
        cf_ok = ok30
    out["closed_form"]["ok"] = cf_ok
    out["_ctx"] = dict(scn=scn, pols=pols, idx=idx, ch=ch, rep=rep, pos=pos, td_sel=td_sel, td_ev=td_ev, V=V, gpu_e=gpu_e,
                       rs=rs, m_t=m_t, lat_ok=lat_ok, edge_e=edge_e, w_e=w_e, ev=ev, comps=comps, est=est, m_e=m_e)
    if not bootstrap:
        return out
    # ---- cond bootstrap: policies fixed; objects, then evaluation placements
    rng = np.random.default_rng(BOOT_SEED)
    _, sobj = td_ev.scene_objects()
    draws = {k: [] for k in comps}
    ab_draws = {k: [] for k in comps}
    rpd_draws = {f: [] for f in ("E_after", "E_all") if ch[f] is not None}
    method = "closed form" if cf_ok else "simulator"
    t0 = time.time()
    pen_draws = []
    if cf_ok:
        ocols = [pos[i] for i in rep if uses_offload_after_first(pols[i])] if resample_o else []
        og = OGrid(scn, td_ev, rpols, ocols, edge_e, rs, td_ev.o_delta)
        nb_done = 0
        while nb_done < B:
            pause()
            nb = min(5000, B - nb_done)
            W = two_stage_weights(rng, sobj, nb)
            d_b = o_penalty(td_ev, W) if resample_o else np.full(nb, td_ev.o_delta)
            pen_draws.append(d_b)
            it_b, ab_b, rpd_b = items_from_means(scn, og.means(W, V, d_b), gpu_e)
            for key, (fa, fb) in comps.items():
                a, b = pos[ch[fa]], pos[ch[fb]]
                draws[key].append(it_b[:, a] / it_b[:, b] - 1)
                ab_draws[key].append(ab_b[:, a] - ab_b[:, b])
            for f in rpd_draws:
                rpd_draws[f].append(rpd_b[:, pos[ch[f]]])
            nb_done += nb
        cf_est = {key: cf_items[pos[ch[fa]]] / cf_items[pos[ch[fb]]] - 1 for key, (fa, fb) in comps.items()}
        cf_ab = {key: cf_ab[pos[ch[fa]]] - cf_ab[pos[ch[fb]]] for key, (fa, fb) in comps.items()}
        cf_r = {f: cf_rpd[pos[ch[f]]] for f in rpd_draws}
    else:
        Bs = sim_B
        for b_ in range(Bs):
            pause()
            wsc = two_stage_weights(rng, sobj, 1)[0]
            tdb = td_ev
            if resample_o:
                tdb = replace(td_ev, o_delta=float(o_penalty(td_ev, wsc)[0]))
                pen_draws.append(np.array([tdb.o_delta]))
            rr = simulate_tree(scn, tdb, rpols, ev, edge_e, world=w_e, scene_weights=wsc,
                               scene_rng=np.random.default_rng(BOOT_SEED + 1 + b_))
            mm = policy_means(rr, len(rpols))
            abb = abandonment(mm)
            for key, (fa, fb) in comps.items():
                a, b = pos[ch[fa]], pos[ch[fb]]
                draws[key].append(np.array([mm["n_delivered"][a] / mm["n_delivered"][b] - 1]))
                ab_draws[key].append(np.array([abb[a] - abb[b]]))
            for f in rpd_draws:
                rpd_draws[f].append(np.array([mm["n_edge_requests"][pos[ch[f]]] / max(1e-9, mm["n_delivered"][pos[ch[f]]])]))
        cf_est = {key: est[key]["estimate"] for key in comps}
        cf_ab = {key: est[key]["abandon_diff"] for key in comps}
        cf_r = {f: out["requests_per_delivered"][pols[ch[f]].name] for f in rpd_draws}
    log(f"  {profile}: cond bootstrap ({method}) {time.time() - t0:.0f}s")
    cent = {}
    for key in comps:
        d = np.concatenate(draws[key])
        cent[key] = d - cf_est[key] + est[key]["estimate"]
        adiff = np.concatenate(ab_draws[key]) - cf_ab[key] + est[key]["abandon_diff"]
        est[key]["ci95_uncorrected"] = [one_sided_bound(est[key]["estimate"], cent[key], est[key]["se_shift"], 0.025, "lo"),
                                        one_sided_bound(est[key]["estimate"], cent[key], est[key]["se_shift"], 0.025, "hi")]
        est[key]["ci95_corrected"] = [one_sided_bound(est[key]["estimate"], cent[key], est[key]["se_shift"], A1, "lo"),
                                      one_sided_bound(est[key]["estimate"], cent[key], est[key]["se_shift"], A1, "hi")]
        est[key]["abandon_diff_upper95"] = float(np.quantile(adiff, 0.975))
    out["requests_per_delivered_ci95"] = {f: np.percentile(np.concatenate(v) - cf_r[f] + out["requests_per_delivered"][pols[ch[f]].name],
                                                           [2.5, 97.5]).tolist() for f, v in rpd_draws.items()}
    out["bootstrap"] = {"method": method, "B": B if cf_ok else sim_B}
    if pen_draws:
        pd_ = np.concatenate(pen_draws)
        out["o"]["penalty_eval_ci95"] = np.percentile(pd_, [2.5, 97.5]).tolist()
        out["o"]["penalty_eval_share_zero"] = float(np.mean(pd_ <= 0))
        if cf_ok:
            out["o"]["penalty_beyond_grid"] = og.beyond
    out["_ctx"]["cent"] = cent
    # ---- v1 'full' bootstrap: re-select in every replicate (closed form, GPU terms from the selection run)
    if full_B:
        t0 = time.time()
        out["full_bootstrap"] = full_bootstrap(scn, pols, idx, td_sel, td_ev, edge_e, rs, gpu_terms_from_sim(m_t), lat_ok,
                                               full_B, resample_o)
        log(f"  {profile}: full bootstrap {time.time() - t0:.0f}s")
    # ---- break-even per replicate (E families only; no policy there depends on the O penalty)
    if be_B:
        t0 = time.time()
        out["break_even"] = break_even(scn, pols, idx, ch, td_sel, td_ev, rs, gpu_terms_from_sim(m_t), lat_ok, B=min(B, be_B))
        log(f"  {profile}: break-even {time.time() - t0:.0f}s")
    return out


def full_bootstrap(scn, pols, idx, td_sel, td_ev, edge_e, rs, gpu_all, lat_ok, B, resample_o=True):
    Vs = scene_values(scn, td_sel, pols, edge_e, rs)
    Ve = scene_values(scn, td_ev, pols, edge_e, rs)
    ocols = [i for i, p in enumerate(pols) if uses_offload_after_first(p)] if resample_o else []
    og_s = OGrid(scn, td_sel, pols, ocols, edge_e, rs, td_sel.o_delta)
    og_e = OGrid(scn, td_ev, pols, ocols, edge_e, rs, td_ev.o_delta)
    objs = sorted({o for o, _ in td_sel.scenes} | {o for o, _ in td_ev.scenes})
    so_s = np.array([objs.index(o) for o, _ in td_sel.scenes])
    so_e = np.array([objs.index(o) for o, _ in td_ev.scenes])
    rng = np.random.default_rng(BOOT_SEED + 7)
    K = len(objs)
    ref = find(pols, "H-H-H")
    keys = ("H2_R_vs_HHH", "a_E_after_vs_R", "b_E_all_vs_R", "H5_E_after_vs_E_all")
    draws = {k: [] for k in keys}
    for b0 in range(0, B, 500):
        pause()
        nb = min(500, B - b0)
        c = rng.multinomial(K, np.full(K, 1.0 / K), size=nb)
        Ws, We = np.zeros((nb, len(so_s))), np.zeros((nb, len(so_e)))
        for k in range(K):
            for W, so in ((Ws, so_s), (We, so_e)):
                mem = np.nonzero(so == k)[0]
                if len(mem):
                    W[:, mem] = rng.multinomial(c[:, k] * len(mem), np.full(len(mem), 1.0 / len(mem)))
        Ws /= Ws.sum(1, keepdims=True)
        We /= We.sum(1, keepdims=True)
        d_s = o_penalty(td_sel, Ws) if resample_o else np.full(nb, td_sel.o_delta)
        d_e = o_penalty(td_ev, We) if resample_o else np.full(nb, td_ev.o_delta)
        it_s, ab_s, _ = items_from_means(scn, og_s.means(Ws, Vs, d_s), gpu_all)
        it_e, _, _ = items_from_means(scn, og_e.means(We, Ve, d_e), gpu_all)
        for i in range(nb):
            ch, _ = select_all(pols, idx, it_s[i], ab_s[i], lat_ok)
            v = it_e[i]
            if ch["E_after"] is not None:
                draws["a_E_after_vs_R"].append(v[ch["E_after"]] / v[ch["R"]] - 1)
            if ch["E_all"] is not None:
                draws["b_E_all_vs_R"].append(v[ch["E_all"]] / v[ch["R"]] - 1)
            if ch["E_after"] is not None and ch["E_all"] is not None:
                draws["H5_E_after_vs_E_all"].append(v[ch["E_after"]] / v[ch["E_all"]] - 1)
            draws["H2_R_vs_HHH"].append(v[ch["R"]] / v[ref] - 1)
    return {k: {"B": len(v), "ci95": np.percentile(v, [2.5, 97.5]).tolist() if v else None,
                "ci97.5": np.percentile(v, [1.25, 98.75]).tolist() if v else None} for k, v in draws.items()}


def break_even(scn, pols, idx, ch, td_sel, td_ev, rs, gpu_all, lat_ok, B=10_000, grid=EDGE_GRID, targets=TARGETS):
    """e* for (a) and (b): at each constant edge success e, the best policy of the family on the selection
    half (closed form, guardrail against the selected R, latency limit) against the selected R on the
    evaluation half. Per replicate (cond weights on the evaluation half) e* is the first grid crossing of
    the target, linearly interpolated; no crossing within the grid = above 1.0."""
    r = ch["R"]
    rng = np.random.default_rng(BOOT_SEED + 11)
    _, sobj = td_ev.scene_objects()
    W = two_stage_weights(rng, sobj, B)
    out = {}
    for fam in ("E_after", "E_all"):
        cand = idx[fam]
        gp = GpuTerms(gpu_all.p_wake[cand + [r]], gpu_all.awake[cand + [r]])
        sel_pols = [pols[i] for i in cand] + [pols[r]]
        g_pt, g_bt, chosen = [], [], []
        for e in grid:
            pause()
            Vs = scene_values(scn, td_sel, sel_pols, float(e), rs).mean(0)
            it_s, ab_s, _ = items_from_means(scn, Vs, gp)
            ok = [k for k in range(len(cand)) if lat_ok[cand[k]] and ab_s[k] <= ab_s[-1] + GUARD + 1e-12]
            q = max(ok, key=lambda k: it_s[k]) if ok else None
            if q is None:
                g_pt.append(np.nan)
                g_bt.append(np.full(B, np.nan))
                chosen.append(None)
                continue
            Ve = scene_values(scn, td_ev, [sel_pols[q], pols[r]], float(e), rs)
            gq = GpuTerms(gp.p_wake[[q, -1]], gp.awake[[q, -1]])
            it_e, _, _ = items_from_means(scn, Ve.mean(0), gq)
            g_pt.append(it_e[0] / it_e[1] - 1)
            it_b, _, _ = items_from_means(scn, np.einsum("bs,spk->bpk", W, Ve), gq)
            g_bt.append(it_b[:, 0] / it_b[:, 1] - 1)
            chosen.append(sel_pols[q].name)
        g_pt, g_bt = np.array(g_pt), np.array(g_bt).T          # (n_e,), (B, n_e)

        def cross(g, tg):
            """(e*, left-censored): first grid crossing; censored if the point before it has no policy
            passing the guardrail (e* is then at most the value given)."""
            above = np.nonzero(np.nan_to_num(g, nan=-np.inf) >= tg)[0]
            if len(above) == 0:
                return np.inf, False
            k = above[0]
            if k == 0:
                return float(grid[0]), True
            e0, e1, g0, g1 = grid[k - 1], grid[k], g[k - 1], g[k]
            if not np.isfinite(g0):
                return float(e1), True
            return (float(e0 + (tg - g0) * (e1 - e0) / (g1 - g0)) if g1 != g0 else float(e1)), False
        res = {}
        for tg in targets:
            pt, cens = cross(g_pt, tg)
            bt = np.array([cross(g_bt[i], tg) for i in range(B)], dtype=object)
            vals = np.array([x[0] for x in bt], float)
            res[f"{tg:.2f}"] = {"e_star": None if not np.isfinite(pt) else pt, "left_censored": bool(cens),
                                "ci95": [float(x) if np.isfinite(x) else None for x in np.percentile(vals, [2.5, 97.5])],
                                "share_no_crossing": float(np.mean(~np.isfinite(vals))),
                                "share_left_censored": float(np.mean([x[1] for x in bt]))}
        out[fam] = {"targets": res, "grid": grid.tolist(), "gain": [None if np.isnan(x) else float(x) for x in g_pt],
                    "policy": chosen}
    return out


def strip(r):
    return {k: v for k, v in r.items() if not k.startswith("_")}


# ================================================================== gate and outcome

def gate(prof: dict):
    """§1: 4 gate tests (2 ways x 2 robots) in one Holm family, coverage-corrected."""
    fam_lo, fam_hi = {}, {}
    for p, r in prof.items():
        c = r["_ctx"]
        for key in ("a_E_after_vs_R", "b_E_all_vs_R"):
            if key in c["cent"]:
                e = r["comparisons"][key]
                fam_lo[f"{p}:{key}"] = (e["estimate"], c["cent"][key], e["se_shift"])
    lo = holm(fam_lo, 0.03, "lo")
    hi = holm(fam_lo, 0.03, "hi")
    out = {}
    for n in fam_lo:
        p, key = n.split(":")
        fam = "E_after" if key.startswith("a_") else "E_all"
        cons = prof[p]["comparisons"].get(f"conservative_{fam}", {}).get("estimate")
        out[n] = {"estimate": fam_lo[n][0], "holm_lower": lo[n]["bound"], "lower_rejects_le3": lo[n]["rejected"],
                  "holm_upper": hi[n]["bound"], "upper_below_3": hi[n]["rejected"], "conservative": cons,
                  "passes": bool(lo[n]["rejected"] and cons is not None and cons >= 0.03),
                  "p_lower": lo[n]["p_one_sided"], "p_upper": hi[n]["p_one_sided"]}
    return out


def h2(prof: dict):
    fam = {}
    for p, r in prof.items():
        e = r["comparisons"]["H2_R_vs_HHH"]
        fam[p] = (e["estimate"], r["_ctx"]["cent"]["H2_R_vs_HHH"], e["se_shift"])
    lo, hi = holm(fam, 0.0, "lo"), holm(fam, 0.03, "hi")
    out = {}
    for p in fam:
        e = prof[p]["comparisons"]["H2_R_vs_HHH"]
        out[p] = {"estimate": e["estimate"], "holm_lower": lo[p]["bound"], "holm_upper": hi[p]["bound"],
                  "passes_3pct_test": bool(e["estimate"] >= 0.03 and lo[p]["rejected"] and e["abandon_diff"] <= GUARD + 1e-12),
                  "upper_below_3": hi[p]["rejected"]}
    return out


def decision(g: dict, h: dict):
    a = [n for n, v in g.items() if ":a_" in n and v["passes"]]
    b = [n for n, v in g.items() if ":b_" in n and v["passes"]]
    profiles = sorted({n.split(":")[0] for n in g})
    if a:
        overall = "(a) passes for at least one robot: continue to Step 4"
    elif b:
        overall = "only (b) passes: continue to Step 4, where A2 is the best possible outcome"
    elif any(v["estimate"] >= 0.03 for v in g.values()):
        overall = "neither passes, but some estimate is >= 3%: stop and show e* to the owner"
    elif all(v["upper_below_3"] for v in g.values()):
        overall = "no offloading gain of 3% even at the ceiling: B or C according to H2"
    else:
        overall = "D (inconclusive)"
    per = {}
    for p in profiles:
        pa = g.get(f"{p}:a_E_after_vs_R", {})
        pb = g.get(f"{p}:b_E_all_vs_R", {})
        if pa.get("passes") or pb.get("passes"):
            per[p] = "reaches Step 4"
        elif pa.get("upper_below_3") and pb.get("upper_below_3"):
            per[p] = "B" if h[p]["passes_3pct_test"] else ("C" if h[p]["upper_below_3"] else "D")
        else:
            per[p] = "D"
    return {"overall": overall, "per_profile_if_not_step4": per}


# ================================================================== O sensitivity (Addendum 5 item 3)

SENS_KEYS = ("a_E_after_vs_R", "b_E_all_vs_R", "O_vs_R", "E_after_vs_O", "H5_E_after_vs_E_all")


def three_pct(c: dict) -> bool:
    """3% test outside the gate family: estimate >= 3%, corrected lower bound > 0, guardrail."""
    lo = c.get("ci95_corrected", [None])[0]
    return bool(c["estimate"] >= 0.03 and lo is not None and lo > 0 and c["abandon_diff"] <= GUARD + 1e-12)


def o_flags(versions: dict) -> dict:
    """versions: O mode -> {"gate": gate(...), "profiles": {profile: analyse_profile output}}. For every gate
    test and every edge comparison, its pass under each O version and whether the pass depends on the version."""
    out = {"gate": {}, "comparisons": {}}
    names = set().union(*[v["gate"].keys() for v in versions.values()])
    for n in sorted(names):
        st = {m: v["gate"].get(n, {}).get("passes") for m, v in versions.items()}
        out["gate"][n] = {"passes": st, "depends_on_O_version": len(set(st.values())) > 1}
    profs = set().union(*[v["profiles"].keys() for v in versions.values()])
    for p in sorted(profs):
        for k in SENS_KEYS:
            st, est = {}, {}
            for m, v in versions.items():
                c = v["profiles"].get(p, {}).get("comparisons", {}).get(k)
                st[m] = three_pct(c) if c else None
                est[m] = c["estimate"] if c else None
            out["comparisons"][f"{p}:{k}"] = {"passes_3pct": st, "estimate": est, "depends_on_O_version": len(set(st.values())) > 1}
    return out


# ================================================================== secondary analyses

def point_gains(r):
    c = r["comparisons"]
    return {k: c[k]["estimate"] for k in ("H2_R_vs_HHH", "a_E_after_vs_R", "b_E_all_vs_R", "H5_E_after_vs_E_all") if k in c} | \
        {"chosen": r["chosen"]}


def per_object_gains(r):
    c = r["_ctx"]
    td, V, pos, ch, scn = c["td_ev"], c["V"], c["pos"], c["ch"], c["scn"]
    objs, so = td.scene_objects()
    rows = []
    for k, o in enumerate(objs):
        it, ab, _ = items_from_means(scn, V[so == k].mean(0), c["gpu_e"])
        row = {"object": o}
        for key, (fa, fb) in c["comps"].items():
            row[key] = float(it[pos[ch[fa]]] / it[pos[ch[fb]]] - 1)
        rows.append(row)
    return pd.DataFrame(rows)


def clutter_check(dfc: pd.DataFrame, prof: dict, durations, log=print):
    if dfc.empty:
        return None
    td, missing, _ = build_tree(dfc, durations)
    td = with_o(td, "measured")
    out = {"scenes": len(td.scenes), "missing_nodes": len(missing), "retry_H": None}
    try:
        out["retry_H"] = retry_analysis(dfc, "H", 5000, BOOT_SEED + 21)
    except Exception as e:  # noqa: BLE001
        out["retry_H"] = repr(e)
    for p, r in prof.items():
        c = r["_ctx"]
        names = {f: c["pols"][i].name for f, i in c["ch"].items() if i is not None}
        pl = [c["pols"][c["ch"][f]] for f in ("HHH", "R", "E_after", "E_all") if c["ch"].get(f) is not None]
        _, m = run_sim(c["scn"], td, pl, c["ev"], c["edge_e"], c["w_e"])
        it = dict(zip([q.name for q in pl], m["n_delivered"]))
        g = {"items": {k: float(v) for k, v in it.items()}}
        for f, key in (("E_after", "a"), ("E_all", "b")):
            if f in names:
                g[f"{key}_vs_R"] = float(it[names[f]] / it[names["R"]] - 1)
        g["direction_ok"] = bool(all(g.get(k, 0.0) >= 0 for k in ("a_vs_R", "b_vs_R")))
        ex = analyse_profile(p, td, td, c["edge_e"], bootstrap=False, scn=c["scn"], cf_check="eval30", log=log)
        g["exploratory_reselected_on_clutter"] = point_gains(ex)
        out[p] = g
    return out


# ================================================================== report

def fmt(x, pct=True):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "-"
    return f"{100 * x:+.1f}%" if pct else f"{x:.3f}"


def write_markdown(rep: dict, path: str):
    L = ["# Q3 pilot analysis (Step 3)", "", f"Rows: {rep['n_rows']} (errors counted as lost: {rep['n_errors']}); "
         f"reachable nodes without trials: {len(rep['missing_nodes'])}", ""]
    L += ["## Gate (4 tests, Holm, coverage-corrected)", "",
          "| Test | Estimate | Holm lower | Holm upper | Conservative | Passes |", "|---|---|---|---|---|---|"]
    for n, v in rep["gate"].items():
        L.append(f"| {n} | {fmt(v['estimate'])} | {fmt(v['holm_lower'])} | {fmt(v['holm_upper'])} | {fmt(v['conservative'])} | {v['passes']} |")
    L += ["", f"**Decision:** {rep['decision']['overall']}", f"Per profile: {rep['decision']['per_profile_if_not_step4']}", ""]
    L += ["## H2: best R against HHH", "", "| Robot | Estimate | Holm lower | Holm upper | 3% test |", "|---|---|---|---|---|"]
    for p, v in rep["H2"].items():
        L.append(f"| {p} | {fmt(v['estimate'])} | {fmt(v['holm_lower'])} | {fmt(v['holm_upper'])} | {v['passes_3pct_test']} |")
    L += ["", "## H1 and the retry decomposition", ""]
    for m in ("H", "L"):
        h = rep[f"retry_{m}"]
        L.append(f"- {m}: first {h['estimates']['p_first']:.3f}; same network after failure {h['estimates'][f'r_{m}']:.3f}; "
                 f"d = {h['d_same_minus_first']:+.3f} (90% {h['d_ci90'][0]:+.3f} to {h['d_ci90'][1]:+.3f}; margin ±{h['margin']}; "
                 f"equivalent: {h['equivalent']}); scene difficulty {h['scene_difficulty_part']:+.3f}; "
                 f"failure itself {h['repeat_effect']:+.3f} (95% {h['repeat_effect_ci95'][0]:+.3f} to {h['repeat_effect_ci95'][1]:+.3f})")
    L += ["", f"Hand-placed grasp after failures: {rep['oracle_after_failure']}",
          f"Hand-placed grasp on the initial scene: {rep.get('oracle_initial_scene')}", ""]
    if "gate_b_at_measured_initial_hand_placed_rate" in rep:
        g0 = rep["gate_b_at_measured_initial_hand_placed_rate"]
        L.append(f"Gate (b) with the edge model's first attempt at the measured initial-scene rate {g0['edge_first']:.3f}:")
        for n, v in g0["gate_b"].items():
            L.append(f"- {n}: {fmt(v['estimate'])}, Holm lower {fmt(v['holm_lower'])}, passes {v['passes']}")
        L.append("")
    o = rep.get("o_first_attempt", {}).get("all", {})
    L += ["## The offload path O (Addendum 5)", "",
          f"O first attempt {o.get('O_first')}, H first attempt {o.get('H_first')} on {o.get('scenes_with_O')} scenes; "
          f"penalty used for offloaded attempts 2-3 (all scenes) {o.get('penalty_used')}", ""]
    od = rep.get("o_dependence")
    if od:
        L += ["| Test | measured | O = H | O = H - 1.7 | Depends on O |", "|---|---|---|---|---|"]
        for n, v in od["gate"].items():
            st = v["passes"]
            L.append(f"| gate {n} | {st.get('measured')} | {st.get('equal')} | {st.get('minus')} | **{v['depends_on_O_version']}** |")
        for n, v in od["comparisons"].items():
            st = v["passes_3pct"]
            L.append(f"| {n} (3% test) | {st.get('measured')} | {st.get('equal')} | {st.get('minus')} | **{v['depends_on_O_version']}** |")
        L.append("")
    md = rep.get("movement_by_distance")
    if md:
        L += ["## Repeat failures by distance moved (Addendum 5 item 6)", ""]
        for m, res in md.items():
            for name, g in res.items():
                if not isinstance(g, dict):
                    continue
                tail = (f"post-failure success {g.get('post_failure_success', float('nan')):.3f}, repeat effect "
                        f"{g.get('repeat_effect', float('nan')):+.3f} {g.get('repeat_effect_ci95', '')}") if g["conclusion_allowed"] \
                    else "fewer than 30 failures: no conclusion"
                L.append(f"- {m}, {name}: {g['failures']} failures; {tail}")
        L.append("")
    for p, r in rep["profiles"].items():
        L += [f"## {p}", "", f"Chosen: {r['chosen']}", f"Closed form ok: {r['closed_form']['ok']}; bootstrap: {r.get('bootstrap')}", "",
              "| Comparison | Estimate | 95% (corrected 97.5%) | Abandonment diff (upper 95%) |", "|---|---|---|---|"]
        for k, v in r["comparisons"].items():
            if "ci95_corrected" in v:
                L.append(f"| {k} | {fmt(v['estimate'])} | {fmt(v['ci95_corrected'][0])} to {fmt(v['ci95_corrected'][1])} | "
                         f"{fmt(v['abandon_diff'])} ({fmt(v['abandon_diff_upper95'])}) |")
            else:
                L.append(f"| {k} | {fmt(v['estimate'])} | | |")
        be = r.get("break_even", {})
        for fam, b in be.items():
            for tg, x in b["targets"].items():
                L.append(f"- e* {fam} for {float(tg):.0%}: {x['e_star']} (95% {x['ci95']}, no crossing {x['share_no_crossing']:.2f})")
        L.append(f"- requests per delivered: {r['requests_per_delivered']} 95%: {r.get('requests_per_delivered_ci95')}")
        L.append("")
    open(path, "w").write("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--trials", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--kind", default="pilot")
    ap.add_argument("--boot", type=int, default=BOOT_B)
    ap.add_argument("--full-boot", type=int, default=FULL_B)
    ap.add_argument("--no-secondary", action="store_true")
    ap.add_argument("--cf-check", choices=["eval30", "extra300"], default="extra300",
                    help="closed-form check: 300 extra shift seeds (owner's decision 4, Addendum 5) or v0.4's 30 evaluation seeds")
    a = ap.parse_args()
    from scripts.q2_power import cool_down
    os.makedirs(a.out, exist_ok=True)
    logf = open(os.path.join(a.out, "analysis.log"), "a")

    def log(s):
        print(s, flush=True)
        logf.write(s + "\n")
        logf.flush()
    df = load_rows(a.trials, a.kind)
    dfc = load_rows(a.trials, "clutter")
    sel, evl = split(df)
    td_all, missing, dur_info = build_tree(df, "measured")
    td_sel, _, _ = build_tree(sel, "measured", dur_from=df)
    td_ev, _, _ = build_tree(evl, "measured", dur_from=df)
    rep = {"n_rows": int(len(df)), "n_errors": int((df.outcome == "error").sum()), "missing_nodes": [str(x) for x in missing],
           "durations": dur_info, "attempt_costs": {"t_type": td_all.t_type, "mv_type": td_all.mv_type},
           "failure_types": df[df.otype != "success"].outcome.value_counts().to_dict()}
    rob = df[~df.option.isin(["O", "oracle"]) & (df.otype != "success")]
    rep["failure_types_by_attempt_on_robot"] = rob.groupby("hist_len").outcome.value_counts().unstack(fill_value=0).to_dict()
    for opt in ("O", "oracle"):
        x = df[(df.option == opt) & (df.otype != "success")]
        rep[f"failure_types_{opt}"] = x.outcome.value_counts().to_dict()
    rep["o_first_attempt"] = {"all": o_summary(with_o(td_all)), "selection": o_summary(with_o(td_sel)),
                              "evaluation": o_summary(with_o(td_ev))}
    orc = df[(df.option == "oracle") & (df.hist_len >= 1)]
    k_or = int((orc.otype == "success").sum())
    rep["oracle_after_failure"] = {"success": k_or, "n": int(len(orc)), "rate": k_or / max(1, len(orc))}
    o0 = df[(df.option == "oracle") & (df.hist_len == 0)]
    k0 = int((o0.otype == "success").sum())
    rep["oracle_initial_scene"] = {"success": k0, "n": int(len(o0)), "rate": k0 / max(1, len(o0))}
    for m in ("H", "L"):
        rep[f"retry_{m}"] = retry_analysis(df, m, a.boot, BOOT_SEED + (m == "L"))
    rep["contrasts"] = contrasts(df, a.boot, BOOT_SEED + 3)
    tab, dist = moved_split(df)
    tab.to_csv(os.path.join(a.out, "moved_split.csv"), index=False)
    rep["movement"] = dist
    rep["movement_by_distance"] = distance_split(df, min(a.boot, 20_000), BOOT_SEED + 31)
    per_object_table(df).to_csv(os.path.join(a.out, "per_object.csv"), index=False)
    prof = {}
    for p in ("industrial", "light"):
        cool_down()
        prof[p] = analyse_profile(p, td_sel, td_ev, E_CEIL, B=a.boot, full_B=a.full_boot, cf_check=a.cf_check,
                                  o_mode="measured", log=log)
        per_object_gains(prof[p]).to_csv(os.path.join(a.out, f"per_object_gains_{p}.csv"), index=False)
    rep["gate"] = gate(prof)
    rep["H2"] = h2(prof)
    rep["decision"] = decision(rep["gate"], rep["H2"])
    rep["profiles"] = {p: strip(r) for p, r in prof.items()}
    # O sensitivity (Addendum 5 item 3): the gate and every edge comparison with O = H and O = H - 1.7 points
    versions = {"measured": {"gate": rep["gate"], "profiles": prof}}
    rep["o_sensitivity"] = {}
    for mode in ("equal", "minus"):
        pm = {p: analyse_profile(p, td_sel, td_ev, E_CEIL, B=a.boot, full_B=0, be_B=0, cf_check=a.cf_check, o_mode=mode,
                                 log=log) for p in prof}
        gm = gate(pm)
        versions[mode] = {"gate": gm, "profiles": pm}
        rep["o_sensitivity"][mode] = {"gate": gm, "decision": decision(gm, h2(pm)), "profiles": {p: strip(r) for p, r in pm.items()}}
    rep["o_dependence"] = o_flags(versions)
    # Addendum 5 item 5: hand-placed grasp on the initial scene; gate (b) with first attempts at its rate if below 0.975
    if rep["oracle_initial_scene"]["n"] and rep["oracle_initial_scene"]["rate"] < E_CEIL:
        r0 = rep["oracle_initial_scene"]["rate"]
        pm = {p: analyse_profile(p, replace(td_sel, edge_first=r0), replace(td_ev, edge_first=r0), E_CEIL, B=a.boot,
                                 full_B=0, be_B=0, cf_check=a.cf_check, log=log) for p in prof}
        gm = gate(pm)
        rep["gate_b_at_measured_initial_hand_placed_rate"] = {"edge_first": r0, "gate_b": {n: v for n, v in gm.items() if ":b_" in n},
                                                             "full_gate": gm, "decision": decision(gm, h2(pm))}
    if rep["oracle_after_failure"]["rate"] < E_CEIL and rep["oracle_after_failure"]["n"]:
        e_m = rep["oracle_after_failure"]["rate"]
        pm = {p: analyse_profile(p, td_sel, td_ev, e_m, B=a.boot, full_B=a.full_boot, cf_check=a.cf_check, log=log) for p in prof}
        rep["gate_at_measured_hand_placed_rate"] = {"edge_e": e_m, "gate": gate(pm), "decision": decision(gate(pm), h2(pm))}
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1, default=float)
    write_markdown(rep, os.path.join(a.out, "report.md"))
    log("primary analysis written")
    if a.no_secondary:
        return
    sec = {}
    for p in prof:
        cool_down()
        s = {}
        for mask in ("m10", "m30"):
            s[f"mask_{mask}"] = point_gains(analyse_profile(p, td_sel, td_ev, E_CEIL, mask=mask, bootstrap=False, log=log))
        t1, _, _ = build_tree(sel, "phase1")
        t2, _, _ = build_tree(evl, "phase1")
        s["phase1_durations"] = point_gains(analyse_profile(p, t1, t2, E_CEIL, bootstrap=False, log=log))
        for env in ("end-ap", "two-ap"):
            s[f"env_{env}"] = point_gains(analyse_profile(p, td_sel, td_ev, E_CEIL, scn=scenario(p, env=env), bootstrap=False, log=log))
        for chn in NIST_SITES_5G:
            s[f"channel_{chn}"] = point_gains(analyse_profile(p, td_sel, td_ev, E_CEIL, scn=scenario(p, channel=chn), bootstrap=False, log=log))
        s["shift_4.5h"] = point_gains(analyse_profile(p, td_sel, td_ev, E_CEIL, scn=scenario(p, shift_h=4.5), bootstrap=False, log=log))
        sec[p] = s
    rep["secondary"] = sec
    rep["clutter"] = clutter_check(dfc, prof, "measured", log=log)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1, default=float)
    log("analysis done")


if __name__ == "__main__":
    main()
