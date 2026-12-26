# Phase 9, Part 1: do the results hold at real-world grasp failure rates? (plan; stopped for the owner)

**Status:** Part 1 is done. Work has stopped. This is follow-on work outside the frozen thesis.
- **No Q1 or Q2 number has been computed.** No trial was run, and no frozen file, script, parameter or number was changed.
- **Branch:** `phase9-failure-rates` (worktree `~/phase9-failure-rates`), cut from `phase2-time-check` at `ff6c20e`.
- **Only computation:** `scripts/p9_part1.py`, which covers the tilt, the effective object counts, the data inventory
  and the Q2 object split. Output: `results/p9-part1/part1.json`. It ran single-threaded under `nice` in 0.3 s.
- **Labels:** [M] measured in the final experiment's trials, [C] calculated, [A] assumed, [S] sourced.

## 1. Time model (confirmed against `phase2-time-check`)
`ff6c20e` was pushed, and its tree is clean. It implements the model the brief describes:
- **B(k):** attempt time = (median duration − median moving) + k × median moving. A success adds the 8 s delivery
  drive at base power, and the 8 s station travel is kept (`q11b_model_B_full.durations_k`).
- **Sleep only if the gap is long enough:** the GPU sleeps only when the gap is at least 4 s; no perception waits
  (`q11e_prewake_fix.evaluate_fixed`).
- **Cap-compliant retry variant:** a speculative wake before every non-final attempt ends, with the wasted wake
  charged (`q11b` SPEC).
- **Earlier versions are marked superseded** in `time_check.md` and `time_check_sweep.md`.
- **Phase 9 uses** B(1) as the main case, B(0.64) and B(2.571) beside it, and frozen model A as the reference.
  Model A runs through the same controller and reproduces the frozen values exactly.
- **No file records the owner calling this model final.** I branched on the match above. If the model changes,
  this branch is rebased.

## 2. Per-object data available (final experiment, 48 objects × 45 placements = 2,160 scenes) [M]
| Item | What exists |
|---|---|
| Arms | a, e (GR-ConvNet, corrected setup), O (GR-ConvNet on the edge server from a JPEG frame), L (GG-CNN2). Each arm uses one method on all three attempts. **No row switches method after a failure.** |
| Rows per attempt 1 / 2 / 3 | a 2,160 / 402 / 190; e 2,160 / 219 / 70; O 2,160 / 189 / 81; L 2,160 / 535 / 227 |
| First-grasp success p_o (arm e) | 45 placements per object. Range 0.02–1.00, median 0.87, unweighted mean 0.804. 4 objects at 1.00 and 4 below 0.50. |
| After an e failure, **same network** | Attempt 2: 219 states, success 0.525. Attempt 3: 70 states, success 0.186. Per object: 11 of 48 objects have no attempt-2 state; median 3, maximum 34. |
| After an e failure, **switch to GG-CNN2** | **None.** L only follows its own failures (attempt 2: 535 states, success 0.477). The owner has ruled it out of Q2. |
| **Skip** | Needs no data. |
| O as "repeats" of e | No. On the same scene its first attempt agrees with e's only 82.3% of the time (different perception input), so it is not used as a repeat. |
| Durations by outcome | `duration_s` and `moving_s` are on every row. The time model uses medians by outcome type, pooled over arms, as frozen. Reweighting changes the outcome mix, not the per-type durations. |
| Both robots | Same physics and the same rows. They differ only in power, perception latency and CPU factor (`sim/params.py`, `timing.json`). |

**Sparse retry data for Q2.** On the proposed scoring objects (§4), counting only the choosing half (even placements):
- attempt 2: 51 states in all; 11 of 24 objects have none; median 1 per object;
- attempt 3: 15 states in all; 22 of 24 objects have none.

