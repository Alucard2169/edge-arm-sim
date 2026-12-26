# Phase 8, Part 2: when does an ideal adaptive policy beat the best fixed policy by 5%?

Branch `phase8-open-sources` (from `phase8-offload-regime`, from `phase2-c1-pilot` b386214). This is calculation
only. No frozen result, script, parameter or number was changed. Written 2026-12-26.

Labels:
- **[C]** calculated here (every Part 2 output is [C]);
- **[A]** assumed;
- **[S-pub]** peer-reviewed or accepted;
- **[S-pre]** preprint;
- **[S-ds]** datasheet;
- **[M]** measured in our simulation;
- **NR** not reported;
- **POST HOC** added after Part 2 output was seen; never decides.

## Decision: NOT WORTH PURSUING (rule as committed in part1 §9, with the owner's clarification in §13)

![gain vs workload](../../results/phase8/fig_gain_vs_workload.png)

`results/phase8/fig_gain_vs_workload.png` (.pdf):
- **Coloured lines** are the frozen 19.2 kbit payload [M] at the 3GPP-model 5th-percentile rate (8.45 Mbps), the frozen
  10 Mbps [A], and the median rate (42.25 Mbps).
- **The grey line** is the largest gain over every payload (19.2 kbit to 20 Mbit) and rate (2 to 200 Mbps) in the grid.
- **Vertical marks** are reference only: GR-ConvNet today [A]; GR-ConvNet from the Pagoda model [C, S-pre]; MLPerf
  ResNet-50 and RetinaNet [C from MLPerf measurements].

**Why:**
1. **No threshold exists for either robot as modelled.**
   - The grid covers:
     - on-robot energy per call 0.5–600 J, plus 0.01–0.47 J for the plot;
     - payload 19.2 kbit–20 Mbit;
     - upload 2–200 Mbps;
     - perception from once per attempt to continuous.
   - Under the 1 s cap, the ideal adaptive policy never beats the best fixed policy by even 2% [C]:
     - largest gain: **0.69%** on the light robot and **0.79%** on the industrial robot;
     - 0 of 864 slices (robot × payload × rate × duty) reach 2%, 5% or 10%.
2. **So no workload can be past the threshold, whatever its unreported values.**
   - The decision does not depend on the NR energies, payloads or inference counts.
   - On D3's bound test the gain stays under 1% at every energy from the lowest computed (0.01 J at 19.2 kbit;
     0.5 J for every payload and rate) up to each workload's [C] upper bound. The bounds are E3GNet 2.5 J,
     GraspNet 7.3 J, HGGD 8.4 J and π0.5 on Orin 26.4 J; Cosmos-Policy on Orin is about 154 J (2.56 s × 60 W).
     All of them lie inside the grid.
   - It holds on both latency lines: t = E ÷ 23 W (main) and t = E ÷ 53 W (module maximum).
   - This is why the outcome is NOT WORTH PURSUING rather than UNCLEAR.
3. **No sourced manipulation workload can be placed anyway:**
   - E3GNet, GraspNet and HGGD: energy and payload NR.
   - π0.5, GR00T N1.6, OpenVLA(-OFT), Cosmos-Policy and π0: energy per call, payload or calls per episode NR.
   - GR-ConvNet today: [A].
   - MLPerf models are reference marks only (§13).
4. **The pre-registered sensitivities stay below 5% at both robots:**
   - GPU awake/asleep power × wake time: ≤ 0.41%;
   - link availability down to A = 0.5: ≤ 3.7%;
   - edge latency t ÷ 7.3: ≤ 0.79%;
   - module-maximum latency: ≤ 0.70%;
   - no cap (sensitivity only): ≤ 0.22%.
5. **5% is reached only outside the two robots or outside the committed design:**
   - the robot-power sweep at a hypothetical 10–20 W base (§4), where no sourced manipulation robot sits;
   - the POST HOC run without GG-CNN2 (§6).
   - Neither decides under the rule.

**No follow-on experiment is proposed** (the brief asks for one only if WORTH PURSUING).

## 1. What computes what
- **Shift model:** a q10b renewal-reward chain. Its pieces are `scripts/q10b_final_analysis.py` (`robot_costs`,
  `link_up_next`, `gpu_base`, `perception_terms`, `attempt_cost`, `evaluate`), all frozen and imported, not copied.
  - `scripts/p8_engine.py` (`attempt_cost8`, `Tables.evaluate`) extends the per-attempt cost with the workload,
    upload rate, perception duty and GPU modes "spec" and "hold" (part1 §1).
  - At frozen inputs it reproduces q10b exactly (max relative difference 0.0, 98 policies; `engine_check.json`).
  - It reproduces the frozen Phase 2 numbers: light 543 / 621 / 685 / 604 / 702, industrial 741 / 847 / 723 / 848
    items (`reuse_check.json`).
