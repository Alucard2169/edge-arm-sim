# Objective, research questions and oracles

Task P0-1 (W5). Written 2026-11-28, before any P0-2 to P0-5 result exists, so that later results are judged against criteria fixed in advance. Change this file only with a dated entry in the change log at the end, stating the reason.

Number labels follow HANDOVER.md: [code], [calc], [cited], [observed], plus [choice] for a value set by decision rather than derived or measured. Every [choice] is a candidate for the sensitivity analysis (P2-1).

## 1. Setting

One mobile manipulator works one shift of length T = 8 h = 28,800 s of simulated time [choice]. It starts the shift with state of charge s0 and usable battery capacity C, and it does not recharge during the shift [choice; opportunity charging is future work]. The shift ends at T or when the battery is empty, whichever comes first.

Work is a sequence of items. Each item takes one or more attempts. An attempt is: sense, choose a perception path a in {light-local, heavy-local, offload}, run it, execute the grasp and place motion. An attempt succeeds with probability p_a. After a failed attempt the robot retries the same item, up to K = 3 attempts in total [choice]; after the third failure the item is skipped and counts as not delivered.

Only the placement of grasp detection is decided by the policy. Arm and base motion are the same for every path.

## 2. Objective and constraint

Primary metric (M1): items delivered per shift, N_del. Higher is better.

Constraint: the 95th percentile of perception latency (time from entering INFER to a grasp pose being available, including upload) must be at most 1.0 s [choice, owner decision 2026-11-28]. With the current fixed motion time of 12 s per attempt [code: `FIXED_MOTION_TIME_S`], this is the same as a 95th-percentile attempt cycle time of at most 13.0 s. The constraint is stated on perception latency so it stays meaningful when P0-2 and P0-3 make motion time vary along a route. It is checked per scenario, on all attempts pooled across seeds; a policy that violates it in a scenario is reported but excluded from "best policy" claims for that scenario.

Why M1 rather than items per charge. The handover proposed "delivered items per charge" as the objective. Proposition 1 below shows that, with that objective, the best policy never uses the battery bit, so the battery half of the thesis would be ruled out by the choice of metric rather than tested. Items per shift also makes the shift length an explicit parameter, which items per charge hides. Items per charge is kept as a secondary metric (M3).

Secondary metrics, all reported with 95% confidence intervals:

| ID | Metric | Definition |
| --- | --- | --- |
| M2 | Energy per delivered item | total energy drawn in the shift / N_del, with a per-component breakdown (inference, radio, motion, baseline, GPU idle) |
| M3 | Items per charge | C / M2: delivered items one full charge would yield at the shift's energy rate |
| M4 | Shift outcome | whether the battery lasted the shift; if not, the time of depletion |
| M5 | Path switches per hour | number of attempts whose path differs from the previous attempt's, per hour of shift |
| M6 | Attempts per item, and skipped items | mean attempts per delivered item; count of items skipped after K failures |
| M7 | Latency | p50, p95 and max of perception latency and of attempt cycle time |
| M8 | Offload mispredictions | share of offload attempts whose upload rate was below the threshold that triggered them, and share whose perception latency exceeded 1.0 s |

Derived reference value: the link rate at which an offload just meets the 1.0 s budget is R* = frame bits / (1.0 s - edge compute - RTT) = 0.4 Mbit / (1.0 - 0.030 - 0.010) s = 0.42 Mbps [calc from `OffloadConfig` defaults]. The current network threshold of 2 Mbps [code] is about five times higher. The threshold is a policy parameter and is swept in P0-4.

## 3. Two structural results

Both follow from the definitions, before any experiment. They decide which experiments can show a battery effect at all.

Proposition 1 (items per charge ignores the battery). Assume (i) the energy e_a and success probability p_a of an attempt, and the channel process, do not depend on the state of charge, and (ii) there is no time limit, so the run ends only at depletion. Take any rule table with a battery threshold θ < s0. It runs its High row until (s0 - θ)C joules have been used and its Low row for the remaining θC joules, whatever the paths chosen, because the battery bit is a function of energy used. By the renewal-reward theorem, the deliveries are approximately (s0 - θ)C ρ(High row) + θC ρ(Low row), where ρ(π) = E[p] / E[e] is the long-run deliveries per joule of the channel-conditioned policy π. Each term is maximised separately by the same row, the one with the highest ρ. So a table whose two rows are identical, which ignores the battery, is optimal, up to boundary effects of one attempt at the switch and one at depletion.

