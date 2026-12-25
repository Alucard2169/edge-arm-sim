# Pre-registration, final experiment: fixed perception and offloading on complete items

**Status:** APPROVED by the owner, 2026-12-24 (~21:50 IST), with the changes below. **This is the thesis's final experiment.** Afterwards, every result is frozen and no new direction is proposed; other ideas stay under future work in `thesis_outline.md`.
- **Freezing:** the commit holding this file, `scripts/q10_final_trials.py` and `scripts/q10b_final_analysis.py` is recorded in `FROZEN_COMMIT.md` before any trial on the experiment's seeds.
- **Pre-run checks** (owner, point 6). The main run starts only if all four pass; otherwise work stops and the owner is told.
  1. Stage 0 passes.
  2. The full analysis runs on made-up data.
  3. All scripts and this file are committed and pushed.
  4. The projected total is ≤ 15 h.
- **During the run:** outcomes are not looked at. `progress.log` holds only counts of scenes and error items, elapsed time and the projection.
- **Afterwards:**
  1. the timing run on a quiet CPU
  2. the analysis, once
  3. push the raw data and the report
  4. update `HANDOFF.md`
  5. stop
- **Not included:** the scorer arm. The offline screen was a no-go (`scorer_offline_check.md`): "a small screen did not show enough gain to justify a full test".
- *The draft of this file was committed in `85295e4`; its §6 power table is kept below.*
- **Dated correction, 2026-12-25 (after the freeze):** §4's shift model is a new, simpler model, not the pilot's. The differences are listed in §4. The check against the pilot's model is in `model_check.md`.

## Owner's changes on approval (2026-12-24 ~21:50 IST)

**1. T1 is conditional on the 48 objects.**
- **Main inference:** placements are resampled within each object; objects are not resampled. **The claim is limited to these 48 objects.**
- **Always beside it:** the object-resampled interval.
- **When this was chosen:** after the power calculation (§6) had been seen, and before any trial.
- **How T1 is described:** as the effect of correcting our own perception setup, **not as a new method**.

**2. T2.**
- **T2-light** keeps objects resampled, and O must beat both e and L.
- **T2-industrial** is moved out of the tests and reported descriptively.
- **The Holm family is now 3 tests:** T1-light, T1-industrial and T2-light.

**3. A stronger on-robot baseline, e with pre-wake** (light robot; shift model only, no extra trials).
- **How it works:** the add-on GPU sleeps after each perception. It is woken 3.5 s before the next perception, while the arm or base is moving.
- **Power charged:** awake power during the wake-up, the inference and the entry into sleep; asleep power otherwise.
- **Waits:** if the motion before a perception is shorter than 3.5 s plus the sleep entry, the robot waits for the remainder, and that wait is charged.
- **Sleep entry [A]:** 0.5 s at awake power, varied over 0, 0.5 and 2 s.
- **Reporting:** O against e with pre-wake (light robot), with an interval, is reported **next to T2-light in every table, summary and conclusion**.
  - If that gain is below 3%, or its interval includes 0, the report says: **"offloading's gain depends on the on-robot GPU staying awake"**.
- **Rule comparison:** e with pre-wake is one of the candidate fixed policies.

**4. The GPU figures are varied:** awake 4, 7 and 10 W × asleep 0.5, 1.1 and 3 W.
- **Sources:** the 7 W, 1.1 W and 3.5 s values come from forum posts (`sim/params.py` sources `orin_idle`, `orin_sc7`, `orin_wake`).

**5. Accepted as proposed:**
- 45 placements per object
- O's wall check runs on the robot
- e on the robot when the link is down
- timing factors × 1 (light robot, NUC) and × 5 (industrial robot, Xavier NX), with sensitivity × 1, × 5 and × 10
- The thesis outline stays "proposed" until the owner's guide has seen it.

## 0. What the pilot's after-failure results apply to

**The pilot's after-failure results apply only to its own perception setup:**
- camera 0.40 m
- GR-ConvNet on the central 224 × 224 crop
- GG-CNN2 on the full 300 × 300 image
- no wall check, and walls never in view

**This covers:**
- retries, repeats, switching and masking
- the hand-placed comparisons after failure
- offloading's rates after failure, and the measured-rate gate versions
- the q5 rule predictions and the q6 near-wall analysis

They are not results about GR-ConvNet, GG-CNN2 or offloading in general (`crop_wall_result.md` §5; dated correction in `pilot_report.md`). The frozen numbers stay.

## 1. Tests

**One Holm family of 3 tests,** with the pilot's coverage correction. It uses the pilot's `holm()` with a1 = α/4 one-sided, α = 0.05.

