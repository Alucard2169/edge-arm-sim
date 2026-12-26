# Time-model check: what the 12 s and 8 s stand for, and what changes without the ×2.571 stretch (POST HOC)

> **SUPERSEDED, in part (owner, 2026-12-26).**
> - **What is superseded:** the model B and C numbers in this file (§2, §3 and §5) use the first definition, in which
>   the whole attempt duration was divided by 2.571 and a success's arm-moving time was set equal to its duration.
>   They were shown to the owner before being superseded.
> - **What replaces them:** the owner reframed the check as a structural correction plus an arm-speed range B(k). B(k)
>   was then redefined as attempt time = (duration − moving) + k × moving, from the trial data's `moving_s`. The
>   current numbers are in `time_check_sweep.md`, `thesis_numbers_B.md` and `results/q11-time-check/model_B*.json`.
> - **What still stands:** §1 (sources of the 12 s and 8 s) and the model A reproduction check.
>
> **Also superseded: the +5.3% (owner, 2026-12-26).** The model B figure for offloading against pre-wake on the light
> robot, +5.3% (+3.5 to +7.2), is kept below as it was shown.
> - **Why it was inflated:** it came from the frozen pre-wake timing, which gave every pre-woken perception the wait
>   of the shortest motion of any kind. Under model B, a failed grasp of 3.55 s made every pre-woken perception wait
>   0.45 s.
> - **The fix:** a post hoc sleep-only-if-worthwhile controller, in which no perception waits.
>   - With retries foreseen, the same comparison at simulator arm speed is +2.8% (+1.0 to +4.6).
>   - Against the cap-compliant speculative variant it is +5.3% (+3.4 to +7.2). The match with the old +5.3% is a
>     coincidence: a different pre-wake, a different interval.
> - **Other figures affected the same way:** the model B and C figures here for pre-wake against awake, and for the
>   rule against pre-wake.

Owner's request 2026-12-26. Branch `phase2-time-check`, created 09:55 IST from `phase2-c1-pilot` at `b386214` (tree
clean). **Post hoc. No new trials. Frozen files, frozen numbers and `guide_summary.md` are unchanged.**
- **Code:** `scripts/q11_time_models.py`, which imports the frozen `q10b_final_analysis.py`.
- **Output:** `results/q11-time-check/time_models.json`.
- **Labels:** [M] measured in the frozen trials, [C] calculated, [A] assumed. Intervals are 95%, objects resampled
  (the frozen bootstrap: seed 20261225, B = 50,000).

## Summary
- **Model A reproduces all 26 frozen values exactly,** estimates and intervals alike.
- **What changes under B (no stretch, delivery drive on successes) and C (B without station travel):**
  1. **Offloading against a pre-waking robot.** The frozen +2.6% (−0.4, +5.5) "can't be told from zero" becomes
     **+5.3% (+3.5, +7.2) under B** and **+9.2% (+7.7, +10.9) under C**. By the frozen wording rule this flips from
     "offloading's gain depends on the on-robot GPU staying awake" to "offloading gains at least 3% over e with
     pre-wake, with an interval above 0". GPU sleep then explains about half of offloading's 13% under B, and about
     a third under C, against most of it under A.
  2. **Correcting the setup (camera comparison) roughly halves.** On the light robot, +14.4% becomes +7.9% (B) or
     +7.8% (C). On the industrial robot, +14.3% becomes +9.5% (B) or +10.1% (C). Every interval stays above 0.
  3. **Pre-wake against an always-awake GPU shrinks:** +10.2% becomes +7.3% (B) or +3.8% (C).
  4. **The rule's loss to pre-wake shrinks:** −9.3% becomes −6.9% (B) or −3.3% (C), still with intervals below 0.
- **Unchanged under every model:**
  - offloading against an always-awake GPU on the light robot, about +13%;
  - offloading on the industrial robot, about 0;
  - the rule against an always-awake GPU, about 0;
  - abandonment differences, which do not depend on time.
- **Retry foresight matters even under A.** If retries cannot be foreseen and the GPU is woken on demand for them,
  offloading beats pre-wake by +4.7% (+1.8, +7.8) under the frozen model. That pre-wake variant puts 11.8% of attempts
  over the 1 s latency limit, so by `objective.md` it is excluded from best-policy claims.

## 1. What the sources say the 12 s and 8 s represent
**The Phase 1 report itself (Table 3.3) is not on file.** We found it in no branch of the repository and in none of
the thesis documents on this machine. The repository only cites it. **Please provide it.** The quotes on file:

