# Pre-registration (DRAFT for approval), final experiment: fixed perception and offloading on complete items

**Status:** DRAFT, 2026-12-24. Not approved, not frozen, and nothing has been run for it.
- **Owner's decisions (2026-12-24):**
  - the near-wall experiment is dropped permanently
  - **this is the thesis's final experiment**
  - afterwards, every result is frozen and no new direction is proposed; other ideas stay under future work in `thesis_outline.md`
- **Limit:** 15 h or less in all, stage 0 and the timing run included (§9).
- **The scorer arm (S) is not included.** The offline screen was a no-go (`scorer_offline_check.md`): "a small screen did not show enough gain to justify a full test". Its rows below are kept only as a record of the conditional plan.
- **Freezing:** on approval, stage 0 runs on development seeds only (§5). Then the trial, analysis and timing scripts are committed, and their commit is recorded here **before any trial on the experiment's seeds**.

## 0. What the pilot's after-failure results apply to

**The pilot's after-failure results apply only to its own perception setup:**
- camera 0.40 m above the bin
- GR-ConvNet on the central 224 × 224 crop
- GG-CNN2 on the full 300 × 300 image
- no wall check, and walls never in view

**This covers:**
- retries, repeats, switching and masking
- the hand-placed comparisons after failure
- offloading's rates after failure, and the measured-rate gate versions
- the q5 rule predictions and the q6 near-wall analysis

They are not results about GR-ConvNet, GG-CNN2 or offloading in general (`crop_wall_result.md` §5; dated correction in `pilot_report.md`). The frozen numbers stay as they are.

**This experiment measures complete items under a fixed setup on fresh seeds.** Each retry starts from the state that the method's own failure left.

## 1. Questions and main tests

**Main tests:** 4 tests in one Holm family, with the pilot's coverage correction (bounds read at α/2, α = 0.05), on both robots.

| Test | Comparison | Rule |
|---|---|---|
| T1-light, T1-industrial | **e against a**: GR-ConvNet with the fixed setup against the pilot setup | 3% test |
| T2-light, T2-industrial | **O against the best on-robot method under the fixed setup** | 3% test against **each** on-robot arm, e and L (intersection–union) |

**The 3% test** (pilot rule): it passes when all three hold:
1. the estimate is ≥ 3% items per shift
2. the Holm-adjusted lower bound is > 0
3. the abandonment guardrail holds

**Also reported:**
- whether the lower bound exceeds 3%
- the Holm-adjusted upper bound. "No gain of 3%" is concluded only from an upper bound below 3%.

**Guardrail:** the method's abandonment may exceed its comparator's by at most 1 percentage point (point estimate; the upper bound is reported).

**T2 is an intersection–union test.** O passes only if it passes against every on-robot arm, each at the family's Holm level. That is the same as passing against the best one, so no selection half and no conservative check are needed. The best on-robot arm (most items per shift) is reported per robot.

**If the scorer arm S had been in** (it is not: the screen was a no-go). Kept as a record of the owner's rule:
- **When it counts as useful:** only if, on these fresh scenes, all three hold:
  - the lower 95% bound of its gain over e is above 0
  - the gain is at least 3% items per shift on both robots, after its compute is charged
  - abandonment stays within the limit
- **Testing:** it is tested as a separate family of 2 (robots), with the same correction.

**Secondary, exploratory, not in any family:**
- the rule-based offloading policy recomputed with the new rates (§7)
- L against e, per robot
- each arm's success by attempt, failure types and durations, and the share of failures that end within 50 mm of a wall
- per-object results
- sensitivity to the timing factors and to O's success penalty

## 2. Arms

Every arm runs **complete items**:
- up to 3 attempts with the same perception method
- each retry re-perceives the state left by that arm's own failure
- an item ends on success, on loss (the object leaves bin A) or after 3 failures

