"""Made-up pilot data with known answers, for tests/test_q3_analysis.py (no pilot result is used).

Rows follow the format and tree order of scripts/q3_pilot_tree.run_scene_tree:
attempt 1 H and L x R0 = 4; from the first failing seed with a saved state:
{H, L, Hm20, Lm20} x R1 = 4, the 10 and 30 mm masks x 2, the hand-placed oracle
once; from the first failing seed of each attempt-2 option: {H, L, Hm20, Lm20} x R2 = 2.
Addendum 5: on the initial scene also O (GR-ConvNet on JPEG-20 depth) x R0 = 4 (node 52) and the
hand-placed grasp once (node 53). Their draws use a separate random stream, so the H / L rows are the
same as before they were added. O's logit is H's plus o_shift.

Truth (logit scale): scene difficulty z ~ N(0, sig_scene) plus a network term
v_m ~ N(0, sig_net); every earlier failure on the item shifts the logit:
rho_same for an earlier failure of the same network (rho_mask if the current
option is masked), rho_other for an earlier failure of the other network.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from sim.scene_tree import A2, OUT_TYPES, ROBOT_OPTS, TreeData

R0, R1, R2, RS = 4, 4, 2, 2
SENS = ("Hm10", "Lm10", "Hm30", "Lm30")


@dataclass
class Truth:
    a: dict = field(default_factory=lambda: {"H": 1.2, "L": 0.7})
    sig_scene: float = 1.0
    sig_net: float = 0.5
    rho_same: float = 0.0
    rho_mask: float = 0.0
    rho_other: float = 0.0
    p_oracle: float = 0.975
    p_lost: float = 0.10                 # share of failures that are lost
    mix: tuple = (0.7, 0.25, 0.05)       # retriable: not_lifted, dropped_in_bin_a, timeout
    dur: dict = field(default_factory=lambda: {"success": 5.0, "not_lifted": 3.0, "dropped_in_bin_a": 4.5,
                                                "lost": 4.5, "timeout": 6.0})
    mov: dict = field(default_factory=lambda: {"success": 4.0, "not_lifted": 2.4, "dropped_in_bin_a": 3.6,
                                                "lost": 3.6, "timeout": 2.0})
    p_moved: float = 0.6
    o_shift: float = 0.0                 # O's logit minus H's on the initial scene


def expit(x):
    return 1.0 / (1.0 + np.exp(-x))


def net(o):
    return "H" if o[0] in "Ho" else "L"


def p_succ(base: dict, hist: list, opt: str, t: Truth) -> float:
    if opt == "oracle":
        return t.p_oracle
    if opt == "O":
        return float(expit(base["H"] + t.o_shift))
    n = net(opt)
    lg = base[n]
    masked = "m" in opt[1:]
    for h in hist:
        if net(h) == n:
            lg += t.rho_mask if masked else t.rho_same
        else:
            lg += t.rho_other
    return float(expit(lg))


def outcome_row(p: float, t: Truth) -> np.ndarray:
    f = 1.0 - p
    return np.array([p, f * t.p_lost] + [f * (1 - t.p_lost) * x for x in t.mix])


def draw_base(rng, t: Truth):
    z = rng.normal(0, t.sig_scene)
    v = rng.normal(0, t.sig_net, 2)
    return {"H": t.a["H"] + z + v[0], "L": t.a["L"] + z + v[1]}


def rows_for_scene(rng, t: Truth, obj: str, oi: int, ps: int, base: dict, kind="pilot", error_rate=0.0, rng_o=None):
    rows = []

    def one(opt, r, hist, rng=rng):
        p = p_succ(base, hist, opt, t)
        u = rng.random()
        pr = outcome_row(p, t)
        k = int(np.searchsorted(np.cumsum(pr), u, side="right"))
        out = ("success",) + OUT_TYPES
        o = out[min(k, 4)]
        if error_rate and rng.random() < error_rate:
            o = "error"
        row = {"kind": kind, "object": obj, "obj_index": oi, "placement_seed": ps, "node": 0, "option": opt, "rep": r,
               "history": list(hist), "outcome": o}
        if o != "error":
            row.update(duration_s=t.dur[o] * (1 + 0.02 * rng.normal()), moving_s=t.mov[o] * (1 + 0.02 * rng.normal()))
        saved = o in ("not_lifted", "dropped_in_bin_a", "timeout")
        if o not in ("success", "error"):
            mv = rng.random() < t.p_moved
            row.update(move_mm=float(rng.uniform(6, 40) if mv else rng.uniform(0, 4)),
                       rot_deg=float(rng.uniform(6, 60) if mv else rng.uniform(0, 4)), moved=bool(mv))
        row["state_saved"] = bool(saved)
        rows.append(row)
        return saved

    s1 = {}
    for m in ("H", "L"):
        for r in range(R0):
            if one(m, r, []) and m not in s1:
                s1[m] = True
    if rng_o is not None:
        for r in range(R0):
            one("O", r, [], rng_o)
        one("oracle", 0, [], rng_o)
    s2 = {}
    for m in ("H", "L"):
        if m not in s1:
            continue
        for o in A2:
            for r in range(R1):
                if one(o, r, [m]) and (m, o) not in s2:
                    s2[(m, o)] = True
        for o in SENS:
            for r in range(RS):
                one(o, r, [m])
        one("oracle", 0, [m])
    for m in ("H", "L"):
        for o2 in A2:
            if (m, o2) not in s2:
                continue
            for o3 in A2:
                for r in range(R2):
                    one(o3, r, [m, o2])
    return rows


def make_rows(t: Truth, n_obj=48, seeds=range(2000, 2010), seed=0, obj_sd=0.0, kind="pilot", error_rate=0.0):
    """Rows for n_obj objects x placements. obj_sd: extra object-level logit shift (clustering)."""
    rng = np.random.default_rng(seed)
    rng_o = np.random.default_rng([seed, 7919])
    rows = []
    for oi in range(n_obj):
        shift = rng.normal(0, obj_sd) if obj_sd else 0.0
        for ps in seeds:
            b = draw_base(rng, t)
            b = {k: v + shift for k, v in b.items()}
            rows += rows_for_scene(rng, t, f"Obj{oi:02d}", oi, ps, b, kind, error_rate, rng_o)
    return rows


def truth_tree(t: Truth, n_scenes=4000, seed=99, obj_sd=0.0) -> TreeData:
    """Exact node probabilities for a large sample of scenes from the truth (the population)."""
    rng = np.random.default_rng(seed)
    S = n_scenes
    p1 = np.zeros((S, 2, 5))
    p2 = np.zeros((S, 2, len(ROBOT_OPTS), 5))
    p3 = np.zeros((S, 2, 4, 4, 5))
    p1o = np.zeros((S, 5))
    for s in range(S):
        b = draw_base(rng, t)
        sh = rng.normal(0, obj_sd) if obj_sd else 0.0
        b = {k: v + sh for k, v in b.items()}
        p1o[s] = outcome_row(p_succ(b, [], "O", t), t)
        for mi, m in enumerate("HL"):
            p1[s, mi] = outcome_row(p_succ(b, [], m, t), t)
            for k, o in enumerate(ROBOT_OPTS):
                p2[s, mi, k] = outcome_row(p_succ(b, [m], o, t), t) if o != "oracle" else outcome_row(t.p_oracle, t)
            for i, o2 in enumerate(A2):
                for j, o3 in enumerate(A2):
                    p3[s, mi, i, j] = outcome_row(p_succ(b, [m, o2], o3, t), t)
    sc = 12.0 / t.dur["success"]
    tt = {"success": 12.0, **{k: t.dur[k] * sc for k in OUT_TYPES}}
    mv = {"success": 12.0, **{k: t.mov[k] * sc for k in OUT_TYPES}}
    mix = np.array([t.p_lost] + [(1 - t.p_lost) * x for x in t.mix])
    ones = np.ones
    pen = max(0.0, float(p1[:, 0, 0].mean() - p1o[:, 0].mean()))     # the analysis model's O penalty, at the truth
    return TreeData([("truth", s) for s in range(S)], p1, p2, p3, ones(p1.shape[:2]), ones(p2.shape[:3]),
                    ones(p3.shape[:4]), tt, mv, mix, pen, p1o, ones(S))


def truth_retry(t: Truth, m="H", n=400_000, seed=5):
    """Population values of the §6 estimands: first-attempt rate, failure-weighted same-network
    post-failure success, and the scene-difficulty prediction."""
    rng = np.random.default_rng(seed)
    z = rng.normal(0, t.sig_scene, n)
    v = rng.normal(0, t.sig_net, n)
    lg = t.a[m] + z + v
    p1 = expit(lg)
    p2 = expit(lg + t.rho_same)
    w = 1 - p1
    return {"p_first": float(p1.mean()), "r_same": float((w * p2).sum() / w.sum()),
            "r_pred": float((p1 * w).sum() / w.sum())}
