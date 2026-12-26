# Phase 9, Part 2: do the results hold at real-world grasp failure rates?

**Scope.** Follow-on work, outside the frozen thesis.
- **Calculation only:** on the final experiment's existing trial rows (`results/q10-final/trials.jsonl`). No new trial
  was run, and no frozen file, script, parameter or number was changed.
- **Branch:** `phase9-failure-rates`, from `phase2-time-check` at `ff6c20e`. The owner declared that time model final
  for phase 9. If Phase 1 Table 3.3 shows that the station travel duplicates the delivery drive, phase 9 is rerun.
- **Plan and dated changes:** `docs/phase9/part1_plan.md`, §§8–10, all recorded before any Part 2 output.
- **Labels:** [M] measured in the frozen trials, [C] calculated, [A] assumed, [S] sourced.
- **Intervals:** 95%, objects resampled, then placements.

## Q2 decision: none (the rule was withdrawn before any Q2 output). Descriptive only.
**Why the owner withdrew it** (§10): REVISIT was unreachable by design.
- The chooser could only stop earlier than the fixed rule.
- The cap allows only about 1 point more abandonment.
- Third-attempt data are missing for 22 of the 24 scoring objects.

**Deciding whether retry choice pays at realistic failure rates needs new trials that record several post-failure
attempts per object.** The existing data have one post-failure attempt per failure state, and no attempt with another
network after a GR-ConvNet failure.

**What the existing data do show** (light robot, B(1)) [C from M]:
- **The upper bound on any retry choice grows quickly as the mix gets harder.** A perfect retry, in which every
  retriable first failure succeeds at attempt 2, would gain over the best fixed rule within the cap:
  - +0.2% (+0.1, +0.5) at 0.95
  - +3.8% (+1.4, +7.8) at 0.80
  - +19.0% (+2.3, +44.1) at the SHOPPER-like 0.61
  - **This is an upper bound and cannot support REVISIT.**
- **GR-ConvNet's attempt-2 success after a failure falls** from 83.9% at 0.95 to 51.7% at 0.80 and 29.7% (15.0, 68.4)
  at 0.61.
- **Failures cluster on a few objects.**
  - Attempt-2 success differs between objects far beyond chance (permutation p < 0.0001).
  - At 0.61, about 4 effective objects supply the post-failure states, against 22.6 effective objects overall.
  - EgadEvalE0 alone (first-grasp success 0.02; 2 of 34 retries succeed) dominates.

![Q2 descriptive](../../results/p9-part2/fig_q2.png)

## Q1: the phase-2 comparisons against target success

![Q1 comparisons](../../results/p9-part2/fig_q1.png)

`results/p9-part2/fig_q1.png` shows B(1) with its 95% band, and A, B(0.64) and B(2.571) as lines. The full tables,
for every model, target and comparison, are in `results/p9-part2/tables.md`.

**The base case.** The 0.80 target has θ = 0.10, so it is nearly the unweighted data. At B(1) it reproduces
`time_check_sweep.md`; at θ = 0 the reproduction is exact (0 mismatches).

**What holds at every target and under every time model:**
- **Pre-wake (cap-compliant) against an always-awake GPU** passes the 3% bar everywhere: +6.6% to +8.7%, with
  intervals well above 3%.
- **The rule loses to the best fixed policy on the light robot.**
  - Every interval is below 0 at every target, availability and model.
  - The loss grows on harder mixes: at B(1) and availability 0.75 it is −8.0% (−10.2, −5.9) at 0.80 and −11.2% (−17.3,
    −5.3) at 0.61.
  - θ_rule stays undefined everywhere, so the rule never switches.
- **The best fixed policy changes on harder mixes.** It is e-e-e with pre-wake at 0.95 and 0.90, and e-L or e-L-L with
  pre-wake from 0.80 down.
- **The industrial nulls hold.**
  - Offloading against on-robot inference has an interval that includes 0 at every target: −1.4% (−5.5, +2.2) at 0.61.
  - So does the rule against the best fixed policy.
  - Some estimates turn slightly negative on harder mixes, but no interval leaves 0.

**What changes** (B(1); the same pattern under all four models unless stated):

