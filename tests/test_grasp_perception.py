"""Overhead camera, preprocessing and pixel-to-world grasps (P1-2, step 4.2)."""

import numpy as np
import pytest

p = pytest.importorskip("pybullet")
pytest.importorskip("cv2")
pytest.importorskip("skimage")

from sim.grasp_perception import (OverheadCamera, PixelGrasp, inpaint, mask_to_bin,  # noqa: E402
                                  network_input, normalise, noisy_depth, to_world)
from sim.scene import Scene, SceneConfig  # noqa: E402
from sim.world import World, WorldConfig  # noqa: E402


@pytest.fixture()
def empty_bin():
    w = World(WorldConfig(gui=False))
    w.reset()
    cfg = SceneConfig(objects=())
    Scene(w, cfg).reset()
    yield w, cfg, OverheadCamera(cfg.bin_a.center_xy)
    w.close()


def _box(w, xy, yaw_deg, he=(0.05, 0.015, 0.015)):
    cid = w.client_id
    col = p.createCollisionShape(p.GEOM_BOX, halfExtents=he, physicsClientId=cid)
    vis = p.createVisualShape(p.GEOM_BOX, halfExtents=he, rgbaColor=[1, 0, 0, 1], physicsClientId=cid)
    return p.createMultiBody(0.0, col, vis, [xy[0], xy[1], 0.01 + he[2]],
                             p.getQuaternionFromEuler([0, 0, np.radians(yaw_deg)]), physicsClientId=cid)


def test_world_run_for_advances_relative():
    w = World(WorldConfig(gui=False))
    w.reset()
    w.run(duration_s=1.0)
    w.run(duration_s=1.0)            # absolute: no further steps
    assert w.sim_time == pytest.approx(1.0)
    w.run_for(0.5)
    assert w.sim_time == pytest.approx(1.5)
    w.close()


def test_intrinsics_from_fov():
    cam = OverheadCamera((1.5, 0.0))
    assert cam.focal_px == pytest.approx(150 / np.tan(np.radians(20)))
    assert cam.intrinsics()["cx"] == 150.0


def test_matches_p11_render(empty_bin):
    from scripts.p11_ycb_scene import render
    w, cfg, cam = empty_bin
    _box(w, (1.52, 0.03), 20)
    rgb0, d0 = render(w, cfg.bin_a.center_xy)
    rgb1, d1 = cam.render(w.client_id)
    assert np.array_equal(rgb0, rgb1) and np.allclose(d0, d1)


@pytest.mark.parametrize("xyz", [(1.55, 0.0, 0.1), (1.5, 0.05, 0.1), (1.6, 0.08, 0.1)])
def test_pixel_to_world_on_rendered_sphere(empty_bin, xyz):
    w, cfg, cam = empty_bin
    cid = w.client_id
    r = 0.005
    p.createMultiBody(0, p.createCollisionShape(p.GEOM_SPHERE, radius=r, physicsClientId=cid),
                      p.createVisualShape(p.GEOM_SPHERE, radius=r, physicsClientId=cid), list(xyz),
                      physicsClientId=cid)
    _, d = cam.render(cid)
    d = mask_to_bin(d, cam, cfg.bin_a)          # else the walls fall in the depth band
    m = np.abs(d - (cam.height - xyz[2] - r)) < 0.004
    est = cam.pixel_to_world(*np.argwhere(m).mean(0), np.median(d[m]))
    assert np.linalg.norm(est[:2] - np.array(xyz[:2])) < 0.002


def test_deproject_matches_pixel_to_world(empty_bin):
    _, _, cam = empty_bin
    d = np.random.default_rng(1).uniform(0.4, 0.6, (300, 300))
    pts = cam.deproject(d)
    for r, c in ((0, 0), (150, 37), (299, 299)):
        assert np.allclose(pts[r, c], cam.pixel_to_world(r, c, d[r, c]))


def test_mask_flattens_empty_bin(empty_bin):
    w, cfg, cam = empty_bin
    _, d = cam.render(w.client_id)
    assert d.min() < 0.5                          # the walls are visible
    z = cam.deproject(mask_to_bin(d, cam, cfg.bin_a))[..., 2]
    assert np.abs(z - cfg.bin_a.wall_thickness).max() < 0.001


def test_box_centre_after_mask(empty_bin):
    w, cfg, cam = empty_bin
    _box(w, (1.52, 0.03), 0)
    _, d = cam.render(w.client_id)
    d = mask_to_bin(d, cam, cfg.bin_a)
    m = np.abs(d - (cam.height - 0.04)) < 0.003
    est = cam.pixel_to_world(*np.argwhere(m).mean(0), 0.56)
    assert np.linalg.norm(est - [1.52, 0.03, 0.04]) < 0.002


