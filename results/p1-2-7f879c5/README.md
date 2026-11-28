# P1-2 measured grasp success (step 4.4), commit 7f879c5

Command: `python -m scripts.p12_grasp_eval --out results/p1-2-7f879c5` (404 s on 12 CPUs, 1,260 trials). Every number below is [observed] from the CSVs in this folder. Success rates are a property of this simulated cell (6 cm parallel-jaw gripper, PyBullet contact, synthetic depth with a chosen noise model), not of the networks in general.

## Protocol (fixed before the run)

- Objects: six YCB objects with a symmetric band of 5 cm or less (clamp, scissors, banana, gelatin box, strawberry, foam brick; class `ycb`) and three primitives (box 3x3x3 cm, box 5x2.5x4 cm, cylinder 3x6 cm; class `primitive`). The 6 cm gripper is kept (owner's choice); objects that do not fit are excluded (see `results/p1-2-calib-9c37c08/`).
- Placements: seeds 100-119 per object (the calibration used 0-19). Every condition sees the same placement and the same sensor-noise draw (noise seed = placement seed), so outcomes are paired.
- Camera: fixed over bin A (owner's choice), 300x300 depth, known-workspace mask, noise model 1 mm white + 1 mm correlated + 0.5% dropout [choice], GG-CNN inpainting.
- Networks: GG-CNN2 (Cornell, 300x300 input); GR-ConvNet3 Jacquard-depth (whole 300x300 frame resized to 224x224, as in its training loader). Grasp = argmax of smoothed quality, as in both repositories. Opening = predicted width + 1 cm, capped at 6 cm.
- Offload path: the robot's inpainted depth is encoded (png16 = millimetre uint16 PNG; jpegQ = frame min-max to 8 bits, JPEG quality Q), decoded, and fed to GR-ConvNet; the grasp pose uses the decoded depth.
- Execution: friction-only hold, calibrated (hand-placed grasps 96.7% in calibration and 96.7% here). Success = object resting in bin B.

## Results

Success rate with Wilson 95% interval (`success.csv`):

| Condition | All 9 objects (180) | YCB (120) | Primitives (60) |
| --- | --- | --- | --- |
| Oracle (hand-placed) | 96.7% (92.9-98.5) | 96.7% (91.7-98.7) | 96.7% (88.6-99.1) |
| GG-CNN2 | 74.4% (67.6-80.3) | 65.0% (56.1-72.9) | 93.3% (84.1-97.4) |
| GR-ConvNet | 57.2% (49.9-64.2) | 45.0% (36.4-53.9) | 81.7% (70.1-89.4) |
| GR-ConvNet, png16 | 58.3% | 46.7% | 81.7% |
| GR-ConvNet, jpeg90 | 56.1% | 45.0% | 78.3% |
| GR-ConvNet, jpeg50 | 57.8% | 45.8% | 81.7% |
| GR-ConvNet, jpeg20 | 59.4% | 50.8% | 76.7% |

1. GR-ConvNet is worse than GG-CNN2 here, the reverse of the cited figures (GR-ConvNet 95.4% vs GG-CNN 94% household). Paired difference -17.2 points on all objects (50 trials only GG-CNN2 succeeds, 19 only GR-ConvNet; exact McNemar p = 0.0002), -20.0 points on YCB (p = 0.0015) (`paired.csv`).
2. Why (`trials.csv`, diagnostic): GR-ConvNet's failures are near the object (median 1.4 cm from the centre of mass) but at the wrong angle. On the foam brick (0/20) and the gelatin box (3/20) it closes across the long side (median 77-82 degrees from the oracle's axis), which is 7-9 cm and does not fit the 6 cm gripper; its median predicted width is 9.9 cm. On thin objects (banana, scissors, clamp, 5x2.5 box) its axis is within 9-17 degrees of the oracle's. So the gap is largely the networks' grasp preference meeting this gripper, not a general accuracy ranking.
3. Compression does not change GR-ConvNet's success at any level tested (largest paired difference +2.2 points at jpeg20, p = 0.50; YCB +5.8 points, p = 0.14). Encoded frame sizes (`codec_sizes.csv`): png16 370 kbit, jpeg90 190 kbit, jpeg50 47 kbit, jpeg20 21 kbit, against the model's `frame_bits` of 400 kbit [code] and 2.88 Mbit raw float32.
4. Predicted quality does not separate success from failure (`auc.csv`). GG-CNN2: AUC 0.47 (bootstrap 95% 0.38-0.57) on all objects, 0.47 (0.37-0.57) on YCB. GR-ConvNet: 0.33 (0.26-0.42), below chance: its higher-quality grasps fail more often. The cascade in P1-3 needs about 0.9; at the measured AUC it gains nothing (`results/p1-3-a8db1db/cascade.csv`: no gain at AUC <= 0.7).

Inference time (`timing.csv`, single process, 6 threads, after warm-up), development laptop CPU, not a Jetson: GG-CNN2 32.8 ms median (66,676 parameters), GR-ConvNet 67.1 ms (1,893,124 parameters). Per-trial `infer_s` in `trials.csv` ran with 1 thread in 10 parallel workers and is not a benchmark.

## Post-hoc finding (see `results/p1-2-posthoc-a91519c/`)

With a centre crop instead of the resize, GR-ConvNet succeeds 89.4% (YCB 84.2%), so the ranking in finding 1 depends on GR-ConvNet's input scale, a preprocessing choice. Read findings 1 and 2 with that in mind.

## Limits

20 placements per object; one camera height; one noise model; GR-ConvNet's Jacquard-depth checkpoint only (the RGB-D models are not tested); a 6 cm gripper that excludes larger objects. The adversarial object set of the cited papers is not available here, so there is no measured counterpart to the cited adversarial rates. Not tested before the run, and therefore not part of the primary result: input cropping instead of resizing for GR-ConvNet, and choosing the best grasp that fits the gripper.
