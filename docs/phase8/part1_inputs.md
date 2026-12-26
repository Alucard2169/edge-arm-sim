# Phase 8, Part 1: inputs for "when does adaptive offloading start to pay?"

**Status: Part 1 approved with changes (owner, 2026-12-26; see §12). Part 2 follows in `part2_result.md`.** Follow-on work, outside the frozen
thesis. Calculation only: no simulator, physics trials, ML or GUI.

Labels: **[M]** measured in our simulation · **[C]** calculated here · **[S-pub]** sourced, peer-reviewed or accepted ·
**[S-pre]** sourced, preprint · **[S-ds]** datasheet or product page · **[S-forum]** forum post · **[A]** assumed ·
**NR** not reported by the source. Sources are listed in `sources.md`.

## 0. Start record
- Branch `phase8-offload-regime`, created from `phase2-c1-pilot` at `b386214` ("docs: handoff time corrected").
  Tree `ac8c694`. Worktree `~/phase8-offload-regime`, clean at creation (no changed or untracked files).
- The main checkout `~/edge-arm-sim` is on `phase3-p2p-fleet` with its own uncommitted `.gitignore` change. Not touched.
- No frozen file, script, parameter or number is changed. New files: `docs/phase8/*`, `scripts/p8_*.py`,
  `results/phase8/*`.

## 1. Which code computes what (reused, not rewritten)

| Quantity | Code (frozen, imported unchanged) |
|---|---|
| Per-attempt time and energy for each method (e = GR-ConvNet on the robot, L = GG-CNN2 on the robot, O = offload) and GPU mode | `scripts/q10b_final_analysis.py`: `robot_costs` → cost dict `c`; `perception_terms`, `attempt_cost` |
| Shift model: renewal-reward Markov chain over (attempt 1–3, link up/down); items = delivery rate × min(8 h, battery ÷ power); abandonment; share of attempts over 1 s | `q10b.evaluate` |
| Attempt outcome rates (5 outcome types × 3 attempts × arm), durations by outcome | `q10b.tensor`, `q10b.durations` on `results/q10-final/trials.jsonl` [M] |
| Fixed-policy family (e/L sequences of 1–3 attempts × GPU awake / on-demand / pre-wake, offload with each fallback) | `q10b.fixed_candidates` |
| The frozen switching rule (θ chosen on the selection half; time-limited and battery-limited tables) | `q10b.rule_comparison` procedure |
| Phase I fluid bound: best mix of two fixed policies under shift time and battery | `sim/experiment.py: fluid_regime` |
| Link goodput distribution | `sim/radio.py: World.rate_mbps` (3GPP InF + 802.11ac), sampled by `scripts/p8_link_rates.py` |

**Check (done, `scripts/p8_reuse_check.py`, `results/phase8/reuse_check.json`)** [C]: with the frozen inputs the
reused code gives light a / e / e pre-wake / L / O = 543.3 / 621.3 / 684.5 / 604.1 / 702.1 items and industrial
a / e / L / O = 741.1 / 847.0 / 723.3 / 848.3. These are the frozen values (543 / 621 / 685 / 604 / 702 and
741 / 847 / 723 / 848). One `evaluate` call takes 0.65 ms.

**How workloads enter without a new energy model.** Every workload quantity is already a field of q10b's cost dict
`c`: inference time `lat_h`, inference power `inc_h` (so energy = `inc_h × lat_h`), upload time `tx` = size ÷ rate,
`lat_up` = edge latency + `tx` + RTT. Part 2 builds `c` per grid point and calls the unchanged `evaluate`.

**Three small additions need your approval** (each is a wrapper around q10b functions; each reduces exactly to the
frozen model at the frozen inputs, and Part 2 re-runs the check above first):
1. **Pre-wake, retries not foreseen.** `attempt_cost` uses on-demand wake for attempts 2–3. This reproduces Phase 5's
   event model: 670.3 against 670.4 items (−2.07% against −2.10%) [C].
   - **Problem:** it puts **11.8% of perceptions over 1 s** [C]. That breaks the 5% cap. So the brief's "+5% without
     foreseen retries" (702 ÷ 670) compares O with a policy that fails the cap.
   - **Proposed cap-meeting variant, "hold":** after a perception the GPU stays awake until the attempt's outcome is
     known. A retry then starts with no wait. Cost: awake minus asleep power over the attempt's duration.
2. **Perception duty** (needed for the robot-type sweep). See §6.
3. **Ideal adaptive bound as a linear programme** over (state, method, GPU mode) time shares. It is the same bound as
   `fluid_regime` over every table, just faster. See §5. It is checked against `fluid_regime` on a subset of points.

