# P1-2 scale study: protocol, fixed before running (2026-11-28)

Why. In `results/p1-2-7f879c5/` GR-ConvNet succeeded on 45.0% of YCB trials with its whole frame resized to 224 px (1.95 mm per pixel), and on 84.2% with the central 224 px crop (1.46 mm per pixel; `results/p1-2-posthoc-a91519c/`, post-hoc). GG-CNN2 was only tested at 1.46 mm per pixel. Each network may have a preferred image scale, so a fair light-vs-heavy comparison tests both at the same set of scales and picks each one's best by a rule fixed in advance. The owner chose this study before feeding measured rates into `sim/params.py` (step 4.5).

This file is committed before any trial of the study runs. Results go to `results/p1-2-scale-<hash>/` (selection) and `results/p1-2-final-<hash>/` (evaluation).

## Factor

Camera height above the ground, with the camera otherwise as in step 4.2 (fixed over bin A, 300x300, vertical FOV 40 degrees): h = 0.80, 0.60, 0.48, 0.40 m. Pixel size at the bin floor = 2 (h - 0.01) tan 20 deg / 300 = 1.92, 1.43, 1.14, 0.95 mm [calc]. This is an optical change (a closer camera), not a digital zoom, so both networks see real detail at each scale.

## Inputs (each repository's deployment, native resolution)

- GG-CNN2: the whole 300x300 frame (at h = 0.60 this is the main run's input).
- GR-ConvNet: the central 224x224 crop (`utils/data/camera_data.py`; at h = 0.60 this is the post-hoc `crop` input). At small h the crop covers less of the bin (0.22 m wide at h = 0.40); objects partly outside it are a property of that deployment and count as they fall.
- Everything else as in the main run: known-workspace mask, noise model, inpainting, argmax of smoothed quality, opening = predicted width + 1 cm capped at 6 cm, friction hold, success = object in bin B. No width filter.

## Stage 1: selection (seeds 200-219)

9 objects (6 YCB, 3 primitives) x 20 placements x 4 heights x 2 networks = 1,440 trials, uncompressed.

Rule: for each network, the selected height is the one with the highest success count on the 120 YCB trials. Ties go to the larger height (wider view). No other criterion.

## Stage 2: evaluation (seeds 300-319)

At the selected heights: oracle (hand-placed, h = 0.60), GG-CNN2, GR-ConvNet, and GR-ConvNet on png16, jpeg90, jpeg50 and jpeg20 depth (offload path), 9 objects x 20 placements = 1,260 trials. Same outputs as the main run (trials, success with Wilson intervals, AUC with bootstrap, paired exact McNemar, codec sizes).

## What feeds back into `sim/params.py` (step 4.5)

All from stage 2, YCB class (120 trials each):

- light-local success = GG-CNN2 rate;
- heavy-local success = GR-ConvNet rate;
- offload success = GR-ConvNet rate with the smallest codec whose paired difference to uncompressed GR-ConvNet is not significant (exact McNemar p >= 0.05); `frame_bits` = that codec's mean encoded size. If every codec differs significantly, png16 is used (lossless to 1 mm).
- P1-3 cascade AUC = GG-CNN2's quality AUC for success, YCB class.

The main run (`p1-2-7f879c5`) and the post-hoc run stay in the record unchanged.

## Change log

- 2026-11-28, before any stage-1 trial ran: corrected the derived pixel sizes in "Factor" (they were 1.95, 1.46, 1.17, 0.97 mm, an arithmetic slip; the formula and the heights are unchanged). The 1.95 and 1.46 mm quoted in "Why" for the earlier runs are likewise 1.92 and 1.43 mm at the floor.