## 3. Tilt w_o ∝ exp(−θ p_o) [C]
| Target | θ | Effective objects (of 48) | Reliable (≥ 10) | Objects holding half the weight | Largest single object's weight share | Items reaching attempt 2 (weighted) | Q2 scoring half: effective objects, θ solved within the half |
|---|---|---|---|---|---|---|---|
| 0.95 | −15.23 | 18.6 | yes | 7 | 8.8% | 2.2% | **9.6** (θ −14.79) |
| 0.90 | −5.47 | 35.9 | yes | 14 | 4.4% | 4.4% | 18.1 |
| 0.80 | +0.10 | 48.0 | yes | 24 | 2.3% | 10.4% | 24.0 |
| 0.70 | +1.79 | 37.1 | yes | 17 | 7.8% | 17.6% | 19.0 |
| 0.61 | +2.74 | 22.6 | yes | 12 | **14.2%** (one object, p_o = 0.02) | 24.4% | 12.0 (θ +2.44) |

- **All five targets are reliable on the 48 objects.**
- **On the Q2 scoring half, 0.95 falls below 10.**
- **With one θ for all 48 objects,** the 0.61 scoring half sits at 0.572, not at the target, with 9.7 effective
  objects. Hence the per-half θ proposed in §4.
- **The tilt changes only which objects are common.** It models a warehouse with harder items, not a worse robot.
  The report will say so.

## 4. Part 2 method, fixed now (before any Part 2 output)
**Weights.** Every row of object o is multiplied by w_o (weights normalised to mean 1). The frozen `boot`, `evaluate`
(with the q11e controller), `comparisons`, `spec_table` and `rule_comparison` then run unchanged on the weighted
counts. Retries therefore keep each object's measured behaviour.
- **Intervals:** objects resampled, then placements (the frozen `weights()`).
- **θ stays at its full-data value,** the literal reading of "resample objects with the weights applied" (decision 3).

**Q1** (sensitivity only; no Holm; light and industrial robots; models A, B(0.64), B(1), B(2.571); 5 targets).
- **Comparisons:**
  - offloading vs always awake (O vs e, and O vs L)
  - offloading vs pre-wake (cap-compliant; the foresight variant beside it)
  - pre-wake (cap-compliant) vs always awake
  - the rule as registered vs the best fixed policy at availability 0.5, 0.75 and 0.95. θ_rule is re-derived on the
    weighted selection half, so the rule may now switch. The implementable rule is shown beside it.
  - the industrial nulls (O vs e; rule vs best fixed)
- **Beside every comparison:** the abandonment difference and the share of attempts over 1 s.
- **Bars as pre-registered:** at least 3% with an interval above 0 for the offloading and pre-wake readings; an
  interval below 0 for "the rule loses"; an interval including 0 for the industrial nulls.
- **Reported:** the first target at which a reading changes sign or crosses its bar.
- **B:** 50,000 (frozen `B_MAIN`) and 2,000 for the rule (frozen `B_SEC`).
- **Clustering check:** the weighted success of attempt 2 (and 3) after an e failure, with intervals, at each target.

