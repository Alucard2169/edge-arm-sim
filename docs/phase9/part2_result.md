# Phase 9, Part 2: do the results hold at real-world grasp failure rates?

**Scope.** Follow-on work, outside the frozen thesis.
- **Calculation only:** on the final experiment's existing trial rows. No new trial was run, and no frozen file,
  script, parameter or number was changed.
- **Branch:** `phase9-failure-rates`, from `phase2-time-check` at `ff6c20e`. The owner declared that time model final
  for phase 9. If Phase 1 Table 3.3 shows that the station travel duplicates the delivery drive, phase 9 is rerun.
- **Plan and every dated change:** `docs/phase9/part1_plan.md`.
  - §§8–10 were recorded before any Part 2 output.
  - §§11–15 were requested after the Q1 output was seen, so they are **post hoc**: abandonment flags, the
    GR-ConvNet-only comparison, the mixed-retry bracket, the same-pre-wake rule comparison, and the rule forms.
- **Labels:** [M] measured in the frozen trials, [C] calculated, [A] assumed, [S] sourced.
- **Intervals:** 95%, objects resampled, then placements.
- **Main case:** time model B(1).

## Q2 decision: none (the rule was withdrawn before any Q2 output). Descriptive only.
**Why the owner withdrew it** (§10): REVISIT was unreachable by design.
- The chooser could only stop earlier than the fixed rule.
- The cap allows only about 1 point more abandonment.
- Third-attempt data are missing for 22 of the 24 scoring objects.

**Deciding whether retry choice pays at realistic failure rates needs new trials that record several post-failure
attempts per object.** The existing data have one post-failure attempt per failure state, and no attempt with another
method after a failure.

**What the data show** (light robot, B(1)) [C from M]:
- **The upper bound on any retry choice grows as the mix gets harder.** A perfect retry would gain over the best fixed
  rule within the cap:
  - +0.2% (+0.1, +0.5) at 0.95
  - +3.8% (+1.4, +7.8) at 0.80
  - +19.0% (+2.3, +44.1) at 0.61
  - **This is an upper bound and cannot support REVISIT.**
- **GR-ConvNet's attempt-2 success after a failure falls** from 83.9% at 0.95 to 51.7% at 0.80 and 29.7% (15.0, 68.4)
  at 0.61.
- **Failures cluster on a few objects.**
  - Retry success differs between objects far beyond chance (permutation p < 0.0001).
  - At 0.61, about 4 effective objects supply the post-failure states, against 22.6 effective objects overall.
  - EgadEvalE0 alone (first-grasp success 0.02; 2 of 34 retries succeed) dominates.

![Q2 descriptive](../../results/p9-part2/fig_q2.png)

## Q1: the phase-2 comparisons against target success, at equal abandonment

![Q1 comparisons](../../results/p9-part2/fig_q1.png)

**The reading rule (owner, §11):** a conclusion holds at a target only if its gain at equal abandonment meets its bar.
- **Equal abandonment** means a side above its cap is mixed in time shares with the policy that defines the cap, as
  q4 does, just enough to meet it.
- **The bars:**
  - offloading and pre-wake: at least 3% with a lower limit above 0;
  - "the rule loses": an interval below 0;
  - the industrial nulls: an interval that includes 0.
- **Base case:** 0.80 is θ = 0.10, nearly the unweighted data. At θ = 0, B(1) reproduces `model_B1.json` exactly, and
  every equal-abandonment file reproduces the Q1 gains exactly.
- **Tables:** `results/p9-part2/tables.md` has all four models.

**Pre-wake used by each comparison** (light robot):
- **Industrial robot:** it has no GPU gating, so every industrial comparison runs with the GPU awake.
- **Controller:** every time model uses the q11e controller, so the GPU sleeps only if the gap is at least 4 s.

| Comparison | Pre-wake on each side |
|---|---|
| Offloading vs always awake | O: GPU asleep, woken on demand for an on-robot fallback; e-e-e: GPU always awake |
| Offloading vs GG-CNN2 | O as above; L-L-L: GPU asleep (no on-robot GR-ConvNet) |
| Offloading vs pre-wake, cap-compliant | O as above; e-e-e: cap-compliant pre-wake (speculative wake for retries) |
| Offloading vs pre-wake, retries foreseen | O as above; e-e-e: frozen pre-wake, retries foreseen (best case) |
| Pre-wake vs always awake | e-e-e cap-compliant pre-wake; e-e-e GPU awake |
| Rule vs never-switching on-robot plan (table below; §12) | rule as registered: GPU awake; e-e-e or e-e: frozen pre-wake (best case for the plan) |
| Rule vs e-e-e with the same pre-wake (§14) | MAIN: both cap-compliant. Beside: e-e-e best case (upper bound); both best case; rule as registered |
| Mixed-retry bracket section | rule as registered: GPU awake; e-e-e: frozen pre-wake; edge only: GPU asleep; best fixed: frozen candidates |
| Switching gain (§16) | rule: best cap-compliant form per cell; e-e-e: cap-compliant pre-wake; edge only: GPU asleep, waits for the link |
| Q2 bound and fixed rules | e, e-e, e-e-e: cap-compliant pre-wake (speculative wake only where the policy can still retry) |

**B(1), gain at equal abandonment** (gain before equalising in brackets, where different):

