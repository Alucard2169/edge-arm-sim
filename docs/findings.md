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
| H2c (added after the results, tested out of sample): the fluid bound predicts the battery bit's value | Supported: 0 failures in 136 P2-1 variants and a 56-scenario sweep on fresh seeds; Spearman 0.92 and 0.87 (F8) | `p2-2b-c6d0eff/h2c.json` |
| H3: tuned 2-bit table captures ≥ 90% of the oracle gap | Not testable as defined: the Lagrangian oracle (O2) does not beat tuned tables | `p0-5-f31f3cf/h3_capture.csv` |

## F7. Measured grasp success (P1-2)

Both networks in one simulated cell: a 6 cm parallel-jaw gripper holding by friction only (calibrated: hand-placed grasps 96.7%, `results/p1-2-calib-9c37c08/`), a fixed overhead camera, six YCB objects that fit the gripper, 120 trials per condition, fresh seeds. Scale and decision rules were fixed before the run (`docs/p1-2_scale_study.md`).

- YCB success (`results/p1-2-final-ceffbec/success.csv`): GG-CNN2 65.8% (Wilson 57.0-73.7), GR-ConvNet 76.7% (68.3-83.3), GR-ConvNet on jpeg20 depth 75.0%, hand-placed 97.5%. GR-ConvNet is better by 10.8 points (paired exact McNemar p = 0.041). The cited rates (94% and 95.4%, household) are higher and put the networks 1.4 points apart.
- Input scale matters more than anything else measured: GR-ConvNet fell to 45.0% when its whole frame was resized instead of cropped (`results/p1-2-7f879c5/`, `results/p1-2-posthoc-a91519c/`), and both networks improved as the camera came closer (`results/p1-2-scale-d60df91/`).
- Compression costs nothing detectable at any level tested; a jpeg20 depth frame is 21.7 kbit against the 400 kbit assumed for the cited sets (`codec_sizes.csv`, `paired.csv`).
- W19: with the old weld, 13 of 80 s8 cycles were delivered although the fingers did not hold the object; with the friction hold, delivery follows the chosen path's grasp (`results/p1-2-w19-24eb308/`).
- Consequence for the shift model: about 15% fewer items per shift than with cited success, on both robots (`results/p0-5-e5c2dd8/scenario_summary.csv`, best battery-blind mean, [calc]).
- Inference time on the development laptop's CPU (not a Jetson): GG-CNN2 about 33 ms, GR-ConvNet about 67 ms (`timing.csv`). `lat_light_s` and `lat_heavy_s` are unchanged.

## F8. The value of battery-aware placement can be predicted before any policy is designed

