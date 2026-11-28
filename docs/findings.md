# Findings (session 2, 2026-11-28; measured grasp success added in session 3)

Every number here is [observed] from a committed result folder, or [calc] from one, with the file named. Results use the model in `docs/parameters.md`; values labelled "choice" there are assumptions, and the sensitivity analysis (P2-1) shows which findings depend on them.

Grasp success comes in three object sets. `household` and `adversarial` are cited from two different papers, robots and object sets. `measured` (session 3, P1-2) was measured in this repository's simulator: both networks in one cell, on the same six YCB objects and placements (F7). Results for the cited sets come from the session-2 folders and reproduce exactly in the session-3 reruns (`results/p0-2-e5c2dd8/`, `p0-4-e5c2dd8/`, `p2-1-e5c2dd8/`); results for the measured set come from the session-3 folders.

## F1. Inference energy is negligible on both robots

Inference plus radio is at most 0.12% of the energy per delivered item, on every path and both robots (`results/p0-2-549393a/energy_breakdown.csv`). The industrial robot spends 54% on baseline power (base, sensors, computers) and 46% on arm motion. On the light robot, baseline power is 86-98%. The one compute cost that matters there is the add-on GPU kept awake: 14% of energy per item for always-heavy-local.

The simulator matches the closed form for local fixed policies within 0.25% (`closed_form_check.csv`).

## F2. A battery bit can add little, and only in a narrow band of energy budgets

- Analytical bound. Under items per charge, the best table ignores the battery (Proposition 1, `docs/objective.md`). Under items per shift, a battery bit can only help when time and energy both bind (Proposition 2). Its maximum value is bounded by the gain of the best two-policy mix over the best single battery-blind policy. With cited success that bound is 0.00% in all 30 industrial scenarios, and at most 1.60% in the 30 light scenarios (`results/p0-2-549393a/fast_lean_gap.csv`). With measured success it is 0.00% on the industrial robot and at most 2.59% on the light robot (end-AP, 4.5 h; 1.16% mid-AP, 0.98% two-AP) (`results/p0-2-e5c2dd8/fast_lean_gap.csv`). It grows because heavy-local is now clearly more accurate than light-local, so the fastest and the leanest policies differ more.
- Measured on fresh seeds. Cited sets: the best battery-aware table gains +0.00% on average; the best case is +1.61% (95% CI ±0.36%), light / end-AP / adversarial / 4.5 h (`results/p0-5-f31f3cf/hypotheses.csv`). Measured set: the best case is +2.17% (±0.71%), light / end-AP / measured / 4.5 h, unadjusted p = 0.001, table LOHH with θ = 0.5; on the industrial robot at most +0.05% (`results/p0-5-e5c2dd8/hypotheses.csv`). No battery-aware gain of at least 1% survives Holm correction in either run (H2b: 0 of 8 marginal scenarios; H2a: 0 of 82 others in the session-3 run).
- The pacing bit (remaining energy against remaining time) never beat the SoC threshold (`summary.txt` in both runs).
- Fragility. In the light marginal scenario, the battery bit's value falls to 0.00% when base power or battery capacity changes by 20%, with cited success (1.43% at base, `results/p2-1-a8db1db/sensitivity.csv`) and with measured success (2.87% at base, `results/p2-1-e5c2dd8/sensitivity.csv`; same-seed selection, biased upward).

## F3. The thesis rule HHLO is close to the best table on the industrial robot, and up to 8% worse on the light robot

- Industrial, cited: HHLO with default thresholds (30%, 2 Mbps) averages −0.13% against the best battery-blind table, ranks 7.5th of 81 at the median, and is statistically tied with the best default-threshold table in 21 of 30 scenarios (`results/p0-5-f31f3cf/rule_rank.csv`). Every reasonable policy delivers within about 1% of the others.
- Industrial, measured: HHLO averages −0.59% (−1.71% to +0.07%), and always-heavy (HHHH) is the best fixed path in all 15 scenarios (`results/p0-5-e5c2dd8/scenario_summary.csv`, [calc]). With an 11-point accuracy gap, every switch away from heavy-local costs items.
- Light: HHLO averages −3.2% (cited) and −2.7% (measured; −7.2% to +2.3%) against the best battery-blind table. It runs heavy-local while the battery is High, which keeps the 7 W GPU awake in shifts that are already battery-limited.
- The High/Good cell (W2). With cited success the best industrial tables mostly keep heavy-local in High/Good (`results/p0-4-0c8e4f9/selections.json`); with measured success heavy-local wins outright. On the light robot, LOLO and OOOO (never wake the GPU) win in the battery-limited scenarios.
- The 3 dB hysteresis variant halves path switches per hour (`results/p0-3-fc833fb/misprediction_switches.csv`).

## F4. Network awareness matters only with poor coverage, and a live reading adds nothing over a radio map

- The best network-aware table beats the best network-blind table by −0.04% to +0.25% on the industrial robot. On the light robot it gains 1.05% on average, and up to 3.87%, but only with a single AP at the aisle end (`results/p0-5-f31f3cf/scenario_summary.csv`, [calc]).
- RQ1 / H1: a live link reading against a radio map of the aisle (path loss plus spatial shadowing) gains −0.48% to +0.14% across 48 configurations; none reaches 1% (`results/p0-5-f31f3cf/rq1.csv`, `fig_rq1.png`; unchanged in `p0-5-e5c2dd8`). The reason is the MCS table: below the outage edge, every rate (≥ 4.2 Mbps) uploads a 0.4 Mbit frame in under 0.1 s, so the only decision that matters is "is the link up". With the measured jpeg20 frame (21.7 kbit, F7) uploads are about 18 times shorter still.
- The legacy channel model (`sim/network.py`) put the link below 1 Mbps within about 10 m. The 3GPP InF model stays above 4 Mbps out to about 85 m (`results/p0-3-fc833fb/rate_vs_distance.png`).