| Comparison | 0.95 | 0.90 | 0.80 (base) | 0.70 | 0.61 |
|---|---|---|---|---|---|
| Offloading vs always awake, light | **+11.4%** (+3.3, +13.9) holds [+12.4%] | +13.2% (+5.3, +14.8) holds | +13.1% (+3.7, +15.1) holds | **+10.1%** (+2.0, +15.1) holds [+12.2%] | **+6.0%** (+1.2, +15.2) holds [+11.2%] |
| Offloading vs GG-CNN2, light | +7.9% holds | +9.6% holds | +8.2% (+3.6, +12.6) holds | **+5.2% (−0.6, +12.3), no clear difference** | **+2.1% (−1.1, +12.3), no clear difference** |
| Offloading vs pre-wake (cap-compliant), light | +4.1% (+1.0, +5.9) holds | +5.3% holds | +5.3% (+1.2, +7.2) holds | +4.0% (+0.4, +7.4) holds | **+2.2% (−0.0, +7.7), no clear difference** |
| Offloading vs pre-wake (retries foreseen), light | +1.7%, below the bar | +2.7%, below the bar | +2.8% (+0.3, +4.6), below the bar | **+2.0% (−0.1, +4.9), no clear difference** | **+1.0% (−0.4, +5.4), no clear difference** |
| Pre-wake (cap-compliant) vs always awake, light | +7.6% holds | +7.6% holds | +7.3% holds | +7.1% holds | +6.9% (+6.4, +7.4) holds |
| *Reference:* rule as registered (GPU awake) vs the never-switching on-robot plan with the frozen pre-wake (best GR-ConvNet-only fixed: robot e-e-e or e-e), light, availability 0.75 | −8.9% loses | −8.3% loses | −8.4% (−10.2, −6.0) loses | −7.9% loses | −7.9% (−10.0, −4.4) loses |
| Offloading vs on-robot, industrial | −0.4%, no clear difference | +0.3% | +0.2% | −0.5% | −0.8% (−1.5, +2.2), no clear difference |
| Rule vs best GR-ConvNet-only fixed, industrial, 0.75 | +0.7%, no clear difference | +1.3% | +1.0% | +1.2% | +0.9% (−1.5, +4.6), no clear difference |
| *Sensitivity:* rule vs best fixed incl. a switch to GG-CNN2, light, 0.75 [†] | −8.9% loses | −8.3% loses | −8.0% (−10.1, −2.6) loses | −9.6% (−13.7, −0.6) loses | −11.2% (−17.0, +0.1), no clear difference |

[†] **Assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured).**

**What holds at every target, under all four time models:**
- **Offloading beats an always-awake GPU** by at least 3% at equal abandonment. Its size falls on hard mixes, to
  +6.0% (+1.2, +15.2) at 0.61 under B(1) and +5.5% under A.
- **Pre-wake beats an always-awake GPU** by +6.6% to +8.7%.
- **The rule as registered loses about 8% to the never-switching on-robot plan on the light robot,** and the loss does
  not grow on harder mixes.
  - The rule as registered keeps the GPU awake. The plan is e-e-e or e-e on the frozen pre-wake, which foresees
    retries, its best case.
  - **This is a GPU-mode effect, not a switching effect.** With the same cap-compliant pre-wake on both sides (the
    main comparison below) there is no clear difference.
- **The industrial nulls hold:** offloading against on-robot inference, and the rule against the best GR-ConvNet-only
  policy. θ_rule stays undefined, so the rule never switches tables.

**What changes, and from which target:**
1. **Offloading vs GG-CNN2:** no clear difference from 0.70 down, under every model.
   - So the pre-registered T2-light two-part test (O beats both e and L) would fail from 0.70 down.
2. **Offloading vs the cap-compliant pre-wake:**
   - The interval reaches 0 at 0.61 under B(1).
   - It reaches 0 at 0.70 under A.
   - Under B(2.571) it is below the bar at 0.95 and 0.70, and reaches 0 at 0.61.
3. **Offloading vs pre-wake with retries foreseen** (already below the bar): the interval includes 0 from 0.70 down.
4. **The sensitivity rule comparison.**
   - **What it shows:** a loss that grows to −11% at 0.61. That growth comes from the e-L and e-L-L plans, which rest
     on the unmeasured GG-CNN2 switch.
   - **At equal abandonment:** its interval reaches 0 at 0.61 under B(1). Under A it already does so at 0.80.
5. **No reading changes sign** except the industrial nulls' point estimates, whose intervals still include 0.

### The rule against e-e-e with the same pre-wake (MAIN rule comparison; owner, §14)
**Both sides use the final time model's cap-compliant pre-wake.** That is a speculative wake for retries, with the GPU
sleeping only if the gap is long enough.
- **The rule's on-robot branch:** a link drop cannot be foreseen. So the GPU is woken before every attempt, offloaded
  ones included, and no on-robot perception waits.
- **e-e-e** never switches, so it needs no mixed-retry assumption. The rule's own edge/robot switches are bracketed
  (a)–(c).
- **Checks:**
  - the pre-wake paths equal the frozen evaluator (within 1e-15);
  - the cap-compliant rule's Monte Carlo agrees within 0.5% at availability 0.5 and 0.95.
- **Latency:** no attempt on either side exceeds 1 s.
- **Results:** `results/p9-part2/q1_prewake.json` and `results/q11-time-check/rule_prewake.json`.

**Main statement.**
- **Setup:** time model B(1), mixed-retry case (a), with (b) and (c) beside it as the bracket.
- **Rule form:** each cell uses the rule's best cap-compliant form at that availability (§15). That is (i), wake before
  every attempt, at 0.5 and 0.75, and (ii), wake on link drop, at 0.95, where (ii) meets the 5% latency cap.
- **Industrial robot:** it has no GPU gating, so both forms run with the GPU awake there.

