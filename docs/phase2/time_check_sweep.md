# Time check, reframed: a structural correction and an arm-speed range (POST HOC)

Owner's requests of 2026-12-26 on branch `phase2-time-check`. **Post hoc throughout.** No new trials. Frozen files,
frozen numbers, `thesis_numbers.md` and `guide_summary.md` are unchanged.
- **Code:** `scripts/q11b_model_B_full.py` (the runs), `scripts/q11c_sweep_summary.py` (this table) and
  `scripts/q11d_thesis_numbers_B.py`.
- **Data:** `results/q11-time-check/model_*.json` and `sweep_summary.json`.
- **Labels:** [S] sourced, [M] measured in the frozen trials, [C] calculated, [A] assumed. Intervals are 95%, objects
  resampled, with the frozen seeds and B.

> **Under review (post hoc modelling fix found after this sweep).**
> - **The problem:** at k = 0.64, the frozen pre-wake rule hides the wake in the *shortest* motion of any kind
>   (2.57 s). Every pre-woken perception then waits 1.43 s, and 100% of pre-wake attempts go over 1 s; at every
>   other k the share is 0%.
> - **What is affected:** every k = 0.64 number involving pre-wake or the rule's best fixed choice. That includes
>   the "tie" at the rated maximum, which is not claimed.
> - **What happens next:** a per-attempt timing fix is being rerun, and those numbers will be replaced.

## Summary
- **The record.** Model A (frozen, ×2.571) is the pre-registered record. Recomputed through the same code, it
  equals every frozen value (0 mismatches).
- **The structural correction.**
  - Model A stretches every attempt by 12 s ÷ the median simulated success. That 12 s came from an s8 simulated
    cycle that includes two 4 s delivery legs (`time_check.md` §1), so failed attempts are also charged part of a
    delivery drive.
  - The correction charges the drive (8 s, base power) to successes only.
