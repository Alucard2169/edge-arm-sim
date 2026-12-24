# Headroom check for direction (i): adaptive against fixed offloading rules

**EXPLORATORY, post hoc.** 2026-12-24.
- **Inputs:** no grasp trial and no third-party code; the pilot's measured retry tree, unchanged, and the light robot's shift-model figures.
- **Files:** script `scripts/q4_headroom.py`; output `results/q4-headroom/`, with every scenario in `summary.csv`.

**Answer.** Wherever the link is up at least half the time, even the upper limit adds **less than 3%** over the best fixed rule:
- **Main results (abandonment cap applied):** at most +2.2% across 72 of 96 scenarios; median +0.2%.
- **Without the cap (sensitivity only):** less than 3% in all 96 scenarios; at most +2.2%, median 0.0%.

Larger headroom appears in one situation only: the abandonment cap binds for offload rules, and a fixed rule can meet it only by keeping the GPU awake.
- **When:** the link is up 25% of the time on battery-limited 8 h shifts with awake power of 7 W or more (6 scenarios).
- **How much:** +5.9% to +20.6%.
- **Out of sample:** it shrinks to +2.1% to +2.4%, and to +0.7% to +1.2% at equal abandonment.

**Rules compared.**
- **Fixed rule:** "offload GR-ConvNet when the link is up, one on-robot policy when it is down". There are 588 such rules: 7 offload sequences × 42 on-robot sequences × 2 GPU settings (sleep after use, or stay awake).
- **Adaptive rule:** a mix of tables over attempt history × link × GPU state. It is chosen by a linear programme over time shares, subject to battery, shift, the latency limit (≤5% of attempts over 1 s) and the abandonment cap. Candidate tables are all fixed rules plus every table that is optimal for some multipliers. It knows link and GPU state, the mean outage, and battery and time left. Its options when the link is down: GG-CNN2, wake the GPU for GR-ConvNet, wait for the link, or give up.
- **Upper limit:** the Lagrangian dual bound over energy, latency and abandonment (λ, κ, μ ≥ 0). The best mix found agrees with it to within 0.1 point in the median, so the bound is tight.

**Guardrail.** Every rule may abandon at most HHH's share plus 1 point. The cap is enforced when choosing, through the linear programme's constraint. That is equivalent to a penalty μ per abandoned item, raised until the cap holds.
- **Selection half:** HHH abandons 19.4%, so the cap is 20.4%.
- **Evaluation half:** HHH abandons 18.3%, so the cap is 19.3%. The rules chosen on the selection half meet this cap in 44 of 96 scenarios (fixed) and 24 of 96 (adaptive).
- **Fresh seeds:** HHH abandons 18.1–18.4%. Of the six checked scenarios, the fixed rule meets the cap in 3 and the adaptive rule in 2.
- **Scenarios where no rule meets the caps** are listed in `summary.csv`, for example the congested link. The cap was not relaxed.

| Base 43.2 W, awake 7 W, outage 5 s | Best fixed (evaluation half): items / abandoned / J per item | Upper limit (best mix): items / abandoned / J per item | Upper-limit gain (dual) | Out of sample: adaptive vs fixed [95%] | At equal abandonment |
|---|---|---|---|---|---|
| 8 h (ends by battery), link 25% | 577 / 19.2% / 1,349 | 585 / 19.3% / 1,330 | +1.4% (+1.5%) | +2.3% [+0.9, +3.9]; **both rules break the evaluation-half cap** (fixed 21.8%, adaptive 22.6%, cap 19.3%) | +1.2% |
| 8 h, link 50% | 610 / 18.7% / 1,274 | 617 / 19.3% / 1,261 | +1.0% (+1.8%) | −0.2% [−0.8, +0.4] | −0.2% |
| 8 h, link 75% | 642 / 19.2% / 1,210 | 645 / 19.3% / 1,206 | +0.4% (+0.4%) | −0.1% [−0.6, +0.3] | −0.1% |
| 8 h, link 95% | 665 / 18.7% / 1,170 | 665 / 19.3% / 1,170 | +0.0% (+0.0%) | −0.0% [−0.1, +0.1] | −0.0% |
| 4 h (ends by time), links 25–95% | 536–548 / 18.4–19.2% / 1,318–1,349 | 537–549 / 19.3% | +0.0% to +0.2% | −0.2% to +0.2%, all intervals include 0 | −0.5% to −0.0% |
| *Largest:* base 30 W, awake 12 W, 8 h, link 25% | 689 / 19.2% / 1,129 (keeps the GPU awake) | 831 / 19.3% / 936 (3 tables) | **+20.5%** (+20.9%) | +2.3% [+0.9, +3.9]; **both rules break the evaluation-half cap** (fixed 21.8%, adaptive 22.6%, cap 19.3%) | +1.2% |
| *Largest out of sample:* awake 12 W, 4 h, outage 120 s, link 50% | 530 / 19.0% / 1,468 | 540 / 19.3% / 1,439 | +2.0% | +5.7% [+1.2, +10.6]; both rules break the evaluation-half cap | +5.7% |

