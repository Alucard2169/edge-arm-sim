"""Depth codecs for the offload path (P1-2 step 4.4)."""

import numpy as np
import pytest

pytest.importorskip("cv2")

from sim.depth_codec import roundtrip  # noqa: E402


def _depth():
    rng = np.random.default_rng(0)
    d = np.full((300, 300), 0.59)
    d[100:160, 120:200] = 0.55
    d[200:240, 60:90] = 0.57
    return d + 0.001 * rng.standard_normal(d.shape)


def test_png16_is_lossless_to_half_a_millimetre():
    d = _depth()
    out, n = roundtrip(d, "png16")
    assert np.abs(out - d).max() <= 0.0005 + 1e-12
    assert n < d.size * 2


def test_jpeg_error_falls_with_quality_and_size_rises():
    d = _depth()
    errs, sizes = [], []
    for q in (20, 50, 90):
        out, n = roundtrip(d, f"jpeg{q}")
        errs.append(np.abs(out - d).mean())
        sizes.append(n)
    assert errs[0] > errs[1] > errs[2]
    assert sizes[0] < sizes[1] < sizes[2]
    assert errs[2] < 0.002


def test_raw_size():
    d = _depth()
    out, n = roundtrip(d, None)
    assert out is d and n == 300 * 300 * 4
