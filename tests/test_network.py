"""Characterisation tests for sim/network.py (P0-0, W17).

Hand values below were computed independently with plain `math`
(rate = B log2(1 + P_tx G0 d^-gamma / N), shadowing switched off).
They are the handover's [calc] medians for AGV (1, 0).
"""

import math

import numpy as np
import pytest

from sim.network import NetworkChannel, NetworkConfig

AGV_XY = (1.0, 0.0)


def test_defaults():
    cfg = NetworkConfig()
    assert cfg.basestation_xy == (0.0, 5.0)
    assert cfg.g0 == 5e-8
    assert cfg.gamma == 3.5
    assert cfg.shadow_sigma_db == 6.0
    assert cfg.tx_power_w == 0.1
    assert cfg.noise_w == 1e-10
    assert cfg.bandwidth_hz == 20e6
    assert cfg.good_threshold_bps == 2e6


@pytest.mark.parametrize(
    "bs_y, expected_bps",
    [
        (2.0, 39_932_818.95),
        (5.0, 4_456_568.276),
        (10.0, 444_897.1748),
        (20.0, 40_120.83034),
    ],
)
def test_shannon_rate_without_shadowing(bs_y, expected_bps):
    ch = NetworkChannel(NetworkConfig(basestation_xy=(0.0, bs_y), shadow_sigma_db=0.0))
    rate, good = ch.sample(AGV_XY)
    assert rate == pytest.approx(expected_bps, rel=1e-6)
    assert good == (expected_bps >= 2e6)


def test_distance_floor_at_10cm():
    ch = NetworkChannel(NetworkConfig(basestation_xy=(0.0, 0.0), shadow_sigma_db=0.0))
    assert ch.sample((0.0, 0.0))[0] == pytest.approx(ch.sample((0.05, 0.0))[0])


def test_seeded_channel_is_deterministic():
    a = NetworkChannel(NetworkConfig(seed=123))
    b = NetworkChannel(NetworkConfig(seed=123))
    assert [a.sample(AGV_XY) for _ in range(50)] == [b.sample(AGV_XY) for _ in range(50)]


def test_reset_replays_sequence():
    ch = NetworkChannel(NetworkConfig(seed=9))
    first = [ch.sample(AGV_XY)[0] for _ in range(10)]
    ch.reset()
    assert [ch.sample(AGV_XY)[0] for _ in range(10)] == first


def test_shadowing_is_iid_per_call():
    """Documents W3: successive samples at the same position are
    uncorrelated. P0-3 is expected to replace this with correlated
    shadowing; update this test then."""
    ch = NetworkChannel(NetworkConfig(seed=1))
    x = np.log([ch.sample(AGV_XY)[0] for _ in range(4000)])
    r = np.corrcoef(x[:-1], x[1:])[0, 1]
    assert abs(r) < 0.05


def test_p_good_matches_lognormal_closed_form():
    # BS (0,5): P(rate >= 2 Mbps) = Q(ln(snr_needed / snr_median) / sigma_ln)
    cfg = NetworkConfig(seed=2024)
    ch = NetworkChannel(cfg)
    d2 = 1.0 + 25.0
    snr_med = cfg.tx_power_w * cfg.g0 * d2 ** (-cfg.gamma / 2) / cfg.noise_w
    snr_need = 2 ** (cfg.good_threshold_bps / cfg.bandwidth_hz) - 1
    sigma_ln = cfg.shadow_sigma_db * math.log(10) / 10
    p = 0.5 * math.erfc(math.log(snr_need / snr_med) / sigma_ln / math.sqrt(2))
    n = 20_000
    hits = sum(ch.sample(AGV_XY)[1] for _ in range(n))
    se = math.sqrt(p * (1 - p) / n)
    assert abs(hits / n - p) < 4 * se
    assert p == pytest.approx(0.7295, abs=1e-3)
