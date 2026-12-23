"""Tests for the Step 3 analysis (sim/scene_tree.py, scripts/q3_pilot_shift.py) on made-up data with
known answers (owner, 2026-12-22): a planted gain, a planted zero gain, planted repeat failures, and
Phase 1's published items per shift with independent retries. No pilot result is used.

Run: OMP_NUM_THREADS=1 python -m pytest tests/test_q3_analysis.py -q
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd
import pytest

from scripts import q3_pilot_shift as A
from sim.params import OBJECT_SETS
from sim.scene_tree import (STOP, TreePolicy, code, e_after_family, find, gpu_terms_from_sim, independent_tree,
                            items_from_means, node_rows, o_family, policy_means, r_family, radio_summary, scene_values,
                            shift_success, simulate_tree, uses_offload_after_first)
from sim.shift import make_scenario, make_world
from tests.q3_synthetic import Truth, make_rows, truth_retry, truth_tree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, "results", "p0-5-e5c2dd8", "eval_runs.csv.gz")
TRUTH_SEEDS = list(range(5000, 5100))
STRONG = Truth(rho_same=-1.5, rho_mask=-0.8, rho_other=-0.4)


@pytest.fixture(autouse=True)
def _thermal_pause():
    """Owner's pacing rule for every CPU job: pause at Tctl 75 C until below 70 C."""
    A.pause()
    yield


@pytest.fixture(scope="module")
def strong_rows():
    return A.prepare(pd.DataFrame(make_rows(STRONG, seed=1, obj_sd=0.3)))


@pytest.fixture(scope="module")
def strong_trees(strong_rows):
    sel, ev = A.split(strong_rows)
    return A.build_tree(sel, dur_from=strong_rows)[0], A.build_tree(ev, dur_from=strong_rows)[0]


def true_items(scn, td, pols, edge_e=0.975):
    res = simulate_tree(scn, td, pols, TRUTH_SEEDS, edge_e, world=make_world(scn, TRUTH_SEEDS))
    return policy_means(res, len(pols))["n_delivered"]


# ------------------------------------------------------------------ Phase 1 match (independent retries)

@pytest.mark.parametrize("objects", ["measured", "household"])
@pytest.mark.parametrize("profile", ["industrial", "light"])
@pytest.mark.parametrize("env", ["mid-ap", "end-ap", "two-ap"])
def test_independent_retries_reproduce_phase1_published(profile, env, objects):
    """With independent retries the scene tree must give Phase 1's published items per shift
    (results/p0-5-e5c2dd8, evaluation seeds 30-59) within 0.5%; it reproduces them run for run."""
    pub = pd.read_csv(PUB, usecols=["scenario_id", "policy_id", "seed", "n_delivered"])
    scn = make_scenario(profile, env=env, objects=objects)
    ob = OBJECT_SETS[objects]
    td = independent_tree(ob.p_heavy.value, ob.p_light.value, ob.p_heavy.value - ob.offload_penalty.value)
    seeds = list(range(30, 60))
    pols = [TreePolicy("HHH", ("H",) * 3), TreePolicy("LLL", ("L",) * 3), TreePolicy("OOO", ("O:H",) * 3)]
    res = simulate_tree(scn, td, pols, seeds, world=make_world(scn, seeds))
    for k, pid in enumerate(("HHHH", "LLLL", "OOOO")):
        mine = res["n_delivered"][res["policy_index"] == k]
        p = pub[(pub.scenario_id == scn.scenario_id) & (pub.policy_id == pid)].sort_values("seed")
        assert len(p) == 30
        assert abs(mine.mean() / p.n_delivered.mean() - 1) <= 0.005
        assert np.array_equal(mine, p.n_delivered.values)