**Q2** (owner's redesign of 2026-12-26, recorded before any Part 2 output). How it will be implemented:
- **Light robot, B(1).** Q11e controller; on-robot only, link not used (A = 1, as in phase 5b).
  - The cap-compliant wake is charged only where the object's policy can still retry.
  - The industrial robot is shown beside it, descriptive only.
- **Object split.** Sort the objects by p_o, pair neighbours, and let a coin (seed 20261226) send one of each pair to
  tuning and the other to scoring. The lists are in `part1.json`.
  - θ is solved within each half, so that each half sits at the target (decision 2).
- **Placements.** The chooser chooses on even placement seeds and is scored on odd ones, the frozen selection and
  evaluation convention.
- **Fixed rule.** The best of skip (e), retry-once (e-e) and retry-twice (e-e-e) on the tuning objects, within the cap
  (tuning e-e-e abandonment + 1 point), then frozen.
- **Chooser.**
  - **What it uses:** for each scoring object, attempt rates from its even placements. An attempt with no state there
    uses the tuning objects' pooled weighted rates [A, fallback].
  - **How it chooses:** skip, retry-once or retry-twice per object, to maximise items per shift of the scoring set
    within the cap on the even placements. This is a Lagrangian over the cap plus a ratio iteration over the items
    objective.
  - **How the choices are combined:** per-item expectations add up, which is exact at A = 1.
  - **Self-check:** one common policy must reproduce the pooled frozen `evaluate` to 1e-9.
- **Scoring.**
  - **Data:** the chooser and the fixed rule are both scored on the scoring objects' odd placements.
  - **Equal abandonment:** a side that is above the scoring cap (odd-placement e-e-e + 1 point) is mixed in time
    shares with e-e-e (`q4` `mix_metrics`) just enough to meet the cap.
  - **Uncapped** results are a sensitivity only.
- **Interval.** B = 2,000, seed 20261226. Scoring objects are resampled, then placements within each half.
  - The chooser re-chooses in every draw.
  - The fixed rule stays as chosen.
- **Beside it:** the perfect-retry upper bound, in which every retriable state succeeds at attempt 2 at e's cost.
  It is labelled as a bound that cannot support REVISIT.
- **Decision (owner):**
  - **REVISIT:** at 0.61, the lower limit is above 5% with at least 10 effective objects.
  - **NOT AT REALISTIC RATES:** the upper limit is below 5% at every reliable target.
  - **INCONCLUSIVE:** anything else.
  - **Gain at every target** is reported.
- **Wording:** "the gain from knowing each object's retry behaviour, which a robot could learn over time". It is not
  a deployable method.
- **Precision warning (before results).**
  - **The data are thin:** the chooser sees about one retry state per object (§2).
  - **Phase 5b's precedent:** on a 24-object half, even a perfect chooser's lower limit stayed at +0.9% to +2.4%.
  - **What this implies:** wide intervals, so INCONCLUSIVE is a likely outcome. The run is cheap enough to do anyway.

## 5. Run time (calculation only) [C from M]
- **Measured on 1,000 bootstrap draws:** the comparisons 0.5 s, the cap-compliant table 0.5 s. The rule comparison
  took 2.9 s with 200 draws.
- **Q1:** 20 model × target runs at about 1–1.5 min each, so **about 25–35 min**.
- **Q2:** about 5–10 min (estimate).
- **Pacing:** one job, single thread, `nice` 19, pause at 75 °C (resume at 70 °C), battery rule.
- **Total:** under about 1 h, including pauses.

## 6. Sources (checked 2026-12-26)
**Published**
- **Sanders, Danielczuk, Mahler, Tanwani, Goldberg,** "Non-Markov Policies to Reduce Sequential Failures in Robot Bin
  Picking", **IEEE CASE 2020** (arXiv:2007.10420 comments). Pre-2021, so flagged as older. Full text read.
  - **86.8%:** 76 failures in 576 picks, with the Dex-Net 4.0 (Markov) policy over 20 physical trials of 25 objects.
  - **27%:** the Markov policy's average reliability on the 12 sequential-failure objects, against 95% for standard
    objects. **This is a per-pick reliability, not the success of a retry after a failure.**
  - **107%:** the gain in mean picks per hour of the most effective non-Markov policy over the Dex-Net Markov policy,
    on 50 physical heaps of 12 sequential-failure objects.
- **Mahler et al.,** "Learning ambidextrous robot grasping policies", **Science Robotics 4(26), 2019.** Pre-2021,
  flagged. Only the project-page overview was read (science.org returned 403).
  - "reliability greater than 95%", clearing bins of up to 25 novel objects, at more than 300 mean picks per hour, on a
    physical robot.

**Preprint**
- **Huang, Cheng et al. (Toyota Research Institute),** "SHOPPER: Practical Insights on Grasp Strategies for Mobile
  Manipulation in the Wild", arXiv:2504.12512v2. Read: the HTML (about 70% verbatim) and the project page.
  - **Venue:** arXiv says "submitted to IROS 2025", while the project page's BibTeX says ICRA 2026. No proceedings
    entry was confirmed, so it stays labelled a preprint until checked.
  - **Success rate:** "SHOPPER attempted 335 distinct pick attempts, with a 61% success rate" (latest field test,
    three nights, more than 10 h).
  - **Failure causes:** heavy, bulky or incompatible items account for 36% of failed picks. The simulator cannot
    produce this.
  - **Cost of a failure:** no time per failed attempt is reported.

## 7. Decisions for the owner
1. **Q2 reliability.** Is "at least 10 effective objects" counted on the scoring half (proposed) or on all 48? Under
   the proposal, 0.95 drops out of Q2 (9.6) and 0.61 stays in (12.0).
2. **Q2 weights and split.** θ within each half on one stratified split (proposed). The alternative is two-fold
   cross-fitting: swap the object halves and the placement halves, and pool. That uses all 48 objects (22.6 effective
   at 0.61) and is never scored on its own choosing data, at about twice the time.
3. **Q1 intervals.** θ fixed at the full-data value (proposed), or re-solved in every draw so that each draw sits
   exactly at the target?
4. **Clustering check.** Sanders' 27% is a per-pick reliability on objects that fail repeatedly, not a retry success
   after a failure. Compare with that label (proposed), or drop the comparison?
5. **Push** `phase9-failure-rates` to the public remote?

---

## 8. Owner's decisions on Part 1 (2026-12-26; recorded before any Part 2 output)
1. **Time model.** `ff6c20e` is final for phase 9.
   - Phase 1 Table 3.3 is still unchecked.
   - If it shows that the station travel duplicates the delivery drive, phase 9 is rerun.
2. **Q2 uses two-fold cross-fitting** over object halves. The chooser's placement halves within each object are
   cross-fitted the same way. Both scoring halves are combined for the estimate and the interval.
3. **Chooser options:** per object, stop after the first failure, or continue with the fixed rule. There is no
   separate retry-twice option.
4. **Leave-one-object-out:** at each target, report whether removing any single object changes a Q1 conclusion or
   the Q2 decision, and name the object if it does.
5. **Run Part 2.**

## 9. Implementation fixed before any Part 2 output
This supersedes §4 where they differ.

**Q2**
- **Weights:** one θ for all 48 objects (the §3 values). The cross-fitted estimate uses all 48 objects, so reliability
  uses the 48-object effective counts, and **all five targets are reliable**.
- **Halves:** the §4 stratified object halves H1 and H2, and placement halves of even or odd placement seed.
- **Four scoring cells:** (scoring object half S, scoring placement half Q).
  - **Fixed rule F_S:** the best of e, e-e and e-e-e by items, chosen on the other object half (both placement halves)
    within that half's cap (its e-e-e abandonment + 1 point).
  - **Chooser:** for each object in S, either "stop after the first failure" (e) or "continue with F_S". It uses the
    object's other placement half, and maximises items per shift on those choosing data within their cap (e-e-e + 1
    point).
  - **Solver:** a Lagrange multiplier on the cap (the smallest that meets it) with a Dinkelbach iteration on the items
    ratio; both the battery-limited and the time-limited case are checked.
  - **Ties:** an object with no retriable failure in its choosing half continues, keeping the fixed rule.
  - **If F_S = e,** the chooser equals the fixed rule.
