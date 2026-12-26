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

## Verdict on the deciding workloads (owner decisions 2026-12-26, part1 §17)

> **Time model (POST HOC, part1 §19).** Everything in this report except §T was computed under the frozen time model
> A (q10b durations, ×2.571 stretch). §T reruns the decision and the thesis-paragraph figures under the final
> corrected model B(1) (`phase2-time-check` ff6c20e). **The verdict is unchanged.** Some figures change (§T).

**Deciding workloads are 2D grasp networks and 3D grasp planners only.** VLA policies are context (§0b).

| Deciding workloads | Constant rate (Part 2 grid, incl. Phase I rates 8.45 / 42.25 Mbps) | Rate varying along the route (D7) |
|---|---|---|
| **Once per attempt** | **< 5% everywhere.** Largest gain 0.69% / 0.79% (light / industrial) over every energy, payload, rate, latency line and GPU value; planners at their bounds < 1% | **< 5% everywhere.** 2D networks at their measured 19.2 kbit upload: ≤ 2.8% (every energy; both latency lines; 36 GPU awake/asleep/wake combinations). 3D planners at their sourced Xavier NX latency: ≤ 0.5% on the grid and **≤ 1.6% at any payload** (bound below) |
| **Continuous perception** (committed cap per perception, item 1) | 2D networks at 19.2 kbit: ≤ 0.02%. Planners: ≤ 0.08%, **context only** (item 2) | 2D networks at 19.2 kbit: ≤ 0.9%. Planners: ≤ 3.7% (HGGD), **context only** (item 2) |

All [C].

**Headline verdict: NOT WORTH PURSUING within datasheet bounds**, for the deciding workloads, once per attempt and
continuous, at both a constant and a varying link rate.
- **Bound used:**
  - energy per inference up to the module's full datasheet power × the sourced latency (Xavier NX 20 W for the
    planners);
  - all payload sizes: the 19.2 kbit–20 Mbit grid, plus the bound below for any larger upload;
  - the 1 s cap [A].