| Comparison | 0.95 | 0.90 | 0.80 (base) | 0.70 | 0.61 |
|---|---|---|---|---|---|
| Offloading vs always awake, light | +12.4%; **guard fails** (+1.1 pt) | +13.2%, passes | +13.1% (+11.0, +15.1), passes | +12.2%; **guard fails** (+1.2 pt) | +11.2% (+6.7, +15.2); **guard fails** (+1.8 pt) |
| Offloading vs GG-CNN2, light | +7.9%, passes | +9.6%, passes | +8.2%, passes | **+5.2% (−2.5, +12.3), no clear difference** | **+2.1% (−8.3, +12.3), no clear difference** |
| Offloading vs pre-wake, cap-compliant | +4.4%; **guard fails** | +5.3%, passes | +5.3% (+3.4, +7.2), passes | +4.7%; **guard fails** (A: no clear difference) | **+4.1% (−0.1, +7.7), no clear difference** (B(0.64): guard fails) |
| Offloading vs pre-wake, retries foreseen | +1.9%, below the bar | +2.7%, below the bar | +2.8% (+0.9, +4.6), below the bar | **+2.3% (−0.5, +4.9), no clear difference** | **+1.8% (−2.2, +5.4), no clear difference** |

**The guard** is the pre-registered T2 condition that offloading abandons at most 1 point more items than the arm it
is compared with.
- **The gain's size holds** against an always-awake GPU: +11% to +13%, with intervals above 0 at every target.
- **The guard fails at three targets.** O, GR-ConvNet on the edge server from a JPEG frame, loses more objects than e
  on the reweighted mixes: +1.1, +1.2 and +1.8 points at 0.95, 0.70 and 0.61, against +0.5 at the base.
- **It does not depend on the time model:** abandonment does not depend on time.

**Answer to "at which target does a conclusion cross its bar":**
1. **Offloading's 13% over an always-awake GPU:**
   - The size holds everywhere.
   - The pre-registered pass fails at 0.95 and at 0.70 and below, through the abandonment guard, not through the gain.
2. **Offloading over GG-CNN2** stops being distinguishable from 0 at 0.70, under every model.
   - So T2-light's two-part test (O beats both e and L) would fail from 0.70 down.
3. **Offloading against the cap-compliant pre-wake:**
   - It passes its 3% bar at 0.90 and 0.80 only.
   - Its interval reaches 0 at 0.61 under B(1) and B(2.571), and at 0.70 under A.
4. **Offloading against pre-wake with retries foreseen:**
   - It was already below the bar.
   - Its interval includes 0 from 0.70 down, under every model. Under A it already included 0 at the base, which is
     the frozen record.
5. **No conclusion changes sign** apart from the industrial nulls' point estimates, whose intervals still include 0.
   - Pre-wake against an always-awake GPU, the rule's loss and the industrial nulls do not cross their bars at any
     target.

## Clustering check [C from M]
| Target | Attempt-2 success after a first failure | Attempt-3 success after two failures | Items reaching attempt 2 |
|---|---|---|---|
| 0.95 | 83.9% (70.5, 93.6) | 33.4% (0.1, 82.2) | 2.2% (1.3, 3.7) |
| 0.90 | 75.7% (64.5, 86.0) | 35.4% (5.4, 65.6) | 4.4% (3.1, 6.2) |
| 0.80 | 51.7% (35.5, 73.5) | 18.1% (4.6, 47.5) | 10.4% (6.5, 15.4) |
| 0.70 | 37.1% (21.0, 70.0) | 11.6% (2.1, 45.6) | 17.6% (8.5, 27.8) |
| 0.61 | 29.7% (15.0, 68.4) | 9.0% (1.3, 45.2) | 24.4% (9.8, 38.1) |

- **Success intervals:** B = 50,000 (the Q1 bootstrap). The Q2 run's intervals (B = 2,000) differ by up to 3.5 points.
- **Items reaching attempt 2:** from the Q2 bootstrap.

**Compared with Sanders et al. (CASE 2020) [S]:**
- **What their 27% measures:** the Dex-Net 4.0 Markov policy's average per-pick reliability on 12 objects that fail
  repeatedly, against 95% on standard objects. **It is not a retry success after a failure.**
- **So the match is loose.** Our 0.61 value (29.7%) is close in number, but it measures a different thing.
- **Nothing was tuned to match it.**

**How uneven the retry success is** (unweighted, 37 objects with at least one post-failure state, 219 states):
- **Homogeneity test:** chi-square 93.8, permutation p < 0.0001 (10,000 permutations). Retry success differs between
  objects.
- **Hard objects also retry worse:** Spearman +0.51 between first-attempt and attempt-2 success, over the 25 objects with
  at least 3 states.