- **Combining:** per side, add the weighted totals over the four cells (deliveries, time, energy, abandoned). Then
  items = deliveries × min(shift / time, battery / energy).
  - **Cap at scoring:** e-e-e on all the data + 1 point.
  - **Equal abandonment:** a side above the cap is mixed with e-e-e in time shares just enough to meet it.
  - **Uncapped** is a sensitivity only.
- **Gain** = chooser items / fixed items − 1.
- **Perfect-retry bound:** over the same cells, every retriable first failure succeeds at attempt 2 at e's cost. It
  is compared with the same fixed side.
- **Interval:** B = 2,000, seed 20261226.
  - Objects are resampled (each keeps its half), then placements within each placement half.
  - **Both the fixed rules and the chooser are re-chosen in every draw.** This changes §4, which kept the fixed rule
    as chosen.
- **Time and robots:** light robot, B(1), q11e controller. The cap-compliant wake is charged only where the policy can
  still retry. The link is not used (A = 1). The industrial robot is shown beside it, descriptive only.
- **Self-checks:**
  - Per-item totals from rates must equal those from counts.
  - A single policy must reproduce the frozen `evaluate_fixed` at A = 1 to 1e-9.

**Q1**
- **Validation:** θ = 0 at B(1) must reproduce `results/q11-time-check/model_B1.json` (the main, cap-compliant and
  rule blocks).
