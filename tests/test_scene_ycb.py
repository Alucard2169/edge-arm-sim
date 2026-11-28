"""YCB objects spawn and settle in bin A (P1-1, W15). Skipped if models are not fetched."""

import os

import numpy as np
import pytest

pytest.importorskip("pybullet")

from sim.scene import Scene, SceneConfig, YCB_DEFAULT, ycb_objects, ycb_root
from sim.world import World, WorldConfig

pytestmark = pytest.mark.skipif(not os.path.isdir(ycb_root()), reason="run scripts/fetch_ycb.sh first")


def test_ycb_objects_settle_in_bin_a():
    world = World(WorldConfig(gui=False))
    world.reset()
    cfg = SceneConfig(objects=ycb_objects())
    scene = Scene(world, cfg)
    scene.reset()
    world.run(duration_s=3.0)
    cx, cy = cfg.bin_a.center_xy
    L, W, H = cfg.bin_a.inner_size
    pos = np.array(scene.object_positions())
    assert len(pos) == len(YCB_DEFAULT)
    assert (np.abs(pos[:, 0] - cx) < L / 2).all()
    assert (np.abs(pos[:, 1] - cy) < W / 2).all()
    assert (pos[:, 2] > 0.0).all() and (pos[:, 2] < H).all()
    # Settled: nothing still moving after 3 s.
    import pybullet as p
    v = [np.linalg.norm(p.getBaseVelocity(b, physicsClientId=world.client_id)[0]) for b in scene.object_ids]
    assert max(v) < 0.05
