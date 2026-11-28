"""P1-1 evidence: YCB objects settled in bin A, rendered from an overhead camera.

Outputs (in --out): bin_a_rgb.png, bin_a_depth.png, object_positions.csv, manifest.json.
The overhead camera is the one a grasp CNN would see (P1-2).

Usage:
    python -m scripts.p11_ycb_scene --out results/p1-1-<hash>
"""

from __future__ import annotations

import argparse
import datetime
import os

import numpy as np
import pandas as pd
import pybullet as p

from sim.metrics import write_manifest
from sim.scene import Scene, SceneConfig, ycb_objects
from sim.world import World, WorldConfig


def render(world: World, center_xy, size=300, height=0.6):
    cx, cy = center_xy
    view = p.computeViewMatrix([cx, cy, height], [cx, cy, 0.0], [1, 0, 0])
    near, far = 0.1, 2.0
    proj = p.computeProjectionMatrixFOV(fov=40, aspect=1.0, nearVal=near, farVal=far)
    _, _, rgb, depth_buf, _ = p.getCameraImage(size, size, view, proj, renderer=p.ER_TINY_RENDERER,
                                               physicsClientId=world.client_id)
    rgb = np.reshape(rgb, (size, size, 4))[:, :, :3].astype(np.uint8)
    d = np.reshape(depth_buf, (size, size))
    depth_m = far * near / (far - (far - near) * d)
    return rgb, depth_m


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    started = datetime.datetime.now(datetime.timezone.utc)
    os.makedirs(args.out, exist_ok=True)
    world = World(WorldConfig(gui=False))
    world.reset()
    cfg = SceneConfig(objects=ycb_objects())
    scene = Scene(world, cfg)
    scene.reset()
    world.run(duration_s=3.0)
    rgb, depth = render(world, cfg.bin_a.center_xy)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.imsave(f"{args.out}/bin_a_rgb.png", rgb)
    plt.imsave(f"{args.out}/bin_a_depth.png", depth, cmap="viridis")
    np.save(f"{args.out}/bin_a_depth_m.npy", depth.astype(np.float32))
    pos = np.array(scene.object_positions())
    pd.DataFrame({"object": [o.ycb_name for o in cfg.objects], "x": pos[:, 0], "y": pos[:, 1], "z": pos[:, 2]}) \
        .to_csv(f"{args.out}/object_positions.csv", index=False)
    files = [f"{args.out}/{n}" for n in ("bin_a_rgb.png", "bin_a_depth.png", "bin_a_depth_m.npy", "object_positions.csv")]
    write_manifest(f"{args.out}/manifest.json", args=vars(args), started_at=started, outputs=files,
                   extra={"ycb_source": "github.com/eleramp/pybullet-object-models @ 57cc4007 (LGPL-2.1)"})
    print(pd.read_csv(f"{args.out}/object_positions.csv").round(3).to_string())


if __name__ == "__main__":
    main()
