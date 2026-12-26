# Time check, reframed: a structural correction and an arm-speed range (POST HOC)

Owner's requests of 2026-12-26 on branch `phase2-time-check`. **Post hoc throughout.** No new trials. Frozen files,
frozen numbers, `thesis_numbers.md` and `guide_summary.md` are unchanged.
- **Code:** `scripts/q11b_model_B_full.py` (the runs), `scripts/q11e_prewake_fix.py` (the pre-wake controller and
  the link-drop wake), `scripts/q11c_sweep_summary.py` (the tables) and `scripts/q11d_thesis_numbers_B.py`.
- **Data:** `results/q11-time-check/model_*.json`.
- **Labels:** [S] sourced, [M] measured in the frozen trials, [C] calculated, [A] assumed. Intervals are 95%, objects
  resampled, with the frozen seeds and B.

> **Superseded.** An earlier version of this sweep used the frozen pre-wake timing (`results/q11-time-check/frozen_prewake_timing/`,
> pushed in commits 4d518c4 and a764279). Its k = 0.64 and k = 1 pre-wake numbers, and the "tie" between the rule and
> the best fixed choice at k = 0.64, were artefacts of that timing rule and are replaced here. So are the
> first-definition model B numbers in `time_check.md`.

## Summary
- **The record.** Model A (frozen, ×2.571) is the pre-registered record. Recomputed through the same code, it
  equals every frozen value (0 mismatches).
- **The structural correction.** Model A stretches every attempt to an s8 cycle whose 12 s includes two 4 s delivery
  legs, so failed attempts are charged part of a delivery drive. The correction charges the drive (8 s, base power)
  to successes only.
- **The arm-speed range.** The xArm 6's rated maximum joint speed is 180°/s, about 3.1 rad/s [S: UFACTORY technical
  specifications], and the simulator moves at 2 rad/s. B(k) multiplies arm-moving time by k = 0.64, 1, 1.5, 2 and
  2.571. **No single k is taken as correct.**
- **A post hoc modelling fix to pre-wake timing.**
  - **The problem:** the frozen model gave every pre-woken perception the wait of the shortest motion of any kind.
    At k = 0.64 that put 100% of pre-wake attempts over 1 s.
  - **The fix:** a sleep-only-if-worthwhile controller (definitions below), under which no perception waits.
  - **The checks:** k = 2.571 reproduces the earlier results exactly (0 mismatches), and so does k = 2. k = 1.5
    differs only in the 2 s sleep-entry sensitivity, where the 5.5 s sleep-wake cycle no longer fits a 4.9 s failed
    attempt.
- **With the fix, every headline's frozen reading holds across k = 0.64–2.571:**
  - all three confirmatory tests pass;
  - offloading against an awake GPU is about +13%;
  - pre-wake against awake is +9.9% to +10.7%;
  - against pre-wake with retries foreseen, offloading gives a small further gain of +2.3% to +2.9%, every
    interval above zero, below the pre-registered 3% bar;
  - the rule as registered loses 7.6% to 9.1% to the best fixed choice;
  - the industrial robot shows no clear difference from offloading or from the rule;
  - first grasps give 79–81% of the setup gain;
  - θ stays undefined.
- **Only the size of the setup gain moves:** +7.1% to +10.5% on the light robot and +7.0% to +13.6% on the
  industrial robot, against the frozen +14%.
- **Retry foresight still matters.**
  - With the cap-compliant (speculative) retry pre-wake, offloading beats pre-wake by +4.3% to +5.6%, with intervals
    above 0 at every k, model A included (+5.0%, +1.9 to +8.0).
  - So the frozen "+2.6%, can't be told from zero" rests on pre-wake foreseeing every retry.