- **Ideal adaptive bound:** `p8_engine.ideal_lp`, an LP over state-action time shares.
  - Its constraints: 8 h, battery, flow balance, and the 1 s cap (≤ 5% of calls over 1 s).
  - Without the cap it equals the Phase I fluid bound (`sim/experiment.py: fluid_regime`) over all 1,728
    deterministic tables to 2e-16 (three checks, `engine_check.json`).
- **Best fixed policy:** best over about 270 fixed tables (`p8_engine.fixed_family`).
  - Each table is a sequence of 1–3 attempts over {GR-ConvNet on robot, GG-CNN2 on robot, offload}, with offload
    falling back when the link is down.
  - Allowed GPU modes: awake, on demand, asleep, spec and hold.
  - Pre-wake with foreknowledge and "wait" are excluded (owner answer 2).
  - A fixed policy counts only if it meets its cap and keeps up with its duty.
- **Link rates:** `scripts/p8_link_rates.py` (frozen `sim/radio.py`) → `link_rates.json`.
  - Mid-AP median 42.25 Mbps, 5th percentile 8.45 Mbps [C via the 3GPP InF / 802.11ac model].
- **Grid:** `scripts/p8_part2.py` (81,270 points plus 3,402 POST HOC).
- **Analysis and figures:** `scripts/p8_part2_analysis.py` → `results/phase8/part2_*.csv`,
  `part2_summary.json`, `fig_*.png/pdf`.

**A data-reading fix, made after the run (no number changed):**
- `p8_part2.write` reused the light robot's header for industrial rows, which have fewer named-policy columns.
- `p8_part2_analysis.load` now parses each row with its own robot's field order and checks every row's length.
  All 81,270 rows parsed.
- The industrial frozen point reproduces: e-e-e 847.0, L 723.3, rule 848.3 items.
- The writer is fixed for future runs.
- The engine file was last edited at 10:11, after the grid had started at 10:08. That edit (`call_terms` used
  `cpu["e"]` for the pilot arm "a") touches only arm "a", which Phase 8 never uses. The rerun check now gives 0.0.

## 2. Today's point (frozen workload, 19.2 kbit, 10 Mbps, once per attempt)

| | Light | Industrial |
|---|---|---|
| Best fixed policy (1 s cap) [C] | O-O, link down → GG-CNN2, GPU asleep: **711.7** | O, link down → GR-ConvNet, awake: **867.3** |
| Ideal adaptive [C] | 712.7 | 867.3 |
| Gain [C] | **0.15%** (95% object-resampled interval 0.04–0.90%, B = 1,000) | **0.0%** (0.00–0.003%) |
| Best fixed, on robot only [C] | GR-ConvNet then GG-CNN2, spec: 690.7 | GR-ConvNet, one attempt: 862.3 |
| Frozen TL rule, O-O-O, down → GR-ConvNet, awake [C] | 620.8 | 848.3 |
| GR-ConvNet × 3 [C]: awake / pre-wake (foreseen) / spec / hold / wait | 621.3 / 684.5 / 657.2 / 636.5 / 670.3 (wait: 11.8% of calls over 1 s, fails the cap) | 847.0 (awake) |

Notes:
- Spec beats hold (657.2 vs 636.5), so spec is the cap-compliant "not foreseen" variant (owner answer 2).
- B = 1,000, not the planned 2,000. The 2,000 was planned only for sourced workloads, and none was placed.

## 3. Items the brief asks for

**Thresholds at 2%, 5% and 10%** (main grid, 1 s cap): **none**, on either robot, in any slice
(`part2_thresholds_1s.csv`). Without a cap (sensitivity only): none either.

**Is a fixed policy within 1% of the ideal everywhere?** **Yes, in the main grid on both robots:** 100% of 18,144
points [C].
- Not in some sensitivities:
  - link availability A ≤ 0.95 (light up to 3.7%);
  - the 10–20 W robot sweep (up to 8.4%);
  - the POST HOC run without GG-CNN2.
- Which fixed policy wins changes with the workload:
  - light robot: offload with a GG-CNN2 fallback wins 85% of points; GG-CNN2 alone wins 9%;
  - industrial robot: offload wins 84% (41% with a GG-CNN2 fallback, the rest with GR-ConvNet).

**Where always-offload captures most of the gain.**
- Offloading is worth a lot: the ideal beats the best on-robot policy by a median **15.7% (light) and 16.6%
  (industrial)** [C].
- At 15,199 of the 18,144 main-grid points, the room over the best on-robot policy exceeds 0.5%. At **97.5%** of
  those, the best fixed offload policy captures more than half of that room [C].
