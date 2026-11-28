# P1-2 scale study, stage 2: evaluation (seeds 300-319), commit ceffbec

These are the P1-2 measured values that feed `sim/params.py` (step 4.5), by the rules fixed in `docs/p1-2_scale_study.md` before the study ran. Command: `python -m scripts.p12_grasp_eval --study final --gg-height 0.4 --gr-height 0.4 --seeds 300-319 --out results/p1-2-final-ceffbec` (409 s, 1,260 trials). All numbers [observed] from the CSVs here; they are properties of this simulated cell (6 cm gripper, PyBullet contact, synthetic depth with a chosen noise model).

Setup: camera 0.40 m (0.95 mm per pixel at the floor), selected for both networks on seeds 200-219 (`results/p1-2-scale-d60df91/`). GG-CNN2 on the 300x300 frame; GR-ConvNet on the central 224x224 crop; oracle at 0.60 m. Fresh placements and noise draws (seeds 300-319), paired across conditions. Otherwise as `results/p1-2-7f879c5/README.md`.

## Feed-back values (YCB class, 120 trials each)

| Quantity | Value | Source |
| --- | --- | --- |
| light-local success (GG-CNN2) | 0.658 (Wilson 0.570-0.737) | `success.csv` |
| heavy-local success (GR-ConvNet) | 0.767 (0.683-0.833) | `success.csv` |
| offload success (GR-ConvNet, jpeg20) | 0.750 (0.666-0.819) | `success.csv` |
| offload `frame_bits` (jpeg20 mean) | 21,736 bit | `codec_sizes.csv` |
| GG-CNN2 quality AUC (cascade) | 0.554 (bootstrap 0.445-0.659) | `auc.csv` |

Offload codec rule: no codec differs significantly from uncompressed GR-ConvNet (png16 p = 0.27, jpeg90 0.63, jpeg50 1.00, jpeg20 0.75, exact McNemar, YCB; `paired.csv`), so the smallest, jpeg20, is used.

## Other results

- GR-ConvNet beats GG-CNN2 by 10.8 points on YCB (24 trials only GR-ConvNet succeeds, 11 only GG-CNN2; p = 0.041) and by 7.8 points on all 9 objects (p = 0.049). The cited figures (GR-ConvNet 95.4%, GG-CNN 94% household) put them 1.4 points apart and higher.
- Both stay well below the oracle (97.5% YCB): 39 and 27 trials respectively where only the oracle succeeds.
- GG-CNN2's selection-seed rate at 0.40 m was 74.2% (89/120) and fell to 65.8% here: picking the best of four heights on the same seeds overstated it, which is why the protocol evaluates on fresh seeds.
- GR-ConvNet's quality separates success from failure much better than GG-CNN2's (AUC 0.82, bootstrap 0.73-0.90, YCB). The P1-3 cascade escalates on the light model's confidence, which is the one that does not separate (0.55).
- Encoded sizes (`codec_sizes.csv`): png16 370 kbit, jpeg90 192 kbit, jpeg50 48 kbit, jpeg20 22 kbit; raw float32 2.88 Mbit.
- Inference time (`timing.csv`): development laptop CPU, not a Jetson.

## Limits

GG-CNN2's success still rose at the closest height tested, so its best scale may lie outside the range; one noise model; 20 placements per object; Jacquard-depth GR-ConvNet only; no adversarial object set (no measured counterpart to the cited adversarial rates).