| Test | Comparison | Inference |
|---|---|---|
| T1-light, T1-industrial | **e vs a**: the effect of correcting our own setup | **Conditional on the 48 objects.** The object-resampled interval is reported beside it |
| T2-light | **O vs the best on-robot arm:** O must pass against **both** e and L (intersection–union; its p-value is the larger of the two) | Objects resampled |

**3% test** (pilot rule): it passes when all three hold:
1. the estimate is ≥ 3% items per shift
2. the Holm-adjusted lower bound is > 0. For T2-light, both parts' bounds must be > 0 at T2's Holm level.
3. the guardrail holds: abandonment at most 1 point above the comparator's

**Also reported:**
- the Holm-level upper bound
- whether the lower bound exceeds 3%

**Next to T2-light everywhere:** O vs e with pre-wake (light robot), objects resampled, with the wording rule of change 3.

**Descriptive, not tested:**
- **T2-industrial:** O vs e and O vs L, objects resampled.
- **Each arm, by attempt:** success, failure types, durations, and the near-wall share of failures.
- **Per object:** results.
- **Levels:** items per shift and abandonment for every arm, with both interval types.

## 2. Arms

**Every arm runs complete items:**
- up to 3 attempts with the same perception
- each retry from the state left by that arm's own failure
- an item ends on success, on loss (the object leaves bin A or cannot be retried) or after 3 failures