- **Untested exception:** tasks that need responses faster than the planners' on-robot 0.13–0.42 s.
- **UNCLEAR reading, kept beside it:** by placement, the verdict is UNCLEAR, because no deciding workload has every
  input sourced (item 4's wording). The values that would settle it are listed below.
- **Recorded:** choosing the headline over that literal reading was decided after the results were seen (owner,
  part1 §18).

**UNCLEAR reading, in detail.**
- **Why UNCLEAR:** no deciding workload can be placed (owner rule: every input must come from its source).
  - The 3D planners (E3GNet, GraspNet-baseline, HGGD; Xavier NX latencies [S-pub]) lack energy per inference and
    upload per call.
  - The one-hour search found neither (`sources.md`).
  - The 2D networks' energy and latency are [A].
- **The values that would settle it**, for each planner:
  1. energy per inference, or power at a stated power mode, on its Jetson;
  2. upload per call: RGB-D resolution and encoding, or point count and format. HGGD's network input is 640×360
     RGB-D (repo); bytes NR;
  3. the response time the task needs (NR; the 1 s cap is [A]).
- **What the bounds imply:** every value inside the sourced bounds gives < 5% in both cases and both modes:
  - energy up to the Xavier NX datasheet maximum × the sourced latency;
  - any payload;
  - the cap at 1 s.
  - So these values would very likely settle it as **NOT WORTH PURSUING**.
  - The exception: the task needs a response time shorter than the planner's on-robot latency (0.13–0.42 s), which
    was not tested.
- **Bound for any payload** (`d7_deciding_robustness.csv.gz`):
  - A larger upload only raises offload costs, and the best never-offload fixed policy is unaffected by it.
  - So no payload can give more than the ideal's gain at 19.2 kbit over that policy. At the full energy bound, once
    per attempt: E3GNet 0.7% / 0.5%, GraspNet 1.4% / 1.1%, HGGD 1.6% / 1.2% (AP mid / at end) [C].
- **Closed-loop check** (item 2):
  - No planner source shows continuous or closed-loop operation. E3GNet and HGGD run detection once per attempt;
    GraspNet states nothing.
  - For the 2D networks: GG-CNN (RSS 2018, before 2021, flagged) runs closed-loop on a robot with 30 Hz depth
    processing, so continuous mode counts for 2D networks. GR-ConvNet only claims it is suitable.
- **Item 1 is a correction to the committed cap, not a new rule.**
  - The earlier continuous and fast-duty results threw out any policy with a single upload slower than the
    perception period. That was stricter than §9.
  - Under the corrected cap, the generic grid (not a deciding workload) still reaches 19.6% (constant) and 17.8%
    (D7). That happens only at 20 Mbit uploads, where a few slow offloaded perceptions are outnumbered by fast
    on-robot ones under the per-perception count.
- **Item 2** was decided after the planner points were seen (part1 §17).

**No follow-on experiment is proposed.** Earlier verdicts, which included VLA workloads, follow and are superseded by
the table above.

## For the thesis discussion
Phase 8 asked whether heavier perception models make adaptive offloading worth more than a fixed policy, and within
this shift model the answer for grasp perception is no: across compute energies up to the module's datasheet power,
any payload, both access-point placements and a link rate that varies along the route as in Phase I, an ideal
adaptive policy beats the best fixed "offload, fall back on the robot when the link is down" policy by at most 2.8%
for 2D grasp networks and 1.6% for 3D grasp planners run once per attempt. What value there is lies in offloading
with a fallback: at the thesis workload (GR-ConvNet, 19.2 kbit, 10 Mbps), offloading beats running on the robot by
about 3% on the light robot (711.7 vs 690.7 items; 95% interval 0.6–6.0%) and 0.6% on the industrial robot (867.3
vs 862.3; −1.2 to 2.9%), and with the access point at the end of the floor the fallback is worth 44–72% against
waiting for the link. Offloading's value grows with the workload (same upload and rate), first exceeding 5% at about
10 J per call and rising most where on-robot execution misses the latency cap. Where large uploads (≥ 7.4 Mbit) do open a gain for
adaptation, one rate threshold comes within 2.9 points of the ideal at worst, so no learned controller is needed. As
context only, for VLA policies without a 2D-grasp backup the one gain no rate rule could reach came from perfectly
timed GPU wake-up during outages, pointing to wake timing rather than offload choice as the open question for heavy
on-robot models; all of this holds within modelled links, bounded energies, and tasks that do not need responses
faster than 0.13–0.42 s.

> **Under the corrected time model B(1)** (POST HOC, §T), the paragraph's conclusion holds, but some of its figures
> change. The paragraph above is the approved text and is not edited here.
> - 2D networks: at most 1.6% (was 2.8%). 3D planners: at most 2.0% (was 1.6%).
> - Thesis workload, light robot: 3.0% (751.1 vs 729.2; 1.5–4.8%). Industrial robot: 0.4% (1,234.3 vs 1,228.8;
>   −0.4 to 1.9%).
> - The fallback with the AP at the end of the floor is worth 78–81% (was 44–72%).
> - The 5% crossover:
>   - industrial robot: 9.9 J, unchanged (the step where on-robot GR-ConvNet passes 1 s, at 9.0 J);
>   - light robot: 6.8 J, the first grid point that reaches it (5.04%). Interpolated, the light crossing moves only
>     from about 6.9 J (A) to 6.7 J (B1); 9.9 J was the first grid point above 5% under A.
> - Above the cap, offloading's value is about 8.9%, not 16–17%. On the light robot it levels off at about 21 J,
>   where GG-CNN2 alone becomes the best on-robot policy, before GR-ConvNet misses the cap.
> - Once per attempt, no upload opens a 5% gain for adaptation (largest 4.9%). At 0.5–1 s duties it still does
>   (up to 8.7%, uploads ≥ 2.7 Mbit), and the rate rule comes within 1.8 points of the ideal (was 2.9).
> - VLA context: unchanged. Once per attempt, the ideal reaches up to 12.0% and no rate rule reaches any of it.

## T. Rerun under the corrected time model B(1) (POST HOC, owner 2026-12-26; part1 §19)

**Was it rerun before? No.**
- Phase 8 branched from b386214, before the time check, and every result above uses the frozen time model A.
- The time check did not cover phase 8 either.

**What this rerun does:**
- It reruns the Part 2 decision, D7 and the thesis-paragraph figures under B(1): `phase2-time-check` ff6c20e, B(k)
  at k = 1, with its pre-wake controller.
- The code, grids, seeds and decision rule are the same. Only the time model differs.
- Outputs: `results/phase8/time_B1/` (`comparison_A_vs_B1.json`). Code: `P8_TIME_MODEL=B1`, `scripts/p8_timeB1.py`.
- **Checks** (part1 §19):
  - model A still reproduces this report exactly;
  - B1 reproduces the time check's own B(1) items exactly for 8 policies, and brackets its pre-wake value;
  - the D7 chain agrees with the trace-driven check within 0.15%.
- All values are [C].

**Why figures move:**
- B(1) removes the ×2.571 stretch, so a failed attempt costs 3.55–11.7 s instead of 9.1–30.1 s.
- Items per shift rise: light robot about 690–712 → 729–751; industrial robot 862–867 → 1,229–1,234.
- Cheaper failures make GG-CNN2's lower grasp success cost less. So GG-CNN2 caps what offloading or adapting can
  add, and the large-upload adaptation gains roughly halve.

**Deciding workloads** (largest gain of the ideal over the best fixed policy):

| Case | A (record) | B(1) |
|---|---|---|
| Constant rate, once per attempt: grid (every energy, payload, rate) | 0.66% / 0.79% (light / industrial) | 0.25% / 0.25% |
| Constant rate, once: 3D planners at their bounds | 0.0% | 0.0% |
| Varying rate (D7), once: 2D networks at 19.2 kbit (grid, module-max latency, 36 GPU combinations) | ≤ 2.8% | ≤ 1.6% |
| D7, once: 3D planners on the payload grid | ≤ 0.5% | ≤ 0.5% |
| D7, once: 3D planners, any payload (room bound; HGGD / GraspNet / E3GNet, AP mid) | 1.6% / 1.4% / 0.7% | 2.0% / 1.7% / 0.6% |
| Continuous, constant rate: 2D at 19.2 kbit / planners (context) | 0.02% / 0.08% | 0.01% / 0.0% |
| Continuous, D7: 2D at 19.2 kbit / planners (context) | 0.9% / 3.7% | 0.5% / 0.5% |

**Verdict: unchanged.**
- NOT WORTH PURSUING within datasheet bounds, for both modes and both link cases. Every deciding value is below 5%
  under B(1) as under A.
- The UNCLEAR-by-placement reading is also unchanged. It depends on which inputs are sourced, not on time.
- The planners' room bound rises from 1.6% to 2.0%, still far below 5%.

**Thesis-paragraph figures:**

| Figure | A (record) | B(1) | Changes? |
|---|---|---|---|
| Thesis workload, light: best offload vs best on-robot | 3.0%: 711.7 vs 690.7 (0.6–6.0%) | 3.0%: 751.1 vs 729.2 (1.5–4.8%) | % unchanged; items and interval change |
| Thesis workload, industrial | 0.6%: 867.3 vs 862.3 (−1.2 to 2.9%) | 0.4%: 1,234.3 vs 1,228.8 (−0.4 to 1.9%) | yes, slightly |
| First energy with offload value ≥ 5% (19.2 kbit, 10 Mbps; same at 8.45 and 42.25 Mbps), light | 9.9 J (grid; 4.97% at 6.8 J; crossing ≈ 6.9 J) | 6.8 J (grid; 5.04%; crossing ≈ 6.7 J) | grid point yes; crossing about 0.2 J |
| Same, industrial | 9.9 J (cap step at 9.0 J) | 9.9 J (cap step at 9.0 J) | no |
| Offload value above the cap | 16% / 17% | 8.8% / 8.9% | yes |
| Largest gain for 2D / 3D planners, once per attempt | 2.8% / 1.6% | 1.6% / 2.0% | yes |
| Fallback vs waiting for the link, thesis workload, same sequence (`d7_outage_fallback.json`), AP mid / at end | 0.9–1.3% / 44–72% | 1.5–1.7% / 78–81% | yes |
| D7 once per attempt: uploads that open ≥ 5% for adaptation | ≥ 7.4 Mbit (up to 10.7–12.5%) | none (largest 4.6–4.9%) | yes |
| D7, any duty: the rule's worst shortfall where the ideal reaches 5% | 2.9 points | 1.8 points | yes |
| VLA context (no GG-CNN2), once per attempt: ideal / rule | up to 11.7% / 0% | up to 12.0% / 0% | no |

**Other runs:**
- Ideal vs best fixed at the thesis workload: light 0.15% (A) → 0.05% (B1); industrial 0 → 0.
- Part 2 sensitivities, largest gain, A → B1:
  - module-max latency 0.70% → 0.16%;
  - edge latency 0.79% → 0.25%;
  - link availability down to 0.5: 3.7% → 2.1%;
  - GPU sweep 0.41% → 0.27%.
- Robot-power sweep: 8.4% → 4.7%. No robot power reaches 5% under B(1); under A, 10–20 W robots did.
- POST HOC sensitivities, never deciding:
  - no GG-CNN2 at all: light 9.2% → 9.3%, industrial 8.0% → 13.7% (only at availability ≤ 0.95);
  - keep-up tolerance: 33.5% → 15.6%;
  - VLAs, continuous, corrected cap: ideal 75% → 34%, rule 47% → 16%.
- The gap-charge bracket (part1 §19) changes none of the thesis-workload or crossover values: they are identical
  under the full and short charges.

## Earlier decision (all workloads, before §17): UNCLEAR once D7 is included; NOT WORTH PURSUING at a constant rate

| Case | Outcome | Basis |
|---|---|---|
| **Constant upload rate** (the committed Part 2 grid, including the Phase I rates 8.45 and 42.25 Mbps) | **NOT WORTH PURSUING** | No 5% threshold anywhere. At the Phase I rates the largest gain is 0.29% / 0.22% (light) and 0.75% / 0.00% (industrial) [C] |
| **Upload rate varying along the route** (D7: Phase I 3GPP InF / 802.11ac trace, AP mid-floor and at the end of the floor) | **UNCLEAR** | A 5% threshold exists, but only for uploads ≥ 7.4 Mbit per call with heavy on-robot calls (§0). Whether a deciding workload lies there depends on NR values |
| **Overall** (owner's D7 rule: WORTH PURSUING if either case passes) | **UNCLEAR** | Neither case passes. The varying-rate case cannot be decided without the values listed in §0 |

- The D7 case and the "either passes" extension were added after Part 2 output had been seen (part1 §16). They are
  labelled POST HOC.
- The verdict below, NOT WORTH PURSUING for a constant rate, is unchanged and applies to that case only.

![gain vs workload](../../results/phase8/fig_gain_vs_workload.png)

`results/phase8/fig_gain_vs_workload.png` (PDF copies kept locally, not committed):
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

## 0. D7: upload rate varying along the route (POST HOC, owner request; part1 §16)

![D7 gain vs payload](../../results/phase8/fig_d7_gain_vs_payload.png)

`results/phase8/fig_d7_gain_vs_payload.png` (PDF copies kept locally, not committed):
- Solid lines: ideal adaptive vs best fixed policy. Dashed lines: the tuned threshold rule vs best fixed.
- Both at today's GR-ConvNet energy [A] and at 20.9 J, once per attempt, 1 s cap.
- Grey solid: the largest ideal gain over every energy, once per attempt.
- Grey dotted: the largest over every duty. Its high values at small payloads are the keep-up band (below).

**How it is computed** (`scripts/p8_d7.py`; frozen `sim/radio.py`, `p8_engine` and q10b inputs, unchanged):
- **Link state:** the goodput level at the start of each attempt. In the Phase I model it takes only 10 values:
  outage, or one of the nine 802.11ac goodputs from 4.2 to 50.7 Mbps. So no rate is rounded.
- **Transitions** are measured from the Phase I trace along the ping-pong route. A retry stays at the same station;
  the next item moves to the next station.
  - Correlation is as in Phase I: spatial AR(1) with a 10 m correlation distance, temporal AR(1) with τ = 5 s.
  - Lags run up to 40 s on the World's 0.5 s grid.
  - Seeds 0–14 tune; seeds 15–29 test. Every reported number is on the test seeds.
  - The trace was usable, so the three-level fallback was not needed.
- **Trace shares** [C via the Phase I model; test seeds]:
  - AP mid-floor: outage 3.2%, below 10 Mbps 9.0%, median 42.25 Mbps.
  - AP at the end of the floor: outage 26.8%, median 16.9 Mbps.
- **Checks:**
  - The level chain is first-order Markov. Running the chosen fixed policy and the tuned rule along the actual trace
    (15 test seeds × 4 outcome draws, 8 points) agrees with the chain to within 0.3%. The trace's standard error is
    1.5–2 items (`d7_trace_check.json`).
  - At today's workload, the best fixed policy is within 0.3% of its Part 2 value, under a different link model
    (trace outages instead of A = 0.991).
- **Policies:**
  - **Best fixed:** the Part 2 family (owner's clarification, part1 §16). It offloads when the link is up, falls
    back on the robot when it is down, and never sees the rate.
  - **Threshold rule:** any fixed offload policy, plus one threshold θ. It offloads only when the current goodput is
    ≥ θ; otherwise it runs that policy's link-down fallback. The policy and θ are tuned on the tuning seeds.
  - **Ideal:** the LP bound over (attempt, rate level).

**Results** (1 s cap; all [C]; `d7_summary.json`, `d7_thresholds.csv`):

| Once per attempt (frozen duty) | Light, AP mid-floor | Light, AP at end | Industrial, AP mid-floor | Industrial, AP at end |
|---|---|---|---|---|
| Today's workload (19.2 kbit [M], GR-ConvNet [A]): ideal gain | 0.40% | 2.3% | 0.0% | 0.0% |
| Smallest payload reaching 5% (grid) | 20 Mbit | 7.4 Mbit | 20 Mbit | 7.4 Mbit |
| 5% threshold E* at that payload | 20.9 J (t = 0.91 s) | 20.9 J | 9.9 J (t = 1.06 s) | 9.9 J |
| Largest ideal gain | 10.7% | 9.7% | 12.5% | 11.3% |
| Largest threshold-rule gain | 10.1% | 9.4% | 11.8% | 10.7% |

- **Mechanism.** With a large upload, every fixed offload policy misses the 1 s cap whenever the rate drops. At
  20 Mbit, rates below 25.35 Mbps occur about a quarter of the time with the AP mid-floor (25%, test seeds). So the best fixed policy has
  to stay on the robot: GG-CNN2 once the heavy model itself misses the cap. The threshold rule offloads only when
  the rate is high (θ = 25.35 Mbps at 20 Mbit; 8.45 Mbps at 7.4 Mbit).
- **At small payloads the rate barely matters** (ideal gain ≤ 0.4% mid-floor).
  - With the AP at the end of the floor, the ideal gains 2–3% at ≤ 10 J. That comes from its perfect GPU
    foreknowledge during frequent outages, not from the rate; the rule gets 0%.
- **Faster perception** (every 0.5–6 s or continuous): up to 16.7% (light) and 15.9% (industrial). Continuous
  perception gives up to 34.8%.
  - At these duties a fixed offload policy is also ruled out whenever it cannot keep up with the perception period
    at a low rate.
  - The largest values (continuous, 15–35% at small payloads) sit on a narrow band where the period (the on-robot
    inference time) is about the upload time.
  - Letting keep-up shortfalls share the 5% budget (sensitivity, `d7_keeptol.csv.gz`) leaves it at 33.5%.
  - These points need a duty no deciding workload's source gives.
- **The threshold rule captures the value.** Wherever the ideal reaches 5%, the rule's largest shortfall from the
  ideal is [C]:
  - 0.7 points (industrial, AP at end), 0.6 (industrial, mid-floor), 1.7 (light, mid-floor) and 2.9 (light, at end);
  - lowest capture of the ideal's gain: 91%, 95%, 67% and 52% respectively.
  - At the thesis workload there is no gain to capture: the rule equals the best fixed policy, and the ideal is
    0.4% (mid-floor) or 2.3% (at end) above it.
  - **So a simple rate-threshold rule already gets the value in this model; ML or RL is not needed.**
  - On the test seeds, the tuned rule misses the cap at 1–3% of grid points (out-of-sample); those points are
    counted as missing it.

**Deciding workloads at their sourced latencies** (D3 bound test; `d7_workload_bounds.csv.gz`):
- **Setup:** each workload runs on its own robot's module at its sourced latency. Energy per call (NR) is swept at
  10–100% of the module-maximum bound; payload (NR) runs from 19.2 kbit to 20 Mbit.

| Workload (module, sourced latency) | Largest ideal gain, once per attempt (AP mid / at end) | Continuous | Reaches 5% only if |
|---|---|---|---|
| Cosmos-Policy (Orin, 2.56 s [S-pub accepted]) | 10.7% / 9.7% | 10.9% / 10.0% | payload ≥ 7.4–20 Mbit |
| π0 (Orin, 0.92 s [S-pre]) | 8.5% / 7.7% | 14.8% / 10.0% | payload ≥ 7.4–20 Mbit and energy ≥ 25–50% of bound (once) |
| OpenVLA (Orin, 1.20 Hz [S-pub]) | 7.7% / 7.0% | 14.6% / 9.4% | payload ≥ 7.4–20 Mbit, energy ≥ 50% of bound (once) |
| OpenVLA-OFT (Orin, 0.53 s [S-pub accepted]) | 4.97% / 4.7% (just below) | 16.6% / 11.3% | continuous, payload ≥ 2.7 Mbit |
| π0.5 (Orin, 0.44 s [S-pre]) | 4.2% / 4.0% | 16.9% / 11.5% | continuous, payload ≥ 2.7 Mbit |
| GR00T N1.6 (Orin, 0.21 s [S-pub accepted]) | 2.1% / 2.8% | 19.9% / 13.5% | continuous, payload ≥ 1 Mbit |
| E3GNet / GraspNet / HGGD (Xavier NX, 0.13 / 0.36 / 0.42 s [S-pub]) | ≤ 0.5% | ≤ 5.4% | continuous, 2.7 Mbit, full bound (GraspNet, HGGD) |

**Why UNCLEAR.** Every VLA reaches 5% for some values its source does not report, and stays below 5% for others,
for example at a 19.2 kbit payload. So the decision depends on values that are NR:
1. **Upload per call** (bits) for every deciding workload. π0.5's source gives camera streams (3 × 640×480 at
   30 FPS, about 100 Mbit/s lossless, part1 §4) but not the per-request payload. Lossless, one frame set would be
   about 3.3 Mbit [C, not a sourced input], which is in the range where the gain appears.
2. **On-robot energy per call** on the robot's module (NR for all; bounded by datasheet maximum × latency).
3. **Calls per attempt** (perception duty) for VLA policies (NR).
4. **Needed response time** (NR; the 1 s cap is [A]).
5. **Whether an on-robot lean fallback can do the task.** In this model the fallback is GG-CNN2, which cannot do a
   VLA task (§7). The gains above assume it can.
6. **The site's link.** The trace is the Phase I model [S via 3GPP TR 38.901 / IEEE 802.11], not a measurement.

**Outage fallback alone** (sensitivity only; owner's clarification; `d7_outage_fallback.json`):
- **Comparison:** the same offload sequence, falling back on the robot when the link is down versus waiting at the
  station for the link to return. Today's workload, no cap [C]:

| | Light, mid-floor | Light, at end | Industrial, mid-floor | Industrial, at end |
|---|---|---|---|---|
| Fallback (O-O, down → GG-CNN2 / O, down → GR-ConvNet) | 709.4 | 685.9 | 867.2 | 866.0 |
| Always offload, wait for the link | 700.6 (2.0% of attempts over 1 s) | 398.8 (14.6% over 1 s, fails the cap) | 859.2 (2.0%) | 602.2 (15.2%, fails the cap) |
| **Outage fallback is worth** | **1.3%** | **72%** | **0.9%** | **44%** |

- **Wait times** (trace, test seeds; `d7_waits_summary.json`):
  - AP mid-floor: mean 14 s, median 3.5 s.
  - AP at the end of the floor: mean 96 s, median 11 s, 99th percentile 2,520 s. A few stations sit in deep shadow.

**Limits of this case:**
- Every call in an attempt uploads at the rate at the attempt's start.
- Position on the route is not in the state, so the ideal is an upper bound within the level chain only.
- Tuning and test seeds differ: outage 1.6% vs 3.2% mid-floor, because of the per-seed spatial shadowing.
- Success rates stay the frozen 2D-grasp ones for every workload.

## 0b. VLA workloads: context only (owner, part1 §17)
The model gives VLA policies 2D-grasp success rates and lets them fall back to GG-CNN2, which a VLA task cannot use.
So these numbers do not describe the VLA task. All [C] (`d7_workload_bounds.csv.gz`, `d7_vla_noL.csv.gz`,
`d7_corrected_workloads.csv.gz`).
- **With the GG-CNN2 backup**, once per attempt: up to 10.7% (Cosmos-Policy), 8.5% (π0), 7.7% (OpenVLA), below 5%
  for the rest. These need uploads ≥ 7.4 Mbit.
  - Continuous, corrected cap: ideal 7–16%; the rule gets 6–13%, except GR00T with the AP mid-floor (0%).
- **Without any GG-CNN2 backup**, the fallback is the VLA on the robot. Each source ran it on an AGX Orin (Pohland:
  32 GB); the light robot carries the 64 GB module.
  - Once per attempt: the ideal gains up to 11.7%, but the threshold rule gets 0%. That gain is the ideal's perfect
    GPU foreknowledge during outages, which no rate rule can use.
  - Cosmos-Policy (2.56 s on Orin) cannot meet the 1 s cap without a backup at most points.
  - Continuous, corrected cap: ideal up to 75%, rule up to 47%. These are driven by the on-robot VLA's energy and the
    per-perception cap count.
- No further search for VLA payloads or energies (owner).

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
- Which fixed policy wins depends on the upload. Offload with an on-robot fallback wins at the thesis workload on
  both robots (light: O-O, down → GG-CNN2; industrial: O, down → GR-ConvNet) and wherever the upload meets the cap.
  On-robot policies win only where the upload is large for the rate. There, either no offload policy meets the cap,
  or those that do are slower (by up to 6.9% [C]).

**Where always-offload captures most of the gain.**
- **At the thesis workload** (GR-ConvNet [A], 19.2 kbit [M], 10 Mbps [A], once per attempt), the best offloading
  policy beats the best on-robot policy [C]:
  - light robot: **3.0%** (711.7 vs 690.7 items; 95% object-resampled interval 0.6–6.0%, B = 1,000);
  - industrial robot: **0.6%** (867.3 vs 862.3; −1.2 to 2.9%);
  - `offload_value_thesis_workload.json`.
  - Offloading captures 95% (light) and 100% (industrial) of the ideal's room over on-robot policies there.
- **Heavier workloads** (same upload and rate): offloading's value grows with energy per call and first exceeds 5%
  at 9.9 J on both robots [C].
  - Industrial robot: that is where on-robot GR-ConvNet misses the 1 s cap (t = 1.06 s).
  - Light robot: it comes earlier (t = 0.43 s), because the battery-limited robot pays for on-robot energy, and the
    value rises again where the cap is missed (30 J, t = 1.32 s).
- A grid-wide median is not quoted: it would depend on the grid's chosen range.
- The best fixed offload policy captures more than half of the room over on-robot policies everywhere except:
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
over 22 energies × 8 payloads; `part2_failing_pairs.csv` also gives all duties). The shares depend on the grid's
range; the last column, where failing starts, does not:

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
