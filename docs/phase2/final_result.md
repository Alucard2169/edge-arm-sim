# Final experiment: result

**Status: FINISHED, 2026-12-25. All results are frozen. No new direction is proposed.**

**Main result:** the frozen analysis, run once by the frozen chain at 06:59 IST.
- Analysis: `results/q10-final/analysis.json` (the printed summary is in `analysis.log`).
- Raw data: `results/q10-final/trials.jsonl` (8,640 items, every attempt row), `results/q10-final/timing.json`.
- Logs: `progress.log`, `main.log`, `timing.log`, `chain.log`; stage 0 in `stage0.json`.
- Frozen code: `c2c621f` (`FROZEN_COMMIT.md`). Pre-registration: `final_preregistration.md`.

**Shift-model check:** `model_check.md`, with outputs in `results/q10-model-check/`.
- It was added after the freeze, at the owner's request. No new trials.
- It is a sensitivity check only. The frozen analysis remains the main result.

## Summary

**Run:**
- 2,160 scenes: the pilot's 48 objects × 45 placements (seeds 2530–2574).
- 4 arms, 8,640 complete items, **0 error items**.
- Main trials took 8.31 h (22:31–06:49 IST). The whole chain took about 8.5 h, within the 15 h limit.

**T1, e vs a: the effect of correcting our own perception setup, not a new method.**
- Inference is conditional on the 48 objects, and the claim is limited to them. The object-resampled interval is always beside it. This choice was made after seeing the power calculation, before any trial.

| Robot | Gain | 95% interval, objects fixed | 95% interval, objects resampled | Abandonment change |
|---|---|---|---|---|
| Light | **+14.4%** | +10.9% to +17.9% | +6.1% to +23.0% | −6.5 points |
| Industrial | **+14.3%** | +11.0% to +17.6% | +6.3% to +22.7% | −6.5 points |

- Both pass the Holm-corrected 3% test.
- **Where the gain comes from (post hoc split, §10 P3):** mostly better first grasps.
  - First-attempt success rose from 0.709 to 0.804.
  - Swapping e's rates into a's policy for the first attempt only gives +12.3%; retries only gives +3.5%. First grasps account for about 81% of the gain on both robots.
  - The retry part mixes better perception with different leftover states.
- **The final experiment changed the crop, the camera height and the wall check together,** so it can't show which of them improved first grasps.
- **Separately (diagnosis, pilot, exploratory):** the pilot's near-wall retry drop came mostly from its camera view and crop. The 14% gain is not a near-wall retry fix.

**T2-light, O vs the best on-robot arm (objects resampled)**, with O vs e with pre-wake beside it:

| Comparison (light robot) | Gain | 95% interval, objects resampled | Result |
|---|---|---|---|
| O vs e | **+13.0%** | +9.7% to +16.2% | T2-light passes the Holm-corrected 3% test (both parts) |
| O vs L | **+16.2%** | +8.0% to +24.3% | |
| **O vs e with pre-wake** | **+2.6%** | **−0.4% to +5.5%** | below 3%, interval includes 0 |

- **Offloading's gain depends on the on-robot GPU staying awake.**
- On the light robot, O beats e by 13.0% only while e keeps its add-on GPU awake. If the GPU sleeps after each perception and is woken 3.5 s before the next one (pre-wake), O's gain falls to +2.6%. That is below 3%, and its interval includes 0.

**T2-industrial (descriptive, not tested):**
- O vs e: +0.2% (−2.4% to +2.7%).
- O vs L: +17.3% (+9.3% to +25.2%).

**The rule-based offloading policy** (pre-registered secondary analysis, §5). As the owner asked on 2026-12-25, it is stated here as a main finding; no number has changed.
- **θ was undefined on both robots, so the rule never switched plans.** It always offloaded when the link was up and ran e with the GPU awake when it was down.
- **Light robot, 8 h:** about 8% fewer items than the best fixed policy (on-robot e then L with pre-wake). Every reported interval is below 0:

  | Availability | Rule vs best fixed | Abandoned: rule / best fixed |
  |---|---|---|
  | 0.5 | −8.7% (−12.2, −5.7) | 13.3% / 15.3% |
  | 0.75 | −8.1% (−12.2, −4.5) | 12.9% / 15.3% |
  | 0.95 | −7.6% (−12.4, −3.4) | 12.6% / 15.3% |

  The best fixed policy abandons more items than the rule on the evaluation half.