| Source | Text |
|---|---|
| `docs/objective.md` (line 19) | "With the current fixed motion time of 12 s per attempt [code: `FIXED_MOTION_TIME_S`], this is the same as a 95th-percentile attempt cycle time of at most 13.0 s." It says nothing about the 8 s travel. |
| `sim/params.py` `TaskParams` | `motion_s` = 12 s, label "code": "FIXED_MOTION_TIME_S; s8 physics run took 10.9-11.9 s per cycle (results/baseline-a1581a4/s8_adaptive_grasp_log.txt)". `travel_s` = 8 s, label "calc": "4 m between pick stations at the 0.5 m/s AGV cruise speed [code]". |
| `scripts/q1_retry_calc.py` (lines 48–49) | `ATTEMPT_S = 12.0  # arm cycle per attempt [Phase 1 Table 3.3]`; `TRAVEL_S = 8.0  # travel per item [Phase 1 Table 3.3]` |
| `docs/phase2/retry_calc.md` | "One item = one travel leg of 8 s plus one arm cycle of 12 s per attempt. Both times come from Phase 1 Table 3.3." |
| `docs/phase2/preregistration.md` | "In the shift model, a successful attempt keeps Phase 1's 12 s [source: Phase 1 Table 3.3]." |
| `sim/shift.py` | "act 12 s arm motion; success drawn from the World … travel to the next pick station after each finished item" |
| Paper draft (`paper_revised.tex`, not in the repository) | "Each attempt costs a fixed 12 s of arm motion plus the perception latency, and the AGV travels 8 s between pick stations along a 100 m aisle with 25 stations." |
| The s8 log cited for the 12 s | Cycle 0 runs from 0.50 s to 12.37 s. It includes `transit` 3.07 → 7.07 s and `return_home` 8.37 → 12.37 s, two 4 s AGV legs between bin A (x = 1.5) and bin B (x = −1.5). The arm accounts for about 3.9 s of it [C]. |

**Reading of the sources:**
- The 12 s is described as the arm motion or arm cycle per attempt. But the simulated cycle it cites is about 3.9 s
  of arm motion plus 8 s of delivery drive.
- The 8 s is described as travel between pick stations, 4 m at 0.5 m/s.
- **Duplication:** the sources describe the station travel and the delivery drive as different legs (station to
  station, against pick bin to drop bin and back). So they do not show that the 8 s station travel duplicates the
  delivery drive.
- **Model C is therefore shown as a reference only.** Whether it applies depends on Table 3.3 and on the station
  layout the owner intends.

## 2. Models [C from M]
Duration vectors by outcome type (success, not lifted, dropped, lost, timeout), in seconds:

| Model | Attempt time | Arm-moving time | Station travel per item |
|---|---|---|---|
| A (frozen, ×2.571) | 12.00, 9.13, 13.56, 13.56, 30.11 | 12.00, 7.03, 9.34, 9.34, 7.93 | 8 s |
| B | **12.67** (4.67 arm + 8 delivery drive), 3.55, 5.27, 5.27, 11.71 | 4.67, 2.73, 3.63, 3.63, 3.08 | 8 s |
| C | as B | as B | 0 |