- **Readings:**
  - **Gains with the 3% bar** (O vs e awake, O vs L, O vs pre-wake in both variants, pre-wake vs awake), in one of four
    categories:
    - passes the bar: estimate ≥ 3%, lower limit > 0, abandonment difference ≤ +1 point;
    - gain below the bar: lower limit > 0, otherwise;
    - no clear difference: the interval includes 0;
    - loss: upper limit < 0.
  - **The rule against the best fixed policy:** loses, no clear difference, or gains.
  - **The industrial nulls:** no clear difference, gain, or loss.
- **What counts as a change:** a category that differs from the reading at the 0.80 target (θ ≈ 0), or a sign change
  of the estimate.

**Leave-one-object-out**
- **Method:** for each target and object, drop the object, re-solve θ on the other 47 so they sit at the target, and
  rerun.
- **Q2:** the whole cross-fit, B = 2,000. The decision is re-evaluated with that target's interval replaced.
- **Q1:** main case B(1) only (both robots, every comparison), screened at B = 2,000. Any change found in the screen is
  rechecked at the full B. Models A, B(0.64) and B(2.571) are not run leave-one-out.

## 10. Q2 decision rule withdrawn (owner, 2026-12-26; recorded before any Q2 output)
**Why the owner withdrew it:** REVISIT was unreachable by design.
- The chooser could only stop earlier than the fixed rule.
- The abandonment cap allows only about 1 point more abandonment.
- Third-attempt data are missing for 22 of the 24 scoring objects, so they cannot support a chooser that retries more.

**Q2 is now descriptive only, at each target:**
- the perfect-retry upper bound, labelled as an upper bound;
- per-object second-attempt success after a failure, and how unevenly it is spread across objects (the clustering
  check);
- the number of post-failure states per object.

**Statement for the report:** deciding whether retry choice pays at realistic failure rates needs new trials that
record several post-failure attempts per object.

**Q1 runs as planned (§9).** The Q2 cross-fitting, the chooser and the Q2 leave-one-out of §9 are not run.

**How the descriptive Q2 is computed** (fixed before any Q2 output):
- **Bound:** as phase 5b, on all 48 weighted objects.
  - Light robot, B(1), q11e controller, cap-compliant wake only where the policy can still retry; A = 1.
  - Compared with e-e-e and with the best of e, e-e and e-e-e within the cap (e-e-e + 1 point), chosen in each draw.
  - Interval: the frozen `boot` (objects, then placements), B = 2,000, seed 20261226. The industrial robot is beside it.
- **Clustering:**
  - **Weighted mean attempt-2 success:** with an interval (same bootstrap).
  - **Per-object values:** attempt-2 success with its state count, and its weight at each target.
  - **State-weighted spread:** the 10th, 50th and 90th percentiles of attempt-2 success, and the share of
    post-failure states on objects that never recovered at attempt 2.
  - **Homogeneity test:** across objects, a permutation chi-square test with 10,000 permutations. It is unweighted
    because it is a property of the data, not of the tilt.
  - **Spearman correlation** of first-attempt with attempt-2 success, on objects with at least 3 states.
- **Post-failure states:**
  - per object (attempt 2 and attempt 3);
  - per target: the weighted share of items reaching a retry;
  - the effective number of objects supplying post-failure states, Kish over w_o × n2_o;
  - the share of states from the top 5 objects.

## 11. Q1 abandonment flags (owner, 2026-12-26; requested AFTER the Q1 output was seen, so post hoc)
**Owner's instructions:**
1. For each comparison and target, report both policies' abandonment shares, the cap and the excess.
2. Where a policy exceeds the cap, also report its gain at equal abandonment, mixing policies to equalise abandonment
   as `q4_headroom.py` does, with intervals. Say what drives the extra abandonment.