- **Industrial robot, 8 h: no clear difference.** +0.6%, +1.2% and +1.8% at the same availabilities; every interval includes 0. Abandoned: 12.6–13.3% against 15.3%.
- **The reason:** it kept the GPU awake while offloading.
  - Post hoc (§10): the rule equals e awake (−0.1%).
  - Against e with pre-wake it delivers −9.3%.

**Shift-model check (added after the freeze; §8):**
- The new shift model reproduces the frozen pilot results: items within 0.8%, gains within 1.0 point.
- The final data run through the pilot's frozen simulator give the same pass/fail on all three tests, with gains within 1.2 points.
- Pre-wake exists only in the new model.
- The main result remains the frozen analysis.

**The pilot's after-failure results apply only to its own perception setup:**
- camera 0.40 m
- GR-ConvNet on the central crop
- GG-CNN2 on the full image
- no wall check

They are not results about GR-ConvNet, GG-CNN2 or offloading in general. The frozen pilot numbers stay.

## 1. Tests

One Holm family of 3, with the pilot's coverage correction (a1 = 0.0125 one-sided).

| Test | Estimate | Holm level | Holm lower bound | p (one-sided) | Abandonment change | 3% test |
|---|---|---|---|---|---|---|
| T1-light (e vs a), objects fixed | +14.4% | 0.0042 | +9.8% | < 1e-8 | −6.5 points | **passes** |
| T1-industrial (e vs a), objects fixed | +14.3% | 0.0063 | +10.2% | < 1e-8 | −6.5 points | **passes** |
| T2-light (O vs e **and** O vs L), objects resampled | +13.0% / +16.2% | 0.0125 | +9.3% / +6.7% | 5.7e-5 | +0.5 / −5.4 points | **passes** |
| *Beside T2-light: O vs e with pre-wake (light)* | *+2.6%* | — | 95%: *−0.4% to +5.5%* | — | *+0.5 points* | *not tested; "offloading's gain depends on the on-robot GPU staying awake"* |