| Robot | Mix | Availability | Rule form used (its best cap-compliant form) | (a) as modelled | (b) first-attempt rate | (c) lower retry rate |
|---|---|---|---|---|---|---|
| light | base | 0.5 | (i) wake before every attempt; 0.0% over 1 s | +0.9% (−0.4, +2.1) | +2.2% (+0.5, +4.3) | +0.8% (−0.7, +2.0) |
| light | base | 0.75 | (i); 0.0% over 1 s | +1.3% (−0.6, +3.1) | +2.2% (+0.2, +4.2) | +1.3% (−0.8, +3.1) |
| light | base | 0.95 | (ii) wake on link drop; 1.9% over 1 s | +6.7% (+4.1, +9.0) | +6.9% (+4.4, +9.2) | +6.7% (+4.1, +9.0) |
| light | 0.61 | 0.5 | (i); 0.0% over 1 s | +0.5% (−2.2, +3.0) | +6.2% (+0.1, +15.1) | +0.0% (−3.1, +2.6) |
| light | 0.61 | 0.75 | (i); 0.0% over 1 s | +0.7% (−3.3, +4.5) | +4.3% (−1.1, +11.0) | +0.5% (−3.9, +4.2) |
| light | 0.61 | 0.95 | (ii); 1.9% over 1 s | +6.3% (+0.8, +11.3) | +7.1% (+1.6, +12.7) | +6.2% (+0.6, +11.2) |
| industrial | base | 0.5 | no GPU gating (GPU awake) | +0.9% (−0.3, +2.1) | +2.3% (+0.6, +4.3) | +0.8% (−0.6, +2.0) |
| industrial | base | 0.75 | no GPU gating | +1.4% (−0.5, +3.2) | +2.3% (+0.3, +4.3) | +1.4% (−0.6, +3.1) |
| industrial | base | 0.95 | no GPU gating | +1.8% (−0.6, +4.0) | +2.0% (−0.4, +4.2) | +1.8% (−0.6, +4.0) |
| industrial | 0.61 | 0.5 | no GPU gating | +0.6% (−2.1, +3.1) | +6.3% (+0.2, +16.5) | +0.1% (−3.2, +2.7) |
| industrial | 0.61 | 0.75 | no GPU gating | +0.9% (−3.2, +4.6) | +4.4% (−0.9, +12.0) | +0.6% (−3.8, +4.4) |
| industrial | 0.61 | 0.95 | no GPU gating | +1.1% (−4.1, +5.9) | +1.9% (−3.2, +7.2) | +1.1% (−4.2, +5.8) |

**Under the corrected time model and a cap-compliant, never-switching baseline, the rule is not distinguishable from
on-robot e-e-e at availability 0.5 and 0.75.**
- **When it comes out ahead there:** only if a retry after switching method succeeds as often as a first attempt.
  That is case (b), and it is unmeasured.
- **At availability 0.95,** the light robot's best cap-compliant form wakes the GPU only on a link drop, and the rule is
  ahead in every case: +6.7% (+4.1, +9.0) at the base mix and +6.3% (+0.8, +11.3) at 0.61.
  - The rule is then almost always offloading with the GPU asleep.
  - So this is offloading's gain over an on-robot GPU kept ready, not a gain from switching.
  - The industrial robot, with no GPU gating, shows no difference there.
- **The pre-registered result is kept as the record:** the rule against the best fixed policy, about −8%: −8.7%
  (−12.2, −5.7) / −8.1% (−12.2, −4.5) / −7.6% (−12.4, −3.4) at availability 0.5 / 0.75 / 0.95. It was measured against
  a baseline using best-case pre-wake or a GG-CNN2 switch.

**The rule against edge only (waiting for the link), and the switching gain** (owner, §16; B(1); best cap-compliant
rule form per cell as above; `results/p9-part2/q1_switching.json`):
- **Switching gain** is the rule against the better of the two never-switching plans in each cell: cap-compliant e-e-e,
  or edge only waiting for the link.
- **How the better one is chosen:** on the selection half, the one with more items among plans meeting the 1 s latency
  cap.
- **The abandonment cap is not used to choose it.** Edge only fails that cap for the same reason as the rule's own
  fixed twin (GR-ConvNet on the edge loses more objects), and the rule is not held to it. Abandonment is handled by the
  equal-abandonment gain, shown beside it.

