# P1-2 scale study, stage 1: selection (seeds 200-219), commit d60df91

Protocol fixed before running: `docs/p1-2_scale_study.md`. Command: `python -m scripts.p12_grasp_eval --study select --seeds 200-219 --out results/p1-2-scale-d60df91` (445 s, 1,440 trials). The script raised an error after writing every output and the manifest, in a final console print (it looked for a paired table that select mode does not produce); fixed in the next commit, outputs unaffected.

YCB successes out of 120 per camera height [observed, `selection.json`, `success.csv`]:

| Network | 0.80 m (1.92 mm/px) | 0.60 m (1.43) | 0.48 m (1.14) | 0.40 m (0.95) | Selected |
| --- | --- | --- | --- | --- | --- |
| GG-CNN2 (300 px frame) | 65 | 70 | 82 | 89 | 0.40 m |
| GR-ConvNet (224 px crop) | 51 | 98 | 98 | 100 | 0.40 m |

By the rule (most YCB successes, ties to the larger height) both networks select 0.40 m. GG-CNN2 rises monotonically as the camera comes closer, so its best scale may lie below the tested range; GR-ConvNet is flat from 0.60 to 0.40 m. Quality AUC (YCB) at 0.40 m: GG-CNN2 0.58 (bootstrap 0.47-0.70), GR-ConvNet 0.84 (0.72-0.94) (`auc.csv`). These selection-seed numbers are not the reported rates; stage 2 evaluates on fresh seeds.
