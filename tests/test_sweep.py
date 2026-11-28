"""Characterisation tests for scripts/s9_sweep.py (P0-0, W17).

The values pinned here are the behaviour of commit 5ac0ea1. P0-2 and
P0-3 change the model on purpose; when they do, update the pinned
values in the same commit and say so in PROGRESS.md.
"""

import json

import pytest

from scripts import s9_sweep as sw
from sim.metrics import write_manifest

VARIANTS = ["rule-based", "always-light", "always-heavy", "always-offload"]


def _run(variant, soc=0.5, bs=(0.0, 5.0), cycles=10, seed_idx=0):
    return sw.run_one(variant, soc, bs, cycles, seed_idx)


def test_sweep_constants():
    assert sw.DECISION_AGV_XY == (1.0, 0.0)
    assert sw.FIXED_MOTION_TIME_S == 12.0
    assert sw.SWEEP_BATTERY_CAPACITY_J == 15.0
    assert sw.SWEEP_SOC_LOW_THRESHOLD == 0.30


def test_stable_seed_is_process_independent():
    # md5-based, so unaffected by PYTHONHASHSEED.
    assert sw._stable_seed("a") == 0x0CC175B9   # md5("a") = 0cc175b9...


@pytest.mark.parametrize("variant", VARIANTS)
def test_run_one_is_deterministic(variant):
    assert _run(variant) == _run(variant)


def test_cycle_timing_bookkeeping():
    outs = _run("rule-based")
    t = 0.0
    for o in outs:
        assert o.started_at_s == t
        assert o.finished_at_s == pytest.approx(t + 12.0 + o.path_result.latency_s)
        assert o.physically_delivered == o.path_result.success   # no retries (W4)
        t = o.finished_at_s


def test_characterisation_quick_grid_seed0():
    """Pinned from `s9_sweep --quick` at 5ac0ea1 (first row printed)."""
    outs = _run("rule-based", soc=0.5, bs=(0.0, 5.0))
    counts = {p: sum(o.path_name == p for o in outs) for p in ("light-local", "heavy-local", "offload")}
    assert len(outs) == 10
    assert counts == {"light-local": 2, "heavy-local": 2, "offload": 6}
    assert sum(o.path_result.energy_j for o in outs) == pytest.approx(3.949, abs=5e-4)


def test_always_heavy_depletes_15j_battery():
    # 7.5 J at SoC 0.5, about 2 J per heavy pick -> 4 cycles [calc].
    assert len(_run("always-heavy", soc=0.5)) == 4
    # From full charge: about 8 cycles [calc in HANDOVER F].
    assert 7 <= len(_run("always-heavy", soc=1.0)) <= 8


def test_all_variants_see_same_first_channel_sample():
    first = {v: _run(v)[0].data_rate_bps for v in VARIANTS}
    assert len(set(first.values())) == 1


def test_non_offloading_variants_stay_paired():
    a, b = _run("always-light"), _run("always-heavy")
    n = min(len(a), len(b))
    assert [o.data_rate_bps for o in a[:n]] == [o.data_rate_bps for o in b[:n]]


@pytest.mark.xfail(strict=True, reason="W27 in the frozen legacy sweep (scripts/s9_sweep.py): "
                   "Offload.execute() draws a second channel sample. s9_sweep is kept unchanged so "
                   "results/baseline-a1581a4 stays reproducible; the evaluation uses sim/shift.py, "
                   "where pairing holds (tests/test_shift.py::test_pairing_*).")
def test_all_variants_paired_on_every_cycle():
    runs = {v: _run(v, soc=1.0, bs=(0.0, 5.0)) for v in VARIANTS}
    n = min(len(r) for r in runs.values())
    for i in range(n):
        assert len({runs[v][i].data_rate_bps for v in VARIANTS}) == 1, f"cycle {i}"


def test_manifest_roundtrip(tmp_path):
    import datetime

    out = tmp_path / "x.csv"
    out.write_text("a,b\n1,2\n")
    m = write_manifest(
        str(tmp_path / "x.manifest.json"),
        args={"seeds": 3},
        started_at=datetime.datetime.now(datetime.timezone.utc),
        outputs=[str(out)],
        extra=sw._manifest_extra(["rule-based"], [0.5], [(0.0, 5.0)]),
    )
    loaded = json.loads((tmp_path / "x.manifest.json").read_text())
    assert loaded["args"] == {"seeds": 3}
    assert loaded["outputs"][0]["lines"] == 2
    assert len(loaded["outputs"][0]["sha256"]) == 64
    assert set(loaded["git"]) == {"commit", "branch", "dirty", "dirty_files"}
    assert "git_at_end" in loaded
    assert loaded["extra"]["rule_tables"]["rule-based"]["battery_low=False,network_good=True"] == "heavy-local"
    assert loaded["extra"]["sweep_constants"]["SWEEP_BATTERY_CAPACITY_J"] == 15.0
    assert m["python"] == loaded["python"]
