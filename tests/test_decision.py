"""Characterisation tests for sim/decision.py (P0-0, W17).

These pin the current rule table and baselines. A test here failing
after a deliberate model change (e.g. P0-4 changing the High/Good
cell, W2) means the test must be updated in the same commit.
"""

import pytest

from sim.decision import (
    HEAVY_LOCAL,
    LIGHT_LOCAL,
    OFFLOAD,
    AlwaysLocalHeavy,
    AlwaysLocalLight,
    AlwaysOffload,
    Decision,
    DecisionConfig,
)

ALL_CELLS = [(False, False), (False, True), (True, False), (True, True)]


def test_default_rule_table_cells():
    # Keys are (battery_low, network_good).
    table = DecisionConfig().rule_table
    assert table == {
        (False, False): HEAVY_LOCAL,
        (False, True): HEAVY_LOCAL,
        (True, False): LIGHT_LOCAL,
        (True, True): OFFLOAD,
    }


@pytest.mark.parametrize("cell", ALL_CELLS)
def test_decide_returns_table_entry(cell):
    d = Decision()
    assert d.decide(cycle=0, battery_low=cell[0], network_good=cell[1]) == \
        DecisionConfig().rule_table[cell]


def test_missing_cell_rejected():
    table = DecisionConfig().rule_table
    del table[(False, False)]
    with pytest.raises(ValueError, match="Missing"):
        DecisionConfig(rule_table=table)


def test_extra_cell_rejected():
    table = DecisionConfig().rule_table
    table[("x", "y")] = OFFLOAD
    with pytest.raises(ValueError, match="Extra"):
        DecisionConfig(rule_table=table)


def test_illegal_path_rejected():
    table = DecisionConfig().rule_table
    table[(False, False)] = "quantum-teleport"
    with pytest.raises(ValueError, match="not one of"):
        DecisionConfig(rule_table=table)


def test_cell_flip_ablation_supported():
    table = DecisionConfig().rule_table
    table[(False, True)] = OFFLOAD
    d = Decision(DecisionConfig(rule_table=table))
    assert d.decide(0, battery_low=False, network_good=True) == OFFLOAD


@pytest.mark.parametrize(
    "cls, name, path",
    [
        (AlwaysLocalLight, "always-light", LIGHT_LOCAL),
        (AlwaysLocalHeavy, "always-heavy", HEAVY_LOCAL),
        (AlwaysOffload, "always-offload", OFFLOAD),
    ],
)
def test_fixed_baselines_ignore_state(cls, name, path):
    d = cls()
    assert d.name == name
    assert {d.decide(i, *cell) for i, cell in enumerate(ALL_CELLS)} == {path}


def test_history_records_and_resets():
    d = Decision()
    d.decide(0, False, True)
    d.decide(1, True, False)
    assert [(r.cycle, r.battery_low, r.network_good, r.path_name) for r in d.history] == [
        (0, False, True, HEAVY_LOCAL),
        (1, True, False, LIGHT_LOCAL),
    ]
    d.reset()
    assert d.history == []