Numerical check [observed], `results/check-soc-independence-3b22bff/report.txt`: all 81 tables run to depletion under the current model (15 J battery, inference-only energy, 30 seeds). In all four base-station positions the table with the highest mean is battery-blind (OOOO at (0,2) and (0,5); LLLL at (0,10) and (0,20)), and the thesis rule HHLO ranks between 31st and 46th of 81. These rankings reflect the current flawed energy model (W1) and are not results about the rule; the check confirms the structural claim only.

Proposition 2 (where a battery bit can help: the fluid limit with two budgets). With both a time limit T and an energy budget E0 = s0 C, replace attempt counts by continuous amounts (a fluid approximation, accurate when a shift has thousands of attempts; one shift has about 2,300 [calc: 28,800 s / 12.4 s]). Let n_k be the number of attempts made under battery-blind policy k, with per-attempt means p_k, e_k and t_k. Maximise the sum of n_k p_k subject to the sum of n_k e_k ≤ E0 and the sum of n_k t_k ≤ T. This linear programme has two constraints, so an optimal solution uses at most two policies, and in the fluid limit the order in which they run does not matter. Three regimes follow:

1. Time-bound: E0 is enough to run the throughput-best policy (highest p/t) for the whole shift. The optimum is that policy throughout; battery state is irrelevant.
2. Energy-bound: E0 runs out before T even under the energy-best policy (highest p/e). The optimum is that policy throughout, as in Proposition 1.
3. Marginal: in between. The optimum mixes two policies so that the battery empties exactly at T. The two lie on the efficient frontier between the throughput-best and the energy-best policy; often they are those two, but not necessarily.

A fixed deterministic battery-blind table cannot mix two policies; a table that switches at a SoC threshold can. So a battery bit can only add value in regime 3, and there its job is to put the switch at the right point. A fixed threshold θ spends (s0 - θ)C on the first policy whatever T and s0 are, so it is right only for particular combinations. A pacing bit ("is remaining energy at least remaining time times a reference power?") adapts the split and is still one interpretable bit; it is a candidate policy for P0-4.

Consequences for the thesis:

- The size of any battery effect is bounded by the gap in items per shift between the throughput-best and the energy-best policy. P0-2 must compute this gap under the revised energy model before more work goes into the battery side. If motion and baseline energy dominate, the gap may be under 1% (the practical-significance threshold in Section 6), and the reframing decision (HANDOVER Section B, open decision 2) has to be taken then.
- The experiments must place scenarios in all three regimes and say which regime each one is in. A battery effect reported from a scenario in regime 1 or 2 would be an error.
- Proposition 2 is a fluid approximation. Stochastic effects (variance in energy use, end-of-shift rounding) can give SoC feedback a small extra value; P0-4 measures this, rather than assuming it.

## 4. Research questions and hypotheses

Each hypothesis states the result that would count against it. Comparisons are paired across policies on the same seeds (common random numbers; P0-3 makes pairing hold on every cycle, W27).

RQ1 (network). Does choosing the path from the measured link state increase items per shift, compared with the best policy that does not read the link, and how does that gain depend on how well the reading predicts the upload?

- Comparators: the best network-blind table, and a map-based policy that knows the expected rate at its position (a radio map) but not the instantaneous reading. The second comparator separates the value of measuring the link from the value of knowing the layout.
- H1: the gain over the map-based policy is zero when shadowing is independent between the reading and the upload, and increases with their correlation ρ. Under the correlated model of P0-3, ρ depends on the decorrelation distance, the AGV speed and the delay between reading and upload.
- Against H1: no gain at any tested ρ, or a gain that does not increase with ρ.
- Already observed [observed], `results/baseline-a1581a4/seeds30_offload_rates.txt` and the check in Section 3: with the current independent shadowing, the reading does not predict the upload at a fixed distance, and at base station (0,5) always-offload has the highest mean of all 81 tables, though the next table (OOLO) is within its confidence interval. This is the ρ = 0 end of H1.