@pytest.mark.parametrize("profile", ["industrial", "light"])
def test_closed_form_independent_matches_simulator(profile):
    scn = make_scenario(profile, env="mid-ap", objects="measured")
    ob = scn.objects
    td = independent_tree(ob.p_heavy.value, ob.p_light.value, ob.p_heavy.value - ob.offload_penalty.value)
    pols = [TreePolicy("HHH", ("H",) * 3), TreePolicy("LLL", ("L",) * 3), TreePolicy("OOO", ("O:H",) * 3)]
    seeds = list(range(5000, 5300))
    w = make_world(scn, seeds)
    m = policy_means(simulate_tree(scn, td, pols, seeds, world=w), 3)
    vis = (m["n_delivered"] + m["n_abandoned"]).max()
    rs = radio_summary(scn, w, int(1.1 * vis) + 1, scn.shift_s / vis)
    it, _, _ = items_from_means(scn, scene_values(scn, td, pols, 0.975, rs).mean(0), gpu_terms_from_sim(m))
    assert np.all(np.abs(it / m["n_delivered"] - 1) <= 0.003)


# ------------------------------------------------------------------ closed form on a scene tree

@pytest.mark.parametrize("profile", ["industrial", "light"])
def test_closed_form_matches_simulator_on_tree(strong_trees, profile):
    _, tde = strong_trees
    scn = A.scenario(profile)
    pols = [TreePolicy("H-H-H", ("H", "H", "H")), TreePolicy("H-L", ("H", "L", None)),
            TreePolicy("O|H-L", ("H", "L", None), ("O:H", "L", None), "O"),
            TreePolicy("EaEE|H", ("H", None, None), ("H", "E", "E"), "E_after"),
            TreePolicy("Eall2|H", ("H", None, None), ("E", "E", None), "E_all"),
            TreePolicy("L-Lm20-H", ("L", "Lm20", "H"))]
    seeds = list(range(5000, 5300))
    w = make_world(scn, seeds)
    m = policy_means(simulate_tree(scn, tde, pols, seeds, world=w), len(pols))
    vis = (m["n_delivered"] + m["n_abandoned"]).max()
    rs = radio_summary(scn, w, int(1.1 * vis) + 1, scn.shift_s / vis)
    it, _, _ = items_from_means(scn, scene_values(scn, tde, pols, 0.975, rs).mean(0), gpu_terms_from_sim(m))
    assert np.all(np.abs(it / m["n_delivered"] - 1) <= 0.003)


# ------------------------------------------------------------------ planted gain

@pytest.fixture(scope="module")
def strong_analysis(strong_trees):
    tds, tde = strong_trees
    return {p: A.analyse_profile(p, tds, tde, B=4000, full_B=200, sim_B=60, cf_check="extra300", be_B=500, log=lambda s: None)
            for p in ("industrial", "light")}


def test_planted_gain_recovered(strong_analysis):
    """Strong repeat failures: the ceiling edge model has a large true gain. The estimate is close to the
    truth of the selected policies, the truth lies inside the corrected interval, and the gate passes."""
    tt = truth_tree(STRONG, obj_sd=0.3)
    for p, r in strong_analysis.items():
        c = r["_ctx"]
        assert r["closed_form"]["ok"], r["closed_form"]
        for key in ("a_E_after_vs_R", "b_E_all_vs_R"):
            fa, fb = c["comps"][key]
            pa, pb = c["pols"][c["ch"][fa]], c["pols"][c["ch"][fb]]
            ti = true_items(c["scn"], tt, [pa, pb])
            truth = ti[0] / ti[1] - 1
            e = r["comparisons"][key]
            assert truth > 0.05
            assert abs(e["estimate"] - truth) < 0.03, (p, key, e["estimate"], truth)
            assert e["ci95_corrected"][0] <= truth <= e["ci95_corrected"][1], (p, key, e["ci95_corrected"], truth)
    g = A.gate(strong_analysis)
    assert any(v["passes"] for n, v in g.items() if ":a_" in n)
    assert A.decision(g, A.h2(strong_analysis))["overall"].startswith("(a) passes")


def test_requests_and_break_even_reported(strong_analysis):
    for r in strong_analysis.values():
        for f in ("E_after", "E_all"):
            lo, hi = r["requests_per_delivered_ci95"][f]
            assert lo <= r["requests_per_delivered"][r["chosen"][f]] <= hi
            be = r["break_even"][f]["targets"]
            assert set(be) == {"0.03", "0.08"}
            if be["0.03"]["e_star"] is not None and be["0.08"]["e_star"] is not None:
                assert be["0.03"]["e_star"] <= be["0.08"]["e_star"] + 1e-9
        # (a) asks the edge model less often than (b) (§8: about 4-9 times less)
        rq = r["requests_per_delivered"]
        assert rq[r["chosen"]["E_after"]] < rq[r["chosen"]["E_all"]]