def test_inpaint_fills_missing_and_normalise():
    rng = np.random.default_rng(0)
    ramp = np.tile(np.linspace(0.55, 0.6, 300), (300, 1))
    holes = noisy_depth(ramp, rng, white_m=0.0, corr_m=0.0, dropout=0.01)
    assert (holes == 0).sum() > 500
    filled = inpaint(holes)
    assert (filled > 0).all() and np.abs(filled - ramp).max() < 0.002
    x = normalise(filled)
    assert abs(x.mean()) < 1e-9 and np.abs(x).max() <= 1.0


def test_network_input_shapes():
    d = np.full((300, 300), 0.59)
    assert network_input(d, "ggcnn2").shape == (300, 300)
    assert network_input(d, "grconvnet").shape == (224, 224)
    assert network_input(d, "grconvnet").dtype == np.float32


def test_to_world_angle_and_width(empty_bin):
    _, _, cam = empty_bin
    d = np.full((300, 300), 0.59)
    # angle 0: fingers close along image columns; image right is world -y.
    g = to_world(PixelGrasp(150, 150, 0.0, 40.0, 1.0, 0.0), d, cam)
    assert abs(abs(np.degrees(g.yaw)) - 90) < 1e-6
    assert g.width_m == pytest.approx(40 * 0.59 / cam.focal_px)
    # angle 90 deg: fingers close along image rows; image up is world +x.
    g = to_world(PixelGrasp(150, 150, np.pi / 2, 40.0, 1.0, 0.0), d, cam)
    assert np.degrees(g.yaw) % 180 == pytest.approx(0.0, abs=1e-6)


@pytest.mark.parametrize("yaw_deg,xy", [(0, (1.52, 0.03)), (30, (1.47, -0.04))])
def test_networks_grasp_rendered_box(empty_bin, yaw_deg, xy):
    """Regression check of the full pipeline on a 10 x 3 x 3 cm box. Fixed
    noise seed, so it is deterministic. Tolerances are loose because this
    checks the plumbing, not the networks' accuracy (that is step 4.4)."""
    pytest.importorskip("torch")
    from sim.grasp_nets import GGCNN2_STATEDICT, load_ggcnn2, load_grconvnet
    import os
    if not os.path.exists(GGCNN2_STATEDICT):
        pytest.skip("run scripts/fetch_grasp_models.sh first")
    from sim.grasp_perception import predict
    w, cfg, cam = empty_bin
    _box(w, xy, yaw_deg)
    _, d = cam.render(w.client_id)
    d = inpaint(noisy_depth(mask_to_bin(d, cam, cfg.bin_a), np.random.default_rng(0)))
    for name, net in (("ggcnn2", load_ggcnn2()), ("grconvnet", load_grconvnet())):
        g, _ = predict(net, network_input(d, name))
        wg = to_world(g, d, cam)
        assert np.linalg.norm(wg.position[:2] - np.array(xy)) < 0.05, name
        if name == "grconvnet":
            rel = (np.degrees(wg.yaw) - yaw_deg) % 180
            assert abs(rel - 90) < 15, rel


def test_crop_input_and_width_mask_mapping():
    """Post-hoc variants (P1-2): crop keeps camera pixels; the width mask
    restricts the argmax."""
    pytest.importorskip("torch")
    import torch
    from sim.grasp_perception import CROP_OFFSET, predict

    class Fake(torch.nn.Module):
        def forward(self, x):
            n = x.shape[-1]
            q = torch.zeros(1, 1, n, n)
            q[0, 0, 10, 20] = 5.0          # best, but too wide
            q[0, 0, 100, 120] = 3.0        # second, fits
            w = torch.full((1, 1, n, n), 0.1)
            w[0, 0, 5:16, 15:26] = 1.0     # 150 px wide around the best
            return q, torch.ones_like(q), torch.zeros_like(q), w

    x = np.zeros((224, 224), np.float32)
    g, _ = predict(Fake(), x, crop_offset=CROP_OFFSET)
    assert (round(g.row), round(g.col)) == (10 + CROP_OFFSET, 20 + CROP_OFFSET)
    g, _ = predict(Fake(), x, crop_offset=CROP_OFFSET, width_ok=lambda w, r, c: w < 100)
    assert (round(g.row), round(g.col)) == (100 + CROP_OFFSET, 120 + CROP_OFFSET)
    assert network_input(np.full((300, 300), 0.59), "grconvnet", "crop").shape == (224, 224)
