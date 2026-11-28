# P1-2: measured grasp success (blocked in the session-2 environment)

Status: Blocked. The session that did P0-0 to P0-5 could not install PyTorch: the network allowlist refused `download.pytorch.org`, and the PyPI Linux wheels pull several gigabytes of CUDA packages. Nothing here has been run. This file is the plan for running it on the owner's machine.

## Why it matters

Grasp success per path is the input that drives every result: on both robots, the energy and time cost of a failed attempt (a full 12 s arm cycle plus a retry) is far larger than any inference energy (`results/p0-2-549393a/energy_breakdown.csv`). The current values are cited from two different papers, robots and object sets (GG-CNN 84%/94%, GR-ConvNet 93%/95.4%), so the light-vs-heavy gap is not a controlled comparison. The sensitivity analysis (`results/p2-1-*/tornado_*.png`) shows which conclusions move with `p_light`.

The cascade (P1-3) also needs the AUC of the light model's quality output for real grasps; `results/p1-3-*/cascade.csv` is conditional on an assumed AUC.

## Steps

1. Environment: `pip install torch torchvision` (CPU is enough), and `bash scripts/fetch_ycb.sh`.
2. Models and weights:
   - GG-CNN2: github.com/dougsm/ggcnn (BSD-3), Cornell-trained weights from the repository's releases.
   - GR-ConvNet: github.com/skumra/robotic-grasping (BSD-3), weights in `trained-models/`.
   Record the commit hashes and weight file hashes in the run manifest.
3. Camera: render 300x300 depth from the overhead camera in `scripts/p11_ycb_scene.py` (`render()` returns depth in metres). GG-CNN expects a 300x300 depth crop, inpainted and normalised as in its `utils/dataset_processing/image.py`; GR-ConvNet expects 224x224 RGB-D.
4. Grasp execution: convert the best pixel (quality map argmax) to a world pose with the camera intrinsics, set gripper width from the width map, run the existing FSM with `solve_tip_ik` (P1-0) and without the fixed-constraint shortcut, so the object is held by friction only. Success = object in bin B after LIFT and TRANSIT.
5. Compression: repeat the offload path with the depth image JPEG/PNG-compressed at several levels before inference.
6. Protocol: each YCB object x 20 random placements x {GG-CNN, GR-ConvNet, GR-ConvNet on compressed input}; record success, the predicted quality, and inference time on the machine used. Report per object class with Wilson intervals.
7. Outputs: `results/p1-2-<hash>/success.csv` with columns model, object, compression, trials, successes, mean_quality; and the AUC of GG-CNN quality for success vs failure.
8. Feed back: set `HOUSEHOLD`/`ADVERSARIAL` in `sim/params.py` (or add a `measured` object set) from this table, regenerate `docs/parameters.md`, rerun P0-4, P0-5, P1-3 and P2-1, and compare.

## Risks

- The simple parallel-jaw gripper in `sim/assets/simple_gripper.urdf` and PyBullet contact friction will dominate success rates, not the networks. Calibrate the gripper first on primitives with known good grasps; report sim-measured success as a property of this simulator, not of the networks.
- Synthetic depth has no sensor noise; add noise as in Morrison et al. if the networks overfit to clean depth.