# ------------------------------------------------------------------ planted zero gain

def _true_zero_edge(scn, tt, rs):
    """Edge success at which the best E_after policy has zero true gain over the best R (closed form on
    the truth, industrial robot: no GPU terms)."""
    R = r_family()
    Ea = e_after_family()
    ref = find(R, "H-H-H")

    def gain(e):
        it, ab, _ = items_from_means(scn, scene_values(scn, tt, R + Ea, e, rs).mean(0))
        r = max([i for i in range(len(R)) if ab[i] <= ab[ref] + 0.01 + 1e-12], key=lambda i: it[i])
        ok = [len(R) + j for j in range(len(Ea)) if ab[len(R) + j] <= ab[r] + 0.01 + 1e-12]
        if not ok:                                   # no E_after policy passes the guardrail: no gain
            return -1.0
        q = max(ok, key=lambda i: it[i])
        return it[q] / it[r] - 1
    lo, hi = 0.05, 0.975
    assert gain(hi) > 0 > gain(lo)
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        if gain(mid) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def test_planted_zero_gain(strong_trees):
    tds, tde = strong_trees
    scn = A.scenario("industrial")
    tt = truth_tree(STRONG, obj_sd=0.3)
    w = make_world(scn, TRUTH_SEEDS)
    rs = radio_summary(scn, w, 900, scn.shift_s / 800)
    e0 = _true_zero_edge(scn, tt, rs)
    r = A.analyse_profile("industrial", tds, tde, edge_e=e0, B=4000, full_B=200, sim_B=60, cf_check="extra300",
                          be_B=200, log=lambda s: None)
    c = r["_ctx"]
    fa, fb = c["comps"]["a_E_after_vs_R"]
    ti = true_items(scn, tt, [c["pols"][c["ch"][fa]], c["pols"][c["ch"][fb]]], e0)
    truth = ti[0] / ti[1] - 1
    e = r["comparisons"]["a_E_after_vs_R"]
    assert truth <= 0.01
    assert abs(e["estimate"]) < 0.03, e["estimate"]
    assert e["ci95_corrected"][0] <= truth <= e["ci95_corrected"][1]
    h = A.holm({"a": (e["estimate"], c["cent"]["a_E_after_vs_R"], e["se_shift"])}, 0.03, "lo")
    assert not h["a"]["rejected"]


# ------------------------------------------------------------------ planted repeat failures

def test_planted_repeat_failures_recovered(strong_rows):
    r = A.retry_analysis(strong_rows, "H", 20_000, 1)
    tr = truth_retry_obj(STRONG, 0.3)               # the rows carry an object-level shift (obj_sd = 0.3)
    rep_true = tr["r_same"] - tr["r_pred"]
    assert rep_true < -0.15
    lo, hi = r["repeat_effect_ci95"]
    assert lo <= rep_true <= hi, (r["repeat_effect"], rep_true, (lo, hi))
    assert abs(r["repeat_effect"] - rep_true) < 0.05
    sd_true = tr["r_pred"] - tr["p_first"]
    assert abs(r["scene_difficulty_part"] - sd_true) < 0.04
    assert not r["equivalent"]                    # d is far outside +-0.11


def truth_retry_obj(t: Truth, obj_sd, n=400_000, seed=5):
    rng = np.random.default_rng(seed)
    lg = t.a["H"] + rng.normal(0, t.sig_scene, n) + rng.normal(0, t.sig_net, n) + rng.normal(0, obj_sd, n)
    p1 = 1 / (1 + np.exp(-lg))
    p2 = 1 / (1 + np.exp(-(lg + t.rho_same)))
    w = 1 - p1
    return {"p_first": float(p1.mean()), "r_same": float((w * p2).sum() / w.sum()), "r_pred": float((p1 * w).sum() / w.sum())}