**State-weighted spread of attempt-2 success** (each post-failure state carries its object's weight):

| Target | 10th / 50th / 90th percentile | States on objects with attempt-2 success ≤ 0.27 |
|---|---|---|
| 0.95 | 0.50 / 1.00 / 1.00 | 0% |
| 0.80 | 0.06 / 0.50 / 1.00 | 27% |
| 0.61 | 0.06 / 0.17 / 0.85 | 56% |

## Effective object counts [C]
| Target | θ | Effective objects (of 48) | Effective objects supplying post-failure states | Top-5 objects' share of those states | Weighted post-failure states, attempt 2 (attempt 3) |
|---|---|---|---|---|---|
| 0.95 | −15.23 | 18.6 | 21.8 | 34% | 47 (4) |
| 0.90 | −5.47 | 35.9 | 30.1 | 24% | 96 (12) |
| 0.80 | +0.10 | 48.0 | 15.2 | 47% | 225 (74) |
| 0.70 | +1.79 | 37.1 | 6.3 | 70% | 380 (177) |
| 0.61 | +2.74 | 22.6 | **4.1** | **80%** | 526 (285) |

- **Every target is reliable by the plan's rule** (at least 10 effective objects).
- **But the retry part is concentrated on few objects.** At 0.70 and 0.61, post-failure behaviour rests on about 6 and 4
  effective objects. The top five at 0.61 are EgadEvalE0, G2, G0, B0 and YcbScissors.
- **So every retry-dependent number at those targets is fragile.** This includes the bound, the rule's loss and the
  offloading-versus-pre-wake gaps.
- Per-object counts are in `results/p9-part2/tables.md`.

## Leave-one-object-out
(pending: B(1), 48 objects × 5 targets, screened at B = 2,000, with changes and near-boundary cases rechecked at
B = 50,000)

## Limits
- **Harder items, not a worse robot.** The tilt changes only which objects are common. It models a warehouse with
  harder items.
  - It cannot create failure types the simulator never produces. In SHOPPER, heavy, bulky or incompatible items
    caused 36% of failed picks [S, preprint].
- **The cost of a failed attempt** comes from the simulator: per-type median durations, pooled over arms as frozen. No
  source reports it; SHOPPER gives no time per failed attempt.
- **Weights from the same data.** The weights come from measured first-grasp success, so objects that were unlucky in
  45 placements get some extra weight.
- **Few objects at hard targets.** Hard-target retry numbers rest on about 4–6 effective objects.
- **Simulation only:** 48 objects (EGAD and YCB), one bin, overhead cameras.
- **Q1 is sensitivity only,** with no Holm correction.
  - The leave-one-out check ran at B(1) only.
  - The rule's implementable variant (in the JSON files) is shown beside the results, not as a conclusion.

## Sources (venues checked 2026-12-26)
**Published**
- **Sanders, Danielczuk, Mahler, Tanwani, Goldberg,** "Non-Markov Policies to Reduce Sequential Failures in Robot Bin
  Picking", IEEE CASE 2020. Pre-2021, flagged as older. Full text read.
  - **86.8%:** 76 failures in 576 picks, with the Dex-Net 4.0 Markov policy over 20 physical trials of 25 objects.
  - **27%:** the Markov policy's per-pick reliability on 12 objects that fail repeatedly.
  - **107%:** the gain in mean picks per hour of the best non-Markov policy, on 50 physical heaps.
- **Mahler et al.,** "Learning ambidextrous robot grasping policies", Science Robotics 4(26), 2019. Pre-2021, flagged.
  Only the project-page overview was read.
  - "reliability greater than 95%", clearing bins of up to 25 novel objects, at more than 300 mean picks per hour.

**Preprint**
- **Huang, Cheng et al.,** "SHOPPER: Practical Insights on Grasp Strategies for Mobile Manipulation in the Wild",
  arXiv:2504.12512v2. The arXiv page says "submitted to IROS 2025", and the project page's BibTeX says ICRA 2026; no
  proceedings entry was confirmed.
  - "335 distinct pick attempts, with a 61% success rate".

## Files
- **Scripts:**
  - `scripts/p9_q1.py`: Q1, the validation and leave-one-out;
  - `scripts/p9_q2.py`: descriptive Q2, with self-checks;
  - `scripts/p9_report.py`: readings, tables and figures.
- **Results:**
  - `results/p9-part2/q1/` (`validate_theta0_B1.json`: 0 mismatches);
  - `results/p9-part2/q2/q2.json` (self-check: worst difference 4e-16 against `evaluate_fixed`);
  - `results/p9-part2/tables.md`, `summary.json`, `fig_q1.png`, `fig_q2.png`.
- **Run times:** Q1 at about 2–6 min per model and target (Tctl 73–76 °C, so the 75 °C pause tripped often); Q2 at
  about 3 min; leave-one-out at about 45–50 s per case.
