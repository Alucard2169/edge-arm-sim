"""Fluid bound and the H2c checks (P2-2b)."""

import numpy as np
import pandas as pd
import pytest

from scripts.p22_bound_validation import h2c_check
from sim.experiment import fluid_regime


def test_worked_example_heavy_light():
    """The example used to explain the bound: heavy 100 items/h at 40 W,
    light 80 items/h at 20 W, 8 h shift, 200 Wh battery -> best mix 680
    items against 640 for always-light: +6.25%. 400 Wh and 100 Wh -> 0%."""
    r = pd.DataFrame({"per_s": [100 / 3600, 80 / 3600], "per_j": [100 / (40 * 3600), 80 / (20 * 3600)]},
                     index=["heavy", "light"])
    T = 8 * 3600.0
    reg = fluid_regime(r, T, 200 * 3600.0)
    assert reg.o3_items == pytest.approx(680.0)
    assert reg.best_single_items == pytest.approx(640.0)
    assert reg.mix_gain_pct == pytest.approx(6.25)
    assert reg.regime == 3
    assert fluid_regime(r, T, 400 * 3600.0).mix_gain_pct == pytest.approx(0.0)
    assert fluid_regime(r, T, 100 * 3600.0).mix_gain_pct == pytest.approx(0.0)


def test_h2c_point_and_interval_rules():
    ok = h2c_check([0.0, 2.0, 3.0], [0.2, 2.5, 1.0])
    assert ok["h2c_holds"]
    bad_i = h2c_check([0.0, 2.0], [0.2, 3.5])          # 3.5 > 2.0 + 1
    assert bad_i["fail_i"] == 1 and bad_i["fail_i_rows"] == [1]
    bad_ii = h2c_check([0.4], [1.2])                  # gain >= 1% but bound < 1%
    assert bad_ii["fail_ii"] == 1
    # interval rules: lower end decides
    assert h2c_check([0.4], [1.2], lo=[-0.1], hi=[2.5])["h2c_holds"]
    assert not h2c_check([0.0], [2.0], lo=[1.5], hi=[2.5])["h2c_holds"]