## 2. Corrections to the brief, found while gathering inputs
1. **Today's GR-ConvNet values are not MEASURED.** The latency and power on robot hardware are choices in
   `sim/params.py`:
   - 50 ms on the AGX Orin add-on: the paper's 20 ms on a desktop GPU × 2.5 [A].
   - 100 ms on the Xavier NX: × 5 [A].
   - 23 W increment: the 30 W nvpmodel budget − 7 W idle [A].
   - 9.31 W on the Xavier NX: a preprint's Xavier NX inference power for another workload, applied to GR-ConvNet [A].
   - What is measured in simulation [M]: success rates, attempt durations, the JPEG-20 depth frame (mean
     **2,394 B = 19.2 kbit**), and CPU work. GR-ConvNet's forward pass on the laptop CPU (207 ms) is measured but
     not used.
2. **On the light robot, the GPU's wake cycle costs more energy than the inference.** One pre-woken perception
   charges (7 − 1.1) W × (3.5 + 0.05 + 0.5) s = **23.9 J** of GPU wake and sleep, against **1.15 J** of
   inference [C from S-forum and A].
3. **Availability.** The frozen link uses A = 0.991 [A] with mean outage 5 s [A]. The 3GPP model at mid-AP gives
   goodput 0 in **2.4%** of station-time samples (A ≈ 0.976) [C]. The 0.991 is kept as the main value; see §7.
4. **The frozen radio tops out at 50.7 Mbps goodput** (802.11ac, 20 MHz, 1 stream, × 0.65 MAC efficiency [A]).
   Swept rates above 50.7 Mbps are [A]: they would need wider channels or another radio.
5. **No source reports per-inference power or energy for a 3D grasp planner or a VLA on Jetson-class hardware in
   its text** (§4). The only sourced energies for VLAs are per episode, on Jetson Thor, compute rails only.
   - So without a bracket (§4, decision D3), the result is **UNCLEAR by construction.**
6. **Placement changes VLA success, and the model cannot show it.** π0.5's handover success is 80% on Thor or an
   A100 and **30% on Orin AGX** [S-pre, Pohland §5.2.4]. Our model keeps the 2D-grasp success rates for every
   workload, so it measures only the energy and time cost of where the model runs.

## 3. Workload axis and grid
Per inference call (= per attempt when there is one call per attempt, as in the frozen model):

| Axis | Grid | Start (today) | Label |
|---|---|---|---|
| Inference energy E (beyond background power) | 25 log-spaced points, 0.5 J to 600 J | light 1.15 J, industrial 0.93 J | [C] from [A] |
| Inference time t | main: t = E ÷ the robot's frozen increment (light 23 W, industrial 9.31 W). Sensitivity: E ÷ (module maximum − idle): AGX Orin 60 − 7 = 53 W; Xavier NX 20 − 4.04 = 15.96 W | 0.05 s / 0.10 s | [A] / [S-ds] |
| Upload size S | 12 log-spaced points, 19.2 kbit to 20 Mbit | 19.2 kbit | [M] start, grid [A] |
| Upload goodput R | 2, 5, **8.45 (p5)**, **10 (frozen)**, 20, **42.25 (median)**, 50, 100, 200 Mbps | 10 Mbps | p5 and median [C] via the 3GPP model; rest [A] |
| Edge (server) latency | main: frozen 20 ms. Sensitivity: t ÷ 7.3 (π0.5 Orin 440 ms ÷ A100 60 ms) | 20 ms | [S-pub, 2020] / [C from S-pre] |
| RTT | frozen 10 ms | | [A] |

- Points where t exceeds the cap, or S ÷ R does, are kept and flagged, not dropped.
- At 600 J and 23 W, t is 26 s, so no one-call local policy meets a 1 s cap there. That is reported as such.

## 4. Real workloads to place on the axis
NR = not reported. "Bound" = **[C] upper bound**: the module's datasheet maximum power × the sourced latency. It is
**not an estimate of the value**; it is only for the robustness test in D3.