- **T1's Holm-level upper bounds:** +19.2% (light) and +18.6% (industrial).
- **T1's Holm lower bounds exceed 3%** on both robots. So do both parts of T2-light.
- **The guardrail holds for every test** (abandonment at most 1 point above the comparator's).
  - O vs e has abandonment 0.5 points higher: 14.1% against 13.7%.

## 2. Items per 8 h shift and abandonment (levels)

| Arm | Light: items (95%, objects resampled) | Industrial: items (95%, objects resampled) | Abandoned | Share of attempts over 1 s (light) |
|---|---|---|---|---|
| a | 543 (497–584) | 741 (678–796) | 20.1% | 0 |
| e | 621 (565–669) | 847 (772–910) | 13.7% | 0 |
| e with pre-wake (light only) | 685 (621–738) | — | 13.7% | 0 |
| L | 604 (551–652) | 723 (660–780) | 19.5% | 0 |
| O (e on the robot when the link is down) | 702 (633–762) | 848 (768–917) | 14.1% | 0.9% |

- **On an 8 h shift the battery runs out before the shift ends.** The light robot's add-on GPU power therefore feeds straight into items per shift. The industrial robot's GPU is part of its Xavier NX and is not gated.
- **O's 0.9% of attempts over 1 s** are link-down attempts that wait 3.5 s for the GPU to wake. This is within the 5% limit.

## 3. Attempt rates per arm (descriptive)

| Arm | Attempt 1: success (n) | Attempt 2: success (n) | Attempt 3: success (n) | Lost at attempt 1 | Item success (mean of the 48 objects) |
|---|---|---|---|---|---|
| a | 0.709 (2,160) | 0.373 (402) | 0.226 (190) | 0.105 | 0.799 |
| e | 0.804 (2,160) | 0.525 (219) | 0.186 (70) | 0.094 | 0.863 |
| O | 0.808 (2,160) | 0.492 (189) | 0.198 (81) | 0.104 | 0.859 |
| L | 0.661 (2,160) | 0.477 (535) | 0.251 (227) | 0.092 | 0.805 |

**Durations** (median by type, scaled so that a success takes 12 s; scale 2.57):

| Outcome | Attempt time | Arm-moving time |
|---|---|---|
| Success | 12.0 s | 12.0 s |
| Not lifted | 9.1 s | 7.0 s |
| Dropped or lost | 13.6 s | 9.3 s |
| Timeout | 30.1 s | 7.9 s |

**Per object (descriptive):**
- e's item success is higher than a's on 35 of the 48 objects, lower on 9 and equal on 4.
  - Largest gains: YCB foam brick (0.53 → 0.98) and EGAD A4 (0.64 → 0.96).
  - Largest losses: YCB scissors (0.91 → 0.60), EGAD G0 (0.76 → 0.51) and EGAD G2 (0.67 → 0.42).
- O against e: higher on 19 objects, lower on 18, equal on 11.

**Near-wall share of retriable failures** (object centre within 50 mm of a bin wall):

| Arm | Share | Count |
|---|---|---|
| a | 48% | 344 / 713 |
| e | 35% | 119 / 336 |
| O | 40% | 128 / 322 |
| L | 55% | 497 / 909 |

**Mean wall checks per attempt:** e 3.6, O 3.3, L 3.9. The mean JPEG-20 frame is 2,394 bytes.

## 4. Sensitivity (objects resampled, B = 2,000)

### GPU power (light robot)

The 7 W awake, 1.1 W asleep and 3.5 s wake values come from forum posts.

| Awake, asleep | O vs e | **O vs e with pre-wake** | O vs L |
|---|---|---|---|
| 4 W, 0.5 W | +7.7% (+4.6, +10.7) | +1.5% (−1.5, +4.2) | +16.2% (+7.9, +24.6) |
| 4 W, 1.1 W | +6.3% (+3.2, +9.2) | +1.1% (−1.8, +3.9) | +16.2% |
| 4 W, 3 W | +1.9% (−1.0, +4.7) | +0.2% (−2.7, +3.0) | +16.2% |
| 7 W, 0.5 W | +14.6% (+11.2, +17.7) | +2.9% (−0.1, +5.7) | +16.2% |
| **7 W, 1.1 W (main)** | **+13.0% (+9.7, +16.1)** | **+2.6% (−0.4, +5.4)** | **+16.2%** |
| 7 W, 3 W | +8.4% (+5.2, +11.3) | +1.6% (−1.3, +4.4) | +16.2% |
| 10 W, 0.5 W | +21.4% (+17.9, +24.7) | +4.4% (+1.3, +7.2) | +16.2% |
| 10 W, 1.1 W | +19.7% (+16.3, +23.0) | +4.0% (+1.0, +6.9) | +16.2% |
| 10 W, 3 W | +14.8% (+11.5, +18.0) | +3.0% (−0.0, +5.8) | +16.2% |

- O vs e moves from +1.9% to +21.4% across the grid.
- Against e with pre-wake, O reaches 3% with an interval above 0 only when the GPU draws 10 W awake and 0.5–1.1 W asleep.

### Sleep entry with pre-wake (assumed 0.5 s at awake power)

| Sleep entry | O vs e with pre-wake |
|---|---|
| 0 s | +2.2% (−0.7, +5.0) |
| 0.5 s | +2.6% (−0.4, +5.4) |
| 2 s | +3.6% (+0.6, +6.5) |

### Timing factor (CPU work × 1, × 5, × 10)

| Factor | e vs a, light | e vs a, industrial | O vs e, light | O vs e with pre-wake, light | O vs e, industrial |
|---|---|---|---|---|---|
| × 1 | +14.4% | +14.4% | +13.0% | +2.6% | +0.1% |
| × 5 | +14.2% | +14.3% | +13.1% | +2.7% | +0.2% |
| × 10 | +14.0% | +14.2% | +13.2% | +2.8% | +0.2% |

The CPU work is a few milliseconds per attempt (§7), so the factor hardly matters.

## 5. The rule-based offloading policy with the new rates (secondary, exploratory)

**θ is undefined on both robots.**
- The battery-limited branch (O when the link is up, L when it is down) never stays within the cap minus the margin on the selection half.
  - The cap is e-e-e + 1 point, and the margin is at least 1 point. So the branch had to abandon no more than e-e-e's 13.2%.
  - It abandons 15.8–17.5% across availabilities, and O alone abandons 15.7% there. These selection-half values were computed afterwards, as a post hoc explanation.
- So the rule always uses its time-limited table: O when the link is up, e with the GPU awake when it is down.

**Light robot** (8 h; outages of 5 s and 120 s give the same picture):
- Rule against the best fixed policy: −9.3% (availability 0.25) to −7.6% (0.95).
- Intervals (objects resampled):
  - availability 0.5: −8.7% (−12.2, −5.7)
  - availability 0.75: −8.1% (−12.2, −4.5)
  - availability 0.95: −7.6% (−12.4, −3.4)
- The best fixed policy chosen on the selection half is on-robot **e then L with pre-wake** at every availability.
- Rule against e-e-e with pre-wake: −8.7% to −7.0%.

**Light robot, 4 h shift (time-limited):** the rule is +0.1% to +1.9% against the best fixed policy (on-robot e-L, GPU awake).

**Industrial robot** (8 h): the rule is −0.1% to +1.8% against the best fixed policy (on-robot e-L).
- Intervals: +0.6% (−3.0, +3.6) at availability 0.5, +1.2% (−3.0, +4.9) at 0.75, and +1.8% (−3.1, +6.1) at 0.95.

**Abandonment beside each comparison** (evaluation half, 8 h):
- The rule abandons 13.7% / 13.3% / 12.9% / 12.6% at availability 0.25 / 0.5 / 0.75 / 0.95, on both robots.
- The best fixed policy (e then L, two attempts) abandons 15.3%.
- e-e-e abandons 14.1%.
- **So the best fixed policy abandons more items than the rule.** It was chosen on the selection half under the cap (e-e-e + 1 point).

**Reading:**
- With these rates, the rule beats no fixed policy by a margin its interval supports.
- On the battery-limited light robot it loses about 8% to on-robot perception with pre-wake, because its link-down branch keeps the GPU awake.
- Mixed items use each method's own measured rate [A].

## 6. Closed form against Monte Carlo

- The closed form and a Monte Carlo of the same model (30 seeds × 20,000 items) agree within 0.5% for all 18 policy–robot–scenario pairs.
  - Largest difference: 0.09% in delivery rate, 0.01% in energy.
- This tests the new model's code only. The comparison with the pilot's model is in the next section.

## 7. Perception timing on a quiet CPU (after all trials)

| Path | Mean CPU time |
|---|---|
| Crop for a | 0.17 ms |
| Centred crop for e | 0.76 ms |
| Normalisation for L | 0.11 ms |
| GR-ConvNet post-processing | 2.2 ms |
| GG-CNN2 post-processing | 3.5 ms |
| JPEG-20 encoding | 0.39 ms |
| Wall check, e and O | 0.35 ms + 1.09 ms per check |
| Wall check, L | 0.42 ms + 1.17 ms per check |

- 200 samples per path, single thread.
- **Network forward passes on this CPU, reported only:** GR-ConvNet 207 ms, GG-CNN2 58 ms. The analysis charges the pilot's GPU latencies instead.
- **No time recorded during any trial is used.**

## 8. Shift-model check (added after the freeze)

Full detail is in `model_check.md`. It was requested by the owner at about 08:08 IST, after the run had finished, and before any final result had been opened. Script and plan were pushed in `91f3bdb` before any result was read. No new trials.

**1. The new model reproduces the frozen pilot.** It was given the pilot's evaluation half, its scene-level retry chains, its durations and no CPU time.

| Robot | Policy | Items, new model | Items, frozen | Gain vs H-H-H, new / frozen |
|---|---|---|---|---|
| Light | H-H-H | 569 | 570 | — |
| Light | L-L-L | 543 | 548 | −4.5% / −4.0% |
| Light | O\|H-Hm20 | 667 | 667 | +17.1% / +16.9% |
| Industrial | H-H-H | 777 | 780 | — |
| Industrial | L-L-L | 658 | 660* | −15.2% / −15.4% |
| Industrial | O\|H-Hm20 | 808 | 809 | +4.0% / +3.8% |

\* Frozen simulator, computed now (not in the frozen report).

- Items agree within 0.8% (limit 3%). Gains, including O vs L-L-L, agree within 1.0 point (limit 2 points). **Agreement holds on both robots.**
- **Why the outside check missed L-L-L:** L-L-L vs H-H-H is the pilot figure most sensitive to its inputs.
  - Selection half: +10.4%. Whole pilot: +2.6%. Retries without the scene-level chains: +5% to +7.5%.
  - O vs H-H-H stays within +14.6% to +21.2% over the same choices.
  - The most likely cause is that the outside check did not use the evaluation-half scene-level chains. This is an inference; what that check did is not known here.

**2. The final data through the pilot's frozen simulator** (signal map, 30 s GPU timer, upload timeout with fallback to GG-CNN2, no CPU-time term). This is a sensitivity check:

| Robot | Comparison | Main analysis | Pilot simulator |
|---|---|---|---|
| Light | e vs a (T1) | +14.4% | +15.6% |
| Industrial | e vs a (T1) | +14.3% | +15.0% |
| Light | O vs e (T2) | +13.0% | +12.4% |
| Light | O vs L (T2) | +16.2% | +15.7% |
| Light | **O vs e with pre-wake** | **+2.6% (−0.4, +5.5)** | not available: pre-wake exists only in the new model |
| Industrial | O vs e | +0.2% | −0.4% |
| Industrial | O vs L | +17.3% | +16.6% |

- The pilot's closed form gives +14.4% for T1 on the light robot. The 1.2-point gap is the noise of its 30-seed simulator estimate.

**3. Both models give the same result on all three tests** (pass/fail and Holm rejection): T1-light, T1-industrial and T2-light all pass in both. **No test result depends on the choice of shift model.**
- O vs e with pre-wake cannot be checked in the pilot's model.

**4. Dated correction:** the pre-registration's §4 now says the shift model is new and simpler, not the pilot's, and lists the differences.

## 9. Limits

- **One simulated cell and robot arm.** Simulation only.
- **The crop, camera height and wall check were changed together** (setup e), so T1 can't show which of them improved first grasps. The post hoc split (§10 P3) puts about 81% of T1 on first grasps.
- **T1's claim is limited to the 48 objects.** The object-resampled intervals are wider: +6.1% to +23.0% on the light robot and +6.3% to +22.7% on the industrial one.
- **The light robot's offloading gain rests on GPU figures from forum posts** and on the GPU's sleep policy. With pre-wake it is +2.6% (−0.4, +5.5).
- **Assumptions [A]** (`final_preregistration.md`):
  - the link model and the 10 Mbps goodput
  - the 0.5 s sleep entry
  - mixed items using each method's own rates
  - CPU factors × 1 and × 5
- **The shift model is new and simpler than the pilot's.** The differences are listed in the pre-registration's dated note, and the check is in §8.

## 10. Post hoc tables (writing stage, owner's request of 2026-12-25; labelled post hoc)

**POST HOC.** These were computed after the results were frozen, with the frozen shift model, from the final experiment's data only.
- Script: `scripts/q10d_posthoc_tables.py`. Output: `results/q10-posthoc/posthoc_tables.json`.
- Nothing here is a test or a proposed method.

**P1. Light robot, 8 h shift, mean outage 5 s.**
- All 2,160 scenes; 95% intervals with objects resampled, B = 10,000.
- Abandonment is beside every row; it differs from e with pre-wake by +0.2 to +0.5 points.

| Availability | Policy | Items per shift (95%) | Abandoned | vs e with pre-wake | vs e awake | Attempts over 1 s |
|---|---|---|---|---|---|---|
| 50% | the rule (GPU awake) | 621 (563–670) | 13.9% | −9.3% (−10.6, −8.0) | −0.1% (−1.6, +1.4) | 0 |
| | offloading, on-demand wake | 636 (575–688) | 13.9% | −7.1% (−8.6, −5.7) | +2.4% (+0.7, +3.9) | **49.9%: breaks the 5% limit** |
| | ideal rule (reference only) | 694 (629–748) | 13.9% | +1.3% (−0.2, +2.8) | +11.7% (+10.0, +13.3) | 0 |
| 75% | the rule | 621 (562–671) | 14.0% | −9.3% (−11.3, −7.4) | −0.1% (−2.3, +2.1) | 0 |
| | offloading, on-demand wake | 668 (604–723) | 14.0% | −2.4% (−4.6, −0.3) | +7.5% (+5.1, +9.9) | **24.9%: breaks the limit** |
| | ideal rule | 699 (632–755) | 14.0% | +2.1% (−0.2, +4.2) | +12.4% (+9.9, +14.9) | 0 |
| 95% | the rule | 621 (561–672) | 14.1% | −9.3% (−11.9, −6.8) | −0.1% (−2.9, +2.6) | 0 |
| | offloading, on-demand wake | 696 (629–754) | 14.1% | +1.7% (−1.2, +4.5) | +12.0% (+8.8, +15.1) | 4.9% |
| | ideal rule | 702 (635–760) | 14.1% | +2.6% (−0.3, +5.4) | +13.1% (+9.8, +16.1) | 0 |
| 99.1% | the rule | 621 (561–672) | 14.1% | −9.3% (−12.0, −6.7) | −0.1% (−3.1, +2.7) | 0 |
| | offloading, on-demand wake (= the main O) | 702 (634–761) | 14.1% | +2.6% (−0.5, +5.5) | +13.0% (+9.6, +16.2) | 0.9% |
| | ideal rule | 703 (635–762) | 14.1% | +2.7% (−0.3, +5.6) | +13.2% (+9.8, +16.4) | 0 |
| any | e awake | 621 (566–669) | 13.7% | −9.2% | — | 0 |
| any | e with pre-wake | 685 (623–737) | 13.7% | — | +10.2% (+10.1, +10.3) | 0 |

- **The rule equals e awake** at every availability (−0.1%). Offloading changes nothing while the GPU stays awake, because O and e succeed about equally often. That is the reason for its −9% against e with pre-wake.
- **The ideal rule** offloads when the link is up and uses e with perfect pre-wake only when it is down. It gains +1.3%, +2.1% and +2.6% over e with pre-wake at 50%, 75% and 95%, and every interval includes 0. These agree with the outside check.
  - It is a post hoc reference, not a proposed method.
  - It assumes the robot knows 3.5 s ahead that it will perceive on the robot.
- **Offloading with on-demand wake breaks the latency limit** at 50% and 75% availability: each link-down attempt waits 3.5 s for the GPU.
- **On the evaluation half only** (odd placement seeds, the half the rule comparison used), O does better than on all scenes:
  - the ideal rule vs e with pre-wake: +2.7% (+0.6, +4.8), +4.1% (+1.0, +7.3), +5.3% (+1.2, +9.3) and +5.5% (+1.3, +9.7)
  - the rule vs e with pre-wake: −8.1%, −7.5%, −7.0% and −6.9%. These are the frozen rule comparison's values.
  - **The all-scene panel is the primary post hoc estimate:** twice the data, as in the main analysis. The difference between the halves shows how uncertain this small margin is.

**P2. e with pre-wake against e awake (light robot).**
- **Main GPU figures:** **+10.2%**; 95% interval +10.1% to +10.3% (objects resampled, B = 50,000). The interval is narrow because both use e's same rates; only the power differs.
- Items: 685 against 621. Abandonment is equal (13.7%). No attempt is over 1 s.
- GPU grid (B = 2,000):

  | Awake \ asleep | 0.5 W | 1.1 W | 3 W |
  |---|---|---|---|
  | 4 W | +6.2% | +5.1% | +1.7% |
  | 7 W | +11.3% | **+10.2%** | +6.7% |
  | 10 W | +16.3% | +15.1% | +11.5% |

  Every interval is within ±0.2 points.
- **Sleep entry** 0 / 0.5 / 2 s: +10.5% / +10.2% / +9.1%.
- **This is a shift-model result.** No pre-wake was run in physics. It assumes the robot predicts each perception 3.5 s ahead and wakes the GPU during the motion before it. The 7 W, 1.1 W and 3.5 s figures come from forum posts.

**P3. Split of T1 (e vs a) in the shift model** (`results/q10-posthoc/posthoc_t1_split.json`; B = 50,000 with the main analysis's weights).
- e's rates and CPU work are swapped into a's policy (GPU awake) for the first attempt only (e-a-a), for retries only (a-e-e), or for both (e-e-e).

| Robot | Swap | Gain (objects fixed; objects resampled) | Abandonment change |
|---|---|---|---|
| Light | First only | +12.3% (+9.1, +15.6; +4.6, +20.4) | −5.4 points |
| Light | Retries only | +3.5% (+1.4, +5.6; −0.1, +8.1) | −1.9 points |
| Light | Both | +14.4% (+10.9, +17.9; +6.1, +23.0) | −6.5 points |
| Industrial | First only | +12.3% (+9.2, +15.5; +4.7, +20.3) | −5.4 points |
| Industrial | Retries only | +3.4% (+1.4, +5.3; +0.0, +7.7) | −1.9 points |
| Industrial | Both | +14.3% (+11.0, +17.6; +6.3, +22.7) | −6.5 points |

- **First-attempt share**, averaged over both swap orders: light 80.8% (objects fixed 70.0–91.9%; objects resampled 58.2–100.8%); industrial 81.3% (71.1–91.6%; 60.1–99.7%).
- These agree with the outside check: light, objects fixed, +12.3% (9.0 to 15.6), +3.5% (1.4 to 5.5) and +14.4% (10.9 to 17.8); about 81%.
- **The parts add to more than the total** (12.3 + 3.5 > 14.4). With better first grasps, fewer items need a retry, so better retries matter less.
- **The retry part mixes better perception with different leftover states,** because each setup retries from its own failures [A].
- **The crop, camera and wall check were changed together,** so the split can't show which of them improved first grasps.
