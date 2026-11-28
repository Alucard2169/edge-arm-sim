"""Tests for the power model, channel model and shift simulator (P0-2, P0-3)."""

import math

import numpy as np
import pytest

from sim.params import ENVIRONMENTS, RadioParams, TaskParams, with_values
from sim.policies import REFERENCE, Policy, all_codes, constant
from sim.radio import World, path_loss_db, rate_mbps_from_rx
from sim.shift import ENERGY_COMPONENTS, make_scenario, make_world, simulate
from scripts.closed_form import expected_constant_policy


# ------------------------------------------------------------------ radio

def test_path_loss_matches_3gpp_inf_hand_values():
    # d = 30 m, fc = 5.2 GHz: LOS 31.84 + 21.5*1.4771 + 19*0.7160 = 77.21 dB,
    # DL 18.6 + 35.7*1.4771 + 20*0.7160 = 85.65 dB -> max = 85.65 dB
    assert path_loss_db(30.0, 5.2) == pytest.approx(85.65, abs=0.02)
    # Near the AP the LOS bound applies: d = 1 m -> LOS 45.45 dB, DL 32.92 dB
    assert path_loss_db(1.0, 5.2) == pytest.approx(45.45, abs=0.02)


@pytest.mark.parametrize("rx, mbps", [(-90, 0.0), (-82, 6.5), (-79.5, 6.5), (-79, 13.0), (-50, 78.0)])
def test_mcs_table(rx, mbps):
    r = RadioParams()
    assert rate_mbps_from_rx(rx, r) == pytest.approx(mbps * r.mac_efficiency.value)


def _world(radio=None, seeds=range(200), t_max=2000.0, env="mid-ap"):
    return World(ENVIRONMENTS[env], radio or RadioParams(), list(seeds), t_max, 50, 3)


def test_spatial_correlation_matches_gudmundson():
    w = _world()
    lag = int(10.0 / 0.5)                                   # 10 m = d_c
    s = w.S[:, 0, :].astype(float)
    r = np.mean([np.corrcoef(s[:, i], s[:, i + lag])[0, 1] for i in range(0, w.nx - lag, 10)])
    assert r == pytest.approx(math.exp(-1.0), abs=0.05)


def test_temporal_correlation_matches_tau():
    w = _world()
    lag = int(5.0 / 0.5)                                    # 5 s = tau
    s = w.T[:, 0, :].astype(float)
    r = np.mean([np.corrcoef(s[:, i], s[:, i + lag])[0, 1] for i in range(0, 3000, 50)])
    assert r == pytest.approx(math.exp(-1.0), abs=0.05)


def test_reading_predicts_upload_as_configured():
    """Correlation of the decision-time reading with the upload-time
    received power at one place: (1-a) + a*exp(-s/tau), shrunk by noise."""
    rd = RadioParams()
    w = _world(rd)
    n = len(w.seeds)
    seed_idx = np.arange(n)
    x = np.full(n, 60.0)
    t_up = np.full(n, 1000.0)
    s, a, tau, sig, nz = (rd.staleness_s.value, rd.temporal_share.value, rd.temporal_tau_s.value,
                          rd.sigma_db.value, rd.meas_noise_db.value)
    rng = np.random.default_rng(0)
    reads, ups = [], []
    for k in range(20):                                     # several times to beat sampling noise
        tt = t_up + 37.0 * k
        reads.append(w.rx_dbm(seed_idx, x, tt - s) + nz * rng.standard_normal(n))
        ups.append(w.rx_dbm(seed_idx, x, tt))
    r = np.corrcoef(np.concatenate(reads), np.concatenate(ups))[0, 1]
    expected = ((1 - a) + a * math.exp(-s / tau)) * sig ** 2 / math.sqrt((sig ** 2 + nz ** 2) * sig ** 2)
    assert r == pytest.approx(expected, abs=0.03)


def test_world_is_deterministic_and_shared():
    a, b = _world(seeds=[3, 4]), _world(seeds=[3, 4])
    np.testing.assert_array_equal(a.S, b.S)
    np.testing.assert_array_equal(a.u_succ, b.u_succ)
    # Same seed in a different batch gets the same world.
    c = _world(seeds=[9, 4])
    np.testing.assert_array_equal(a.S[1], c.S[1])


# ------------------------------------------------------------- simulator

@pytest.fixture(scope="module")
def ind_runs():
    scn = make_scenario("industrial", "mid-ap", "household", 8.0, 1.0)
    seeds = list(range(4))
    pols = list(REFERENCE.values())
    return scn, simulate(scn, pols, seeds, make_world(scn, seeds))


def test_energy_components_sum_to_total(ind_runs):
    _, res = ind_runs
    r = res.runs
    total = sum(r[f"energy_{c}_j"] for c in ENERGY_COMPONENTS)
    np.testing.assert_allclose(total, r["energy_total_j"], rtol=1e-9)


def test_runs_end_on_shift_or_depletion(ind_runs):
    scn, res = ind_runs
    df = res.runs_frame()
    assert set(df.end_reason) <= {"shift_end", "depleted"}
    dep = df[df.end_reason == "depleted"]
    # Usable battery is empty to within one attempt's energy.
    assert (dep.energy_total_j >= scn.energy_budget_j).all()
    assert (dep.energy_total_j <= scn.energy_budget_j + 6000).all()