| Robot | Mix | Availability | Rule vs edge only, waiting for the link: (a); (b); (c) | Edge only: attempts over 1 s | Better never-switching baseline | **Switching gain**: (a); (b); (c) | Switching gain at equal abandonment, (a) |
|---|---|---|---|---|---|---|---|
| light | base | 0.5 | (a) +6.6% (+5.2, +8.3); (b) +8.0% (+5.9, +11.1); (c) +6.5% (+5.1, +8.0) | 40.2% | cap-compliant e-e-e | **(a) +0.9% (−0.4, +2.1); (b) +2.2% (+0.5, +4.3); (c) +0.8% (−0.7, +2.0)** | +0.9% (−0.4, +2.1) |
| light | base | 0.75 | (a) +0.6% (+0.0, +1.3); (b) +1.5% (+0.4, +3.0); (c) +0.6% (−0.1, +1.2) | 19.7% | cap-compliant e-e-e | **(a) +1.3% (−0.6, +3.1); (b) +2.2% (+0.2, +4.2); (c) +1.3% (−0.8, +3.1)** | +1.3% (−1.2, +3.1) |
| light | base | 0.95 | (a) +0.7% (+0.5, +0.8); (b) +0.8% (+0.6, +1.2); (c) +0.7% (+0.5, +0.8) | 3.9% | edge only, waiting for the link | **(a) +0.7% (+0.5, +0.8); (b) +0.8% (+0.6, +1.2); (c) +0.7% (+0.5, +0.8)** | +0.7% (+0.5, +0.9) |
| light | 0.61 | 0.5 | (a) +9.0% (+5.6, +13.4); (b) +15.2% (+6.3, +27.0); (c) +8.5% (+5.3, +12.2) | 38.7% | cap-compliant e-e-e | **(a) +0.5% (−2.2, +3.0); (b) +6.2% (+0.1, +15.1); (c) +0.0% (−3.1, +2.6)** | +0.5% (−4.5, +3.0) |
| light | 0.61 | 0.75 | (a) +1.4% (+0.1, +3.1); (b) +5.0% (+0.5, +10.8); (c) +1.1% (−0.1, +2.5) | 18.4% | cap-compliant e-e-e | **(a) +0.7% (−3.3, +4.5); (b) +4.3% (−1.1, +11.0); (c) +0.5% (−3.9, +4.2)** | +0.7% (−5.5, +4.5) |
| light | 0.61 | 0.95 | (a) +0.8% (+0.5, +1.1); (b) +1.6% (+0.7, +2.8); (c) +0.7% (+0.5, +1.0) | 3.5% | edge only, waiting for the link | **(a) +0.8% (+0.5, +1.1); (b) +1.6% (+0.7, +2.8); (c) +0.7% (+0.5, +1.0)** | +0.8% (+0.3, +1.2) |
| industrial | base | 0.5 | (a) +12.3% (+10.9, +14.1); (b) +13.8% (+11.5, +17.1); (c) +12.2% (+10.7, +13.9) | 40.4% | cap-compliant e-e-e | **(a) +0.9% (−0.3, +2.1); (b) +2.3% (+0.6, +4.3); (c) +0.8% (−0.6, +2.0)** | +0.9% (−0.3, +2.1) |
| industrial | base | 0.75 | (a) +6.1% (+5.4, +6.9); (b) +6.9% (+5.8, +8.6); (c) +6.0% (+5.3, +6.8) | 19.8% | cap-compliant e-e-e | **(a) +1.4% (−0.5, +3.2); (b) +2.3% (+0.3, +4.3); (c) +1.4% (−0.6, +3.1)** | +1.4% (−0.4, +3.2) |
| industrial | base | 0.95 | (a) +1.2% (+1.1, +1.3); (b) +1.4% (+1.1, +1.7); (c) +1.2% (+1.0, +1.3) | 3.9% | cap-compliant e-e-e | **(a) +1.8% (−0.6, +4.0); (b) +2.0% (−0.4, +4.2); (c) +1.8% (−0.6, +4.0)** | +1.8% (−0.4, +4.0) |
| industrial | 0.61 | 0.5 | (a) +15.4% (+11.4, +19.6); (b) +21.9% (+12.0, +34.0); (c) +14.8% (+11.1, +18.3) | 38.8% | cap-compliant e-e-e | **(a) +0.6% (−2.1, +3.1); (b) +6.3% (+0.2, +16.5); (c) +0.1% (−3.2, +2.7)** | +0.6% (−1.3, +3.1) |
| industrial | 0.61 | 0.75 | (a) +7.3% (+5.5, +9.1); (b) +11.1% (+6.0, +17.0); (c) +7.0% (+5.3, +8.5) | 18.5% | cap-compliant e-e-e | **(a) +0.9% (−3.2, +4.6); (b) +4.4% (−0.9, +12.0); (c) +0.6% (−3.8, +4.4)** | +0.9% (−1.5, +4.6) |
| industrial | 0.61 | 0.95 | (a) +1.4% (+1.0, +1.7); (b) +2.2% (+1.2, +3.3); (c) +1.3% (+0.9, +1.6) | 3.6% | cap-compliant e-e-e | **(a) +1.1% (−4.1, +5.9); (b) +1.9% (−3.2, +7.2); (c) +1.1% (−4.2, +5.8)** | +1.1% (−1.6, +5.9) |

**Only the switching-gain column measures what switching adds.** The rule-vs-e-e-e column at high availability measures
offloading over on-robot execution.
- **Under (a),** the switching gain's interval is above 0 only at availability 0.95 on the light robot: +0.7% (+0.5,
  +0.8) at the base mix and +0.8% (+0.5, +1.1) at 0.61. That is far below the pre-registered 3% bar.
- **Elsewhere under (a) and (c),** the intervals include 0.
- **Only under (b),** the unmeasured optimistic end, does the switching gain reach 3% with an interval above 0: at 0.61,
  availability 0.5, it is +6.2% (light) and +6.3% (industrial).
- **At availability 0.5 and 0.75,** edge only puts 18–40% of its attempts over 1 s, so the better baseline there is
  e-e-e.

**Beside it (B(1), (a), base mix):**

| Comparison | Availability 0.5 | 0.75 | 0.95 |
|---|---|---|---|
| Rule form (i) at every availability vs cap-compliant e-e-e | +0.9% (−0.4, +2.1) | +1.3% (−0.6, +3.1) | +1.7% (−0.8, +3.9) |
| Rule form (i) vs e-e-e at its best case (frozen pre-wake, retries foreseen; UPPER BOUND for e-e-e) | −1.6% (−2.8, −0.4) | −1.1% (−3.0, +0.6) | −0.8% (−3.2, +1.4) |
| Both at their best case (the rule also foreseeing link drops; a reference, not a method) | +2.3% (+1.0, +3.5) | +3.5% (+1.6, +5.3) | +4.5% (+2.0, +6.8) |
| Rule as registered (GPU awake) vs cap-compliant e-e-e | −6.1% | −5.7% | −5.4% |