RQ2 (battery). In which regimes of Proposition 2 does conditioning on battery state increase items per shift over battery-blind policies, by how much, and does the fluid mix bound, computed from fixed-path rates alone, predict that gain? (The last clause was added on 2026-11-28 after the P0-5 and P1-2 results; see the change log.)

- Comparators: the best battery-blind table per scenario (O1 restricted to battery-blind tables), the best single battery-blind table across all scenarios, and the fluid mix O3.
- H2a: in regimes 1 and 2, no battery-conditioned table beats the best battery-blind table for that scenario by more than the practical-significance threshold (Section 6).
- H2b: in regime 3, the best battery-conditioned table beats the best battery-blind table for that scenario, and a pacing bit gets closer to O3 than a fixed SoC threshold does.
- Against H2b: no significant gain in any regime-3 scenario, or a pacing bit that does no better than a fixed threshold.
- H2c (added 2026-11-28, after the results): the fluid mix bound O3 predicts the battery bit's value. (i) No scenario's observed battery-aware gain exceeds its bound by more than the practical threshold (1 point); (ii) every scenario with a gain of at least 1% has a bound of at least 1%. Tested on scenarios the bound has not been compared with before, by the protocol in `docs/p22_bound_validation.md`; the check on the 90 P0-5 scenarios that motivated H2c is exploratory.
- Against H2c: any tested scenario where (i) or (ii) fails.

RQ3 (cost of interpretability). How much of the clairvoyant oracle's gain over the best fixed path does a 2-bit rule table capture, and how much more do richer policies capture?

- Policy classes: fixed paths; all 81 tables at the default thresholds; tables with tuned thresholds; the pacing-bit table; a depth-2 decision tree on continuous SoC and rate; continuous thresholds; the confidence cascade (P1-3).
- H3: the best 2-bit table with tuned thresholds captures at least 90% of the gap between the best fixed path and O2 [choice of 90%].
- Against H3: below 90% in at least one regime-3 scenario. That would be reported as a limit of the 2-bit design, not hidden.

The thesis rule HHLO is evaluated inside RQ3 as one of the 81 tables. Its rank, its gap to the best table, and whether it is statistically tied with the best are reported as they come out.

## 5. Oracles and reference policies

O1, best stationary table. For each scenario, the table among all 81 (and later, with tuned thresholds) with the highest mean N_del that meets the latency constraint. To avoid selection bias, tables and thresholds are chosen on tuning seeds 0 to 29 and reported on evaluation seeds 30 to 59. O1 is also computed across all scenarios jointly ("best single table"), which is the fair answer to "what should the rule have been".

O2, clairvoyant oracle. At each attempt it knows the realised upload rate that attempt would get, the remaining energy and the remaining shift time. It does not know grasp outcomes. It chooses the path that maximises expected deliveries over the rest of the shift. P0-4 implements it either exactly, by dynamic programming over (remaining time, remaining energy), in which case it is an upper bound for every non-anticipating policy, up to discretisation error that P0-4 bounds by refining the grid, or approximately, by a per-attempt Lagrangian rule (maximise p - μe - νt with multipliers tuned per scenario), in which case it is labelled a reference and not a bound. P0-4 must state which.

O3, fluid mix. The solution of the linear programme in Proposition 2, computed from measured per-policy means p_k, e_k and t_k. It is the best any stationary policy can do in the fluid limit, and it tells which regime each scenario is in.

Reference policies kept from the current code: always-light, always-heavy, always-offload (the constant tables LLLL, HHHH, OOOO) and the thesis rule HHLO.

## 6. Statistical protocol

- Seeds: at least 30 evaluation seeds per scenario, separate from tuning seeds.
- Pairing: every policy sees the same precomputed channel trace and success draws for a given seed (P0-3).
- Intervals: paired differences between policies, with t-based 95% confidence intervals (df = n - 1). Single-policy means use the same t-interval. (`analyze_sweep.py` currently uses the normal approximation; P0-5 switches it.)
- Practical significance: a gain counts only if the lower end of its paired 95% interval is above zero and its point estimate is at least 1% of the comparator's N_del [choice].
- Multiple testing: H1, H2a, H2b and H3 are the confirmatory tests, corrected with Holm's method. Rankings of the 81 tables are reported as the set of tables statistically tied with the best, not as a single winner. Everything else is labelled exploratory.
- Placeholders: until P1-2 measures grasp success, p_a uses the current values (0.85, 0.95, 0.95) [code], and every result is labelled as conditional on them. P0-5 is rerun when P1-2 lands.
- Reporting: every result is reported, including negative and inconclusive ones, with its file in `results/` and its manifest.

