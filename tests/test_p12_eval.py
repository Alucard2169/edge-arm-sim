"""Statistics used by scripts/p12_grasp_eval.py (P1-2 step 4.4)."""

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("pybullet")

from scripts.p12_grasp_eval import auc, paired_table  # noqa: E402


def test_auc_perfect_random_and_ties():
    assert auc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]) == 1.0
    assert auc([0.1, 0.2, 0.8, 0.9], [1, 1, 0, 0]) == 0.0
    assert auc([0.5, 0.5, 0.5, 0.5], [1, 0, 1, 0]) == 0.5
    assert np.isnan(auc([0.1, 0.2], [1, 1]))


def test_auc_matches_pairwise_count():
    rng = np.random.default_rng(0)
    s, y = rng.uniform(size=50), rng.uniform(size=50) < 0.6
    pos, neg = s[y], s[~y]
    want = np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg])
    assert auc(s, y) == pytest.approx(want)


def test_paired_mcnemar_counts():
    rows = []
    for i in range(10):
        rows.append({"model": "ggcnn2", "compression": "none", "object": "YcbX", "placement_seed": i, "success": i < 5})
        rows.append({"model": "grconvnet", "compression": "none", "object": "YcbX", "placement_seed": i, "success": i < 8})
    df = pd.DataFrame(rows)
    t = paired_table(df)  # no variant column: treated as "main"
    r = t[(t.a == "ggcnn2/main/none") & (t.b == "grconvnet/main/none") & (t.object_class == "ALL")].iloc[0]
    assert (r.only_a, r.only_b, r.pairs) == (0, 3, 10)
    assert r.mcnemar_exact_p == pytest.approx(0.25)


def test_select_heights_rule_and_tie_break():
    from scripts.p12_grasp_eval import select_heights
    rows = []
    for h, k in ((0.8, 5), (0.6, 7), (0.48, 7), (0.4, 3)):
        for i in range(10):
            rows.append({"model": "ggcnn2", "object_class": "ycb", "camera_height": h, "success": i < k})
            rows.append({"model": "ggcnn2", "object_class": "primitive", "camera_height": h, "success": True})
    sel = select_heights(pd.DataFrame(rows))
    assert sel["ggcnn2"]["selected_height"] == 0.6          # tie 7 vs 7 -> larger height
    assert sel["ggcnn2"]["ycb_trials_per_height"] == 10