- **Link-drop foresight** (owner):
  - **The ideal rule is a reference only.** It offloads when the link is up and pre-wakes GR-ConvNet when it is
    down, foreseeing every drop 3.5 s ahead.
  - **The implementable rule** sleeps the GPU while offloading and wakes it when the link drops. It equals the
    implementable outage-fallback baseline, because θ is undefined so the rule never switches.
  - **Against the best fixed choice** (re-chosen including implementable baselines), the implementable rule gains
    +0.7% to +1.0% at availability 0.5 and +2.1% to +2.5% at 0.75. But it puts 10% and 7.6% of attempts over 1 s,
    above the 5% limit.
  - **At availability 0.95** it gains +3.6% to +4.3% (1.9% over 1 s). Its intervals are above 0 for k = 0.64–2 and
    include 0 under A and k = 2.571.
  - **This is not a gain from switching.** The identical fixed policy was excluded by the pre-registered
    abandonment cap on the selection half (15.6% against a cap of 14.2%), while the rule is not held to that cap.
- **No radio-map variant.** The link is a two-state Markov process in time, not tied to position.
- **D7 is not covered here.** It belongs to phase 8 (the `phase8-open-sources` worktree) and was not touched.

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

**Pre-wake controller** (post hoc modelling fix; owner's definition), for every policy that sleeps the GPU between
on-robot GR-ConvNet perceptions:
- **The sleep decision:** after a perception, the GPU sleeps only if the time until the next possible perception is
  at least sleep entry + wake (0.5 + 3.5 = 4 s), and it then wakes in time. Otherwise it stays awake, and the gap is
  charged at idle-awake power. No perception waits.
- **First attempts:** the gap is the travel (and drive) before them, at least 8 s.
- **Retries:** the gap is the failed attempt's duration.
- **Speculative wake** keeps its wasted wake: (7 − 1.1 W) × 4 s per non-final attempt that ends the item.

**Implementable link-drop wake** (owner), for the rule's local branch and the outage-fallback baselines:
- **The setup:** the GPU sleeps while the robot offloads. The robot sees a link drop when it happens and starts the
  wake then.
- **The wait:** an on-robot perception that follows an offloaded one waits max(0, 3.5 s − time since the drop). The
  wait is averaged over when the drop fell, given the link was up at the offloaded perception and down at the next.
  Under the frozen link (availability A, mean outage 5 s), the mean wait is about 1.0–1.1 s, and 41–44% of these
  perceptions exceed 1 s [C].
- **Between on-robot perceptions,** the controller applies.

**Ideal-rule reference** (frozen meaning): the same tables, with every on-robot perception foreseen 3.5 s ahead.
It is not a method, and it does not decide anything.

**Model C** (B without the station travel) stays a reference only, until the Phase 1 report's Table 3.3 is on file.
It is not used here.

## Results across the arm-speed range
Light robot unless stated. "Rule vs best fixed" in the first table is the pre-registered evaluation-half comparison
(8 h, 5 s outages). Bold cells mark where the frozen reading changes. With the controller, none do.
| Headline | A (frozen) | B(k = 0.64) | B(k = 1) | B(k = 1.5) | B(k = 2) | B(k = 2.571) | Frozen reading holds across k? |
|---|---|---|---|---|---|---|---|
| camera fix e vs a, light | +14.4% (+6.1%, +23.0%) pass | +7.1% (+2.8%, +11.5%) pass | +7.9% (+3.2%, +12.7%) pass | +8.9% (+3.7%, +14.2%) pass | +9.7% (+4.1%, +15.4%) pass | +10.5% (+4.5%, +16.7%) pass | yes |
| camera fix e vs a, industrial | +14.3% (+6.3%, +22.7%) pass | +7.0% (+2.7%, +11.4%) pass | +7.9% (+3.1%, +12.6%) pass | +11.6% (+5.0%, +17.8%) pass | +12.7% (+5.6%, +20.1%) pass | +13.6% (+6.0%, +21.5%) pass | yes |
| offload vs awake, light | +13.0% (+9.7%, +16.2%) pass | +13.1% (+11.1%, +14.9%) pass | +13.1% (+11.0%, +15.1%) pass | +13.1% (+11.0%, +15.2%) pass | +13.2% (+10.9%, +15.4%) pass | +13.2% (+10.8%, +15.5%) pass | yes |
| offload vs L, light | +16.2% (+8.0%, +24.3%) | +7.2% (+3.1%, +11.1%) | +8.3% (+3.8%, +12.7%) | +9.7% (+4.7%, +14.5%) | +10.9% (+5.5%, +16.1%) | +12.0% (+6.2%, +17.6%) | yes |
| offload vs awake, industrial | +0.2% (-2.4%, +2.7%) | +0.2% (-1.5%, +1.9%) | +0.2% (-1.6%, +2.0%) | +0.2% (-1.9%, +2.2%) | +0.2% (-2.1%, +2.6%) | +0.2% (-2.2%, +2.7%) | yes |
| offload vs pre-wake (frozen foresight), light | +2.6% (-0.4%, +5.5%) | +2.9% (+1.1%, +4.6%) | +2.8% (+1.0%, +4.6%) | +2.6% (+0.7%, +4.5%) | +2.4% (+0.4%, +4.4%) | +2.3% (+0.2%, +4.4%) | yes |
| offload vs pre-wake (cap-compliant retries), light | +5.0% (+1.9%, +8.0%) | +5.6% (+3.8%, +7.4%) | +5.3% (+3.4%, +7.2%) | +5.0% (+3.0%, +6.9%) | +4.6% (+2.5%, +6.7%) | +4.3% (+2.1%, +6.4%) | yes |
| pre-wake (frozen foresight) vs awake, light | +10.2% (+10.1%, +10.3%) | +9.9% (+9.7%, +10.0%) | +10.0% (+9.8%, +10.2%) | +10.2% (+10.0%, +10.4%) | +10.5% (+10.3%, +10.6%) | +10.7% (+10.5%, +10.8%) | yes |
| pre-wake (cap-compliant retries) vs awake, light | +7.7% (+7.6%, +7.7%) | +7.1% (+6.9%, +7.2%) | +7.4% (+7.2%, +7.5%) | +7.8% (+7.6%, +7.9%) | +8.2% (+8.1%, +8.2%) | +8.5% (+8.5%, +8.6%) | yes |
| rule vs best fixed, light, availability 0.5 | -8.7% (-12.2%, -5.7%) | -8.2% (-9.9%, -6.7%) | -8.3% (-10.1%, -6.6%) | -8.7% (-10.8%, -6.8%) | -8.9% (-11.2%, -6.9%) | -9.1% (-11.5%, -7.0%) | yes |
| rule vs best fixed, light, availability 0.75 | -8.1% (-12.2%, -4.5%) | -7.9% (-9.9%, -6.0%) | -7.9% (-10.1%, -5.9%) | -8.3% (-10.8%, -6.0%) | -8.5% (-11.2%, -6.0%) | -8.7% (-11.5%, -6.1%) | yes |
| rule vs best fixed, light, availability 0.95 | -7.6% (-12.4%, -3.4%) | -7.6% (-10.0%, -5.4%) | -7.6% (-10.1%, -5.3%) | -7.9% (-10.9%, -5.3%) | -8.1% (-11.3%, -5.3%) | -8.3% (-11.6%, -5.3%) | yes |
| rule vs best fixed, industrial, availability 0.5 | +0.6% (-3.0%, +3.6%) | +1.2% (-0.7%, +2.9%) | +1.3% (-0.7%, +3.1%) | +0.5% (-1.8%, +2.0%) | +0.7% (-2.5%, +3.4%) | +0.7% (-2.7%, +3.5%) | yes |
| rule vs best fixed, industrial, availability 0.75 | +1.2% (-3.0%, +4.9%) | +1.6% (-0.6%, +3.7%) | +1.8% (-0.7%, +4.0%) | +1.0% (-1.8%, +3.1%) | +1.4% (-2.5%, +4.6%) | +1.3% (-2.7%, +4.7%) | yes |
| rule vs best fixed, industrial, availability 0.95 | +1.8% (-3.1%, +6.1%) | +2.0% (-0.6%, +4.5%) | +2.1% (-0.7%, +4.7%) | +1.4% (-1.9%, +3.9%) | +1.9% (-2.5%, +5.6%) | +1.8% (-2.7%, +5.8%) | yes |

| Share of attempts over 1 s (limit 5%) | A (frozen) | B(k = 0.64) | B(k = 1) | B(k = 1.5) | B(k = 2) | B(k = 2.571) |
|---|---|---|---|---|---|---|
| e with pre-wake (frozen foresight) | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| e with cap-compliant (speculative) retries | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| O (offload; e with on-demand wake when the link is down) | 0.9% | 0.9% | 0.9% | 0.9% | 0.9% | 0.9% |

| Policy, light robot (pooled rates) | A (frozen) | B(k = 0.64) | B(k = 1) | B(k = 1.5) | B(k = 2) | B(k = 2.571) |
|---|---|---|---|---|---|---|
| a-a-a awake | 543 items; 0.0% over 1 s | 658 items; 0.0% over 1 s | 613 items; 0.0% over 1 s | 559 items; 0.0% over 1 s | 514 items; 0.0% over 1 s | 471 items; 0.0% over 1 s |
| e-e-e awake | 621 items; 0.0% over 1 s | 705 items; 0.0% over 1 s | 661 items; 0.0% over 1 s | 609 items; 0.0% over 1 s | 564 items; 0.0% over 1 s | 520 items; 0.0% over 1 s |
| e-e-e pre-wake | 684 items; 0.0% over 1 s | 775 items; 0.0% over 1 s | 727 items; 0.0% over 1 s | 671 items; 0.0% over 1 s | 623 items; 0.0% over 1 s | 576 items; 0.0% over 1 s |
| e-e-e speculative | 669 items; 0.0% over 1 s | 755 items; 0.0% over 1 s | 710 items; 0.0% over 1 s | 656 items; 0.0% over 1 s | 610 items; 0.0% over 1 s | 565 items; 0.0% over 1 s |
| L-L-L | 604 items; 0.0% over 1 s | 744 items; 0.0% over 1 s | 690 items; 0.0% over 1 s | 628 items; 0.0% over 1 s | 576 items; 0.0% over 1 s | 526 items; 0.0% over 1 s |
| O (on-demand e when down) | 702 items; 0.9% over 1 s | 797 items; 0.9% over 1 s | 748 items; 0.9% over 1 s | 689 items; 0.9% over 1 s | 638 items; 0.9% over 1 s | 589 items; 0.9% over 1 s |
| rule as registered (O up, e awake down) | 621 items; 0.0% over 1 s | 705 items; 0.0% over 1 s | 661 items; 0.0% over 1 s | 609 items; 0.0% over 1 s | 564 items; 0.0% over 1 s | 520 items; 0.0% over 1 s |
| ideal-rule reference (O up, e pre-wake down, drops foreseen 3.5 s ahead) | 703 items; 0.0% over 1 s | 799 items; 0.0% over 1 s | 749 items; 0.0% over 1 s | 690 items; 0.0% over 1 s | 639 items; 0.0% over 1 s | 590 items; 0.0% over 1 s |
| rule / outage-fallback baseline, implementable (O up, e down, GPU sleeps, wake starts at an unforeseen drop) | 703 items; 0.4% over 1 s | 798 items; 0.4% over 1 s | 749 items; 0.4% over 1 s | 689 items; 0.4% over 1 s | 639 items; 0.4% over 1 s | 589 items; 0.4% over 1 s |

| Rule vs best fixed, light, evaluation half (8 h, 5 s outages) | A (frozen) | B(k = 0.64) | B(k = 1) | B(k = 1.5) | B(k = 2) | B(k = 2.571) |
|---|---|---|---|---|---|---|
| rule as registered (GPU awake) vs frozen-candidate best fixed, availability 0.5 | -8.7% (-12.2%, -5.7%) | -8.2% (-9.9%, -6.7%) | -8.3% (-10.1%, -6.6%) | -8.7% (-10.8%, -6.8%) | -8.9% (-11.2%, -6.9%) | -9.1% (-11.5%, -7.0%) |
| rule as registered (GPU awake) vs frozen-candidate best fixed, availability 0.75 | -8.1% (-12.2%, -4.5%) | -7.9% (-9.9%, -6.0%) | -7.9% (-10.1%, -5.9%) | -8.3% (-10.8%, -6.0%) | -8.5% (-11.2%, -6.0%) | -8.7% (-11.5%, -6.1%) |
| rule as registered (GPU awake) vs frozen-candidate best fixed, availability 0.95 | -7.6% (-12.4%, -3.4%) | -7.6% (-10.0%, -5.4%) | -7.6% (-10.1%, -5.3%) | -7.9% (-10.9%, -5.3%) | -8.1% (-11.3%, -5.3%) | -8.3% (-11.6%, -5.3%) |
| **implementable rule** (GPU sleeps, wake at an unforeseen drop) vs best fixed incl. implementable baselines, availability 0.5 | +0.7% (-3.2%, +4.1%) | +0.9% (-1.1%, +2.7%) | +1.0% (-1.2%, +2.9%) | +0.8% (-1.7%, +2.9%) | +0.7% (-1.9%, +3.0%) | +0.7% (-2.1%, +3.1%) |
| **implementable rule** (GPU sleeps, wake at an unforeseen drop) vs best fixed incl. implementable baselines, availability 0.75 | +2.4% (-2.2%, +6.5%) | +2.5% (+0.1%, +4.6%) | +2.5% (+0.0%, +4.8%) | +2.3% (-0.7%, +4.9%) | +2.2% (-1.0%, +4.9%) | +2.1% (-1.2%, +5.0%) |
| **implementable rule** (GPU sleeps, wake at an unforeseen drop) vs best fixed incl. implementable baselines, availability 0.95 | +4.3% (-1.1%, +9.1%) | +4.3% (+1.6%, +6.8%) | +4.3% (+1.4%, +6.9%) | +3.9% (+0.5%, +6.9%) | +3.8% (+0.1%, +6.9%) | +3.6% (-0.2%, +7.0%) |
| ideal-rule reference (drops foreseen; not a method) vs the same best fixed, availability 0.5 | +2.0% (-1.9%, +5.4%) | +2.4% (+0.4%, +4.2%) | +2.4% (+0.3%, +4.3%) | +2.1% (-0.4%, +4.2%) | +1.9% (-0.7%, +4.1%) | +1.8% (-1.0%, +4.1%) |
| ideal-rule reference (drops foreseen; not a method) vs the same best fixed, availability 0.75 | +3.4% (-1.3%, +7.5%) | +3.6% (+1.3%, +5.8%) | +3.6% (+1.1%, +5.9%) | +3.2% (+0.3%, +5.8%) | +3.1% (-0.0%, +5.8%) | +2.9% (-0.4%, +5.8%) |
| ideal-rule reference (drops foreseen; not a method) vs the same best fixed, availability 0.95 | +4.5% (-0.9%, +9.3%) | +4.6% (+1.9%, +7.1%) | +4.6% (+1.7%, +7.2%) | +4.2% (+0.8%, +7.2%) | +4.0% (+0.3%, +7.2%) | +3.8% (+0.0%, +7.2%) |
| over 1 s: implementable rule / best fixed, availability 0.5 | 10.1% / 0.0% | 10.5% / 0.0% | 10.4% / 0.0% | 10.2% / 0.0% | 10.1% / 0.0% | 10.1% / 0.0% |
| over 1 s: implementable rule / best fixed, availability 0.75 | 7.5% / 0.0% | 7.7% / 0.0% | 7.7% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% | 7.6% / 0.0% |
| over 1 s: implementable rule / best fixed, availability 0.95 | 1.9% / 0.0% | 1.9% / 0.0% | 1.9% / 0.0% | 1.9% / 0.0% | 1.9% / 0.0% | 1.9% / 0.0% |
| best fixed (incl. implementable baselines), availability 0.5 / 0.95 | robot e-L [prewake] / robot e-L [prewake] | robot e-L-L [prewake] / robot e-L-L [prewake] | robot e-L-L [prewake] / robot e-L-L [prewake] | robot e-L [prewake] / robot e-L [prewake] | robot e-L [prewake] / robot e-L [prewake] | robot e-L [prewake] / robot e-L [prewake] |
| industrial: implementable rule vs best fixed, availability 0.5 | +0.6% (-3.0%, +3.6%) | +1.2% (-0.7%, +2.9%) | +1.3% (-0.7%, +3.1%) | +0.5% (-1.8%, +2.0%) | +0.7% (-2.5%, +3.4%) | +0.7% (-2.7%, +3.5%) |
| industrial: implementable rule vs best fixed, availability 0.75 | +1.2% (-3.0%, +4.9%) | +1.6% (-0.6%, +3.7%) | +1.8% (-0.7%, +4.0%) | +1.0% (-1.8%, +3.1%) | +1.4% (-2.5%, +4.6%) | +1.3% (-2.7%, +4.7%) |
| industrial: implementable rule vs best fixed, availability 0.95 | +1.8% (-3.1%, +6.1%) | +2.0% (-0.6%, +4.5%) | +2.1% (-0.7%, +4.7%) | +1.4% (-1.9%, +3.9%) | +1.9% (-2.5%, +5.6%) | +1.8% (-2.7%, +5.8%) |

## Confirmatory tests rerun exactly as pre-registered (Holm family of 3; post hoc under B(k), with the controller)

| Model | T1-light (e vs a) | T1-industrial | T2-light (O vs e and O vs L) |
|---|---|---|---|
| A (frozen) | pass (p < 1e-8, level 0.0042) | pass (level 0.0063) | pass (p = 6e-5, level 0.0125) |
| B(0.64) | pass | pass | pass (p = 7e-4) |
| B(1) | pass | pass | pass (p = 3e-4) |
| B(1.5) | pass | pass | pass (p = 1e-4) |
| B(2) | pass | pass | pass (p = 5e-5) |
| B(2.571) | pass | pass | pass (p = 4e-5) |

- **θ** is undefined on both robots at every k.
- **Best fixed choice** (pre-registered selection on the selection half), light robot: robot e-L-L with pre-wake at
  k = 0.64 and 1, and robot e-L with pre-wake otherwise.

## Which thesis conclusions change (`guide_summary.md` numbering; that file is not edited)

| Conclusion | Across k = 0.64–2.571, with the pre-wake controller |
|---|---|
| 1a. Offloading +13% over on-robot inference with the GPU awake, light | **Holds:** +13.1% to +13.2% |
| 1b. Pre-wake about +10% over an awake GPU | **Holds:** +9.9% to +10.7% |
| 1c. Against pre-wake, offloading adds 2.6% (−0.4 to +5.5), which can't be told from zero (pre-registered record) | **Against pre-wake with retries foreseen:** a small further gain, about 2–3% (+2.3% to +2.9%), every interval above zero, below the pre-registered 3% bar. **Changes if retries cannot be foreseen:** with the cap-compliant retry pre-wake, offloading gains +4.3% to +5.6%, with intervals above 0 at every k, model A included. |
| 1d. Industrial: offloading adds nothing measurable | **Holds:** +0.2% |
| 2. The rule loses about 8% to the best fixed choice (light); no clear difference (industrial); θ undefined | **Holds for the rule as registered:** light −7.6% to −9.1% with intervals below 0; industrial intervals include 0; θ undefined. The implementable rule (post hoc) is reported separately above. Where it stays within the latency limit, its "gain" comes from the abandonment cap, not from switching. |
| 4. Correcting the setup gives about 14% more items, mostly from first grasps | **Test and direction hold; size +7% to +14%** (light +7.1% to +10.5%, industrial +7.0% to +13.6%); the first-grasp share is 79–81% |
| 3 and 5 | Do not depend on the time model |

## Limits
- **Simulation only.** The arm-speed range scales the simulator's measured moving times. The joint-speed bound is a
  rated maximum, not a measured cycle.
- **The controller and the link-drop wake are post hoc models.**
  - Retries use the failed attempt's whole duration as the gap.
  - The speculative variant charges its full wasted wake.
  - The drop wake is averaged under the frozen Markov link.
- **Not rerun:** pilot and Phase 1 numbers, which come from other simulators (`thesis_numbers_B.md`).
- **The implementable rule** is compared on the evaluation half against a best fixed choice made on the selection
  half, as pre-registered. Its fixed twin's exclusion by the cap is a feature of that split.