- **The arm-speed range.**
  - Arm speed is an assumption in both models. The xArm 6's rated maximum joint speed is 180°/s, about 3.1 rad/s
    [S: UFACTORY technical specifications], and the simulator moves at 2 rad/s [code].
  - B(k) multiplies the arm-moving part of every attempt by k = 0.64 (rated maximum), 1 (simulator), 1.5, 2 and
    2.571 (model A's stretch). **No single k is taken as correct.**
- **Holds across the whole range k = 0.64–2.571:**
  - all three confirmatory tests pass (T1-light, T1-industrial, T2-light);
  - offloading against an always-awake GPU stays about +13%;
  - offloading on the industrial robot stays about 0;
  - the rule's threshold θ stays undefined, and on the industrial robot the rule shows no clear difference from the
    best fixed choice;
  - first grasps give about four-fifths of the setup gain (79–81%).
- **Changes with arm speed:**
  - **Setup gain:** +7% to +14% instead of +14%, with the test still passed.
  - **Pre-wake against awake:** +1.3% at the rated maximum, up to about +10.7%.
  - **Offloading against frozen pre-wake:** "can't be told from zero" holds only at k ≥ 1.5. At k ≤ 1 offloading
    gains +5.3% to +11.6%, with intervals above 0.
  - **The light-robot rule against the best fixed choice:** it loses (intervals below 0) at k ≥ 1, but ties at the
    rated maximum (+1.1% to +1.8%, intervals including 0).
- **Retry foresight.** With the cap-compliant retry pre-wake (owner's definition, below), offloading beats pre-wake
  by **+4.3% to +14.3% at every k, model A included** (A: +5.0%, +1.9 to +8.0). The frozen "+2.6%, can't be told from
  zero" rests on the frozen pre-wake's assumption that every retry is foreseen 3.5 s ahead.

## Definitions
**B(k)**, as redefined by the owner before any B(k) result was reported:
- **Attempt time:** per outcome type, (median duration − median moving time) + k × median moving time [M,
  `duration_s` and `moving_s`]. Gripper, settling and timeout waiting are not scaled.
- **Successes** add the 8 s delivery drive at base power. **Failures** carry their arm attempt time only. The 8 s
  station travel is kept.
- **Energy:** arm-motion energy uses k × moving time. All time draws background power.

| Simulated seconds [M] | Duration | Moving | Not scaled |
|---|---|---|---|
| Success | 4.667 | 3.050 | 1.617 |
| Not lifted | 3.550 | 2.733 | 0.817 |
| Dropped or lost | 5.273 | 3.633 | 1.640 |
| Timeout | 11.708 | 3.083 | 8.625 |

| Attempt time (s) [C] | A (frozen) | B(0.64) | B(1) | B(1.5) | B(2) | B(2.571) |
|---|---|---|---|---|---|---|
| Success (B: drive included) | 12.00 | 11.57 | 12.67 | 14.19 | 15.72 | 17.46 |
| Not lifted / dropped / timeout | 9.13 / 13.56 / 30.11 | 2.57 / 3.96 / 10.60 | 3.55 / 5.27 / 11.71 | 4.92 / 7.09 / 13.25 | 6.28 / 8.91 / 14.79 | 7.84 / 10.98 / 16.55 |

**Cap-compliant retry pre-wake** (owner):
- The GPU starts waking before every non-final attempt ends, so a retry never waits beyond the frozen pre-wake rule.
- It sleeps again if the item ends there (success, or the object is lost).
- The wasted wake is charged at awake power: (7 − 1.1 W) × (3.5 s + 0.5 s) per non-final attempt that ends the item.
- No attempt exceeds the 1 s latency limit.

**Model C** (B without the station travel) stays a reference only, until the Phase 1 report's Table 3.3 is on file.
It is not used here.

## Headlines across the arm-speed range
Light robot unless stated. The rule against the best fixed choice is the pre-registered evaluation-half comparison
(8 h, 5 s outages). Bold cells are where the frozen reading changes.
| Headline | A (frozen) | B(k = 0.64) | B(k = 1) | B(k = 1.5) | B(k = 2) | B(k = 2.571) | Frozen reading holds across k? |
|---|---|---|---|---|---|---|---|
| camera fix e vs a, light | +14.4% (+6.1%, +23.0%) pass | +7.1% (+2.8%, +11.5%) pass | +7.9% (+3.2%, +12.7%) pass | +8.9% (+3.7%, +14.2%) pass | +9.7% (+4.1%, +15.4%) pass | +10.5% (+4.5%, +16.7%) pass | yes |
| camera fix e vs a, industrial | +14.3% (+6.3%, +22.7%) pass | +7.0% (+2.7%, +11.4%) pass | +7.9% (+3.1%, +12.6%) pass | +11.6% (+5.0%, +17.8%) pass | +12.7% (+5.6%, +20.1%) pass | +13.6% (+6.0%, +21.5%) pass | yes |
| offload vs awake, light | +13.0% (+9.7%, +16.2%) pass | +13.1% (+11.1%, +14.9%) pass | +13.1% (+11.0%, +15.1%) pass | +13.1% (+11.0%, +15.2%) pass | +13.2% (+10.9%, +15.4%) pass | +13.2% (+10.8%, +15.5%) pass | yes |
| offload vs L, light | +16.2% (+8.0%, +24.3%) | +7.2% (+3.1%, +11.1%) | +8.3% (+3.8%, +12.7%) | +9.7% (+4.7%, +14.5%) | +10.9% (+5.5%, +16.1%) | +12.0% (+6.2%, +17.6%) | yes |
| offload vs awake, industrial | +0.2% (-2.4%, +2.7%) | +0.2% (-1.5%, +1.9%) | +0.2% (-1.6%, +2.0%) | +0.2% (-1.9%, +2.2%) | +0.2% (-2.1%, +2.6%) | +0.2% (-2.2%, +2.7%) | yes |
| offload vs pre-wake (frozen foresight), light | +2.6% (-0.4%, +5.5%) | **+11.6% (+9.6%, +13.6%)** | **+5.3% (+3.5%, +7.2%)** | +2.6% (+0.7%, +4.5%) | +2.4% (+0.4%, +4.4%) | +2.3% (+0.2%, +4.4%) | **no** |
| offload vs pre-wake (cap-compliant retries), light | +5.0% (+1.9%, +8.0%) | +14.3% (+12.3%, +16.3%) | +7.9% (+6.0%, +9.8%) | +5.0% (+3.0%, +6.9%) | +4.6% (+2.5%, +6.7%) | +4.3% (+2.1%, +6.4%) | yes |
| pre-wake (frozen foresight) vs awake, light | +10.2% (+10.1%, +10.3%) | +1.3% (+0.5%, +2.0%) | +7.3% (+6.9%, +7.7%) | +10.2% (+10.0%, +10.4%) | +10.5% (+10.3%, +10.6%) | +10.7% (+10.5%, +10.8%) | yes |
| pre-wake (cap-compliant retries) vs awake, light | +7.7% (+7.6%, +7.7%) | **-1.1% (-1.8%, -0.5%)** | +4.8% (+4.5%, +5.1%) | +7.8% (+7.6%, +7.9%) | +8.2% (+8.1%, +8.2%) | +8.5% (+8.5%, +8.6%) | **no** |
| rule vs best fixed, light, availability 0.5 | -8.7% (-12.2%, -5.7%) | **+1.1% (-0.8%, +2.8%)** | -6.3% (-8.2%, -4.6%) | -8.7% (-10.8%, -6.8%) | -8.9% (-11.2%, -6.9%) | -9.1% (-11.5%, -7.0%) | **no** |
| rule vs best fixed, light, availability 0.75 | -8.1% (-12.2%, -4.5%) | **+1.5% (-0.8%, +3.6%)** | -5.9% (-8.2%, -3.8%) | -8.3% (-10.8%, -6.0%) | -8.5% (-11.2%, -6.0%) | -8.7% (-11.5%, -6.1%) | **no** |
| rule vs best fixed, light, availability 0.95 | -7.6% (-12.4%, -3.4%) | **+1.8% (-0.8%, +4.3%)** | -5.6% (-8.2%, -3.2%) | -7.9% (-10.9%, -5.3%) | -8.1% (-11.3%, -5.3%) | -8.3% (-11.6%, -5.3%) | **no** |
| rule vs best fixed, industrial, availability 0.5 | +0.6% (-3.0%, +3.6%) | +1.2% (-0.7%, +2.9%) | +1.3% (-0.7%, +3.1%) | +0.5% (-1.8%, +2.0%) | +0.7% (-2.5%, +3.4%) | +0.7% (-2.7%, +3.5%) | yes |
| rule vs best fixed, industrial, availability 0.75 | +1.2% (-3.0%, +4.9%) | +1.6% (-0.6%, +3.7%) | +1.8% (-0.7%, +4.0%) | +1.0% (-1.8%, +3.1%) | +1.4% (-2.5%, +4.6%) | +1.3% (-2.7%, +4.7%) | yes |
| rule vs best fixed, industrial, availability 0.95 | +1.8% (-3.1%, +6.1%) | +2.0% (-0.6%, +4.5%) | +2.1% (-0.7%, +4.7%) | +1.4% (-1.9%, +3.9%) | +1.9% (-2.5%, +5.6%) | +1.8% (-2.7%, +5.8%) | yes |

## Confirmatory tests rerun exactly as pre-registered (Holm family of 3; post hoc under B(k))

| Model | T1-light (e vs a) | T1-industrial | T2-light (O vs e and O vs L) |
|---|---|---|---|
| A (frozen) | pass (p < 1e-8, level 0.0042) | pass (level 0.0063) | pass (p = 6e-5, level 0.0125) |
| B(0.64) | pass | pass | pass (p = 7e-4) |
| B(1) | pass | pass | pass (p = 3e-4) |
| B(1.5) | pass | pass | pass (p = 1e-4) |
| B(2) | pass | pass | pass (p = 5e-5) |
| B(2.571) | pass | pass | pass (p = 4e-5) |

T1 passes at every k, and its abandonment change (−6.5 points) does not depend on time. The objects-fixed intervals
for T1 and the Holm-level bounds are in `thesis_numbers_B.md` (rows 1–6).

## The rule's evaluation-half comparison, exactly as pre-registered

| Model | θ (light / industrial) | Best fixed choice on the selection half, light | Industrial |
|---|---|---|---|
| A | undefined / undefined | robot e-L with pre-wake | robot e-L, GPU awake |
| B(0.64) | undefined / undefined | **robot e-L-L, GPU awake** | robot e-L-L, awake |
| B(1) | undefined / undefined | robot e-L-L with pre-wake | robot e-L-L, awake |
| B(1.5) | undefined / undefined | robot e-L with pre-wake | robot e-e, awake |
| B(2), B(2.571) | undefined / undefined | robot e-L with pre-wake | robot e-L, awake |

- **At the rated maximum arm speed, pre-wake stops paying.** It gains only +1.3% over an awake GPU, and the
  cap-compliant version loses 1.1%. So the best fixed choice keeps the GPU awake, which is what the rule does, and
  the two tie.
- **At every slower arm speed,** the best fixed choice uses pre-wake and the rule loses 5.6–9.1%.

## Which thesis conclusions change (`guide_summary.md` numbering; that file is not edited)

| Conclusion | Across k = 0.64–2.571 |
|---|---|
| 1a. Offloading +13% over on-robot inference with the GPU awake, light | **Holds:** +13.1% to +13.2%, every interval above +10.8% |
| 1b. Pre-wake about +10% over an awake GPU | **Depends on arm speed:** +1.3% (k 0.64) to +10.7% (k 2.571), every interval above 0 |
| 1c. Against pre-wake, offloading adds 2.6%, which can't be told from zero, so "offloading pays mostly because the GPU can sleep" | **Depends on arm speed and on retry foresight.** With the frozen pre-wake: +11.6% (k 0.64) and +5.3% (k 1) pass the 3% bar with intervals above 0; +2.3% to +2.6% at k ≥ 1.5 do not. With cap-compliant retries: +4.3% to +14.3% at every k, A included. |
| 1d. Industrial: offloading adds nothing measurable | **Holds:** +0.2%, every interval including 0 |
| 2. The rule loses about 8% to the best fixed choice on the light robot (intervals below 0); no clear difference on the industrial robot; θ undefined | **Light: holds at k ≥ 1 (−5.6% to −9.1%) but not at the rated maximum (+1.1% to +1.8%, intervals including 0). Industrial and θ: hold.** |
| 4. Correcting the setup gives about 14% more items, mostly from first grasps | **Direction and test hold; the size depends on arm speed:** light +7.1% to +10.5%, industrial +7.0% to +13.6%. The four-fifths share holds (79–81%). |
| 3 and 5 | Do not depend on the time model |

## Limits
- **Simulation only.** The arm-speed range scales the simulator's measured moving times, and the joint-speed bound
  is a rated maximum, not a measured cycle.
- **What carries over from the frozen model:** the s8 delivery drive (2 × 4 s), the 8 s station travel, the power
  figures and the per-type medians.
- **Not rerun:** pilot and Phase 1 numbers, which come from other simulators (`thesis_numbers_B.md`).
- **The cap-compliant retry pre-wake** charges the full wasted wake, even when a success is known before the wake
  ends. It is a post hoc variant defined by the owner.
- **Superseded:** the first-definition model B numbers in `time_check.md`, which were shown earlier.