The fluid bound (best two-path mix over the best single path, computed from each fixed path's long-run deliveries per second and per joule, i.e. from speed, power and grasp success with retries) predicts how much any battery-aware table can add (`results/p2-2b-c6d0eff/`, protocol `docs/p22_bound_validation.md`; H2c, added to RQ2 after the session-3 results and tested on scenarios it had not been compared with):

- 136 P2-1 parameter variants: the observed battery value never exceeds the bound by more than 0.67 points (same-seed values, biased upward); where the bound is 0 (78 variants) it is at most 0.11%; where the bound is at least 1%, the mean error is 0.3 points; Spearman 0.92.
- A 56-scenario sweep of battery size through the balanced zone, evaluated on fresh seeds: the bound follows the observed gain (peak 2.92% bound, 2.95% observed), every significant gain of at least 1% is predicted, nothing is predicted where nothing is found; Spearman 0.87. The bound is a close predictor rather than a strict finite-sample ceiling (largest exceedance 0.31 points, within the interval).
- When it can pay: only when the battery is between about 88% and 100% of what the fastest path needs for the shift (rho, light robot), and only if the fastest path is not also the cheapest per delivered item. With measured grasp success the industrial robot's heavy path is both, so the bound is 0 at every battery size and every compute power from 0.25x to 4x. On the light robot the always-awake GPU makes the heavy path costlier per item, which opens the zone; more compute power widens it (peak 4.7% at 4x).
- Against rho the bound does not depend on shift length; it needs no policy search (seconds, against minutes for the 81-table search).

Limit: bound and simulator share one model, so this establishes the bound as a predictor of the model, not of real robots. The bound's mathematics is classical (two-mode optimum under a deadline, Ishihara and Yasuura 1998; mixtures in constrained MDPs, Altman 1999); what the literature search of 2026-11-28 did not find is its use as an a-priori predictor of the value of battery-aware perception placement, or a validation of one (`docs/literature_gap.md` Sec. 6, including the two papers not yet read).

## F9. The channel model checked against NIST factory measurements (P3-1)

NIST Technical Note 1951 (Candell et al. 2017, doi:10.6028/NIST.TN.1951) measured 5.4 GHz channel gain in a machine shop, a steam plant and a transmission assembly plant (two routes), and tabulates a log-distance fit per site (Table 4.1: path loss exponent 1.6, 2.8, 3.9 and 5.8). `scripts/p31_nist_channel.py` puts each fit in place of the 3GPP path loss (`pl_model="nist"`, floored at free space; shadowing, MCS table and all else unchanged) and reruns the network results (`results/p3-1-nist-44247f4/`).

- The 3GPP model is the pessimistic end. Beyond about 20 m its path loss is higher than every NIST site; at 100 m it is 104.3 dB against 86.8 to 100.3 dB (`path_loss.csv`, `fig_path_loss.png`). Outage along the aisle with one AP at the end: 20.9% (3GPP) against 0.1% to 7.0% (NIST); with a mid-aisle or two APs, at most 0.4% for any NIST site (`outage.csv`).
- RQ1 holds in every measured factory: a live link reading never beats a radio map by 1% (0 of 48 NIST configurations; range -1.13% to +0.02%) (`network_results.csv`).
- Network awareness still matters only on the light robot with one AP at the aisle end. There it is larger with the NIST channels: +9.0% to +9.3% (measured grasp success; 95% CI about ±0.95%) against +6.1% with 3GPP; household objects +0.7%. In every other layout and on the industrial robot, it adds nothing (-1.44% to +0.02%; negative values are tuning-seed selection noise). The reason: in the measured factories dead zones are rare and short, so a network-aware table (LOLO) can offload almost everywhere while keeping 95% of responses under 1 s; always-offload breaks the latency cap at those spots and the best network-blind table is always-light.
- Limit: Table 4.1 gives fitted slopes and intercepts, not shadowing statistics, so shadowing stays at the 3GPP value (7.2 dB, 10 m); the raw NIST files (about 5 GB each) were not processed. The NIST gains include the sounder's antennas.

## F10. Across six real mobile manipulators, battery-aware placement pays nowhere at the robot's own battery (P3-3)

`scripts/p33_robot_chart.py` applies the F8 bound (no policy search) to mobile manipulators with official post-2015 specifications (`results/p3-3-robots-44247f4/robots.csv`, sources there): Hello Robot Stretch 3 (216 Wh, 5 h) and Stretch 4 (512 Wh, 8 h, data sheet Rev5 2026), PAL TIAGo (36 V 20 Ah, 4-5 h), Boston Dynamics Spot with Arm (564 Wh, 90 min), MiR250 with xArm 6 (the industrial profile) and MiR250 with Kinova Gen3 (36 W average). Each is crossed with two compute options for the heavy model: a GPU integrated in the main computer (Xavier NX figures, no gating) and an add-on Jetson AGX Orin that sleeps when unused (light-profile figures). Mid-aisle AP; average base power = battery / rated runtime, so arm power is inside it except for the MiR configurations.

- With an integrated GPU the bound is 0.00% for every robot, at every battery size (ρ 0.30-1.20), with measured and with household success: heavy-local is both the fastest and the leanest path.
- With an add-on GPU a zone opens on four robots, always just below ρ = 1: Stretch 3 peak 1.6% (zone ρ 0.92-0.99), Stretch 4 1.4% (0.94-0.99), Kinova on MiR250 0.8%, TIAGo 0.8% (ρ ≈ 0.98 only); xArm 6 on MiR250 at most 0.06%, Spot 0.00%. With household (cited) success at most 0.07% anywhere (`chart.csv`).
- At each robot's own battery, for 4 h and for 8 h shifts, the bound is 0.0% in all 24 cases (`fig_design_chart.png`). The nearest miss is Stretch 4 with an add-on GPU on an 8 h shift: ρ = 0.90, zone starts at 0.94.
- Rule of thumb (observed, [calc] from `chart.csv`): the zone's width 1 - ρ_lean equals the add-on GPU's idle-minus-sleep power (7.0 - 1.1 = 5.9 W) divided by the fastest path's average robot power, within 0.002 on the four robots with a zone (Stretch 3: 0.119 vs 5.9/50.3 = 0.117; Stretch 4 0.084 vs 0.083; TIAGo 0.036 vs 0.035; Kinova 0.037 vs 0.038). The zone opens only if that saving exceeds the extra retries of the cheaper path; on Spot (383 W) it does not. A designer can therefore read off from two power figures whether battery-awareness is worth building.
- Limits: rated runtimes are the makers' own conditions (light CPU load, average use) and stand in for the base power; battery swapping and opportunity charging are not modelled; compute figures are the two profiles' (no robot-specific measurements); the bound is validated against the simulator only (F8).

## F11. A training-free deployment rule against today's practice (P3-5)

The problem the rule addresses: items lost per shift to failed grasps (an inaccurate model forces retries, F7), to offload stalls in Wi-Fi dead zones (responses past the 1 s cap, F9), and to an add-on GPU kept awake (F1, F3). The rule, built from F1-F10, uses no per-pick battery signal and no live link measurement:

1. At the start of the shift, check whether the battery covers the shift running the heavy model: usable energy >= shift length x heavy-path average power (closed form, `scripts/closed_form.py`; the F8 criterion with the fastest path). If yes, run heavy-local all shift.
2. Otherwise: if the heavy model runs on a GPU inside the main computer, still run heavy-local; if it needs an add-on GPU, offload where a one-time radio map of the aisle says the link is up (>= 0.42 Mbps, the rate that meets the 1 s cap) and run light-local elsewhere, with the add-on GPU asleep.

Step 1 was added after a first run without it (`results/p3-5-practice-44247f4/`, seeds 30-59: the light robot lost up to 5% to always-heavy when the battery covered the shift). The rule with step 1 was then evaluated on seeds 60-89, used by no earlier experiment (`results/p3-5b-rule2-fresh-44247f4/`). Grid: 2 robots x 3 AP layouts x 5 battery budgets x 5 channels (3GPP and the four NIST fits), measured grasp success; the best table is tuned on seeds 0-29.

| Rule's extra items per shift vs | Industrial robot (median, range) | Light robot (median, range) |
| --- | --- | --- |
| always light-local | +12.3% (+11.7 to +14.1) | +9.9% (+7.3 to +12.6) |
| always heavy-local | +0.0% (rule = always heavy) | +2.9% (+0.0 to +11.3) |
| always offload | +2.4% (+1.6 to +5.0) | +0.1% (-0.1 to +5.2) |
| battery-first rule HHLO (thesis design) | +0.6% (+0.0 to +1.8) | +1.0% (-2.0 to +7.6) |
| best of all tables, tuned | +0.0% (-0.0 to +0.3) | +0.0% (-2.0 to +0.9) |

- The rule meets the 1 s response cap (p95) in all 150 scenarios. Always offload breaks it in 15 of 75 scenarios per robot, every one with a single AP at the aisle end: the arm waits on more than 5% of picks.
- The rule is never worse than always-heavy on either robot. Its largest loss to any policy is -2.0%, against battery-aware tables in the light robot's 4.5 h budget, where the battery just fails to cover the shift (the F8 zone).
- What it needs on the robot: its battery level and shift length once per shift, its heavy-path average power (data sheet or one calibration run), and a radio map of the aisle. No training, no per-pick battery or link reading.

## F12. Ceiling for any policy: no policy, learned or not, can do much better than the rule (P3-4)

`sim/dp_oracle.py` bounds expected items per shift for every policy that does not foresee grasp outcomes and meets the 1 s cap in expectation, by Lagrangian duality over energy, time and the cap, with an exact DP of the relaxed problem. The oracle knows more than any table: a perfect radio map, the realised rate of the current attempt, its GPU state, the item and attempt index. One approximation: temporal shadowing at successive attempts (>= 12 s apart) is treated as independent (model correlation 0.09). Results: `results/p3-4-dpbound-44247f4/`.

- Validity: for fixed paths the single-action bound matches the simulated policy within -0.12% to +0.07% on 16 checks (30 seeds each), inside 2 standard errors of the simulated mean every time (`validity.csv`). The bound is on the expectation, so values slightly below a sampled mean are sampling noise (about ±0.35% per scenario).
- Industrial robot, 15 scenarios: the ceiling is at most +0.02% above the best table found (median -0.06%); always-heavy is optimal (`headroom.csv`).
- Light robot, 15 scenarios: at most +0.34% with a mid-aisle AP or two APs on 6-8 h shifts, +0.5% to +0.7% at the 4.5 h budget, and up to +2.4% with one AP at the aisle end. That last margin is what knowing the current attempt's real link rate could add over a map; F4/F9 found that a live reading in a table recovers none of it.
- Against the deployment rule of F11 on the same seeds (3GPP channel; [calc] from `p3-5-practice-44247f4/practice.csv` and `headroom.csv`): the ceiling is at most 0.00% above the rule on the industrial robot, at most 0.3% on the light robot with good coverage on 6-8 h shifts, 1.0-1.2% at 4.5 h, and 1.4-3.9% with a single end-of-aisle AP (largest at 4.5 h, where the battery just fails to cover the shift).

## Limitations

Simulation only, one robot per AP, no contention (P2-4 deferred), no hardware measurements (P2-3). The measured grasp rates belong to one simulated cell (6 cm gripper, PyBullet contact, synthetic depth with a chosen noise model, one camera); GG-CNN2 was still improving at the closest camera height tested; there is no measured counterpart to the cited adversarial rates. The Lagrangian oracle of P0-4 is a coarse-grid rule, not a bound; the upper bound is F12's (one approximation: independent temporal shadowing between attempts). Sensitivity values pick and score policies on the same seeds.

## What the thesis can claim (proposal for the owner)

Under the unchanged title and problem statement (with the prediction clause added to RQ2, disclosed in `docs/objective.md`): battery-aware placement of grasp detection does not deliver a measurable benefit on an industrial mobile manipulator, and at most about 1.6% (cited grasp success) or 2.2% (measured) on a compute-heavy light robot, in a narrow band of energy budgets, in neither case significant after correction. The contribution is an a-priori criterion (F8), built on a classical two-mode bound (Ishihara and Yasuura 1998; Altman 1999) but, as far as the search of 2026-11-28 found, not used this way before: a fluid bound, computed from each placement's speed, power and grasp success, that predicts whether and how much battery-awareness can add, validated out of sample in simulation. It explains the negative result: a battery bit can only matter when the battery covers 88-100% of what the fastest placement needs for the shift and the fastest placement is not also the cheapest per delivered item. The measured grasp rates (F7) strengthen the main lever: accuracy, not energy, decides items per shift, and in this cell the heavy model is worth 11 points of success, so the industrial robot should simply run it. The confidence cascade does not pay at the measured AUC (F5); the light robot's GPU power-gating (F1, F3) remains the positive direction.