3. In the summary, a conclusion holds at a target only if the equal-abandonment gain meets its bar. Otherwise, state
   the gain and the extra abandonment side by side.
4. Give a 95% interval (objects resampled) on each policy's extra abandonment against its cap. Say whether each flip
   still holds when the interval is taken into account.

**Implementation, fixed before any of this output:**
- **Cap.**
  - For X vs Y in the offloading and pre-wake comparisons: Y's abandonment + 1 point (the T2 guard).
  - For the rule vs the best fixed policy: e-e-e (GPU awake) on the evaluation half + 1 point (the frozen cap).
  - **Excess** = abandonment − cap, with a 95% interval from the same bootstrap.
  - **A flip holds with its interval** only if the excess interval lies entirely above 0. Otherwise the flip is "not
    established".
- **Equal-abandonment gain.**
  - **Mixing:** in each draw, a side above the cap is mixed in time shares with the policy that defines the cap: Y
    for X vs Y, and e-e-e awake for the rule comparison. It is mixed just enough to meet the cap.
  - **Items** = mixed delivery rate × min(shift, battery / mixed power). This is q4's `mix_metrics`, applied with the
    frozen `evaluate` rates.
  - **Gain** = mixed items / the other side's items − 1.
  - **Beside it:** strict equality, in which X is mixed with Y down to Y's own abandonment.
- **Reading.** A comparison holds at a target only if its equal-abandonment gain (mixed to the cap) meets its bar.
  - **The bars:** at least 3% with a lower limit above 0 for the offloading and pre-wake readings; an interval below 0
    for "the rule loses"; an interval including 0 for the industrial nulls.
- **Drivers.**
  - Per policy and target: the weighted share of items abandoned through a loss at attempt 1, 2 or 3, or through three
    failures.
  - The three objects contributing most to the weighted difference.
- **Same bootstrap as the Q1 main run:** seed 20261225, B = 50,000. For the rule: the evaluation half, seed 20261237,
  B = 2,000. The gains must reproduce the Q1 values exactly.
- **Leave-one-object-out:** for the bar comparisons (offloading and pre-wake) it is recomputed with the same mixing at
  B(1), with B = 2,000. Near-boundary cases are rechecked at full B. The rule and null readings come from the running
  leave-one-out screen.
- **Correction, 2026-12-26, before any of this output: the strict-equality variant is dropped.** Mixing X with Y down
  to Y's own abandonment needs a share of Y of 1, which gives Y itself and a gain of 0, so it carries no information.
  Only the mix to the cap is reported.

## 12. Rule comparison without the unmeasured GG-CNN2 switch (owner, 2026-12-26; after Q1 output, post hoc)
**Why:** GG-CNN2 after a GR-ConvNet failure was never measured. The same standard as in Q2 applies.

**Phase 9 Q1:**
- **Main comparison:** the rule against the best fixed policy using GR-ConvNet only, at every target.
  - The candidates are the frozen ones that never use GG-CNN2: on the robot (e) or on the edge (O), including
    pre-wake.
  - Selection is frozen: the selection half, the cap (e-e-e awake + 1 point) and the latency limit.
  - The evaluation half, seed and B are frozen too, and the §11 equal-abandonment rule applies.
- **Sensitivity:** the comparison against plans that switch to GG-CNN2 after a failure (e-L, e-L-L), labelled
  "assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured)".
- **Note:** the offload candidates and the rule itself still use e after an O failure (and the reverse) when the link
  changes within an item, a frozen [A] of the same kind. It is stated, not removed.

**Frozen thesis:**
- **The frozen best fixed policy:** robot e-L [prewake] on the light robot and robot e-L [awake] on the industrial
  robot, at availability 0.5, 0.75 and 0.95. Both switch to GG-CNN2 after a failure.
- **Under B(k):** e-L or e-L-L, except the industrial robot at k = 1.5 (e-e).
- **The added calculation:** on `phase2-time-check`, `scripts/q11f_rule_gr_convnet_only.py` gives the rule against the
  best GR-ConvNet-only policy, with intervals, for A and every B(k).