## F5. Accuracy, not energy, is the lever; the confidence cascade does not pay at the measured AUC

The grasp-success gap is the only input that moves results by more than 1% on the industrial robot (`results/p2-1-a8db1db/tornado_rule_gap.png`). A cascade (light model first, escalate when its confidence is low) needs that confidence to separate good from bad grasps. Measured AUC of GG-CNN2's quality for success: 0.554 (bootstrap 0.445-0.659, `results/p1-2-final-ceffbec/auc.csv`). At that AUC the cascade loses to the best table in every scenario tested: −1.0% to −6.4% on the measured set, −0.3% to −4.5% on adversarial objects (`results/p1-3-e5c2dd8/cascade.csv`). It would gain +2.9% (AUC 0.8) to +6.2% (AUC 0.9) on average with the measured accuracy gap, so a better-calibrated light model would change this. GR-ConvNet's quality separates much better (AUC 0.82), but the cascade escalates on the light model's confidence. Uncertainty-triggered offloading is prior work (Chinchali et al. 2019).

## F6. Hypotheses (docs/objective.md Sec. 4)

| Hypothesis | Outcome | Evidence |
| --- | --- | --- |
| H1: reading beats radio map, more so with higher ρ | Not supported: gain < 1% everywhere (0/48), although rising with the temporal term | `p0-5-f31f3cf/rq1.csv` |
| H2a: no battery gain ≥ 1% in regimes 1 and 2 | Supported (0/55 cited; 0/82 with the measured set) | `p0-5-f31f3cf/`, `p0-5-e5c2dd8/hypotheses.csv` |
| H2b: battery gain ≥ 1% in regime 3; pacing beats a fixed threshold | Not supported (0/5 cited, largest +1.61%; 0/8 with the measured set, largest +2.17%, unadjusted p = 0.001); pacing never better | `p0-5-f31f3cf/`, `p0-5-e5c2dd8/hypotheses.csv` |
| H3: tuned 2-bit table captures ≥ 90% of the oracle gap | Not testable as defined: the Lagrangian oracle (O2) does not beat tuned tables | `p0-5-f31f3cf/h3_capture.csv` |

## F7. Measured grasp success (P1-2)

Both networks in one simulated cell: a 6 cm parallel-jaw gripper holding by friction only (calibrated: hand-placed grasps 96.7%, `results/p1-2-calib-9c37c08/`), a fixed overhead camera, six YCB objects that fit the gripper, 120 trials per condition, fresh seeds. Scale and decision rules were fixed before the run (`docs/p1-2_scale_study.md`).

- YCB success (`results/p1-2-final-ceffbec/success.csv`): GG-CNN2 65.8% (Wilson 57.0-73.7), GR-ConvNet 76.7% (68.3-83.3), GR-ConvNet on jpeg20 depth 75.0%, hand-placed 97.5%. GR-ConvNet is better by 10.8 points (paired exact McNemar p = 0.041). The cited rates (94% and 95.4%, household) are higher and put the networks 1.4 points apart.
- Input scale matters more than anything else measured: GR-ConvNet fell to 45.0% when its whole frame was resized instead of cropped (`results/p1-2-7f879c5/`, `results/p1-2-posthoc-a91519c/`), and both networks improved as the camera came closer (`results/p1-2-scale-d60df91/`).
- Compression costs nothing detectable at any level tested; a jpeg20 depth frame is 21.7 kbit against the 400 kbit assumed for the cited sets (`codec_sizes.csv`, `paired.csv`).
- W19: with the old weld, 13 of 80 s8 cycles were delivered although the fingers did not hold the object; with the friction hold, delivery follows the chosen path's grasp (`results/p1-2-w19-24eb308/`).
- Consequence for the shift model: about 15% fewer items per shift than with cited success, on both robots (`results/p0-5-e5c2dd8/scenario_summary.csv`, best battery-blind mean, [calc]).
- Inference time on the development laptop's CPU (not a Jetson): GG-CNN2 about 33 ms, GR-ConvNet about 67 ms (`timing.csv`). `lat_light_s` and `lat_heavy_s` are unchanged.

## Limitations

Simulation only, one robot per AP, no contention (P2-4 deferred), no hardware measurements (P2-3). The measured grasp rates belong to one simulated cell (6 cm gripper, PyBullet contact, synthetic depth with a chosen noise model, one camera); GG-CNN2 was still improving at the closest camera height tested; there is no measured counterpart to the cited adversarial rates. The oracle is a coarse-grid Lagrangian rule and not an upper bound; the dynamic-programming oracle in `docs/objective.md` was not implemented. Sensitivity values pick and score policies on the same seeds.

## What the thesis can claim (proposal for the owner)

The per-pick battery-aware rule does not deliver a measurable benefit on an industrial mobile manipulator, and at most about 1.6% (cited grasp success) or 2.2% (measured) on a compute-heavy light robot, in a narrow band of energy budgets, and in neither case significantly after correction. The defensible contribution is the quantified negative result plus the bound (Propositions 1 and 2) that explains it: a battery bit can only matter when the robot's energy and time budgets are close to balanced and the fastest and most energy-efficient placements differ. The measured grasp rates (F7) strengthen the main lever: accuracy, not energy, decides items per shift, and in this cell the heavy model is worth 11 points of success, so the industrial robot should simply run it. The confidence cascade does not pay at the measured AUC (F5); the light robot's GPU power-gating (F1, F3) remains the positive direction.