def test_no_repeat_effect_when_independent():
    """Scene difficulty only: d < 0 comes from difficulty, and the repeat effect is near zero."""
    t = Truth(sig_scene=1.0)
    df = A.prepare(pd.DataFrame(make_rows(t, seed=3)))
    r = A.retry_analysis(df, "H", 20_000, 2)
    tr = truth_retry(t)
    lo, hi = r["repeat_effect_ci95"]
    assert lo <= 0.0 <= hi
    assert abs(r["repeat_effect"]) < 0.04
    assert r["d_same_minus_first"] < 0
    assert abs(r["scene_difficulty_part"] - (tr["r_pred"] - tr["p_first"])) < 0.04


# ------------------------------------------------------------------ building blocks

def test_holm_step_down():
    rng = np.random.default_rng(0)
    fam = {"big": (0.20, 0.20 + 0.02 * rng.standard_normal(50_000), 0.0),
           "mid": (0.06, 0.06 + 0.02 * rng.standard_normal(50_000), 0.0),
           "none": (0.00, 0.00 + 0.02 * rng.standard_normal(50_000), 0.0)}
    h = A.holm(fam, 0.03, "lo")
    assert h["big"]["rejected"] and not h["none"]["rejected"]
    assert h["big"]["level"] == pytest.approx(A.A1 / 3)
    # once a test fails, every later one fails
    order = sorted(h, key=lambda n: h[n]["p_one_sided"])
    seen_fail = False
    for n in order:
        if not h[n]["rejected"]:
            seen_fail = True
        elif seen_fail:
            raise AssertionError("Holm step-down violated")
    # a single corrected 95% bound is the 1.25% quantile
    d = rng.standard_normal(200_000)
    assert A.one_sided_bound(0.0, d, 0.0, A.A1, "lo") == pytest.approx(np.quantile(d, 0.0125), abs=1e-9)


def test_two_stage_weights():
    rng = np.random.default_rng(1)
    so = np.repeat(np.arange(48), 5)
    W = A.two_stage_weights(rng, so, 20_000)
    assert np.allclose(W.sum(1), 1)
    assert np.allclose(W.mean(0), 1 / 240, rtol=0.03)
    per_obj = np.stack([W[:, so == k].sum(1) for k in range(48)], 1)
    # object totals ~ Multinomial(48, 1/48) / 48: variance (1/48)(1 - 1/48) / 48
    assert per_obj.var(0).mean() == pytest.approx((1 / 48) * (1 - 1 / 48) / 48, rel=0.06)


