# P2-2b: does the fluid bound predict the battery bit's value? Protocol, fixed before running (2026-11-28)

Tests H2c (`docs/objective.md` Sec. 4, added 2026-11-28). This file is committed before any trial below runs. Code: `scripts/p22_bound_validation.py`; results: `results/p2-2b-<hash>/`.

## The bound

For a scenario with shift length T and energy budget E0 (= SoC0 x capacity), take the battery-blind tables whose behaviour does not depend on the battery (codes with the High and Low halves equal) at each rate threshold (0.42, 2, 10 Mbps), as in P0-2's `gap_rows`. Simulate each with an unlimited battery on seeds 0-29 to get deliveries per second and per joule, keep the latency-feasible ones, and solve the fluid mix (`sim.experiment.fluid_regime`). The bound is the percentage by which the best mix of two of them beats the best single one (`mix_gain_pct`). No battery-aware policy is simulated to compute it.

Observed battery value: best battery-aware table (all 81 table codes x SoC thresholds and the pacing tables, battery-dependent ones only) minus the best battery-blind table, in percent of the latter.

## H2c (from `docs/objective.md`)

(i) No tested scenario's battery value exceeds its bound by more than 1 point. (ii) Every tested scenario with a battery value of at least 1% has a bound of at least 1%. Any failure counts against H2c and is reported.

## Part 1: the P2-1 variants (out of sample)

All 140 rows of `results/p2-1-e5c2dd8/sensitivity.csv` (4 bases: industrial mid-AP adversarial 8 h, light end-AP adversarial 4.5 h, and the same with measured success; each at base and at the low and high value of 17 parameters). The bound is computed here for each variant scenario (`scripts.p21_sensitivity.build`). The observed value is P2-1's `battery_value_pct` as committed: policies picked and scored on the same 20 seeds, which biases it upward, so this part is harder for the bound to pass, not easier. (i) is applied to the point estimate; (ii) to the point estimate.

## Part 2: a sweep through the balanced zone

Robots {light, industrial} x objects {measured, adversarial}, end-AP, shift 4.5 h, SoC0 = 1. The battery is set so that rho = E0 / (T x P_fast) takes 10 values, 0.3, 0.4, ..., 1.2, where P_fast is the average power of the fastest feasible battery-blind policy (per_s / per_j from the unlimited-battery run). rho = 1 means the fastest policy just lasts the shift. 40 scenarios.

Observed value: the best battery-aware and the best battery-blind policy are selected on tuning seeds 0-29 (latency-feasible only), then both are evaluated on seeds 30-59; the gain is the paired mean difference with a t-based 95% interval.

H2c on this part: (i) fails if the interval's lower end is above bound + 1 point; (ii) fails if the interval's lower end is above 0, the estimate is at least 1%, and the bound is below 1%. Reported descriptively as well: Spearman correlation between bound and gain over the 40 scenarios, and a figure of both against rho.

## Part 3: where the two robots sit (descriptive, no test)

For the light and industrial profiles (measured success, end-AP), the bound on a grid of rho (0.2 to 1.5) and of a compute-power factor f in {0.25, 0.5, 1, 2, 4} that multiplies the heavy model's power increment and, where gating is modelled, the GPU idle power. Long-run rates do not depend on the battery, so each f needs one unlimited-battery run. The sourced robots are marked at f = 1 and their real rho for 8 h and 4.5 h shifts.

## Limits fixed in advance

All three parts use the same simulator the bound summarises, so they test whether the bound is a good predictor of this model, not of real robots (see `docs/findings.md`, Limitations).