| Workload | Hardware | Latency per call | Power / energy | Upload per call | Response time the task needs | Status |
|---|---|---|---|---|---|---|
| GR-ConvNet (frozen e) | AGX Orin add-on (light) / Xavier NX (industrial) | 50 ms / 100 ms [A] | 23 W → 1.15 J / 9.31 W → 0.93 J [A] | 2,394 B JPEG-20 depth [M] | 1 s cap, ≤5% over (owner rule) | repo |
| GG-CNN2 (frozen L) | robot CPU | 30 ms [A] | 20 W → 0.60 J (light), 2 W → 0.06 J (industrial) [A] | not offloaded | as above | repo |
| E3GNet (6-DoF, RGB-D) | Jetson Xavier NX (mode NR) | **126.7 ms** (TX2: 157.9 ms) | NR. Bound ≤ 20 W × 0.1267 s = 2.5 J | NR (RGB-D, size NR) → swept | NR → no cap, and 1 s [A] | [S-pub] ISCAS 2025 |
| GraspNet-baseline (6-DoF) | Xavier NX | **363.1 ms** | NR. Bound ≤ 7.3 J | NR → swept | NR | [S-pub] same paper, Table II |
| HGGD (6-DoF) | Xavier NX | **418.1 ms** | NR. Bound ≤ 8.4 J | NR → swept | NR | [S-pub] same paper |
| π0.5 (VLA), action chunk | Orin AGX / Thor / A100 | **440 / 144 / 60 ms** (§5.2.4); A100 batch 1: 63.3 ms (Table 4) | W and J NR (Fig. 9 is a plot with no values). Bound Orin ≤ 60 W × 0.44 s = 26.4 J; Thor ≤ 130 W × 0.144 s = 18.7 J | per request NR. Streams: 3 cameras 640×480 at 30 FPS, lossless ~100 Mbit/s, H.264 **12 / 6.5 Mbit/s** | no number: "strict real-time requirements"; "expect 100–200 ms" (expected, not needed); task window 70 s; chunk 50, executes 20 | [S-pre] Pohland 2603.18284 v1 |
| π0.5 | AGX Orin / Thor | RTTmax **457.3 / 180.6 ms** (Table 7; includes observation transfer) | per inference NR | NR; resolution NR | NR | [S-pub, accepted] ASPLOS '27 (front matter; not yet presented) |
| GR00T N1.6 | AGX Orin / Thor | RTTmax **206.8 / 126.7 ms** | **Thor: 73 J per successful episode** (compute rails); 34.8 J (Long) and 16.8 J (Short) at 85% success | NR | NR | same |
| OpenVLA-OFT | AGX Orin / Thor | RTTmax **528.2 / 306.8 ms** | NR | NR | NR | same |
| Cosmos-Policy | AGX Orin / Thor | RTTmax **2,558.4 / 1,023.0 ms** | **Thor: > 1,000 J per episode** | NR | NR | same |
| OpenVLA | AGX Orin, MAX mode | **1.20 Hz** (the paper's per-chunk ms values have inconsistent units and are not used) | NR | one 224×224 RGB image, bytes NR | NR | [S-pub] Asilomar 2025 (arXiv comment; ACM page unreadable) |
| π0 | AGX Orin / Thor | 920.6 / 246.0 ms (Table 1) | "Energy (kJ)" 1.866 / 1.282, measurement window undefined → **not used** | NR | NR | [S-pre] 2604.24447 |

- **Per-episode energies** (GR00T 73 J, Cosmos > 1,000 J) are placed directly on the per-attempt energy axis, taking
  one episode as one attempt. Two caveats: they are on Thor, which neither of our robots carries, and they count
  compute rails only.
- **Not used:** GraRe (AAAI-27) times detectors on a desktop RTX 2060 (2.0–2.3 s), not on Jetson-class hardware.
  EagleVLA (preprint 2607.12659) was seen only in a search snippet and not read.

## 5. Policies
All of them share the same GPU options and the same swept sleep power and wake time ("fixed policies get the same
sleep options").

**GPU modes** (light robot only; the industrial robot's GPU is inside its Xavier NX and is never gated):
- awake;
- asleep (no on-robot GR-ConvNet);
- on-demand (each call waits for the wake);
- pre-wake with retries foreseen (frozen);
- pre-wake with retries not foreseen, in two forms: "wait" (on-demand at retries, fails the cap) and "hold" (§1.1).

**Fixed policies:**
- F1, always local (e e e), in each GPU mode.
- F2, GG-CNN2 only (L L L), GPU asleep.
- F3, the frozen sequence family: e/L sequences of 1–3 attempts in each GPU mode (`q10b.fixed_candidates`).
- F4, always offload (O when the link is up), with link-down fallback to e (awake / on-demand / hold), to L, or
  stop.
- F5, the frozen switching rule. θ is re-chosen at each grid point by the frozen procedure on the selection half,
  then the rule is evaluated.
- **Best fixed** = the policy with the most items per 8 h shift among F1–F4 that meet that workload's cap. The rule
  (F5) is reported beside it.

**Ideal adaptive (upper bound):**
- It chooses e / O / L / stop per state (attempt 1–3 × link up/down), knowing the link state 3.5 s ahead.
- It has perfect GPU pre-wake for every on-robot call, retries and link-down fallbacks included.
- It can switch on the battery: any time-share of such tables that fits within 8 h and the battery.
- Computed as a linear programme over state-action time shares. The constraints are shift time, battery energy, the
  Markov flow balance, and the cap (calls over the cap ≤ 5% of calls).
- This equals `fluid_regime` over all 1,728 deterministic tables, but runs faster. It is checked on a subset.
- It bounds every policy that uses battery, link or GPU state within this model. It does not cover the rate
  variation inside "link up" (§7).

## 6. Robots and the robot-type sweep
- **Light and industrial robots unchanged** (`sim/params.py`): light 43.2 W base, 216 Wh, AGX Orin add-on
  7 / 1.1 W, 3.5 s wake; industrial 137.8 W background + 191.6 W arm motion, 1,467 Wh usable, Xavier NX.
- **Sweep (owner addendum).** Base-plus-arm power P_robot = 10, 15, 20, 30, 43.2, 60, 80, 120, 160, 240, 320 W [A grid].
  - Modelled as `P_bg` = P_robot and `P_mv` = 0 [A].
  - Two anchors: the light robot's compute and its 216 Wh battery, and the industrial robot's compute and its
    1,467 Wh battery.
  - Every grid point is [A]. Real robots are marked on the sweep:

| Robot | Base + arm power | Basis | Link (read 2026-12-26) |
|---|---|---|---|
| Stretch 3 | **43.2 W** (minimal load); 108 W (high CPU) | 216 Wh ÷ 5 h and ÷ 2 h [C]. Runtimes [S-ds]. 216 Wh from 12 V × 18 Ah [S-ds] and Pohland [S-pre] | http://docs-arch.hello-robot.com/0.3/hardware/battery_maintenance_guide_se3/ |
| Stretch 3 (Pohland) | **30 W** sensors and motors | [S-pre] §5.3 | arXiv:2603.18284 |
| Stretch 4 | **64–85 W** | 25.6 V × 20 Ah = 512 Wh ÷ 6–8 h [C from S-ds] | https://docs.hello-robot.com/stretch4_docs/working-with-stretch/general_use/keeping-stretch-charged.md |
| PAL TIAGo (1 battery) | **144–180 W** | 720 Wh ÷ 4–5 h [C]. Autonomy [S-ds]; 36 V 20 Ah is the repo's citation, **not printed on today's page** | https://pal-robotics.com/robots/tiago/ |
| MiR250 base | **125 W** | 1.63 kWh ÷ 13 h [C]. 13 h [S-ds]; the 1.63 kWh is the repo's citation, **not on today's spec page** | https://mobile-industrial-robots.com/products/robots/mir250/specifications |
| + xArm 6 | +8.4 W idle, +191.6 W moving | repo citation; **today's pages do not print it and the PDF could not be read** → treat as [A] until checked | https://www.ufactory.cc/xarm-collaborative-robot/ |
| + Kinova Gen3 | **+36 W** average | [S-ds] | https://www.kinovarobotics.com/product/gen3-robots |
| Boston Dynamics Spot | **376 W** (above the 320 W top) | 564 Wh ÷ 90 min [C from S-ds] | https://bostondynamics.com/products/spot/ |
| TurtleBot 4 | NR | 26 Wh [S-pre]; runtime not found | — |

**Perception duty** τ = time between call starts during an attempt: once per attempt (frozen, about 1 per 12 s),
6, 3, 1, 0.5 s, and continuous (τ = t) [A grid]. The proposed per-attempt cost is addition 2 in §1:
- Calls per attempt of outcome type y: n_y = ⌈duration_y ÷ τ⌉. The frozen case keeps n = 1.
- The first call adds its latency to the attempt, as in the frozen model. The others overlap with the motion.
- Energy: n × E (on the robot), or n × (radio power × S ÷ R + CPU encode) (offload).
- GPU: if τ − t ≥ wake + sleep entry, it can sleep between calls. Otherwise it stays awake for the whole attempt.
- Offload: if n × S ÷ R > the attempt's duration, the link cannot sustain the calls. The point is flagged as failing
  any cap.
- **Limit:** the link state is drawn at the attempt's start, so an outage in mid-attempt is not modelled.

## 7. Link
- **Frozen two-state link:** A = 0.991, mean outage 5 s [A]. Sensitivity at A = 0.976 [C, this section] and at the
  frozen grid A = 0.5, 0.75 and 0.95 with outages of 5 s and 120 s [A].
- **Upload goodput in the 3GPP InF / 802.11ac model** (`results/phase8/link_rates.json`; 30 seeds × 25 stations ×
  8 h at 5 s steps) [C]:

| Layout | Median | 5th percentile | 1st percentile | Share at 0 | Share below 10 Mbps |
|---|---|---|---|---|---|
| **mid-AP (the frozen pilot scenario)** | **42.25 Mbps** | **8.45 Mbps** | 0 | 2.4% | 7.4% |
| end-AP | 16.9 | 0 | 0 | 24.7% | 39.3% |
| two-AP | 42.25 | 12.68 | 4.23 | 0.2% | 2.5% |

- Main results are reported at the mid-AP median (42.25 Mbps) and 5th percentile (8.45 Mbps), and at 10 Mbps to
  compare with the frozen numbers. The full sweep runs from 2 to 200 Mbps.
- **Limit:** the q10b link has one rate while "up". A policy that offloads only when the rate is high is not inside
  the bound. If you want it, Part 2 can add a three-level rate state (D7).

## 8. Latency caps (owner correction)
- **2D grasp networks:** ≤ 5% of calls over 1 s.
- **Heavier workloads:** no source gives a number for the response time the task needs (§4), so each is reported
  **without a cap and with a 1 s cap [A]**.
- Every policy-workload pair that fails its cap is listed at each upload rate, not dropped.

## 9. Decision rule (committed here before any Part 2 calculation; wording from the brief, unchanged)
- For each robot, find the smallest workload at which the ideal adaptive policy beats the best fixed policy by at
  least **5% items per 8 h shift**. Call it the threshold.
- **WORTH PURSUING:** at least one sourced real workload lies past the threshold on at least one robot, and meets
  the latency cap under some policy.
- **NOT WORTH PURSUING:** no sourced workload reaches the threshold on either robot.
- **UNCLEAR:** the decision depends on values that are not reported or only illustrative. List them.

**How it is applied** (definitions only):
- Gain = items(ideal) ÷ items(best fixed meeting its cap) − 1. It is computed from point estimates at the frozen
  pooled rates. At the sourced workloads, 95% object-resampled intervals are added beside it (B = 2,000).
- The threshold is the smallest E on the grid with gain ≥ 5%, given for each slice (robot, S, R, duty, cap). Any
  point where the gain falls back below 5% at larger E is reported.
- If no fixed policy meets the cap but the ideal does, the point is "adaptive only", and it is reported separately.
- A sourced workload "lies past the threshold" if its sourced latency, energy and payload are past it. Where a value
  is NR, D3 applies.
- Also reported:
  - the threshold at 2% and 10%;
  - the threshold across GPU sleep power 0.5 / 1.1 / 3 W (final pre-registration §4) × wake time
    1, 2, 3.5, 5, 7, 10, 15, 20, 30 s (Phase 5 pre-registered stress values);
  - where always-offload alone captures most of the gain: (best F4 − best local fixed) ÷ (ideal − best local fixed);
  - whether some fixed policy is within 1% of the ideal everywhere;
  - the region of (P_robot, τ) where the gain is ≥ 5%, at each workload.

## 10. Run plan for Part 2 (after approval)
- About 27,000 main grid points, 110,000 in the robot sweep and 120,000 in the GPU sweep. Each point needs about 90
  `evaluate` calls and one LP, about 65 ms.
- That is **about 4–5 h**, single-threaded, nice 19, with the 75/70 °C and battery pauses.
- Results are written after each slice. The first slice is checked against the frozen numbers before the rest runs.
- Figure: gain against workload energy (per robot, at R = 8.45 / 10 / 42.25 Mbps), with the sourced workloads marked
  and NR bounds drawn as intervals.

## 11. Decisions needed from the owner (my default in bold)
- **D1.** The GR-ConvNet start values are [A], not [M]. **Use them, labelled [A].**
- **D2.** Pre-wake with retries not foreseen. **Report both "wait" (fails the cap) and "hold"; only "hold" may be
  the best fixed policy.**
- **D3.** NR energies. **Test robustness with the bound [0, module maximum × sourced latency].** If the decision is
  the same at both ends, it stands; if not, it is UNCLEAR and the values are listed. Without D3 the result is
  UNCLEAR outright.
- **D4.** **Approve the duty addition in §6.**
- **D5.** Inference time **= E ÷ the frozen increment** (main), with the module maximum as sensitivity.
- **D6.** Edge latency **frozen at 20 ms** (main), with t ÷ 7.3 as sensitivity.
- **D7.** Rate variation while the link is up: **not modelled** (stated as a limit), or add a three-level rate state.
- **D8.** Robot sweep anchors: **216 Wh and 1,467 Wh, `P_mv` = 0.** xArm 6 power stays [A] until its datasheet is read.

## 12. Owner answers (2026-12-26, recorded before any Part 2 calculation)
1. **Labels:** GR-ConvNet latency and power are ASSUMED everywhere (changed above in §2 and §4; the frozen docs do
   not call them measured).
2. **Retry timing:**
   - **Main cap-meeting "not foreseen" policy: speculative wake.** Waking starts before any non-final attempt ends;
     the GPU sleeps again if the attempt succeeds, and the extra wake energy is charged.
   - "Hold" is also reported.
   - The fixed baseline is whichever of the two meets the cap with more items.
   - The late-wake variant ("wait") is reported only as failing the cap.
   - **Implementation [A]:** the failure is known only at the attempt's end, and the attempt's outcome type is not
     known in advance. So the wake starts at (shortest retry-causing duration − wake time) after the motion starts:
     9.1 − 3.5 = 5.6 s at the frozen values. The GPU then stays awake until the attempt ends.
     - If a retry follows, the idle-awake time beyond the wake is charged.
     - If the item ends, the whole wasted wake, idle-awake time and sleep entry are charged.
3. **Heavy workloads:** proceed and report the threshold map.
   - A real workload is placed on the map only if every input comes from its source.
   - A per-episode energy may be converted only if the source also gives the episode length and the inference count
     (labelled CALCULATED). Otherwise the workload is **unplaced**.
   - The decision is likely UNCLEAR; that is acceptable.
4. **Outside the model:** the report gets a section on placement changing task success for heavy models.
5. **D5–D8:** not changed by the owner ("Then run Part 2"), so the defaults in §11 are used.
6. **Later the same day:** the owner asked for AGX Orin active and idle-awake power from NVIDIA's Jetson
   PowerEstimator (labelled "NVIDIA estimate", on a new branch, frozen parameters unchanged), with the GPU
   sensitivity map rerun and the estimate marked on it. The tool requires an NVIDIA login (it redirects to
   login.nvidia.com), so the values must come from the owner's session. Waiting for them.

## 13. Owner clarification of the committed rule (2026-12-26, before any Part 2 result was read)
1. **Only robot manipulation perception workloads count toward the decision:** 2D grasp networks, 3D grasp planners
   and VLA policies with sourced values. MLPerf models are reference marks on the plot, not deciding workloads.
2. **Latency in the decision:** a deciding workload must meet its sourced response time or, if none is sourced, the
   1 s cap [A]. Results without a cap are sensitivity only and never decide.
3. **Seen before this clarification: no Part 2 output.**
   - The only runs so far reproduce the frozen numbers at frozen inputs (`results/phase8/reuse_check.json`).
   - An engine check (`scripts/p8_engine.py`, frozen inputs) stopped with an error before it printed anything.
   - No workload grid point had been computed. Nothing in Part 2 is post hoc on this account.

## 14. Open sources added at the owner's request (2026-12-26; PowerEstimator skipped, it needs a login)
Details are in `sources_open.md` on branch `phase8-open-sources`. Sleep power and wake time have no open source;
they stay [A] and are swept.

## 15. Post hoc addition (2026-12-26, 10:12 IST, after the first Part 2 chunk was seen)
- The first chunk (light robot, perception once per attempt) showed that the best fixed policy is offloading with a
  GG-CNN2 fallback almost everywhere.
- So a sensitivity **without GG-CNN2** (the heavy model either on the robot or offloaded, nothing else) was added as
  section `noL` in `scripts/p8_part2.py`.
- It is **POST HOC**, it never decides, and it is reported as such.
- Nothing else in the plan was changed after seeing output.

## 16. D7 answered by the owner (2026-12-26, about 13:10 IST): time-varying upload rate. POST HOC
- **When:** after the first Part 2 chunk had been seen (best gain 0.66%), as the owner asked us to record. Also, in
  fairness: the whole Part 2 grid had been run and its verdict (NOT WORTH PURSUING, `part2_result.md`, commit e58509c after the history rewrite that removed PDFs)
  computed and reported in the session before this answer arrived. The owner asked for D7 to be answered before they
  read that verdict.
- **The case:** the per-attempt upload rate comes from the Phase I 3GPP InF / 802.11ac model along the ping-pong route,
  correlated as in Phase I (spatial and temporal AR(1) shadowing), with the AP mid-floor and at the end of the floor.
  The rate takes only 10 values in that model (outage and 9 MCS goodputs). So the link state is the rate level at the
  start of each attempt, with transitions measured from the trace (retry: same station; next item: next station).
  This is not the three-level fallback. Details are in `scripts/p8_d7.py`.
- **Policies:**
  - best fixed policy: no rate information; it falls back only when the link is down, as frozen;
  - simple rate-threshold rule: offload if the current rate ≥ θ, else run locally. θ, the local method, the number
    of attempts and the GPU mode are tuned on seeds 0–14 and reported on seeds 15–29;
  - ideal adaptive policy: the LP upper bound over the same states.
  - Report: all three, and the share of the ideal's gain the rule captures.
- **Decision (owner's extension of §9, made after Part 2 output was seen):**
  - Apply the committed rule (ideal vs best fixed, 5%, a deciding workload, its latency cap) separately to the
    constant-rate grid at the Phase I rates (8.45 and 42.25 Mbps) and to this varying-rate case.
  - WORTH PURSUING if either passes. Both are reported separately.
- **If the threshold rule gets within 1 point of the ideal,** that is stated: a simple rule then already captures
  the value, and ML or RL is not needed.
- **Owner clarification (2026-12-26, before any D7 output):**
  - The deciding "best fixed" policy is the Part 2 one: it offloads when the link is up, falls back on the robot when
    the link is down, and never uses the link speed. The earlier "no runtime information" wording was loose.
  - **Sensitivity only:** a policy that also ignores outages. It always offloads and waits for the link to return
    (1–3 attempts per item, no on-robot fallback). This shows what outage fallback alone is worth, especially with
    the AP at the end of the floor.
  - The wait is the time until the rate at the same station is above zero again, measured on the Phase I trace. The
    attempt then offloads at that rate. An attempt counts as over 1 s if the wait plus its upload latency is over
    1 s. The policy is reported with and without the cap.

## 17. Owner decisions on workloads and the cap (2026-12-26, about 14:20 and 14:45 IST)
- **Workloads:**
  - VLA workloads are context only. The model gives them grasp success rates and a 2D-grasp backup, which a VLA
    task cannot use.
  - D7 is also run for VLAs with no GG-CNN2. The fallback is the VLA on the robot: each source ran it on an AGX
    Orin (Pohland: 32 GB), and the light robot carries the 64 GB module.
  - No further search for VLA payloads or energies.
- **Deciding workloads:** 2D grasp networks and 3D grasp planners only. At most one hour was spent sourcing
  latency, energy or power, and payload for 3D planners on Jetson-class hardware (record in `sources.md`). Any value
  not found stays NR.
- **Item 1, a correction to the committed rule, not a new rule:**
  - A deciding workload's perceptions must meet its sourced response time. If none is sourced, at most 5% of
    perceptions may be over 1 s [A].
  - Uploads are no longer required to finish within the planner's on-robot time. Calls run at the slower of the duty
    and their own latency. Late perceptions reuse the previous estimate. The waiting they cause is charged, and only
    the first perception of each attempt blocks, as frozen.
  - The strict keep-up rule used for the earlier continuous and fast-duty results was stricter than §9. It is kept
    in those files and is superseded for deciding.
  - Implementation: `p8_engine.PERCEPTION_CAP` (off by default, so Part 2's own numbers are unchanged).
- **Item 2, decided after the planner points were seen:** continuous mode counts as deciding for a planner only if
  its source, or another cited source, shows it run continuously or closed-loop. Otherwise its continuous-mode
  result is context.

## 18. Phase 8 closed (owner, 2026-12-26, after all results were seen)
- **Headline:** NOT WORTH PURSUING within datasheet bounds for the deciding workloads, in both modes and both link
  cases.
  - Bound: full module power × sourced latency; all payload sizes.
  - Untested exception: tasks needing responses faster than the planners' 0.13–0.42 s.
- **The UNCLEAR reading** (no deciding workload placeable, item 4's wording) is kept beside it.
- **This resolution of item 4's wording was made after the results were seen.**
- No follow-on. Both branches pushed without PDFs.
- **Later edit (owner):**
  - The thesis paragraph and §3 no longer quote grid-wide medians or shares as headlines; a median depends on the
    grid's chosen range.
  - They quote offloading's value at the thesis workload instead: 3.0% (light, 95% interval 0.6–6.0%) and 0.6%
    (industrial, −1.2 to 2.9%), B = 1,000 objects resampled.
  - For heavier workloads they give the pattern and the 5% crossover: 9.9 J per call on both robots.

## 19. Rerun under the corrected time model B(1) (owner, 2026-12-26, after phase 8 was closed; POST HOC)
- **Owner's question:** were the Part 2 decision and the thesis-paragraph figures rerun under the final corrected time
  model (branch `phase2-time-check`, ff6c20e, B(k) at k = 1)?
- **Answer: no.**
  - Phase 8 branched from `phase2-c1-pilot` b386214, before the time check.
  - Every phase 8 result through 5601381 uses the frozen time model A: q10b durations, the ×2.571 stretch, 12 s per
    success.
  - The time check did not touch phase 8 either (`time_check_sweep.md`: "D7 is not covered here").
- **Rerun (POST HOC):** `P8_TIME_MODEL=B1` in `scripts/p8_engine.py`; outputs in `results/phase8/time_B1/`.
  The model A record in `results/phase8/` is unchanged.
- **What B1 takes from ff6c20e:**
  - B(1) attempt times, per outcome: (median duration − median moving) + 1 × median moving. A success adds the 8 s
    delivery drive at base power. Arm-motion energy uses the median moving time. `durations_k` is copied from
    `q11b_model_B_full.py`.
  - Attempt times: 12.67 s (success), 3.55 s (not lifted), 5.27 s (dropped or lost), 11.71 s (timeout). The 8 s
    station travel is kept.
  - The sleep-only-if-worthwhile pre-wake controller (`q11e_prewake_fix.py`): no perception waits for a wake. The
    frozen rule would have made every pre-woken perception wait 0.45 s under B(1).
- **Phase 8 definitions carried over, each [A]:**
  - Perceptions per attempt are counted over the arm attempt, without the success's delivery drive: n = ceil(arm
    time ÷ duty).
  - The speculative and hold modes keep the GPU awake only until the arm attempt's outcome is known, also without
    the drive.
  - **The controller's gap charge is bracketed.** The exact charge needs the previous attempt's outcome, which the
    chain state does not carry.
    - "Full" charges 4 s at awake power before every foreseen on-robot perception, as frozen (upper bound).
    - "Short" charges min(4 s, 3.55 s) before every foreseen retry (lower bound).
    - All runs use "full". The bracket is reported where it matters.
- **Checks:**
  - Model A still reproduces phase 8 exactly:
    - engine check: attempt cost 0, chain 0, LP against fluid_regime 2e-16;
    - light e-e-e values unchanged;
    - 40 random main-grid rows, difference 0.
  - B1 equals the time check's `model_B1.json` exactly for light e-e-e awake (661.27), L-L-L (690.26), O
    (747.78), the rule as registered (661.20), the ideal-rule reference (749.05), and industrial e-e-e (1,225.83),
    L-L-L (1,131.27) and O (1,228.26).
  - Light e-e-e with pre-wake: 727.22 (full) to 727.50 (short), bracketing the time check's 727.47.
- **What was rerun:**
  - Part 2 main grid and every sensitivity;
  - D7 grid, workload bounds, the corrected-cap runs and the deciding-workload robustness runs;
  - the thesis-workload bootstrap (same seed, B = 1,000);
  - the planners at constant rate;
  - the D7 trace check.
  - Same code, grids, seeds and decision rule. Only the time model differs.
- **Result** (`part2_result.md` §T; `results/phase8/time_B1/comparison_A_vs_B1.json`):
  - **The verdict is unchanged:** NOT WORTH PURSUING within datasheet bounds. Every deciding value stays below 5%:
    2D networks ≤ 1.6% (was 2.8%), 3D planners ≤ 2.0% (was 1.6%). The UNCLEAR-by-placement reading is unchanged.
  - **Thesis workload:**
    - light robot: 3.0% (751.1 vs 729.2; 1.5–4.8%), was 3.0% (711.7 vs 690.7; 0.6–6.0%);
    - industrial robot: 0.4% (1,234.3 vs 1,228.8; −0.4 to 1.9%), was 0.6% (867.3 vs 862.3; −1.2 to 2.9%).
  - **5% crossover:**
    - industrial robot: 9.9 J, unchanged (the cap step at 9.0 J);
    - light robot: the first grid point moves from 9.9 J to 6.8 J. Between grid points the crossing moves only
      from about 6.9 J to 6.7 J.
  - **The approved thesis paragraph is not edited.** A POST HOC note under it gives the B(1) figures; whether to
    replace them is the owner's decision.
- **Later edit (owner, after §T was seen):**
  - The thesis paragraph now quotes the B(1) figures. The 5% thresholds are interpolated crossings, not the next
    grid point: about 6.7 J (light robot) and about 9 J (industrial robot, the cap step).
  - One line under the paragraph keeps the model A figures.