- The exceptions are:
  - points where no offload policy meets the cap: large payloads at low rates, or calls that cannot keep up with
    the duty;
  - 8 light-robot points at perception every 3–6 s with payloads ≥ 2.7 Mbit.

**GPU sleep power × wake time** (light robot; awake 4 / 7 / 10 W × asleep 0.5 / 1.1 / 3 W × wake 1–30 s, all [A];
`fig_gpu_map_once.png`, `fig_gpu_map_cont.png`, `part2_gpu_maxgain.csv`):
- The largest gain over the workload grid is **0.4% in every one of the 81 cells** (max 0.41%).
- No threshold exists in any cell, so it does not move.
- No NVIDIA estimate is marked: PowerEstimator needs a login and was skipped. Sleep power and wake time have no open
  source and stay [A].

**Policy-workload pairs that fail their cap, by upload rate** (once per attempt; the share of grid points that fail,
over 22 energies × 8 payloads; `part2_failing_pairs.csv` also gives all duties):

| Policy | 2 Mbps | 5 | 8.45 | 10 | 20 | 42.25 | 50 | 100 | 200 | Fails from |
|---|---|---|---|---|---|---|---|---|---|---|
| Light: GR-ConvNet × 3 (awake, pre-wake, spec or hold) | 43% | 43% | 43% | 43% | 43% | 43% | 43% | 43% | 43% | E ≥ 30.3 J (t ≥ 1.3 s at 23 W [A]); rate-independent |
| Light: GR-ConvNet × 3, wait | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | 100% | everywhere (11.8% over 1 s today) |
| Light: GG-CNN2 × 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | (0.8% at fast duties) |
| Light and industrial: O-O-O, down → GR-ConvNet (frozen TL rule) | 38% | 25% | 13% | 13% | 13% | 0 | 0 | 0 | 0 | payload ≥ 2.7 Mbit at 2 Mbps, ≥ 7.4 Mbit at 5 Mbps, 20 Mbit at 8.45–20 Mbps |
| Industrial: GR-ConvNet × 3 | 57% | 57% | 57% | 57% | 57% | 57% | 57% | 57% | 57% | E ≥ 9.9 J (t ≥ 1.06 s at 9.31 W [A]) |
| Industrial: GG-CNN2 × 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — |

## 4. Robot-power sweep (owner addendum)

Robot power P_robot runs from 10 to 320 W [A grid]. Perception runs from once per attempt to continuous. The
upload is 19.2 kbit, 1 Mbit or 20 Mbit, at 8.45, 10 or 42.25 Mbps. Robot powers with their datasheet links are in
part1 §6.

![robot map](../../results/phase8/fig_robot_map_light.png)

- **Light anchor** (AGX Orin, 216 Wh): the gain is **≥ 5% only at P_robot = 10–20 W** [C], up to **8.4%**. This
  needs:
  - perception every 0.5–1 s or continuous (once at 3 s at 20 W, 4.7%);
  - heavy calls of 2.2–21 J;
  - payload ≥ 1 Mbit, so no offload policy keeps up.
- **Mechanism:**
  - At about 15 W plus compute, the robot sits at the boundary where the 8 h shift and the 216 Wh battery bind
    together.
  - The ideal mixes GR-ConvNet-first and GG-CNN2-first attempts so that the battery runs out exactly at 8 h.
  - A one-threshold battery switch would reach this. It is the Phase I fluid mix gain, not a link or GPU effect.
- **Region (1 s cap):**

  | P_robot | Duty | Payload | Energy band | Max gain |
  |---|---|---|---|---|
  | 15 W | continuous | 20 Mbit | 2.2–21 J | 7.5% |
  | 15 W | continuous | 1 Mbit | 2.2–3.2 J | 6.9% |
  | 15 W | 0.5 s | 20 Mbit | 9.9 J | 8.4% |
  | 15 W | 1 s | 20 Mbit | 21 J | 7.4% |
  | 20 W | 0.5 s | 20 Mbit | 4.7–6.8 J | 7.2% |
  | 20 W | 1 s | 20 Mbit | 9.9–14 J | 7.1% |
  | 10 W | continuous | 20 Mbit | 21 J | 5.0% |

  All [C]. The full list is in `part2_summary.json`.
- **Real robots on the sweep are all ≤ 0.5%:**
  - Stretch 3: 30 W [S-pre] and 43.2 W [C from S-ds];
  - Stretch 4: 64–85 W;
  - MiR250: 125 W;
  - TIAGo: 144–180 W.
- **Industrial anchor** (Xavier NX, 1,467 Wh): ≤ 0.63% at every P_robot from 10 to 320 W
  (`fig_robot_map_industrial.png`).

## 5. Other sensitivities (none decides)