**Leave-one-object-out:** removing any single object changes no reading of the form (i) comparison, of the e-e-e upper
bound, or on the industrial robot, at the base mix or at 0.61 (B(1), (a), B = 2,000).

### Rule forms (owner, §15; post hoc; NEITHER IS THE PRE-REGISTERED RULE, which keeps the GPU awake)
**The two forms:**
- **(i) Wake before every attempt:** the GPU is woken before every attempt, as above.
- **(ii) Wake at the drop:** the GPU sleeps while offloading and starts the wake when the link drops. So the first
  on-robot attempt after an unforeseen drop may wait. On-robot retries use the cap-compliant pre-wake.
- **Fixed plans:** each competes in its best cap-compliant form: GPU awake, cap-compliant pre-wake, on demand, (i) or
  (ii). The frozen pre-wake that foresees retries is not a candidate.
- **The latency cap:** a form counts only where at most 5% of its attempts exceed 1 s.
- **Checks:** (ii) equals q11e's `sleep_impl` (within 1e-15).
- **Results:** `results/p9-part2/q1_forms.json` and `results/q11-time-check/rule_forms.json`.

| Light robot, B(1) | Availability 0.5 | 0.75 | 0.95 |
|---|---|---|---|
| Attempts over 1 s, (i) / (ii), base | 0.0% / **10.5%** | 0.0% / **7.7%** | 0.0% / 1.9% |
| Rule's best compliant form | (i) | (i) | (ii) |
| Best fixed plan (cap-compliant) | robot e-L-L, cap-compliant pre-wake [†] | the same | the same |
| Rule vs best fixed [†], base | −1.5% (−3.5, +0.3) | −1.1% (−3.5, +1.2) | **+4.2% (+1.3, +6.8)**; at equal abandonment +4.2% (−0.4, +10.3) |
| Rule vs cap-compliant e-e-e, base | +0.9% (−0.4, +2.1) | +1.3% (−0.6, +3.1) | **+6.7% (+4.1, +9.0)** |
| Rule vs best fixed [†], 0.61 | −5.2% (−11.9, +0.9) | −4.9% (−11.9, +1.7) | +0.2% (−7.2, +7.5) |
| Rule vs cap-compliant e-e-e, 0.61 | +0.5% (−2.2, +3.0) | +0.7% (−3.3, +4.5) | **+6.3% (+0.8, +11.3)** |

- **(ii) is not the pre-registered rule.** It counts only at availability 0.95; at 0.5 and 0.75 it breaks the 5% latency
  cap.
- **Where the rule's best form beats the best fixed plan with an interval above 0:** availability 0.95, base mix, light
  robot only.
  - It does so under k = 0.64, 1, 1.5 and 2, brackets (a) and (c), by +3.6% to +4.2%.
  - It does not under A, B(2.571), bracket (b), at 0.61, or on the industrial robot.
- **In every such cell, the gain comes from the cap, not from switching.** The rule's identical fixed twin (offload O x3
  | down e-e-e in form (ii)) was excluded by the abandonment cap on the selection half: 15.5% against a cap of 14.2%.
  The rule is not held to that cap, as frozen.
- **The best fixed plan there switches to GG-CNN2 after a failure** (e-L or e-L-L), so the comparison is sensitivity
  [†].
- **At equal abandonment** the interval includes 0 under B(0.64), B(1) and B(2), and is just above 0 under B(1.5):
  +5.9% (+0.1, +12.2).
- **Against cap-compliant e-e-e,** form (ii) at availability 0.95 gains +6.7% (base) and +6.3% (0.61). This is
  offloading's gain over a sleeping on-robot GPU, as in the "offloading vs pre-wake" rows. At 0.95 the link is almost
  always up, so the rule mostly offloads.

### Check of the phase 2 "+4%, 1.9% over 1 s at availability 0.95" figure
- **Where it comes from:** `time_check_sweep.md`; row N7 of `thesis_numbers_B.md`. It is the implementable rule
  against the best fixed plan including implementable baselines, light robot, 8 h, 5 s outages.
- **Time model:** reported under every model.

  | Model | Gain (95% interval) |
  |---|---|
  | A | +4.3% (−1.1, +9.1) |
  | B(0.64) | +4.3% (+1.6, +6.8) |
  | B(1) | +4.3% (+1.4, +6.9) |
  | B(1.5) | +3.9% (+0.5, +6.9) |
  | B(2) | +3.8% (+0.1, +6.9) |
  | B(2.571) | +3.6% (−0.2, +7.0) |

- **Pre-wake:**
  - The rule's GPU sleeps while offloading and wakes at the drop.
  - Its on-robot retries used the frozen pre-wake with retries foreseen, not the cap-compliant one.
  - The best fixed plan, robot e-L-L or e-L, also used the frozen pre-wake and switches to GG-CNN2.
- **Interval:** yes, objects resampled, B = 2,000, evaluation half. 1.9% of the rule's attempts were over 1 s, against
  0.0% for the best fixed plan.
- **The same caveat:** the identical fixed twin was excluded by the abandonment cap (15.6% against 14.2%).