def test_loader_reads_pilot_format(tmp_path):
    rows = make_rows(Truth(), n_obj=2, seeds=range(2000, 2002), seed=4, error_rate=0.01)
    f = tmp_path / "Obj00.jsonl"
    with open(f, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
        fh.write(json.dumps({"scene_done": ["Obj00", 2000], "trials": 10}) + "\n")
        fh.write(json.dumps({"scene_error": ["Obj00", 2001], "error": "x"}) + "\n")
    df = A.load_rows(str(tmp_path))
    assert len(df) == len(rows)
    assert set(df.otype) <= set(A.OUTCOMES)
    assert (df.outcome == "error").sum() == (df.otype == "lost").sum() - sum(r["outcome"] == "lost" for r in rows)
    td, missing, _ = A.build_tree(df)
    assert len(td.scenes) == 4
    probs = np.concatenate([td.p1.reshape(-1, 5), td.p2.reshape(-1, 5), td.p3.reshape(-1, 5), td.p1o])
    assert np.allclose(probs.sum(1), 1)
    assert (td.n1o == 4).all()


# ------------------------------------------------------------------ the offload path O (Addendum 5 item 3)

O_PEN = Truth(rho_same=-1.5, rho_mask=-0.8, rho_other=-0.4, o_shift=-0.5)


@pytest.fixture(scope="module")
def o_rows():
    return A.prepare(pd.DataFrame(make_rows(O_PEN, seed=11, obj_sd=0.3)))


def test_o_rows_loaded_and_penalty_recovered(o_rows):
    td, missing, _ = A.build_tree(o_rows)
    assert not [m for m in missing if m[2] == "O"]
    assert (td.n1o == 4).all() and np.allclose(td.p1o.sum(1), 1)
    # O and the initial-scene hand-placed rows leave H's and L's first attempts and the on-robot mix alone
    plain, _, _ = A.build_tree(o_rows[~((o_rows.hist_len == 0) & o_rows.option.isin(["O", "oracle"]))])
    assert np.array_equal(td.p1, plain.p1) and np.array_equal(td.pooled_fail_mix, plain.pooled_fail_mix)
    true_pen = truth_tree(O_PEN, obj_sd=0.3).o_delta
    assert true_pen > 0.04
    est = A.o_penalty(td)[0]
    assert abs(est - true_pen) < 0.03, (est, true_pen)
    _, so = td.scene_objects()
    d = A.o_penalty(td, A.two_stage_weights(np.random.default_rng(3), so, 20_000))
    lo, hi = np.percentile(d, [2.5, 97.5])
    assert lo <= true_pen <= hi and hi - lo > 0.01
    # O better than H: penalty 0 (the owner's cap)
    better = A.prepare(pd.DataFrame(make_rows(Truth(o_shift=0.6), n_obj=20, seed=12)))
    assert A.o_penalty(A.build_tree(better)[0])[0] == 0.0


def test_o_versions_and_node_rows(o_rows):
    td = A.build_tree(o_rows)[0]
    m, e, n = A.with_o(td, "measured"), A.with_o(td, "equal"), A.with_o(td, "minus")
    assert m.o_delta == pytest.approx(A.o_penalty(td)[0]) and np.array_equal(m.p1o, td.p1o)
    assert np.array_equal(e.p1o, td.p1[:, 0]) and e.o_delta == 0
    assert np.allclose(n.p1o[:, 0], np.maximum(td.p1[:, 0, 0] - A.O_PHASE1, 0)) and n.o_delta == A.O_PHASE1
    S = len(td.scenes)
    sc = np.arange(S)
    full = lambda c: np.full(S, code(c))            # noqa: E731
    # offloaded first attempt: O's own measured rows
    assert np.allclose(node_rows(m, sc, 0, STOP, STOP, full("O:H"), 0.975), m.p1o)
    # offloaded attempt 2 after an offloaded failure (history stored as H): H's node, success minus the penalty
    r2 = node_rows(m, sc, 1, code("H"), STOP, full("O:H"), 0.975)
    assert np.allclose(r2, shift_success(m.p2[:, 0, 0], m.o_delta, m.pooled_fail_mix))
    assert np.allclose(r2.sum(1), 1) and np.all(r2[:, 0] <= m.p2[:, 0, 0, 0] + 1e-12)
    # an on-robot attempt after an O failure uses H's saved failure state (the owner's assumption)
    assert np.allclose(node_rows(m, sc, 1, code("H"), STOP, full("L"), 0.975), m.p2[:, 0, 1])


def test_e_after_may_offload_first():
    Ea = e_after_family()
    assert len(Ea) == 126 and len({p.name for p in Ea}) == 126
    off = [p for p in Ea if p.up_seq[0] == "O:H"]
    assert len(off) == 42 and all(p.seq[0] == "H" for p in off)
    assert not any(uses_offload_after_first(p) for p in Ea)        # E_after never depends on the penalty
    assert any(uses_offload_after_first(p) for p in o_family())
    pols, idx = A.families()
    assert len(idx["E_after"]) == 126


@pytest.fixture(scope="module")
def o_analysis(o_rows):
    sel, ev = A.split(o_rows)
    tds, tde = A.build_tree(sel, dur_from=o_rows)[0], A.build_tree(ev, dur_from=o_rows)[0]
    kw = dict(B=4000, full_B=0, sim_B=60, cf_check="extra300", be_B=0, log=lambda s: None)
    return {mode: A.analyse_profile("industrial", tds, tde, o_mode=mode, **kw) for mode in ("measured", "measured_fixed", "equal", "minus")}


def test_planted_o_penalty_through_shift_analysis(o_analysis):
    r = o_analysis["measured"]
    tt = truth_tree(O_PEN, obj_sd=0.3)
    c = r["_ctx"]
    assert r["closed_form"]["ok"], r["closed_form"]
    lo, hi = r["o"]["penalty_eval_ci95"]
    assert hi > lo
    checked = 0
    for key in ("O_vs_R", "a_E_after_vs_R", "E_after_vs_O"):
        if key not in c["comps"]:
            continue
        fa, fb = c["comps"][key]
        ti = true_items(c["scn"], tt, [c["pols"][c["ch"][fa]], c["pols"][c["ch"][fb]]])
        truth = ti[0] / ti[1] - 1
        e = r["comparisons"][key]
        assert abs(e["estimate"] - truth) < 0.03, (key, e["estimate"], truth)
        assert e["ci95_corrected"][0] <= truth <= e["ci95_corrected"][1], (key, e["ci95_corrected"], truth)
        checked += 1
    assert checked >= 2


def test_o_penalty_uncertainty_reaches_intervals(o_rows, o_analysis):
    """Resampling the penalty in each replicate widens the spread of a comparison whose policy offloads
    attempts 2-3 (O|H-H-H against H-H-H); the penalty grid reproduces the point estimate."""
    _, ev = A.split(o_rows)
    td = A.with_o(A.build_tree(ev, dur_from=o_rows)[0], "measured")
    assert td.o_delta > 0
    scn = A.scenario("industrial")
    pols = [o_family()[find(o_family(), "O|H-H-H")], TreePolicy("H-H-H", ("H", "H", "H"))]
    assert uses_offload_after_first(pols[0])
    w = make_world(scn, TRUTH_SEEDS)
    rs = radio_summary(scn, w, 900, scn.shift_s / 800)
    V = scene_values(scn, td, pols, 0.975, rs)
    og = A.OGrid(scn, td, pols, [0], 0.975, rs, td.o_delta)
    _, so = td.scene_objects()
    W = A.two_stage_weights(np.random.default_rng(5), so, 4000)
    d = A.o_penalty(td, W)
    fixed = np.full(len(d), td.o_delta)
    assert np.allclose(og.means(W[:20], V, fixed[:20]), np.einsum("bs,spk->bpk", W[:20], V), rtol=1e-4)
    it_r, _, _ = items_from_means(scn, og.means(W, V, d))
    it_f, _, _ = items_from_means(scn, og.means(W, V, fixed))
    g_r, g_f = it_r[:, 0] / it_r[:, 1] - 1, it_f[:, 0] / it_f[:, 1] - 1
    assert g_r.std() > 1.05 * g_f.std(), (g_r.std(), g_f.std())
    # in the full analysis, the fixed-penalty run carries no penalty spread and the resampled run does
    a, b = o_analysis["measured"], o_analysis["measured_fixed"]
    assert a["o"]["penalty_eval_ci95"][1] > a["o"]["penalty_eval_ci95"][0]
    assert b["o"]["penalty_eval_ci95"][0] == b["o"]["penalty_eval_ci95"][1]


def test_o_sensitivity_flags(o_analysis):
    versions = {m: {"gate": A.gate({"industrial": o_analysis[m]}), "profiles": {"industrial": o_analysis[m]}}
                for m in ("measured", "equal", "minus")}
    f = A.o_flags(versions)
    assert set(f["gate"]) == {"industrial:a_E_after_vs_R", "industrial:b_E_all_vs_R"}
    for v in list(f["gate"].values()) + list(f["comparisons"].values()):
        assert isinstance(v["depends_on_O_version"], bool)
    # E_all never uses O: its comparison against R is the same under every O version
    est = f["comparisons"]["industrial:b_E_all_vs_R"]["estimate"]
    assert est["measured"] == pytest.approx(est["equal"]) == pytest.approx(est["minus"])
    same = A.o_flags({"x": versions["equal"], "y": versions["equal"]})
    assert not any(v["depends_on_O_version"] for v in same["gate"].values())


# ------------------------------------------------------------------ movement groups (Addendum 5 item 6)

def test_distance_groups(strong_rows):
    d = A.distance_split(strong_rows, 2000, 1)
    pm = A.parent_move_mm(strong_rows)
    for m in ("H", "L"):
        groups = {k: g for k, g in d[m].items() if isinstance(g, dict)}
        assert set(groups) == {name for _, _, name in A.MOVE_BINS}
        n_states = sum(1 for (o, p, h) in pm if h == (m,))
        assert sum(g["failures"] for g in groups.values()) + d[m]["no_distance_recorded"] == n_states
        for g in groups.values():
            assert g["conclusion_allowed"] == (g["failures"] >= A.MIN_GROUP)
            assert ("repeat_effect_ci95" in g) == g["conclusion_allowed"]