- **Where it is reported:** `docs/phase2/thesis_numbers_B.md` gets rows N9 (light) and N10 (industrial), with the
  assumption noted beside rows 29 and 31. The file is regenerated by `scripts/q11d_thesis_numbers_B.py`. No frozen
  file is edited.

## 13. One treatment for every mixed retry (owner, 2026-12-26; after Q1 output, post hoc)
**A mixed retry** is a retry by a different method or location than the failed attempt: edge after on-robot,
on-robot after edge, or GG-CNN2 after GR-ConvNet.

**Modelling assumption, stated once here and in `thesis_numbers_B.md`:** a mixed retry is given the retrying method's
own retry rate. No trial ran a mixed retry, so this is unmeasured. It also applies to the frozen rule evaluation.

**Bracket**, applied to every policy that can mix:
- (a) as modelled: the retrying method's own retry rate at that attempt;
- (b) the retrying method's first-attempt rate;
- (c) the lower of the two methods' retry rates at that attempt, using the outcome distribution of the lower one.

**Implementation:** `scripts/q11g_mixed_retry_bracket.py`, on `phase2-time-check`, cherry-picked here.
- The state is extended by the link state at the previous attempt, so the previous method is known.
- Under (a) it must equal `evaluate_fixed` exactly.
- The frozen rule comparison is re-run under each bracket: θ, the rule's table and the best fixed policy are re-chosen.

**Reported, for both robots, at the base mix (θ = 0) and at 0.61**, under models B(1), A, B(0.64) and B(2.571):
- the rule against the best fixed policy;
- the rule against two never-switching plans:
  - robot e-e-e with pre-wake (awake on the industrial robot);
  - edge only: O while the link is up, with the item given up when the link is down at an attempt start, which is the
    only never-switching edge plan in the frozen action set.
- Abandonment, the cap and the equal-abandonment gain are reported beside each comparison.
- **The question answered:** does the sign of the rule's loss hold across all three brackets?

**Scope:** no further per-pair corrections for this assumption. Any new case falls under this bracket. The
GR-ConvNet-only comparison (§12) was requested earlier and is kept as computed. It still mixes edge and on-robot
retries, so the bracket applies to it.
- **"Edge only" redefined (owner, 2026-12-26, before any bracket output).**
  - **Definition:** it never runs on the robot. If the link is down when an attempt starts, the robot waits at the
    station until it returns, with the wait charged at background power and the GPU asleep.
  - **What is reused:** the structure of phase 8's outage-wait model (`p8_d7.py` 'Owait'): the wait counts in that
    attempt's latency, and the attempt then starts with the link up.
  - **The wait distribution** is the frozen link's remaining outage, exponential with a mean of 5 s. Phase 8's D7 waits
    came from the Phase I radio trace, a different link model, so they are not used here.
  - **Check:** a Monte Carlo of the same plan.
  - **The skip-on-outage version was never computed** and is not used.

## 14. Rule against the never-switching on-robot plan with the same pre-wake (owner, 2026-12-26; post hoc)
**Main comparison:** both the rule's on-robot branch and e-e-e use the final time model's cap-compliant pre-wake. That
is a speculative wake for retries and sleep only if the gap is long enough. It is computed with intervals for both
robots, at the base mix and at 0.61.
- **For the rule:**
  - **The problem:** a link drop cannot be foreseen. So no on-robot perception waits only if the GPU is woken before
    every attempt, offloaded ones included.
  - **The cost:** (P_awake − P_asleep) × min(gap, 4 s) before each perception, a wasted wake for each possible retry
    that does not happen, and inference at awake power as frozen. This is `spec_all` in `q11g.evaluate_mixed`.
- **For e-e-e:** pre-wake with q11b's speculative wake.
- **The industrial robot** has no GPU gating, so pre-wake does not apply there. The rule and e-e-e both run with the
  GPU awake.