### Abandonment flags (owner, §11)
**O vs e on the light robot** (cap = e + 1 point, from the main run's bootstrap). The industrial robot is the same,
because abandonment does not depend on time.

| Target | O abandoned | e abandoned | Cap | O's excess over the cap (95%) | Share mixed with e to meet the cap (point) | Does the earlier flip hold? |
|---|---|---|---|---|---|---|
| 0.95 | 4.2% | 3.1% | 4.1% | +0.08 pt (−1.75, +2.04) | 7% | **not established** |
| 0.90 | 6.7% | 6.4% | 7.4% | −0.72 pt (−2.56, +1.08) | 0 | no flip |
| 0.80 | 14.5% | 14.0% | 15.0% | −0.51 pt (−2.71, +1.73) | 0 | no flip |
| 0.70 | 23.7% | 22.5% | 23.5% | +0.18 pt (−2.57, +3.02) | 15% | **not established** |
| 0.61 | 32.4% | 30.6% | 31.6% | +0.77 pt (−2.54, +4.11) | 44% | **not established** |

- **No flip holds with its interval.** None of the earlier "abandonment guard fails" flips is established: every
  excess interval includes 0.
- **The same is true of O vs pre-wake,** which has the same abandonment.
- **The conclusions above use the equal-abandonment gain anyway.**
- **The best fixed plans that switch to GG-CNN2** sit at or just above their cap at the base under A: 15.3% against
  15.1%.

**What drives O's extra abandonment** [M, weighted per item, each arm's own rows]:
- **The cause is objects lost at the first attempt.**
  - O loses 4.0% against e's 2.8% at 0.95, and 16.6% against 14.6% at 0.61.
  - O runs GR-ConvNet on the edge from a JPEG frame, so its grasps differ from e's; the same-scene first-attempt
    outcomes agree only 82.3% of the time.
- **It is not GG-CNN2 fallback.** O falls back to on-robot GR-ConvNet when the link is down.
- **It is not exhausted retries.** The share abandoned after three failures differs by 0.0–0.9 points.
- **Objects contributing most:** EgadEvalD2, EgadEvalD6 and YcbBanana at 0.95; EgadEvalB0, EgadEvalG2 and
  YcbScissors at 0.61.

### Mixed retries: one assumption, bracketed (owner, §13)
**Modelling assumption** (it also applies to the frozen rule evaluation):
- A mixed retry is a retry by a different method or location than the failed attempt: edge after on-robot, on-robot
  after edge, or GG-CNN2 after GR-ConvNet.
- The model gives it the retrying method's own retry rate.
- **No trial ran a mixed retry, so this is unmeasured.**

**The bracket**, applied to every policy that can mix, with selection and θ re-done:
- (a) as modelled;
- (b) the retrying method's first-attempt rate;
- (c) the lower of the two methods' retry rates.

**What the bracket tests: the edge/robot switches.** For GG-CNN2 after a GR-ConvNet failure it is no two-sided test.
- **At the base mix and at 0.95–0.80,** GG-CNN2's own attempt-2 retry rate is already the lower one (0.477 against
  0.525 at the base) [M]. So (c) equals (a) at the step that e-L and e-L-L use, and (b) only raises it.
- **At 0.70 and 0.61,** GR-ConvNet's retry rate is the lower one (0.297 against 0.335 at 0.61), so (c) does lower it
  there.
- **Consequence:** the plans that switch to GG-CNN2 after a failure (e-L, e-L-L) stay sensitivity only, labelled
  **"assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured)"**.

**Checks:**
- Under (a) the extended chain equals the frozen evaluator to 7e-15, and reproduces every model file's rule
  comparison exactly.
- "Edge only" waits at the station for the link, using phase 8's wait structure with the frozen link's remaining
  outage (mean 5 s). Its Monte Carlo agrees within 0.5%.
- Results: `results/q11-time-check/mixed_retry_bracket.json` and `results/p9-part2/q1_bracket.json`.

**Reference only: the rule as registered (GPU awake) against the never-switching on-robot plan on the frozen pre-wake.**
The main rule comparison is the same-pre-wake one above.
- **At the base mix:** the rule loses to it under (a), (b) and (c), at every availability and under every time model.
  The losses run from −5.6% to −8.9%, and every interval is below 0.
- **At 0.61:** the loss holds under (a) and (c). Under (b), the optimistic end for the rule's own switches, there is no
  clear difference:
  - at availability 0.5 and 0.75, under all four models;
  - under A, also at 0.95: −6.4% (−13.6, +0.7);
  - under A at availability 0.5, the point estimate turns positive: +1.1% (−8.6, +14.2).

**Light robot, B(1): the rule against three plans, under (a) / (b) / (c)**, at availability 0.5 / 0.95:

| Mix | vs robot e-e-e with the frozen pre-wake (never switches; reference) | vs edge only, waiting for the link (never switches) | *Sensitivity:* vs best fixed re-chosen, which may switch to GG-CNN2 (e-L, e-L-L) [†] |
|---|---|---|---|
| Base | (a) −8.4 / −7.6; (b) −7.1 / −7.5; (c) −8.4 / −7.7. All intervals below 0. | (a) −0.7 (−2.1, +0.8) / −10.7; (b) +0.6 (−1.5, +3.5) / −10.5; (c) −0.8 / −10.7. Edge only puts 40% / 4% of attempts over 1 s. | (a) −8.3 / −7.6; (b) −9.2 / −9.6; (c) −8.4 / −7.6. All intervals below 0. |
| 0.61 | (a) −8.1 / −7.7, below 0; **(b) −3.0 (−8.9, +5.9) / −7.0 (−11.9, −2.0)**; (c) −8.6 / −7.8, below 0. | (a) +1.9 (−1.6, +6.3) / −10.5; (b) +7.7 (−1.0, +19.1) / −9.8; (c) +1.5 / −10.6. Over 1 s as above. | (a) −11.4 / −11.0; (b) −13.7 / −17.3; (c) −9.8 / −9.1. All intervals below 0. |