def test_retries_bounded(ind_runs):
    _, res = ind_runs
    r = res.runs
    items = r["n_delivered"] + r["n_skipped"]
    assert (r["n_attempts"] <= 3 * (items + 1)).all()


def test_identical_policies_give_identical_runs():
    scn = make_scenario("light", "end-ap", "adversarial", 2.0, 1.0)
    seeds = [0, 1]
    res = simulate(scn, [Policy(), Policy()], seeds, make_world(scn, seeds))
    for k, v in res.runs.items():
        if k != "policy_index":
            np.testing.assert_array_equal(v[:2], v[2:])


def test_pairing_same_world_draws_for_same_item_attempt():
    """W27 fixed for the new simulator: offloading does not consume
    shared randomness, so a policy's early items are unaffected by what
    another policy did. HHHH and OOOO see the same success draw on item 0."""
    scn = make_scenario("industrial", "two-ap", "adversarial", 1.0, 1.0)
    seeds = [5]
    w = make_world(scn, seeds)
    res = simulate(scn, [constant("H"), constant("O")], seeds, w, log_policies={0, 1})
    lg = res.attempts_log
    a0 = lg[(lg.policy_index == 0) & (lg.item_index == 0) & (lg.attempt_index == 0)].iloc[0]
    u = w.u_succ[0, 0, 0]
    assert a0.predicted_success == (u[1] < scn.objects.p_heavy.value)


# ------------------------------------------------------ closed-form check

@pytest.mark.parametrize("profile", ["industrial", "light"])
@pytest.mark.parametrize("path", ["L", "H"])
def test_energy_per_delivered_matches_closed_form(profile, path):
    """Simulator vs closed form for local constant policies, no battery or
    time limit binding, within 1% (W4 completion criterion)."""
    scn = make_scenario(profile, "mid-ap", "adversarial", 4.0, 1.0)
    scn = type(scn)(with_values(scn.profile, capacity_j=1e12), scn.objects, scn.env,
                    scn.shift_s, scn.soc0, scn.task, scn.radio)
    seeds = list(range(6))
    res = simulate(scn, [constant(path)], seeds, make_world(scn, seeds))
    sim_epi = res.runs["energy_total_j"].sum() / res.runs["n_delivered"].sum()
    cf = expected_constant_policy(scn, path)
    assert sim_epi == pytest.approx(cf["energy_per_delivered_j"], rel=0.01)


def test_attempt_log_selects_by_seed_value():
    scn = make_scenario("industrial", "mid-ap", "household", 0.2, 1.0)
    seeds = [30, 31]
    res = simulate(scn, [Policy()], seeds, make_world(scn, seeds), log_policies={0}, log_seeds={31})
    assert set(res.attempts_log.seed) == {31}


def test_cascade_never_escalating_equals_always_light():
    scn = make_scenario("light", "mid-ap", "adversarial", 1.0, 1.0)
    seeds = [0, 1]
    w = make_world(scn, seeds)
    res = simulate(scn, [Policy(kind="cascade", tau=-1e9, auc=0.8), constant("L")], seeds, w)
    for k in ("n_delivered", "n_attempts", "energy_total_j"):
        np.testing.assert_allclose(res.runs[k][:2], res.runs[k][2:])
    assert res.runs["n_escalated"].sum() == 0


def test_cascade_escalation_share_follows_auc():
    """With tau = 0, an uninformative score escalates about half of
    attempts; an informative one escalates about the failure share."""
    scn = make_scenario("industrial", "mid-ap", "adversarial", 2.0, 1.0)
    seeds = list(range(4))
    w = make_world(scn, seeds)
    res = simulate(scn, [Policy(kind="cascade", tau=0.0, auc=0.5, network="none"),
                         Policy(kind="cascade", tau=0.0, auc=0.999, network="none")], seeds, w)
    r = res.runs
    share = [r["n_escalated"][k * 4:(k + 1) * 4].sum() / r["n_attempts"][k * 4:(k + 1) * 4].sum() for k in (0, 1)]
    assert abs(share[0] - 0.5) < 0.05
    assert share[1] < 0.2 + 0.05


def test_wilson_ci_known_values():
    """Wilson 95% intervals (P1-2); reference values from the closed form."""
    from sim.experiment import wilson_ci
    lo, hi = wilson_ci(8, 10)
    assert lo == pytest.approx(0.4902, abs=1e-4) and hi == pytest.approx(0.9433, abs=1e-4)
    lo, hi = wilson_ci(0, 20)
    assert lo == 0.0 and hi == pytest.approx(0.1611, abs=1e-4)
    lo, hi = wilson_ci(20, 20)
    assert hi == 1.0 and lo == pytest.approx(0.8389, abs=1e-4)


def test_measured_object_set_and_frame_bits_override():
    """P1-2 measured set: observed values, its own frame size; cited sets keep 400 kbit."""
    from sim.params import MEASURED, MEASURED_LIGHT_AUC
    from sim.shift import make_scenario
    assert MEASURED.p_light.label == MEASURED.p_heavy.label == "observed"
    assert MEASURED.p_heavy.value - MEASURED.offload_penalty.value == pytest.approx(0.750)
    assert make_scenario(objects="measured").task.frame_bits.value == 21_736.0
    assert make_scenario(objects="household").task.frame_bits.value == 400_000.0
    assert 0.5 < MEASURED_LIGHT_AUC.value < 0.6