**Out of sample** (rules chosen on the selection half, tested on the evaluation half):
- **Where the cap is met out of sample:**

| Rule | Meets the evaluation-half cap | Meets the cap on fresh seeds (6 checks) |
|---|---|---|
| Fixed | 44 of 96 scenarios | 3 of 6 |
| Adaptive | 24 of 96 scenarios | 2 of 6 |

- **Every out-of-sample gain of +2% or more breaks the cap:** in each such scenario, both rules break the evaluation-half cap. The +2.3% above becomes +1.2% at equal abandonment.
- The median gain is +0.0%.
- No 95% interval lies above 3%.
- Six Monte Carlo checks on 40 fresh shift seeds give −0.1% to +0.7%, and agree with the model to within 1%.

**Where offloading should lose.** These inputs are assumptions with no data behind them [A].
- **Congested link [A]** (1.5 s uploads): no offload rule meets the latency limit. The best rule is on-robot H-H-L with the GPU awake.
- **Stronger compression costing O 10 points [A]:** no offload rule meets the caps.
- **200 J per upload [A]:** fixed offloading loses to on-robot by 5% on 8 h shifts.
- **Slow link [A] or 50 J per upload [A]:** offloading still wins over on-robot, by +1.3% to +14.9%.
- **Upper limit over the better of fixed offloading and on-robot:** at most +2.7%, except with 5-point compression on 8 h shifts: +4.5% at 50% link and +10.5% at 95%. There, no fixed offload rule meets the abandonment cap, and a mix meets it on average.

**Scenario coverage.**
- Shifts of 8 h end by battery (48 of 48). Shifts of 4 h end by time in 42 of 48; the other 6 end by battery, all with 43.2 W base draw and 12 W awake power.
- Inputs covered: awake power 3.5 / 7 / 12 W; base draw 30 W (Pohland et al.) and 43.2 W; outages 5 s and 120 s [A].

**Model checks.**
- **Leak:** the 1e-7 leak has no effect; 1e-6 and 1e-8 give identical numbers in 3 scenarios.
- **Frozen simulator:** the model reproduces it to within −0.8% to +0.2% for O|H-Hm20, L-L-L and H-H-H.
- **Earlier uncapped run:** kept as a sensitivity in `results/q4-headroom-uncapped/`, with the script version that produced it. Its 2-table rule and coarse bound were superseded.

**Against Phase 1.**
- **Same answer:** F11's map-based rule is near the ceiling, and F12 found at most +0.3% headroom with good coverage. Here, once offloading is on, adapting adds little beyond the right fixed fallback; the best fixed rule is usually O, then GG-CNN2 when the link is down, with the GPU asleep.
- **What's new:**
  - the measured retry tree, instead of independent retries
  - outages in time, with wait and give-up actions
  - the abandonment guardrail. The only large headroom appears there, from mixing rules to meet a service cap cheaply.
  - explicit loss cases
  - out-of-sample and fresh-seed checks

**Literature.** Ijaz et al., RE&PQJ 24(5), 2026, is added to `docs/phase2/lit_table.md`. It minimises fleet battery energy per mission with offloading, compression, transmit power and CPU frequency, under deadlines. It models no grasp success or retries, no sleeping GPU, and no items per charge.
