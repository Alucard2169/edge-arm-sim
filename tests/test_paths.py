"""Characterisation tests for sim/paths.py (P0-0, W17)."""

import math

import pytest

from sim.network import NetworkChannel, NetworkConfig
from sim.paths import (
    HeavyLocal,
    HeavyLocalConfig,
    LightLocal,
    LightLocalConfig,
    Offload,
    OffloadConfig,
)

AGV_XY = (1.0, 0.0)


def _quiet_channel(bs_y=5.0):
    return NetworkChannel(NetworkConfig(basestation_xy=(0.0, bs_y), shadow_sigma_db=0.0))


def test_light_defaults():
    c = LightLocalConfig()
    assert (c.latency_base_s, c.compute_power_w, c.success_rate, c.latency_jitter_frac) == \
        (0.080, 0.4, 0.85, 0.20)


def test_heavy_defaults():
    c = HeavyLocalConfig()
    assert (c.latency_base_s, c.compute_power_w, c.success_rate, c.latency_jitter_frac) == \
        (0.400, 5.0, 0.95, 0.20)


def test_offload_defaults():
    c = OffloadConfig()
    assert (c.latency_base_s, c.frame_size_bits, c.tx_power_w, c.success_rate,
            c.rtt_overhead_s, c.latency_jitter_frac) == (0.030, 400_000, 0.1, 0.95, 0.010, 0.20)


@pytest.mark.parametrize("cls, cfg_cls", [(LightLocal, LightLocalConfig), (HeavyLocal, HeavyLocalConfig)])
def test_local_energy_is_latency_times_power(cls, cfg_cls):
    cfg = cfg_cls(seed=11)
    p = cls(cfg)
    ch = _quiet_channel()
    for _ in range(200):
        r = p.execute(AGV_XY, ch)
        assert r.energy_j == r.latency_s * cfg.compute_power_w
        assert cfg.latency_base_s * 0.8 <= r.latency_s <= cfg.latency_base_s * 1.2
        assert r.compute_latency_s == r.latency_s
        assert r.tx_latency_s == 0.0


def test_local_paths_do_not_touch_network_rng():
    ch = NetworkChannel(NetworkConfig(seed=5))
    ref = NetworkChannel(NetworkConfig(seed=5))
    LightLocal(LightLocalConfig(seed=1)).execute(AGV_XY, ch)
    HeavyLocal(HeavyLocalConfig(seed=1)).execute(AGV_XY, ch)
    assert ch.sample(AGV_XY) == ref.sample(AGV_XY)


def test_offload_latency_and_energy_formula():
    ch = _quiet_channel(bs_y=5.0)
    rate = 4_456_568.276  # hand value, see test_network
    p = Offload(OffloadConfig(seed=3))
    r = p.execute(AGV_XY, ch)
    tx = 400_000 / rate
    assert r.data_rate_bps == pytest.approx(rate, rel=1e-6)
    assert r.tx_latency_s == pytest.approx(tx, rel=1e-6)
    assert r.latency_s == pytest.approx(r.compute_latency_s + tx + 0.010, rel=1e-9)
    assert r.energy_j == pytest.approx(tx * 0.1, rel=1e-9)
    assert 0.030 * 0.8 <= r.compute_latency_s <= 0.030 * 1.2


def test_offload_draws_one_extra_network_sample():
    """Documents W3/W27: Offload.execute() re-samples the channel."""
    ch = NetworkChannel(NetworkConfig(seed=5))
    ref = NetworkChannel(NetworkConfig(seed=5))
    Offload(OffloadConfig(seed=1)).execute(AGV_XY, ch)
    ref.sample(AGV_XY)
    assert ch.sample(AGV_XY) == ref.sample(AGV_XY)


@pytest.mark.parametrize(
    "cls, rate",
    [(LightLocal, 0.85), (HeavyLocal, 0.95), (Offload, 0.95)],
)
def test_success_frequency_matches_rate(cls, rate):
    p = cls() if cls is not Offload else Offload()
    p.reset(seed=777)
    ch = _quiet_channel()
    n = 20_000
    hits = sum(p.execute(AGV_XY, ch).success for _ in range(n))
    assert abs(hits / n - rate) < 4 * math.sqrt(rate * (1 - rate) / n)


def test_seeded_paths_are_deterministic():
    a, b = HeavyLocal(HeavyLocalConfig(seed=42)), HeavyLocal(HeavyLocalConfig(seed=42))
    ch = _quiet_channel()
    assert [a.execute(AGV_XY, ch) for _ in range(20)] == [b.execute(AGV_XY, ch) for _ in range(20)]
