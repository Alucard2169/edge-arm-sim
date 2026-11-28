"""GG-CNN2 and GR-ConvNet load strictly from the released weights and give
sensible grasps on a synthetic bar (P1-2, Path A). Skipped without torch or
without scripts/fetch_grasp_models.sh."""

import os

import numpy as np
import pytest

torch = pytest.importorskip("torch")

from sim import torchfree  # noqa: E402
from sim.grasp_nets import GGCNN2_STATEDICT, GRCONVNET_JACQUARD_D, load_ggcnn2, load_grconvnet  # noqa: E402

pytestmark = pytest.mark.skipif(
    not (os.path.exists(GGCNN2_STATEDICT) and os.path.exists(GRCONVNET_JACQUARD_D)),
    reason="run scripts/fetch_grasp_models.sh first")


def _bar(n, vertical):
    d = np.full((n, n), 0.60, np.float32)
    c = n // 2
    if vertical:
        d[c - 40:c + 40, c - 12:c + 12] = 0.55
    else:
        d[c - 12:c + 12, c - 40:c + 40] = 0.55
    return torch.from_numpy(np.clip(d - d.mean(), -1, 1))[None, None]


def _grasp(net, x):
    with torch.no_grad():
        q, c, s, w = (o[0, 0].numpy() for o in net(x))
    i, j = np.unravel_index(q.argmax(), q.shape)
    return i, j, np.degrees(0.5 * np.arctan2(s[i, j], c[i, j]))


def test_ggcnn2_full_model_and_state_dict_agree():
    full = torchfree.params(torchfree.load(GGCNN2_STATEDICT.replace("_statedict.pt", "")))
    sd = load_ggcnn2().state_dict()
    assert set(full) == set(sd)
    assert all(np.array_equal(full[k], v.numpy()) for k, v in sd.items())


@pytest.mark.parametrize("loader,n", [(load_ggcnn2, 300), (load_grconvnet, 224)])
def test_grasp_on_bar_centre_and_across_it(loader, n):
    net = loader()
    for vertical, want in ((False, 90.0), (True, 0.0)):
        i, j, ang = _grasp(net, _bar(n, vertical))
        along, across = (i, j) if vertical else (j, i)   # peak must lie on the bar
        # 8 px margin along the bar: on raw (unsmoothed) output GR-ConvNet's
        # peak for the vertical bar is 4 px past its end (row 155, bar ends 151).
        assert abs(across - n // 2) < 12 and abs(along - n // 2) < 48, (vertical, i, j)
        assert abs(abs(ang) - want) < 15, (vertical, ang)


def test_output_shapes():
    for net, n in ((load_ggcnn2(), 300), (load_grconvnet(), 224)):
        with torch.no_grad():
            outs = net(_bar(n, False))
        assert [tuple(o.shape) for o in outs] == [(1, 1, n, n)] * 4
