# H2c: does the fluid bound predict the battery bit's value? Commit c6d0eff

Protocol fixed before running: `docs/p22_bound_validation.md` (including its change log: in-zone sweep points were added after a one-scenario smoke test, before the main run). Command: `python -m scripts.p22_bound_validation --out results/p2-2b-c6d0eff --workers 10` (about 210 s). An identical run at `393ec62` gave the same numbers; it was discarded only to redraw the figures.

The bound is computed from the long-run deliveries per second and per joule of the battery-blind fixed-path policies (unlimited battery, seeds 0-29) and the fluid mix (`sim.experiment.fluid_regime`). No battery-aware policy is simulated to compute it.

## Result [observed, `h2c.json`]: H2c holds

| Part | Scenarios | (i) gain > bound + 1 point | (ii) gain >= 1% with bound < 1% | Spearman(bound, gain) |
| --- | --- | --- | --- | --- |
| 1: P2-1 variants (same-seed observed values) | 136 | 0 | 0 | 0.92 |
| 2: balanced-zone sweep (selected on seeds 0-29, evaluated on 30-59) | 56 | 0 | 0 | 0.87 |

Part 1 (`part1_variants.csv`, `fig_part1`): the observed value never exceeds the bound by more than 0.67 points, although it is biased upward (picked and scored on the same seeds). Where the bound is 0 (78 variants), the observed value is at most 0.11%; 2 more have a bound between 0 and 1%. Where it is at least 1% (56), the mean absolute difference is 0.3 points. (The protocol said 140 rows; the P2-1 file has 136: 35 for each measured base, 33 for each cited base.)

Part 2 (`part2_sweep.csv`, `fig_part2`): on the light robot the bound tracks the observed gain through the balanced zone (rho 0.88-1.0): peak bound 2.92% at rho = 0.95, observed 2.95% (95% CI 2.32-3.58). All 10 significant gains of at least 1% have a bound of at least 1%. At some points the observed gain is slightly above the bound (largest: 1.73% against 1.42% at rho = 0.97, measured objects, interval 1.30-2.16%), so the bound is a close predictor, not a guaranteed finite-sample upper bound. On the industrial robot the bound is 0 at every rho and the observed gain is never significant (largest point estimate 0.29%).

Part 3 (`part3_map.csv`, `fig_part3`, descriptive): against rho the bound does not depend on shift length (4.5 h and 8 h agree to 5e-14). Industrial robot: 0 at every rho and every compute-power factor from 0.25x to 4x: with measured success the heavy path is both the fastest and the cheapest per delivered item, so no battery size makes switching worthwhile. Light robot: positive only for rho between about 0.88 and 1.0 at the sourced compute power (the real robot is at rho = 0.95 for a 4.5 h shift, bound 2.59%; rho = 0.54 for 8 h, bound 0); the zone widens and the peak rises with compute power (4.74% at 4x; 0 at 0.5x and below).

## Limit

The bound and the simulator share one model, so this shows that the bound is a close, cheap predictor of the model's outcome, not that real robots follow the model.
