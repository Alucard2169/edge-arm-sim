# Corrected retry calculation (Step 1)

All numbers are **[calc]** from `scripts/q1_retry_calc.py` (output `results/q1-retry-calc/`). The inputs are **[measured]** in Phase 1: `results/p1-2-final-ceffbec/trials.csv`, YCB, uncompressed, 120 scenes (6 objects × 20 placements), each scene run once by both networks with the same placement and depth noise.

## Model

- One item = one travel leg of 8 s plus one arm cycle of 12 s per attempt. Both times come from Phase 1 Table 3.3. Perception latency (≤ 0.1 s) is ignored, so attempt times are equal.
- Items per hour = 3600 · S / (8 + 12 · A), where S is the probability the item is delivered and A is the expected number of attempts per item.
- A policy is a sequence of networks, one per attempt (H = GR-ConvNet, L = GG-CNN2). Its length is its attempt cap. An item not delivered within the cap is **abandoned**, and abandonment = 1 − S.
- No energy, battery or channel. This is a time-only proxy, not the shift simulator.

Three retry models:
- **iid:** every attempt is a fresh draw at the pooled rate (H 0.767, L 0.658). This is Phase 1's shift model.
- **object:** attempts are independent given the object, using per-object rates. For H: 1.00, 0.25, 0.95, 0.90, 0.70, 0.80.
- **repeat:** the scene is unchanged after a failure, and each network's outcome on it is fixed. Retrying a network that failed fails again; switching gives the other network's outcome on the same scene. Paired counts: both succeed 68, H only 24, L only 11, both fail 17.

## Selected results (travel 8 s)

| Policy | Retry model | Delivered S | Abandoned | Attempts A | Items/hour |
|---|---|---|---|---|---|
| HHH | iid | 0.987 | 0.013 | 1.288 | 151.6 |
| HHH | object | 0.924 | 0.076 | 1.351 | 137.4 |
| HHH | repeat | 0.767 | 0.233 | 1.467 | 107.8 |
| H (cap 1) | any | 0.767 | 0.233 | 1.000 | 138.0 |
| HL (cap 2) | repeat | 0.858 | 0.142 | 1.233 | 135.5 |
| HLH (cap 3) | repeat | 0.858 | 0.142 | 1.375 | 126.1 |
| LHL (cap 3) | repeat | 0.858 | 0.142 | 1.483 | 119.8 |

## Where the earlier figures came from

**"−29%"** = HHH under **repeat** against HHH under **iid**, travel 8 s: 107.8 / 151.6 − 1 = −28.9%. It is the gap between Phase 1's iid model and the opposite extreme where every failure repeats. Without travel the gap is −31.8%. Independence given the object alone gives −9.4% (−10.8% without travel).

**"+26%"** = HL **with a 2-attempt cap** against HHH **with a 3-attempt cap**, both under repeat: 135.5 / 107.8 − 1 = +25.7%. **This figure was wrong as a measure of switching.** It mixes two effects:
1. Switching networks after a failure.
2. Dropping a third attempt that can never succeed under exact repeats.

Giving up after one attempt (H, cap 1) alone is already +28.0% over HHH, with the same abandonment (23.3%). The comparison should use equal caps.

**Equal caps (3), exact repeats:**
- HLH against HHH: +17.0% items/hour with 8 s travel; +19.4% without travel.
- LHL against HHH: +11.1% with travel; +10.7% without.
- Delivered items alone (S): 0.858 / 0.767 = +12.0%.

Your 12% to 19% therefore corresponds to the delivered-items ratio (or the L-first order) at the low end and HLH without travel at the high end. With the Phase 1 travel time, switching under equal caps and exact repeats is **+17.0%** (H first) or **+11.1%** (L first).

All switching gains above are **on-robot**. Under the new pilot question they do not count as offloading gains.

## Equivalence margin derived here (used in the pre-registration)

δ is the deviation of post-failure success (same model, attempts 2 and 3) from its first-attempt rate that changes items per hour of the always-same-model policy (cap 3) by 3%:

| Model | First-attempt rate | δ (lower side) | δ (upper side) |
|---|---|---|---|
| H | 0.767 | 0.118 | 0.152 |
| L | 0.658 | 0.071 | 0.079 |

Proposed margins: **δ_H = 0.11** (confirmatory) and **δ_L = 0.07** (secondary).

## Battery-limited version (owner, item 7)

All numbers are **[calc]** from `scripts/q1_retry_calc.py`, output `results/q1-retry-calc/battery_limited.csv`.

**Model.**
- Items per 8 h shift = S × min(8 h / time per item, usable energy / energy per item).
- Energy terms are Phase 1's closed form (`scripts/closed_form.py`): per attempt (P_bg + P_gpu)(L + m) + P_move·m + P_inc·L; per item of travel (P_bg + P_gpu) × 8 s. Parameters come from `sim/params.py`:
  - industrial: 5.28 MJ usable; base 125.4 W + arm idle 8.4 W + compute standby 4.04 W; arm motion +191.6 W
  - light: 0.78 MJ; base 43.2 W; add-on GPU 7 W awake / 1.1 W asleep
- Simplification: on the light robot, a policy that uses H keeps the GPU awake all shift. The pilot's shift simulator models wake and sleep properly.
- Failed attempts take a motion time m_fail of 12 s, or 6 s as a sensitivity, with motion energy scaled to match.

**Both robots end the shift by battery depletion.** Under HHH with independent retries, the battery lasts 5.6 h (industrial) and 4.3 h (light).

| Robot | Policy, retry model | Delivered | Energy per item | Items per shift (m_fail 12 s) | Items per shift (m_fail 6 s) |
|---|---|---|---|---|---|
| Industrial | HHH, independent | 0.987 | 6.21 kJ | 839 | 928 |
| Industrial | HHH, independent given object | 0.924 | 6.46 kJ | 755 | 868 |
| Industrial | HHH, exact repeats | 0.767 | 6.92 kJ | 585 | 731 |
| Industrial | H (cap 1), exact repeats | 0.767 | 5.07 kJ | 799 | 878 |
| Industrial | HLH, exact repeats | 0.858 | 6.56 kJ | 691 | 819 |
| Industrial | LHL, exact repeats | 0.858 | 6.98 kJ | 650 | 790 |
| Light | HHH, independent | 0.987 | 1.18 kJ | 649 | 703 |
| Light | HHH, exact repeats | 0.767 | 1.29 kJ | 462 | 552 |
| Light | H (cap 1), exact repeats | 0.767 | 1.01 kJ | 592 | 636 |
| Light | HLH, exact repeats | 0.858 | 1.23 kJ | 541 | 619 |

**The comparisons, now battery-limited:**

| Comparison | Industrial (12 s / 6 s) | Light (12 s / 6 s) | Time-only (12 s) |
|---|---|---|---|
| HHH, exact repeats vs independent retries | −30.3% / −21.2% | −28.9% / −21.5% | −28.9% |
| HHH, independent given object vs independent | −10.1% / −6.4% | −9.4% / −6.4% | −9.4% |
| HLH vs HHH, exact repeats, equal caps | +18.2% / +12.0% | +17.0% / +12.0% | +17.0% |
| LHL vs HHH, exact repeats, equal caps | +11.1% / +8.0% | +11.2% / +8.8% | +11.1% |
| H (cap 1) vs HHH, exact repeats | +36.5% / +20.2% | +28.1% / +15.2% | +28.0% |

**What changes.** The conclusions of the time-only model hold when the battery binds. Charging failed attempts only 6 s, as an abort at the lift would, shrinks every retry effect by **21–46% of its size**. The smallest reduction is LHL on the light robot (+11.2% → +8.8%); the largest is giving up at once on the light robot (+28.1% → +15.2%). Under battery limits, giving up at once gains even more on the industrial robot (+36.5%), because a failed attempt costs arm-motion energy. This is why the 1-point abandonment guardrail against HHH is needed.