| Arm | Perception (`scripts/q10_final_trials.py`) |
|---|---|
| **a** | The pilot's `make_grasp("H")`: camera 0.40 m, GR-ConvNet on the central crop, no wall check |
| **e** | Camera 0.495 m, crop centred on the object, GR-ConvNet, wall check (q8 setup e: exact kinematic test, 3 mm; fallback to the unrestricted best grasp if none of 150 checked clears) |
| **O** | e on JPEG-20-coded depth (`sim/depth_codec.roundtrip`, as the pilot's O). In the shift model: GR-ConvNet on the edge, wall check on the robot |
| **L** | GG-CNN2 on the full raised-camera image, with the same wall check and fallback |

**How each scene runs:**
- The world is built once per scene.
- Each arm's item runs in its own forked child from that same initial state.
- An item that crashes is recorded as an error row and counted as **lost**, as in the pilot.
- If more than 2% of items (after the first 100) end in error, the run stops and the owner is told.

## 3. Objects and seeds

- **Objects:** the pilot's 48.
- **Placements:** seeds **2530–2574**, 45 per object, so 2,160 scenes × 4 arms.
  - **Order:** a fixed random order that interleaves objects (seed 20261225).
  - **Resume:** a resume skips items already recorded.
- **Noise:** 800,000,000 + 10⁶ × object index + 10⁴ × (placement seed mod 100) + 100 × attempt. It is the same for every arm at a given attempt.
- **Development seeds:** 1710–1719, for stage 0 only.
- **Shift seeds** for the Monte Carlo check: 9400–9429.
- **Analysis seeds:** bootstrap seed 20261224, with fixed offsets per part.

## 4. Shift model (`scripts/q10b_final_analysis.py`)

> **Dated correction (2026-12-25, added after the freeze, at the owner's request).** This model is **new and simpler, written for this experiment. It is not the pilot's frozen shift model.** The draft approved in `85295e4` promised "the renewal–reward closed form of the pilot", with the light robot's GPU as "the pilot's model unchanged" (30 s idle timer). `q10b_final_analysis.py` does neither.
>
> Differences from the pilot's model (`sim/scene_tree.py`, `scripts/q3_pilot_shift.py`):
> 1. **GPU (light robot):**
>    - Pilot: one 30 s idle timer for every policy. A GR-ConvNet attempt on the robot that finds the GPU asleep waits 3.5 s for it to wake; the GPU stays awake while used within 30 s.
>    - New: a fixed mode per policy (awake, asleep, on-demand or pre-wake) and no timer. On-demand waits 3.5 s at every GR-ConvNet attempt on the robot. It also charges a sleep-entry cost (0.5 s at awake power) [A] that the pilot did not have.
>    - Pre-wake exists only in the new model.
> 2. **Link:**
>    - Pilot: a signal map along the robot's route (path loss and shadowing at each item's position). The link is up where the received power reaches the sensitivity. The upload rate comes from the map, and an upload over 1 s times out and falls back to GG-CNN2 on the robot.
>    - New: a two-state on/off process in time (up 99.1%, mean outage 5 s). Uploads run at a fixed 10 Mbps goodput, with no timeouts and no fallback to GG-CNN2.
> 3. **Retry data:**
>    - Pilot: a per-scene tree whose nodes depend on what was tried before, including mixed histories measured in the pilot.
>    - New: each arm's own retry chain, pooled over scenes. An item that mixes methods (O with link-down attempts by e) uses each arm's own attempt-k rate [A].
> 4. **Offloaded attempts 2–3:** pilot = GR-ConvNet's on-robot node minus a pooled penalty; new = O's own measured attempts.
> 5. **Compute:** the new model adds the CPU work timed on a quiet CPU (crop, wall check, JPEG encoding) × the robot factor. The pilot charged network latency only.
> 6. **Calculation:**
>    - Pilot: a Monte Carlo shift simulator (30 evaluation shift seeds; each item drawn from a scene; the shift ends when time or battery runs out). Its closed form had to match the simulator within 0.5% before the bootstrap.
>    - New: an exact renewal–reward closed form (items = delivery rate × min(shift, battery / power)). It is checked only against a Monte Carlo of the same new model, which tests the code, not agreement with the pilot.
> 7. **Latency:** pilot = ±20% jitter, with the 95th percentile ≤ 1 s; new = no jitter, at most 5% of attempts over 1 s.
> 8. **Policies:** the pilot picked the best policy per family on a selection half; the new model uses fixed policies with no selection.
> 9. **Frame:** pilot = 400 kbit at the map's rate; new = this experiment's mean JPEG-20 size at 10 Mbps.
>
> **Shared:**
> - the duration model (medians by outcome type, scaled so that a success takes 12 s; dropped and lost pooled)
> - 8 s travel
> - the power and battery values of `sim/params.py`
> - the network latencies
>
> The check of the new model against the pilot's model, and the final data run through the pilot's frozen simulator, are in `model_check.md`. Both were added after the freeze. The frozen analysis in this section remains the main result.

**The model:** renewal–reward over attempt starts. The state is (attempt 1–3, link up or down); a policy gives the method (or stop) per state, plus a GPU mode.

**Outcome types:** success, not lifted, dropped in bin A, lost and timeout, with this experiment's rates per arm and attempt. Error rows count as lost.

**Durations:** this experiment's median attempt and arm-moving times by type, scaled so that a success takes 12 s, as in the pilot's duration model. Dropped and lost are pooled. Travel between items takes 8 s.

**Link:**
- **Model:** a two-state Markov process in time. Main tests use availability 0.991 (the pilot's frozen radio scenario) with a mean outage of 5 s [A].
- **Upload:** frame = this experiment's mean JPEG-20 size, sent at 10 Mbps goodput [A, as q4], plus the RTT and edge latency from `sim/params.py`.

**Power and battery:** `sim/params.py`.

**Perception per attempt:**
- **Network latency:** the pilot's GPU figures, unchanged.
- **CPU work:** the timing run's mean CPU work × the robot factor, at the CPU increment (20 W on the light robot's NUC, 2 W on the industrial robot's Xavier NX).
- **Wall-check time:** fixed time + time per check × this arm's mean number of checks in the trials.
- **Latency limit:** at most 5% of attempts over 1 s, as in q4.

**Light robot's GPU modes:**

| Mode | Behaviour | Used by |
|---|---|---|
| awake | 7 W all the time | a, e |
| asleep | 1.1 W | L, and O while the link is up |
| on-demand | Asleep; a GR-ConvNet attempt on the robot waits 3.5 s for the wake. Awake power during the wake, inference and sleep entry | O's fallback when the link is down |
| pre-wake | Change 3 | e with pre-wake |

The industrial robot's GPU is part of the Xavier NX, so it has no gating.

**Shift:**
- **Items per 8 h shift** = delivery rate × min(shift, battery / power).
- **Abandoned** = lost + a third failure + a stop.

**Check of the closed form:** a Monte Carlo of the same model with a continuous-time link (30 shift seeds × 20,000 items) must match the closed form's delivery and energy rates within 0.5%. This is required for the 9 main policy-robot pairs, at availability 0.991 with 5 s outages and at availability 0.5 with 120 s outages. If any differs, that is reported, and the Monte Carlo values are used for the affected rows.

**Intervals:**
- **T1:** objects fixed, placements resampled within objects.
- **Everything else:** objects resampled, then placements.
- **Bootstrap sizes:** B = 50,000 for the main tests and the pre-wake comparison; B = 2,000 for sensitivities and the rule.

## 5. Stage 0 (development; nothing from it enters a result)

1. **Reproduction on 20 pilot scenes** (perception only):
   - Arm a's grasp equals the pilot's H grasp.
   - Arm L's code at camera 0.40 m without the wall check equals the pilot's GG-CNN2 grasp: pixel, position, yaw and opening.
   - The JPEG-20 roundtrip is deterministic.
2. **Determinism:** 10 development scenes × 4 arms, run twice. Outcomes, final poses and grasps must be identical, with 0 errors.
3. **The raised camera** sees no robot body at the start of the 10 development scenes.
4. **Run time:** the projected total (stage 0 + main + 0.8 h for timing and analysis) must be ≤ 15 h.
5. **Stop rule during main:** after 10% of the scenes the projection is rechecked. If it exceeds 15 h, the last placement seeds are dropped evenly for every object, and this is logged.

## 6. Power (draft, planning only; kept as computed in `85295e4`)

**What drives the power:** the spread between objects of e − a, with an SD of about 18 points estimated from thin data.

| Test, at 45 placements per object | Planning effect | Power: pessimistic / optimistic / objects fixed | Detectable gain at 80% |
|---|---|---|---|
| T1-light: e vs a | +10.1% | 0.43 / 0.58 / **1.00** | 14.1% / 12.2% / **5.8%** |
| T1-industrial: e vs a | +10.2% | 0.49 / 0.65 / **1.00** | 13.5% / 11.6% / **5.5%** |
| T2-light: O vs e | +13.3% [A] | 0.91 / 1.00 / 1.00 | 11.7% / 5.7% / 5.5% |
| T2-light: O vs L | +18.4% [A] | 0.88 / 0.96 / 1.00 | 16.9% / 14.7% / 7.0% |
| T2-industrial: O vs e (now descriptive) | 0% [A] | — | — |

**With T1 conditional on the objects (change 1):**
- **T1:** power about 1.00 at +10%, detectable gain about 6%.
- **T2-light, objects resampled:** about 0.80–0.96 for both parts together.
- **Not in the planning model:** the pre-wake baseline (change 3). Under it, O's light-robot planning gain shrinks to the GPU's sleep-time saving that pre-wake does not capture.

## 7. The rule-based offloading policy with the new rates (secondary, exploratory)

**The owner's rule (q5):**
- **Link up:** O.
- **Link down, time-limited mode:** e with the GPU awake.
- **Link down, battery-limited mode:**
  - availability ≥ θ: L, GPU asleep
  - otherwise: e, GPU awake

**Choosing θ:** on the selection half (even placement seeds). θ is the smallest grid availability at which the L branch abandons no more than the cap minus the margin, at every availability above it.
- **Margin:** max(1 point, 2 × the selection-half bootstrap SE).
- **The q5 difference:** q5 took the SE from the evaluation half.

**The best fixed policy** is chosen on the selection half, under the cap and the latency limit, from:
- **Offload policies:** O when the link is up and an on-robot sequence when it is down. Sequences of e and L of length 1–3, with the GPU awake or on-demand.
- **On-robot policies:** the same sequences, with the GPU awake, on-demand or **pre-wake**.

**The cap:** e-e-e with the GPU awake, + 1 point.

**Reported on the evaluation half:**
- availability 0.25–0.95; outages of 5 s and 120 s; both robots; 8 h and 4 h shifts
- the rule against the best fixed policy and against e with pre-wake
- intervals (objects resampled, B = 2,000) at availability 0.5, 0.75 and 0.95 (8 h, 5 s)

**Assumption [A]:** in mixed items, each method keeps its own measured rate at that attempt. Mixed items are not run.

## 8. Perception timing on a quiet CPU (`--stage timing`, after all trials)

**Conditions:**
- nothing else on the CPU
- AC power, single thread
- the temperature rule as usual

**Samples:** 50 scenes (the first 50 of the main order, initial state, no grasp) × 4 repeats, so 200 samples per path. Mean, median and 95th percentile are reported.

**Timed, as CPU work only:**
- the crop and normalisation for a, e and L
- the post-processing
- the wall check, as a fixed part plus a part per check, fitted by least squares
- JPEG-20 encoding

**Charged per attempt:**
- **a:** crop + post-processing
- **e:** centroid, centred crop + post-processing + wall check
- **O:** encoding + wall check (the network and post-processing run on the edge)
- **L:** normalisation + post-processing + wall check

**Not charged:** the network forward pass on the CPU. It is reported only, because the pilot's GPU latencies are charged instead. **No time recorded during any trial is used.**

## 9. Size, run time and limits

**Size:** 2,160 scenes × 4 arms.

**Run-time estimates:**
- **Development scene** (all 4 arms): about 10 s. Stage 0 gives the projection used for the go-ahead.
- **Planning estimate** (`85295e4`): 11.4 h. It assumed 2.7 s per attempt and 1.5 s per world build per arm.

**Total limit:** 15 h, including stage 0, the timing run and the analysis.

**Pacing:**
- one CPU job at a time, single thread, `nice -n 19`
- pause at Tctl ≥ 75 °C and resume below 70 °C, polled every second
- pause only on battery below 50%
- no SIGSTOP

## 10. After the experiment

**Everything is frozen:** results, claims and numbers. No new direction is proposed.
