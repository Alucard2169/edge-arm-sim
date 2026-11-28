# Findings (session 2, 2026-11-28)

Every number here is [observed] from a committed result folder, or [calc] from one, with the file named. Results use the model in `docs/parameters.md`; values labelled "choice" there are assumptions, and the sensitivity analysis (P2-1) shows which findings depend on them. Grasp success rates are cited placeholders until P1-2 (blocked) measures them, so every result is conditional on them.

## F1. Inference energy is negligible on both robots

Inference plus radio is at most 0.12% of the energy per delivered item, on every path and both robots (`results/p0-2-549393a/energy_breakdown.csv`). The industrial robot spends 54% on baseline power (base, sensors, computers) and 46% on arm motion. On the light robot, baseline power is 86-98%. The one compute cost that matters there is the add-on GPU kept awake: 14% of energy per item for always-heavy-local.

The simulator matches the closed form for local fixed policies within 0.25% (`closed_form_check.csv`).

## F2. A battery bit can add little, and only in a narrow band of energy budgets

- Analytical bound. Under items per charge, the best table ignores the battery (Proposition 1, `docs/objective.md`). Under items per shift, a battery bit can only help when time and energy both bind (Proposition 2). Its maximum value is bounded by the gain of the best two-policy mix over the best single battery-blind policy. That bound is 0.00% in all 30 industrial scenarios, and at most 1.60% in the 30 light scenarios, with one scenario at or above 1% (`results/p0-2-549393a/fast_lean_gap.csv`, `summary.txt`).
- Measured on fresh seeds. The best battery-aware table, selected on tuning seeds, gains +0.00% on average over the best battery-blind table on both robots. The best case is +1.61% (95% CI ±0.36%), for light / end-AP / adversarial / 4.5 h. No battery-aware gain of at least 1% survives Holm correction (H2b: 0 of 5 marginal scenarios; H2a: 0 of 55 others) (`results/p0-5-f31f3cf/hypotheses.csv`). In that best case the winning table is the thesis rule's own structure, HHLO, with θ = 0.5 and a 0.42 Mbps threshold.
- The pacing bit (remaining energy against remaining time) never beat the SoC threshold (`summary.txt`).
- Fragility. In the light marginal scenario, the battery bit's value falls from 1.43% to 0.00% when base power or battery capacity changes by 20% (`results/p2-1-a8db1db/sensitivity.csv`, `tornado_battery_value.png`).

## F3. The thesis rule HHLO is close to the best table on the industrial robot, and up to 8% worse on the light robot

- Industrial: HHLO with default thresholds (30%, 2 Mbps) averages −0.13% against the best battery-blind table, ranks 7.5th of 81 at the median, and is statistically tied with the best default-threshold table in 21 of 30 scenarios (`results/p0-5-f31f3cf/rule_rank.csv`). Here every reasonable policy delivers within about 1% of the others: the best fixed path is −0.24% to +0.22% from the best table.
- Light: HHLO averages −3.2% against the best battery-blind table, and reaches −7.9% to −8.2% in the 8 h and 6 h shifts. It runs heavy-local while the battery is High, which keeps the 7 W GPU awake in shifts that are already battery-limited. It is tied with the best table in 10 of 30 scenarios.
- The High/Good cell (W2). The best tables on the industrial robot mostly keep heavy-local in High/Good (HHHO in 10 of 30 scenarios, HHLH in 5; `results/p0-4-0c8e4f9/selections.json`). With a 100 ms heavy latency (a modelling choice) against about 45 ms for offload on a good link (20 ms edge compute, about 13 ms upload, 10 ms RTT), the difference is about 0.05 s per 20 s item, which is smaller than the run-to-run noise. On the light robot, LOLO (light-local when Bad, offload when Good, ignoring battery) is the most frequent winner (10 of 30), because it never wakes the GPU.
- The 3 dB hysteresis variant halves path switches per hour (`results/p0-3-fc833fb/misprediction_switches.csv`).