| Sensitivity | Largest gain, light / industrial [C] |
|---|---|
| Latency at module maximum, t = E ÷ 53 W / 15.96 W [S-ds] | 0.39% / 0.70% |
| Edge latency max(20 ms, t ÷ 7.3) [C from S-pre] | 0.67% / 0.79% |
| Link availability A = 0.976 / 0.95 / 0.75 / 0.5 [A], outage 5 or 120 s [A] | 0.39 / 0.70 / 2.8 / **3.7%** (light); ≤ 0.75% (industrial) |
| No cap (sensitivity only; §13) | 0.22% / 0.0% |
| Abandonment guard (a sensitivity in the runner from the start, not in Part 1) | main 3.1% / 1.0%; module-max latency 6.0% (light); A = 0.75 7.2% (light) |

- The link-availability sweep gives a 2% threshold for the light robot at A ≤ 0.75 [A]: E* = 0.5–14 J, depending on
  payload. The gain falls back below 2% at larger E. No 5% threshold.
- **Abandonment guard:** both sides may abandon at most 1 point more items than GR-ConvNet × 3. That removes the
  short-sequence fixed policies, and both sides then deliver about a third fewer items: at the 6.0% point the best
  fixed policy gives 385 items with the guard against 605 without it. The gain there is between two much lower
  totals.

## 6. POST HOC: without GG-CNN2 (part1 §15; never decides)
Added after the first main chunk showed the best fixed policy leaning on GG-CNN2. This tests the case where the heavy
model cannot be replaced by a 2D grasp net, as for a VLA task.
- **At the frozen availability A = 0.991:** largest gain 1.7% (light) and 1.5% (industrial) [C].
- **At A = 0.95:** up to **9.2% (light)** and **8.0% (industrial)**, for workloads ≥ 413 J. The ideal abandons items
  while the link is down.
- **At A = 0.75 / 0.5 (light):** 7.6% / 5.4% at 14–21 J. There the ideal runs GR-ConvNet when the link is down,
  with the GPU woken by foreknowledge.
- At **773 points no fixed policy meets the cap but the ideal does** ("adaptive only"). At 411 points nothing meets
  the cap: heavy on-robot calls with a 20 Mbit payload.
- So without a lean fallback, the result would hinge on link availability [A], which no source pins for a
  warehouse.

## 7. Outside the model: placement changes task success for heavy models
- π0.5's handover success is **80% on Jetson Thor or an A100 but 30% on AGX Orin** [S-pre, Pohland et al.,
  arXiv:2603.18284 §5.2.4]. Chunk latency is 60 / 144 / 440 ms on A100 / Thor / Orin.
- The shift model keeps the 2D-grasp success rates for every method and placement. It therefore cannot show this
  effect.
- For VLA-scale models, **capability (whether the model can do the task where it runs), not battery, likely decides
  placement**.
- This rests on one preprint, so it is a pointer, not a finding.

## 8. Limits
- Link rate variation while the link is up is not modelled (D7).
- The ideal uses perfect GPU foreknowledge. It is an upper bound, so the real gap is smaller.
- The success rates are the frozen 2D-grasp ones at every workload energy. Only the heavy model's cost scales.
- GR-ConvNet's latency and power are [A] (owner answer 1). The Pagoda model puts its energy about 10× lower (0.12 J
  vs 1.15 J [C, S-pre]). The gain is 0.18% at 0.12 J (19.2 kbit) and at most 0.23% at 1.15 J over all payloads
  and rates.
- Robot base powers in the sweep are an [A] grid. P_mv = 0 (D8).

## 9. Sources
- **Peer-reviewed or accepted:**
  - E3GNet (ISCAS 2025);
  - "Beyond LLM Serving" (ASPLOS '27, accepted);
  - cross-platform VLA scaling (Asilomar 2025);
  - GraRe (AAAI-27; context only);
  - GR-ConvNet (IROS 2020) and GG-CNN (RSS 2018 / IJRR 2020), both before 2021 and foundational (flagged);
  - 3GPP TR 38.901 and IEEE 802.11-2020 (standards).
- **Measured benchmark:** MLPerf Inference v3.1 Edge, NVIDIA closed division, Orin MaxQ (whole dev kit, wall AC).
  Energy is [C] from measured power × mean latency. Reference marks only.
- **Preprints:**
  - Pohland et al. arXiv:2603.18284;
  - arXiv:2604.24447;
  - Pagoda arXiv:2509.20189 (energy roofline, [C] only);
  - arXiv:2506.09554 (no usable numbers);
  - RRTO arXiv:2507.21739 (frozen industrial powers).
- **Datasheets:** in `sources.md`. Full details are in `docs/phase8/sources.md` and `docs/phase8/sources_open.md`.
