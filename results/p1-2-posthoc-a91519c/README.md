# P1-2 post-hoc sensitivity (step 4.4), commit a91519c

**Post-hoc.** These variants were chosen after seeing `results/p1-2-7f879c5/`, with the owner's agreement, to test whether GR-ConvNet's low score there came from the gripper or from the input scale. They are not the main result. Same objects, placements (100-119), noise draws and friction hold as the main run; paired tests are against the main run's trials.

Command: `python -m scripts.p12_grasp_eval --posthoc --out results/p1-2-posthoc-a91519c` (285 s, 900 trials).

Variants:
- `crop`: GR-ConvNet sees the central 224x224 crop of the 300x300 frame (1.46 mm per pixel at the floor), as the repository's camera wrapper `utils/data/camera_data.py` does, instead of the whole frame resized to 224 (1.95 mm per pixel) as in its Jacquard training loader.
- `fit`: argmax of quality restricted to pixels whose predicted width, converted to metres with that pixel's depth, plus the 1 cm margin fits the 6 cm opening.

## Results [observed]

| Condition | All (180) | YCB (120) | Primitives (60) | AUC all (bootstrap 95%) |
| --- | --- | --- | --- | --- |
| GG-CNN2, main (for reference) | 74.4% | 65.0% | 93.3% | 0.47 (0.38-0.57) |
| GR-ConvNet, main, resize (for reference) | 57.2% | 45.0% | 81.7% | 0.33 (0.26-0.42) |
| GR-ConvNet, crop | **89.4%** (84.1-93.1) | **84.2%** (76.6-89.6) | 100% | 0.76 (0.63-0.88) |
| GR-ConvNet, fit | 42.2% | 49.2% | 28.3% | 0.81 |
| GR-ConvNet, crop+fit | 52.8% | 57.5% | 43.3% | 0.86 |
| GR-ConvNet, crop+fit, jpeg20 | 52.2% | 58.3% | 40.0% | 0.86 |
| GG-CNN2, fit | 8.9% | 11.7% | 3.3% | 0.83 |

(`success.csv`, `auc.csv`; Wilson intervals in `success.csv`; paired exact McNemar tests in `paired.csv`.)

1. Input scale decides GR-ConvNet's result. Cropping instead of resizing raises it from 57.2% to 89.4% (YCB 45.0% to 84.2%; 68 trials only crop succeeds, 10 only resize; p < 0.0001). With the crop GR-ConvNet is above GG-CNN2's main-run rate (YCB 84.2% vs 65.0%). The main-run comparison between the networks therefore reflects a preprocessing choice, not a property of the networks.
2. The `fit` rule is harmful. Both networks predict widths of 10-12 cm for objects of 1-5 cm here (main run, median), so the pixels it allows are mostly off the object: GG-CNN2 falls to 8.9%. The width output is not reliable at this image scale, and `fit` says nothing about the networks' accuracy. Its high AUCs reflect that its rare on-object picks succeed, not useful ranking.
3. Compression still has no detectable effect (crop+fit, jpeg20 vs none: 12 vs 11 discordant pairs, p = 1.0).
4. GG-CNN2 was not tested at other scales. Its input is the native 300x300 frame; whether it too would gain from a different scale is open.
