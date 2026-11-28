"""Characterisation tests for sim/battery.py (P0-0, W17)."""

import pytest

from sim.battery import Battery, BatteryConfig


def test_defaults():
    cfg = BatteryConfig()
    assert cfg.capacity_j == 360_000.0
    assert cfg.soc_initial == 1.0
    assert cfg.soc_low_threshold == 0.30


def test_consume_drains_and_accumulates():
    b = Battery(BatteryConfig(capacity_j=100.0))
    b.consume(25.0)
    b.consume(5.0)
    assert b.remaining_j() == pytest.approx(70.0)
    assert b.total_consumed_j() == pytest.approx(30.0)
    assert b.state_of_charge() == pytest.approx(0.70)


def test_low_threshold_is_strictly_below_30_percent():
    b = Battery(BatteryConfig(capacity_j=100.0, soc_initial=0.30))
    assert not b.is_low()            # exactly 30% is not Low
    b.consume(1e-9)
    assert b.is_low()


def test_consume_clamps_at_zero_but_counts_full_draw():
    b = Battery(BatteryConfig(capacity_j=10.0, soc_initial=0.1))
    b.consume(5.0)
    assert b.remaining_j() == 0.0
    assert b.is_depleted()
    assert b.total_consumed_j() == pytest.approx(5.0)


def test_negative_consume_rejected():
    with pytest.raises(ValueError):
        Battery().consume(-1.0)


def test_reset_restores_initial_soc():
    b = Battery(BatteryConfig(capacity_j=50.0, soc_initial=0.5))
    b.consume(10.0)
    b.reset()
    assert b.remaining_j() == pytest.approx(25.0)
    assert b.total_consumed_j() == 0.0


@pytest.mark.parametrize(
    "kwargs",
    [dict(capacity_j=0.0), dict(soc_initial=1.5), dict(soc_low_threshold=-0.1)],
)
def test_config_validation(kwargs):
    with pytest.raises(ValueError):
        BatteryConfig(**kwargs)