- **How B is charged:** the delivery drive adds time at background power, with no arm-motion power ("base power
  only"). Failures carry arm time only.
- **Pre-wake under B and C:** the frozen rule hides the wake (3.5 s + 0.5 s sleep entry) in the shortest motion before
  a perception, which is now 3.55 s [M ÷ 2.571]. So every pre-woken perception waits 0.45 s under B and C, by the
  frozen logic.
- **Pre-wake without retry foresight** [A, defined here]: the first attempt is pre-woken as frozen, and every retry
  is woken on demand (the frozen 'ondemand' terms: a 3.5 s wait at awake power). The truth lies between the two
  variants, because a robot can start the wake when it detects a failure, part-way through the retract.

## 3. Headline comparisons (gain in items per shift, 95% interval, objects resampled)

| Comparison | A (frozen) | B | C (reference) |
|---|---|---|---|
| **Camera: corrected e vs pilot setup a, light** (T1) | +14.4% (+6.1, +23.0) | +7.9% (+3.2, +12.7) | +7.8% (+3.5, +12.2) |
| **Camera: e vs a, industrial** (T1) | +14.3% (+6.3, +22.7) | +9.5% (+4.0, +15.0) | +10.1% (+4.5, +15.7) |
| Offload O vs e awake, light (T2) | +13.0% (+9.7, +16.2) | +13.1% (+11.0, +15.1) | +13.3% (+11.7, +14.9) |
| Offload O vs L, light (T2) | +16.2% (+8.0, +24.3) | +8.3% (+3.8, +12.7) | +9.4% (+5.0, +13.7) |
| Offload O vs e, industrial | +0.2% (−2.4, +2.7) | +0.2% (−1.7, +2.1) | +0.5% (−1.2, +2.2) |
| Offload O vs L, industrial | +17.3% (+9.3, +25.2) | +11.0% (+5.7, +16.1) | +12.9% (+7.3, +18.3) |
| **O vs e with pre-wake, light (with retry foresight)** | +2.6% (−0.4, +5.5) | **+5.3% (+3.5, +7.2)** | **+9.2% (+7.7, +10.9)** |
| O vs e with pre-wake, light (no retry foresight) | +4.7% (+1.8, +7.8) | +7.4% (+5.3, +9.7) | +12.6% (+10.2, +15.5) |
| e pre-wake vs e awake, light (with foresight) | +10.2% (+10.1, +10.3) | +7.3% (+6.9, +7.7) | +3.8% (+3.1, +4.3) |
| e pre-wake vs e awake, light (no foresight) | +7.9% (+6.6, +8.9) | +5.3% (+3.8, +6.5) | +0.7% (−1.7, +2.5) |
| Rule (as run) vs e awake, light | −0.1% (−3.0, +2.8) | −0.0% (−1.8, +1.7) | +0.3% (−1.1, +1.7) |
| Rule vs e pre-wake, light (with foresight) | −9.3% (−11.9, −6.7) | −6.9% (−8.5, −5.2) | −3.3% (−4.7, −1.9) |
| Rule vs e pre-wake, light (no foresight) | −7.4% (−10.0, −4.7) | −5.1% (−6.9, −3.0) | −0.4% (−2.4, +2.3) |

- **Abandonment differences** are the same under every model, because they do not depend on time: e vs a −6.5 points,
  O vs e +0.5, O vs L −5.4.
- **Share of attempts over 1 s:** O 0.9%, unchanged. Pre-wake without foresight 11.8% in every model, above the 5%
  needed for the 95th percentile to stay under 1 s.

**Items per shift** (95% interval):

| Policy | A | B | C |
|---|---|---|---|
| Light a-a-a / e-e-e awake | 543 (496–584) / 621 (565–669) | 613 (580–640) / 661 (625–690) | 1,015 / 1,094 |
| Light e-e-e pre-wake (with / without foresight) | 684 (621–738) / 670 (602–728) | 710 (668–743) / 697 (649–734) | 1,135 / 1,102 |
| Light L-L-L / O / rule | 604 / 702 (633–762) / 621 | 690 / 748 (703–783) / 661 | 1,133 / 1,240 / 1,098 |
| Industrial a / e / L / O | 741 / 847 / 723 / 848 | 1,116 / 1,222 / 1,103 / 1,224 | 1,575 / 1,734 / 1,544 / 1,743 |

Every shift ends on the battery, not the clock, in all three models.

## 4. The camera comparison (pilot setup vs corrected)
The data allow it.
- **Data:** the pilot's setup was re-run inside the final experiment as arm a, 2,160 items with per-attempt durations
  and arm-moving times. So no separate pilot data are needed.
- **Durations** are pooled over the four arms, as frozen. A per-arm duration model was not run.
- **Result:** the setup correction's gain roughly halves under B and C (§3), because failures cost much less time than
  successes once the stretch is removed.

## 5. Which thesis conclusions change (`guide_summary.md` numbering; the summary itself is not edited)

| Conclusion | Under B | Under C (reference) |
|---|---|---|
| 1a. Offloading gives 13% more items than on-robot inference with the GPU awake, light (10–16%) | **Holds:** +13.1% (+11.0, +15.1) | Holds: +13.3% |
| 1b. Pre-wake gets about 10% more than an awake GPU | **Smaller:** +7.3% (+6.9, +7.7) | **Smaller:** +3.8% (+3.1, +4.3) |
| 1c. Against pre-wake, offloading adds 2.6%, which can't be told from zero, so "offloading pays mostly because the GPU can sleep" | **Changes:** +5.3% (+3.5, +7.2) beats the 3% bar with an interval above 0. GPU sleep explains about half of the 13%, not most. | **Changes:** +9.2% (+7.7, +10.9) |
| 1d. Industrial: offloading adds nothing measurable | **Holds:** +0.2% (−1.7, +2.1) | Holds |
| 2. The rule loses about 8% to the best fixed choice (light), intervals below 0 | **Smaller, same sign:** against e pre-wake, −6.9% (−8.5, −5.2). The evaluation-half "best fixed" comparison (#29–31) was not rerun. | Smaller: −3.3% (−4.7, −1.9). With no retry foresight it is no different from 0: −0.4% (−2.4, +2.3). |
| 4. Correcting the setup gives about 14% more items | **Changes in size:** +7.9% light, +9.5% industrial. Still above 0 and above 3% as estimates. The confirmatory test (conditional interval, Holm) was not rerun. | +7.8% / +10.1% |
| 3 and 5 (diagnosis; open simulator) | Not time-dependent | — |

**Retry foresight** applies under every model. The frozen pre-wake assumes each retry is predicted 3.5 s ahead.
Without that foresight, conclusion 1c changes even under A, to +4.7% (+1.8, +7.8). But that variant breaks the 1 s
latency limit on 11.8% of attempts.

## 6. Limits
- **What A and B rest on:** both use the frozen per-type medians and the frozen power figures. B's delivery drive is
  the s8 world's 2 × 4 s, and the station layout is not modelled.
- **What was not rerun:** the confirmatory tests' conditional intervals and Holm levels, the rule's evaluation-half
  comparison, and the sensitivities.
- **Pre-wake without foresight** is the pessimistic end, because retries are woken only on demand.
