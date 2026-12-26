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