## 7. Schema changes required

Every metric above must be computable from logged data. The current per-cycle CSV (`sim/metrics.py::_CSV_FIELDS`) cannot compute M1, M2, M4, M6 or M8. These changes are needed; P0-2 and P0-3 implement them, and each implementing commit lists the change in PROGRESS.md.

Per-attempt rows (the current per-cycle file becomes per-attempt):

| Column | Change | Needed for |
| --- | --- | --- |
| `item_index`, `attempt_index` | new | M1, M6 (retries) |
| `perception_latency_s` | rename of `latency_s`, same meaning | constraint, M7 |
| `attempt_duration_s` | new (currently derivable as `finished_at_s - started_at_s`) | M7 |
| `upload_rate_mbps` | new, kept separate from the decision-time `data_rate_mbps` | M8, W23 |
| `energy_inference_j`, `energy_radio_j`, `energy_motion_j`, `energy_baseline_j`, `energy_gpu_idle_j` | new | M2 breakdown |
| `energy_j` | meaning changes from inference-only to the attempt's total; document in the commit | M2 |
| `soc_after` | new | M4 |
| `policy_id` | new, 4-letter table code plus thresholds, or a policy name | RQ3, W22 |
| `scenario_id` | new | all, grouping |

Per-run summary file (`runs.csv`, one row per run): `run_id`, `policy_id`, `scenario_id`, `seed`, `n_delivered`, `n_attempts`, `n_skipped`, `energy_total_j`, `end_reason` (`shift_end` or `depleted`), `end_time_s`, `n_switches`. Scenario constants (capacity, s0, T, route, channel parameters, thresholds) go in the manifest.

Computation check:

| Metric | Computed from |
| --- | --- |
| M1 | `runs.n_delivered` |
| M2 | `runs.energy_total_j / runs.n_delivered`; breakdown from the per-attempt energy columns |
| M3 | manifest capacity / M2 |
| M4 | `runs.end_reason`, `runs.end_time_s` |
| M5 | `runs.n_switches / (runs.end_time_s / 3600)` |
| M6 | `runs.n_attempts / runs.n_delivered`, `runs.n_skipped` |
| M7 | percentiles of `perception_latency_s` and `attempt_duration_s` |
| M8 | offload rows: `upload_rate_mbps` below the policy's threshold; `perception_latency_s` above 1.0 s |
| Constraint | pooled p95 of `perception_latency_s` per scenario |
| Regime (Prop. 2) | O3 from per-policy means of `predicted_success`, `energy_j`, `attempt_duration_s` |

## 8. What this document does not decide

- Wattages and battery capacity (P0-2, with sources).
- Channel correlation parameters and route (P0-3, with sources).
- The scenario grid: which (C, s0) pairs fall in each regime is computed from O3 after P0-2, and P0-5 picks scenarios to cover all three regimes.
- The canonical battery threshold (25% or 30%): P0-4 sweeps it; the thesis reports the swept result.

## Change log

| Date | Change |
| --- | --- |
| 2026-11-28 | RQ2 extended and H2c added, after the P0-5 (session 3) and P1-2 results, at the owner's request: the thesis keeps its title and problem statement, and adds the question whether the value of battery-aware placement can be predicted before a policy is designed. An exploratory check on the 90 P0-5 scenarios motivated it (bound 0 in 82 scenarios with observed gains of at most 0.26%; both clear gains flagged; Spearman 0.90 where the bound is positive). H2c is tested on new scenarios (`docs/p22_bound_validation.md`); H1-H3 are unchanged. |
| 2026-11-28 | First version. Owner chose the objective and the 13 s cycle-time cap; the cap is written as a 1.0 s perception-latency cap, equivalent at the current 12 s motion time. Primary metric changed from items per charge (as proposed in the handover) to items per shift, because of Proposition 1. |