## F4. Network awareness matters only with poor coverage, and a live reading adds nothing over a radio map

- The best network-aware table beats the best network-blind table by −0.04% to +0.25% on the industrial robot. On the light robot it gains 1.05% on average, and up to 3.87%, but only with a single AP at the aisle end (`results/p0-5-f31f3cf/scenario_summary.csv`, [calc]).
- RQ1 / H1: a live link reading against a radio map of the aisle (path loss plus spatial shadowing) gains −0.48% to +0.14% across 48 configurations. None reaches 1%. The gain rises with the time-varying share of shadowing (Spearman 0.32-0.60) but stays well under 1% (`results/p0-5-f31f3cf/rq1.csv`, `fig_rq1.png`). The reason is the MCS table: below the outage edge, every rate (≥ 4.2 Mbps) uploads a 0.4 Mbit frame in under 0.1 s, so the only decision that matters is "is the link up", which a map predicts as well as a reading does.
- The legacy channel model (`sim/network.py`) put the link below 1 Mbps within about 10 m. The 3GPP InF model stays above 4 Mbps out to about 85 m (`results/p0-3-fc833fb/rate_vs_distance.png`). With i.i.d. shadowing (W3), the legacy decision-time reading was uncorrelated with the upload once distance was fixed (`results/baseline-a1581a4/seeds30_offload_rates.txt`).

## F5. Accuracy, not energy, is the lever, and a confidence cascade could use it (modelled)

The grasp-success gap is the only input that moves results by more than 1% on the industrial robot (`tornado_rule_gap.png`: offload compression penalty and heavy-model latency). A modelled cascade (light model first, escalate when its confidence is low) gains +0.3% to +2.2% over the best table on adversarial objects if the confidence's AUC is 0.9. It gains nothing at AUC ≤ 0.7 (`results/p1-3-a8db1db/cascade.csv`). The AUC is not measured, and uncertainty-triggered offloading is prior work (Chinchali et al. 2019), so this is a direction to test, not a result.

## F6. Hypotheses (docs/objective.md Sec. 4)

| Hypothesis | Outcome | Evidence |
| --- | --- | --- |
| H1: reading beats radio map, more so with higher ρ | Not supported: gain < 1% everywhere (0/48), although rising with the temporal term | `p0-5/rq1.csv` |
| H2a: no battery gain ≥ 1% in regimes 1 and 2 | Supported (0/55 significant) | `p0-5/hypotheses.csv` |
| H2b: battery gain ≥ 1% in regime 3; pacing beats a fixed threshold | Not supported (0/5 after Holm; largest +1.61%, unadjusted p = 0.0008); pacing never better | `p0-5/hypotheses.csv` |
| H3: tuned 2-bit table captures ≥ 90% of the oracle gap | Not testable as defined: the Lagrangian oracle (O2) does not beat tuned tables (mean −0.02%), and only 3 scenarios have an oracle gain ≥ 1% over the best fixed path | `p0-5/h3_capture.csv` |

## Limitations

Simulation only, one robot per AP, no contention (P2-4 deferred), no hardware measurements (P2-3), grasp success cited from two different papers (P1-2 blocked), cascade AUC assumed. The oracle is a coarse-grid Lagrangian rule and not an upper bound; the dynamic-programming oracle in `docs/objective.md` was not implemented. Sensitivity values pick and score policies on the same seeds.

## What the thesis can claim (proposal for the owner)

The per-pick battery-aware rule does not deliver a measurable benefit on an industrial mobile manipulator, and delivers at most about 1.6% on a compute-heavy light robot in a narrow band of energy budgets. The defensible contribution is the quantified negative result plus the bound (Propositions 1 and 2) that explains it: a battery bit can only matter when the robot's energy and time budgets are close to balanced, and when the fastest and most energy-efficient placements differ, which needs compute to be a large share of platform power. The positive directions are the light robot's GPU power-gating (F1, F3) and accuracy-gated escalation (F5), which the reframing options in `HANDOVER.md` Section B already list.