**Reported beside the main comparison:**
- the best case (frozen pre-wake, retries foreseen), labelled an upper bound for e-e-e;
- both sides at their best case (the rule also foresees link drops; it is the ideal-rule reference);
- the rule as registered (GPU awake), against both e-e-e versions.

**How it is run:**
- the evaluation half, seed and B of the frozen rule comparison;
- the mixed-retry bracket (a)–(c), because the rule switches between edge and robot;
- models B(1), A, B(0.64) and B(2.571); for the thesis, every k at the base mix.

**Checks:**
- the pre-wake paths must equal `evaluate_fixed`;
- `spec_all` against a Monte Carlo of the same accounting.

**Reporting:** both documents say which pre-wake each comparison uses.

## 15. Rule variants in cap-compliant forms (owner, 2026-12-26; post hoc; NOT the pre-registered rule)
**The two forms of the rule:**
- **(i) Wake before every attempt.** The GPU is woken before every attempt, offloaded ones included, so no on-robot
  perception waits.
- **(ii) Wake at the drop.** The GPU sleeps while offloading, and the wake starts when the link drops. So the first
  on-robot attempt after an unforeseen drop may wait max(0, 3.5 s − time since the drop). This is q11e's
  `sleep_impl`, with the speculative wake for on-robot retries.
- **The latency cap:** each form's share of attempts over 1 s is reported, and a form counts only where it meets the
  5% cap.

**Fixed plans:** every frozen candidate sequence, in each cap-compliant form it can take.
- **On-robot plans:** GPU awake, or the cap-compliant pre-wake.
- **Offload plans:** GPU awake, on demand, (i), or (ii).
- **GG-CNN2-only plans:** GPU asleep.
- **Not a candidate:** the frozen pre-wake that foresees retries. It is a best case, not a cap-compliant form.

**Selection** follows the frozen rule comparison, on the selection half.
- **The rule's best form:** at each availability, the one of (i) and (ii) with more items among those meeting the
  latency cap.
- **The best fixed plan:** the best (plan, form) pair meeting both the latency cap and the frozen abandonment cap.
- **The rule is not held to the abandonment cap,** as frozen.
- **The rule's twin:** "offload O x3 | down e-e-e" in the same form is among the fixed plans. It is reported with
  whether a cap excluded it.

**Reported, with intervals:** the rule's best form against the best fixed plan and against cap-compliant e-e-e.
- On the evaluation half, B = 2,000, as frozen.
- For both robots, at the base mix and at 0.61.
- Under models B(1), A, B(0.64) and B(2.571), with the mixed-retry bracket.

**Wording rules:**
- Form (ii) is stated plainly not to be the pre-registered rule.
- If the rule's best form beats the best fixed plan with an interval above zero anywhere, the report says where and by
  how much, and the cap status of its twin.
- No frozen statement changes.

**Speculative wakes are now policy-aware** (`evaluate_mixed`). The wake for a possible retry, and form (i)'s wake
before an attempt, are charged only where that attempt could run GR-ConvNet on the robot. q11b's flag charged them for
any e attempt, including before a GG-CNN2 retry. For e-e-e and the rule the two are identical.

## 16. Switching gain (owner, 2026-12-26; post hoc)
**What is added**, in both files:
- the rule (its best cap-compliant form per cell) against edge only, waiting for the link and never running on the
  robot;
- reported at each availability, under B(1), cases (a)–(c), both robots and both mixes, with intervals.

**The switching-gain column:** the rule against the better of e-e-e and edge only in each cell.
- **How the better one is chosen:** on the selection half, by items, among plans meeting the 1 s latency cap.
- **Why not also the abandonment cap:** edge only fails it for the same reason as the rule's own twin, and the rule is
  not held to it, so choosing by it would let offloading's gain into the switching column. Equal abandonment is shown
  beside it.
- **Implementation choice:** this was decided after a first run that used both caps.
  - In that run edge only was excluded at 0.95, and the column equalled the rule against e-e-e.
  - The change was made before the column was reported.

**Stated in both files:** only the switching-gain column measures what switching adds. The rule against e-e-e at high
availability measures offloading over on-robot execution.