[†] **Assumes GG-CNN2 after a GR-ConvNet failure performs as after its own failures (unmeasured).** The bracket does
not test that assumption two-sidedly (see above).

**Against edge only, waiting for the link:**
- The rule is not distinguishable from it at availability 0.5 under any bracket, and loses at 0.75 and 0.95.
- But edge only breaks the 1 s latency limit at 0.5 and 0.75 (40% and 20% of attempts over 1 s), and meets it only at
  0.95 (3.9–4.0%).

**Industrial robot:**
- **Against robot e-e-e (never switches):** no clear difference under (a) and (c).
  - **Under (b) the rule gains:** at the base at availability 0.5 and 0.75, and at 0.61 at availability 0.5.
  - **Under A at availability 0.5:** +3.8% (+1.0, +7.2) at the base and +10.4% (+0.9, +23.5) at 0.61.
  - This is the one industrial reading the bracket changes.
- **Against edge only:** the rule gains at every availability.
- **Sensitivity [†]:** against the best fixed plan, no clear difference under (a), (b) and (c), at both mixes.

**For the thesis** (`phase2-time-check` `03c92be`, `thesis_numbers_B.md`; no frozen file edited):
- **What the frozen −8% compares against:** the frozen "best fixed policy" behind the rule's loss (rows 29 and 31) is
  robot e-L [prewake] on the light robot and robot e-L [awake] on the industrial robot. Both switch to GG-CNN2, so those
  rows are labelled sensitivity [†].
- **The file now leads with the main statement** above: B(1), case (a), both robots, base mix and 0.61, each
  availability, with the form used in each cell and (b) and (c) beside it (rows N41–N43 and N47–N49).
  - It includes the rule against edge only and the switching-gain column.
  - Its 0.61 values are copied from phase 9 with their provenance.
- **Also in the file:**
  - rule form (i) at every availability (N29–N31);
  - e-e-e's upper bound (N32–N34);
  - the rule forms (N36–N49), stated not to be the pre-registered rule;
  - which pre-wake every row uses.
- **Kept for reference:** the GPU-awake comparisons (N9–N13), −5.6% to −9.2%.

## Clustering check [C from M]
| Target | Attempt-2 success after a first failure | Attempt-3 success after two failures | Items reaching attempt 2 |
|---|---|---|---|
| 0.95 | 83.9% (70.5, 93.6) | 33.4% (0.1, 82.2) | 2.2% (1.3, 3.7) |
| 0.90 | 75.7% (64.5, 86.0) | 35.4% (5.4, 65.6) | 4.4% (3.1, 6.2) |
| 0.80 | 51.7% (35.5, 73.5) | 18.1% (4.6, 47.5) | 10.4% (6.5, 15.4) |
| 0.70 | 37.1% (21.0, 70.0) | 11.6% (2.1, 45.6) | 17.6% (8.5, 27.8) |
| 0.61 | 29.7% (15.0, 68.4) | 9.0% (1.3, 45.2) | 24.4% (9.8, 38.1) |

**Compared with Sanders et al. (CASE 2020) [S]:**
- **What their 27% measures:** the Dex-Net 4.0 Markov policy's average per-pick reliability on 12 objects that fail
  repeatedly. **It is not a retry success after a failure.**
- **So the match is loose.** Our 0.61 value (29.7%) is close in number, but it measures a different thing.
- **Nothing was tuned to match it.**

**How uneven the retry success is:**
- **Homogeneity across 37 objects** (219 states): permutation p < 0.0001.
- **Hard objects also retry worse:** Spearman +0.51 between first-attempt and attempt-2 success, over 25 objects.
- **State-weighted spread of attempt-2 success:**
  - **Percentiles (10th / 50th / 90th):** 0.50 / 1.00 / 1.00 at 0.95 and 0.06 / 0.17 / 0.85 at 0.61.
  - **States on objects with success ≤ 0.27:** 0% at 0.95, 27% at 0.80, 56% at 0.61.

## Effective object counts [C]
| Target | θ | Effective objects (of 48) | Effective objects supplying post-failure states | Top-5 objects' share of those states |
|---|---|---|---|---|
| 0.95 | −15.23 | 18.6 | 21.8 | 34% |
| 0.90 | −5.47 | 35.9 | 30.1 | 24% |
| 0.80 | +0.10 | 48.0 | 15.2 | 47% |
| 0.70 | +1.79 | 37.1 | 6.3 | 70% |
| 0.61 | +2.74 | 22.6 | **4.1** | **80%** |

- **Every target is reliable by the plan's rule.**
- **But the retry part rests on about 4–6 effective objects at 0.70 and 0.61.**

## Leave-one-object-out (B(1); owner, §8 item 4)
**Method:** at each target each object was left out, θ re-solved on the other 47, and every Q1 reading recomputed.
- **Screen:** B = 2,000, all 240 cases, using the equal-abandonment readings.
- **Rechecks:** the 15 offloading or pre-wake cases whose category changed were rechecked at B = 50,000.
- **Rule rows:** these use B = 2,000 in the main run as well, so their screen result is final.
- **Not rechecked:** near-boundary cases without a change. The screen's Monte Carlo error is about ±0.2 points.
- **The same-pre-wake main rule comparison** had its own leave-one-out (above): no reading changes at the base mix or
  at 0.61.

**Changes that survive** (`results/p9-part2/summary.json`):