| Arm | Perception | Where it runs |
|---|---|---|
| **a** | Pilot setup: camera 0.40 m, GR-ConvNet on the central 224 × 224 crop, no wall check (the pilot's `make_grasp("H")`) | Robot |
| **e** | Fixed setup: camera 0.495 m, crop centred on the object, GR-ConvNet, wall check (3 mm, exact kinematic test; fallback to the unrestricted best grasp if none of 150 checked clears) | Robot |
| **O** | e on JPEG-20-coded depth (`sim/depth_codec.py`, as the pilot's O). GR-ConvNet on the edge; the wall check on the robot [choice, conservative for O] | Edge when the link is up |
| **L** | GG-CNN2 on the full raised-camera image, with the same wall check and fallback | Robot |
| ~~S~~ | *Not included: the screen was a no-go.* The plan was e with the scorer re-ranking e's 10 candidates | — |

**Shared by every arm:**
- the same 48 objects
- the same placements
- the same physics, gripper and noise model

**How each scene runs:**
- The world is built once per scene.
- Each arm's item runs in its own forked child from that same initial state, so the arms are paired at attempt 1.

## 3. Objects, placements and seeds

- **Objects:** the pilot's 48 (42 EGAD evaluation objects and 6 YCB objects), unchanged.
- **Placements:** new seeds **2530–2574**, 45 per object, so 2,160 scenes × 4 arms. *Owner decision: fewer placements cost little power if objects are resampled (§6).*
  - Their last two digits (30–74) enter the pilot's noise formula. They differ from every seed run so far: 2000–2009, 1700–1705, 1800–1809, 3000–3029 and the step-3 scenes.
  - They also avoid the never-run seeds of the dropped studies: 2140–2169 and 2300–2343.
- **Noise seeds:** the pilot's formula with a new offset, "final" = 800,000,000, with node = attempt index (0–2) and r = 0. The same seed is used for every arm at a given attempt.
- **Development seeds for stage 0:** 1710–1719, from the pilot's reserved development range. They are excluded from every result.
- **Shift seeds,** if the simulator is used: 9400–9429.

## 4. Measures and shift model

**Per arm:** success, loss and failure type at attempts 1, 2 and 3, with each attempt's duration and arm-moving time measured in physics.

**Items per 8 h shift on both robots,** with the renewal–reward closed form of the pilot (sequences, separate durations for success and failure):
- **attempt rates:** this experiment's attempt 1, 2 and 3 rates, all measured (no reuse of attempt-2 rates)
- **power and battery:** `sim/params.py`, unchanged
- **perception time and energy:** the network latencies of `sim/params.py` (GPU figures, as in the pilot), plus the CPU work timed in §8
- **light robot's GPU:** the pilot's model unchanged. GR-ConvNet on the robot wakes the add-on GPU (3.5 s), which sleeps after the 30 s idle timeout.

**Offloading (O):**
- **Link and costs:** the two-state link of `scripts/q4_headroom.py`, upload time and energy from the radio model with the measured JPEG-20 frame size, and the pilot's timeout.
- **Main tests:** the pilot's frozen radio scenario, with the link up 99.1% of the time.
- **When the link is down:** e on the robot [choice for the main test].

**Intervals:**
- **Primary:** the cond bootstrap, over objects and then placements. B = 50,000, seed 20261224. Fallback to B = 10,000 if one family needs more than 2 h of CPU; this is logged.
- **Correction:** coverage correction and Holm as in the pilot.
- **Before the bootstrap,** the closed form must match the shift simulator within 0.5% on every reported point estimate. Otherwise the simulator is used with B = 500.

**Latency limit:** as in the pilot. The 95th-percentile perception latency must be ≤ 1 s, including GPU wake-up and upload. An arm that breaks it is reported as such.

## 5. Stage 0 (development seeds; nothing from it enters a result)

1. **Reproduction.**
   - Arm a's attempt-1 grasp equals the pilot's `make_grasp("H")` on 20 pilot scenes. This is perception only; no grasp is executed.
   - Arm L's code at camera 0.40 m without the wall check equals the pilot's GG-CNN2 grasp on the same 20 scenes.
   - Arm O's coding equals the pilot's JPEG-20 codec.
2. **Determinism.** 10 development scenes × every arm, run twice: identical outcomes and final poses.
3. **Run time** on the development scenes, for the stop rule in §9.
4. *(The scorer step is not needed: S is not included.)*

## 6. Power

**Planning only:** `scripts/q9b_final_power.py`, output `results/q9-final-power/power.json`, using existing pilot-seed data.

**Assumptions [A]:**
- O's rates equal e's (the pilot's O matched H on first attempts).
- L's rates are the pilot's GG-CNN2 rates, because no data exist for L under the fixed setup.
- The arms are simulated as independent, which is conservative because the real design is paired.

*Filled in after the power script has run; see the table below.*

**What drives the power:** the spread between objects of the e − a difference, not the number of placements per object.
- **The spread:** from the paired first-attempt data (`crop_wall_result.md` §2.4), the between-object SD of e − a is about 18 points.
  - **Caveat:** this rests on 2 placements × 2 repeats per object, so it is itself uncertain.
- **Its effect:** with the pilot's two-stage bootstrap (objects resampled), more placements per object barely narrow the interval. Only more objects would, and there are no more: the EGAD training set is unreachable.

**Three planning modes** (300 replicates each; the 3% test with Holm over 4 tests and the coverage correction, worst-case z = 2.73):
- **pessimistic:** true rates redrawn from each object's posterior
- **optimistic:** true rates fixed at the shrunk estimates, objects resampled
- **objects fixed:** inference conditional on these 48 objects

| Test, at 45 placements per object | Planning effect | Detectable gain at 80% power: pessimistic / optimistic / objects fixed | Power at the planning effect: pessimistic / optimistic / objects fixed |
|---|---|---|---|
| T1-light: e vs a | +10.1% | 14.1% / 12.2% / 5.8% | 0.43 / 0.58 / 1.00 |
| T1-industrial: e vs a | +10.2% | 13.5% / 11.6% / 5.5% | 0.49 / 0.65 / 1.00 |
| T2-light: O vs e | +13.3% [A] | 11.7% / 5.7% / 5.5% | 0.91 / 1.00 / 1.00 |
| T2-light: O vs L | +18.4% [A] | 16.9% / 14.7% / 7.0% | 0.88 / 0.96 / 1.00 |
| T2-industrial: O vs e | 0% [A] | 9.6% / 4.6% / 4.5% | 0.00 / 0.00 / 0.00 |
| T2-industrial: O vs L | +19.1% [A] | 16.4% / 14.3% / 6.8% | 0.92 / 0.98 / 1.00 |

**Where the planning effects come from:**
- **T1:** the fixes' exploratory gain everywhere, recomputed with this model (+9.5% / +10.0% in `crop_wall_result.md` §2.6).
- **T2-light:** the add-on GPU sleeping (1.1 W instead of 7.0 W) on a battery-limited shift. O and e have equal success [A].
- **T2-industrial:** **no expected gain.** With equal success and equal power, O's gain is about 0, so T2-industrial is expected to fail. Its upper bound at a true 0 would be roughly +3.5% to +7.4%, so "no gain of 3%" is also unlikely to be shown.
- **O vs L:** the pilot's GG-CNN2 rates [A], which are probably too low for L under the fixed setup.

**Power of T2 as a whole** (intersection–union): at least about the product of its two parts, 0.80 to 0.96 for the light robot.

**Reading:**
- **With objects resampled** (the pilot's practice, aimed at similar objects): T1 has about **43–65% power** at the planning effect. It detects only gains of about 12–14%.
- **Conditional on the 48 objects:** T1 is well powered, with a detectable gain of about 6%. But the claim then covers only these 48 objects.
- *Owner decision* (§11).

## 7. The rule-based offloading policy with the new rates (secondary, exploratory)

**The owner's rule, as in `scripts/q5_rule_predictions.py`:**
- **Link up:** offload (O).
- **Link down, time-limited mode:** e on the robot, GPU awake.
- **Link down, battery-limited mode:**
  - availability ≥ θ: L, GPU asleep
  - otherwise: e on the robot

**How θ is chosen:** by the q5 procedure on a selection half of the placements (even seeds), with predictions on the other half (odd seeds).

**The best fixed policy** is computed as in `scripts/q4_headroom.py`: one offload sequence when the link is up, one on-robot sequence when it is down, and a GPU setting. The candidate sequences are the arms measured here.

**Scenarios:**
- availability 0.25–0.95, as in the q5 grid
- mean outages of 5 s and 120 s
- both robots
- 8 h and 4 h shifts
- the abandonment cap: the share of GR-ConvNet on the robot for all 3 attempts + 1 point, as in q4 and q5. Under the fixed setup that is arm **e**'s share + 1 point.

**Assumption [A]:** in a mixed item, for example O then L when the link drops, a retry by another method uses that method's retry rate measured after its own failures. Mixed items are not run. The pilot found that switching after a failure did worse than predicted, so these numbers carry that caveat.

## 8. Perception timing on a quiet CPU, and charging it

**When and how:**
- **When:** after all trials.
- **Conditions:**
  - nothing else on the CPU: no agents and no other job
  - AC power, single thread
  - the temperature rule as usual
- **Inputs:** 50 recorded scenes from the experiment.
- **Repeats:** 200 per path; median and 95th percentile reported.
- **No time recorded during any trial is used.**

**Timed: the CPU work of each arm's perception, from depth image to grasp pose:**

| Arm | CPU work timed |
|---|---|
| a | the crop |
| e | the object centroid, the centred crop, and the wall check (IK and distance queries for every candidate checked) |
| O | JPEG-20 encoding on the robot, and the wall check on the robot |
| L | the wall check |

**Network inference** keeps the pilot's GPU latencies (`sim/params.py`), so that it stays comparable with the frozen results. On the edge it uses the pilot's published GPU figure.

**Conversion to the robots [A]:**
- **Light robot,** main computer an Intel NUC: × 1.
- **Industrial robot,** main computer a Jetson Xavier NX: × 5, the pilot's factor for the Xavier NX.
- **Sensitivity:** × 1 and × 10.

**Charged per attempt:**
- **time:** added to perception latency and to the attempt's duration
- **energy:** time × the robot's CPU increment from `sim/params.py`: 20 W on the light robot's NUC, 2 W on the industrial robot's Xavier NX

## 9. Size, run time and limits

**Size:** 4 arms × 2,160 scenes = 8,640 items. Expected attempts per item (planning rates): a 1.23, e 1.11, O 1.11, L 1.37, so about 10,200 attempts.

**Run-time estimate:** sequences **11.4 h** at 45 placements per object (7.6 h at 30). Adding stage 0, the timing run and the analysis (about 1.2 h) gives **about 12.6 h** (8.8 h at 30). The estimate assumes about 2.7 s per attempt and 1.5 s per world build, as observed in the q8 stages. It is conservative, because the world is built once per scene, not once per arm.

**Total limit: 15 h**, including:
- stage 0: about 0.4 h
- the timing run: about 0.3 h
- the analysis: about 0.5 h

**Stop rule** (fixed in advance):
- Scenes run in a fixed random order that interleaves objects, with all arms for each scene.
- After 10% of the scenes, the projected total is checked. If it exceeds 15 h, the last placement seeds are dropped evenly for every object, so that the projection fits. This is logged.

**Pacing:**
- one CPU job at a time, single thread, `nice -n 19`
- pause at Tctl ≥ 75 °C and resume below 70 °C, polled every second
- pause only on battery below 50%
- no SIGSTOP

## 10. After the experiment

**Everything is frozen:** results, the thesis's claims and the documents' numbers. No new direction is proposed. Other ideas stay as future work in `thesis_outline.md`.

## 11. Decisions needed from the owner

1. **Approval of this draft,** including the arms, the 4-test family and the intersection–union form of T2.
2. **Where O's wall check runs:** on the robot, as proposed (conservative), or on the edge.
3. **O's fallback when the link is down** in the main tests: e on the robot, as proposed.
4. **The timing factors [A]:** × 1 for the light robot (NUC), × 5 for the industrial robot (Xavier NX).
5. **The inference target for the main tests:**
   - **objects resampled,** as in the pilot. T1 has about 43–65% power and detects about 12–14%. Placements per object could then drop to 30 (about 8.8 h) at little cost.
   - **or conditional on the 48 objects.** T1 has about 100% power and detects about 6%, but the claim covers these objects only.
6. **The seeds and placements per object** (45 proposed: about 12.6 h in all).