| Target | Reading (full data) | Object whose removal changes it | Reading without it |
|---|---|---|---|
| 0.61 | Offloading vs cap-compliant pre-wake: +2.2% (−0.0, +7.7), no clear difference | EgadEvalB0, YcbScissors | holds: +4.4% (+0.1, +8.3); +3.3% (+0.0, +8.2) |
| 0.61 | the same | EgadEvalG0, EgadEvalG2 | gain below the bar: +2.6% (+0.0, +8.2); +2.9% (+0.0, +8.1) |
| 0.70 | Offloading vs cap-compliant pre-wake: holds, +4.0% (+0.4, +7.4) | EgadEvalE0 | gain below the bar: +2.2% (+0.0, +7.5) |
| 0.70 | Offloading vs pre-wake, retries foreseen: no clear difference | EgadEvalB0 | gain below the bar: +2.9% (+0.0, +5.4) |
| 0.80 | Offloading vs pre-wake, retries foreseen: gain below the bar, +2.8% | EgadEvalB0 | holds: +3.1% (+0.6, +4.9) |
| 0.61 | Reference rule (GPU awake) vs never-switching plan, availability 0.75 / 0.95: loses | EgadEvalG0 | no clear difference: −6.4% (−12.6, +0.3) / −6.1% (−12.5, +1.4) |
| 0.90 | Industrial: rule vs best GR-ConvNet-only plan: no clear difference, lower limit −0.1 | 14–18 of the 48 objects (by availability), each alone | a small gain, +0.9% to +2.0%, lower limits +0.0 to +0.4 |
| 0.95 | the same, lower limit −0.2 to −0.3 | YcbBanana | a small gain, lower limit +0.0 |

**Reading:**
- **Every surviving change sits on an interval end within about 0.4 points of 0 or of the 3% bar.**
- **None reverses a sign.**
- **The headline readings do not depend on any single object:**
  - offloading against an always-awake GPU;
  - pre-wake against an always-awake GPU;
  - offloading against GG-CNN2 from 0.70 down;
  - the industrial offloading null;
  - the same-pre-wake rule comparison.
- **Most fragile:** offloading against the cap-compliant pre-wake at 0.61, which sits exactly on the boundary.
- **The GG-CNN2 sensitivity rows also change with single objects at 0.61 and 0.70.** Their equal-abandonment intervals
  end near 0 there. They are sensitivity only.

## Limits
- **Harder items, not a worse robot.** The tilt changes only which objects are common.
  - It cannot create failure types the simulator never produces. In SHOPPER, heavy, bulky or incompatible items
    caused 36% of failed picks [S, preprint].
- **The cost of a failed attempt** comes from the simulator. No source reports it.
- **Mixed retries are unmeasured.** The bracket covers that assumption, but its ends are assumptions too, not
  measurements.
- **Weights from the same data.** The weights come from measured first-grasp success.
- **Few objects at hard targets.** Hard-target retry numbers rest on few effective objects.
- **The edge-only plan's wait** uses the frozen two-state link's remaining outage, not a measured one.
- **The cap-compliant rule wakes the GPU before every attempt** because a drop cannot be foreseen. A robot with a
  better link predictor would sit between that and the best case.
- **The GPU powers and the 3.5 s wake** come from forum posts (sim/params.py); phase 2 varied them.
- **Simulation only.**
- **Q1 is sensitivity only,** with no Holm correction. The leave-one-out check ran at B(1) only.

## Sources (venues checked 2026-12-26)
**Published**
- **Sanders, Danielczuk, Mahler, Tanwani, Goldberg,** "Non-Markov Policies to Reduce Sequential Failures in Robot Bin
  Picking", IEEE CASE 2020. Pre-2021, flagged as older. Full text read.
  - **86.8%:** 76 failures in 576 picks.
  - **27%:** per-pick reliability on 12 sequential-failure objects.
  - **107%:** the gain in mean picks per hour, on 50 physical heaps.
- **Mahler et al.,** "Learning ambidextrous robot grasping policies", Science Robotics 4(26), 2019. Pre-2021, flagged.
  Only the project overview was read.
  - "reliability greater than 95%", bins of up to 25 novel objects.

**Preprint**
- **Huang, Cheng et al.,** "SHOPPER", arXiv:2504.12512v2. The arXiv page says "submitted to IROS 2025", and the project
  page's BibTeX says ICRA 2026; neither was confirmed.
  - "335 distinct pick attempts, with a 61% success rate".

## Files
- **Phase 9 scripts:**
  - `p9_q1.py`: Q1 and the θ = 0 validation;
  - `p9_q1_aband.py`: abandonment, equal-abandonment gains, the GR-ConvNet-only comparison, leave-one-out and the
    selection check (30 of 30 match the frozen function);
  - `p9_q1_bracket.py`: the mixed-retry bracket;
  - `p9_q2.py`: descriptive Q2;
  - `p9_report.py`: tables and figures.
- **Results:** `results/p9-part2/` (`q1/`, `q1_aband/`, `q1_bracket.json`, `q2/q2.json`, `tables.md`,
  `summary.json`, the figures).
- **Thesis-side additions** (`phase2-time-check`):
  - `scripts/q11f_rule_gr_convnet_only.py` and `scripts/q11g_mixed_retry_bracket.py`, the latter cherry-picked into
    phase 9;
  - `results/q11-time-check/rule_gr_convnet_only.json` and `mixed_retry_bracket.json`;
  - `docs/phase2/thesis_numbers_B.md`, regenerated (rows N9–N28 and the assumption).
